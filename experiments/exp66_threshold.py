"""How the result depends on the fit of the threshold: weights of participants, scale of the scores, strength of the penalty.

    python experiments/exp66_threshold.py

Section 13 of docs/bbbd_upgrade_plan.md, exploratory. The scores of a fold do not depend on the classifier, so all
variants are fitted to the same scores.
"""

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from exp39_bbbd_full import boot
from exp43_bbbd_corrca import CACHE, build_cache
from exp47_bbbd_foldwise import ROOT, corrca_groups, fold_scores, grams
from exp57_followup import mean_ba, second_viewings
from exp62_selection import SIGNALS, without
from exp63_nested_permutation import threshold
from exp64_preprocessing import SHARED, TWO, recordings, signal_grams
from exp65_robustness import SINGLE
from src import results_io as rio

N_DRAWS, N_PERM, GRID = 100, 1000, (0.01, 0.1, 1, 10, 100, 1000)
VARIANTS = {"default": (False, False), "weighted": (True, False), "scaled": (False, True), "weighted and scaled": (True, True)}


def equal_weights(y, sub):
    """Each participant counts the same in each condition; mean one."""
    _, cell, n = np.unique([f"{s}|{c}" for s, c in zip(sub, y)], return_inverse=True, return_counts=True)
    return len(y) * (1 / n[cell]) / (1 / n[cell]).sum()


def line(x, y, m, C, scale):
    """Slope and intercept of an L2-penalised logistic regression (as scikit-learn, solved to convergence)."""
    s = x.std() if scale else 1.0
    w, b = threshold(x / s, y.astype(float), C * m, len(x))
    return w / s, b


def inner_choice(x, y, sub, scale):
    """The C with the highest balanced accuracy per participant in five folds of whole participants."""
    people = np.unique(sub)
    fold, own = np.searchsorted(people, sub) % 5, np.searchsorted(people, sub)
    n = np.stack([np.bincount(own[y == c], minlength=len(people)) for c in (0, 1)])
    score = []
    for C in GRID:
        hit = np.zeros(len(x))
        for f in range(5):
            a = fold != f
            w, b = line(x[a], y[a], np.ones(a.sum()), C, scale)
            hit[~a] = (w * x[~a] + b > 0) == y[~a]
        right = np.stack([np.bincount(own[y == c], hit[y == c], minlength=len(people)) for c in (0, 1)])
        with np.errstate(invalid="ignore"):
            score.append(np.nanmean(right / n))
    return GRID[int(np.argmax(np.round(score, 12)))]


def one_draw(g, seed, grid, kw):
    """Hits of every variant for one draw of the omitted reference viewer, and the C chosen in each fold."""
    rows, chosen = [], []
    for (x, y, sub), (tx, ty, s, v) in fold_scores(g, rng=np.random.default_rng(seed), **kw):
        one, eq = np.ones(len(x)), equal_weights(y, sub)
        fits = {k: line(x, y, eq if w else one, 1, sc) for k, (w, sc) in VARIANTS.items()}
        if grid:
            for sc, name in ((False, "raw"), (True, "scaled")):
                fits |= {f"{name} C={C:g}": line(x, y, one, C, sc) for C in GRID}
                C = inner_choice(x, y, sub, sc)
                fits[f"{name} C chosen"] = line(x, y, one, C, sc)
                chosen.append((name, C))
        rows.append(pd.DataFrame({"sub": s, "video": v, "y": ty, **{k: (w * tx + b > 0) == ty for k, (w, b) in fits.items()}}))
    return pd.concat(rows), chosen


def per_participant(h):
    return h.drop(columns="video").groupby(["sub", "y"]).mean().groupby("sub").mean()


def score(ba):
    return {"ba": float(ba.mean()), "ci95": boot(ba), "n": int(len(ba))}


def variants(pool, g, grid=False, **kw):
    done = pool(delayed(one_draw)(g, s, grid, kw) for s in range(N_DRAWS))
    ba = sum(per_participant(h) for h, _ in done) / N_DRAWS
    rec = sum(h.set_index(["sub", "video", "y"]).astype(float) for h, _ in done) / N_DRAWS
    changed = {k: float(np.mean([(h[k] != h["default"]).mean() for h, _ in done])) for k in VARIANTS}
    out = {k: score(ba[k]) for k in ba}
    for k in list(VARIANTS)[1:]:
        d = ba[k] - ba["default"]
        out[k] |= {"change": float(d.mean()), "change_ci95": boot(d), "recordings_changed": changed[k], "participants_changed_over_5_points": int((d.abs() > .05).sum()),
                   "attentive_correct": float(rec[k].groupby("y").mean()[0]), "distracted_correct": float(rec[k].groupby("y").mean()[1])}
    if grid:
        c = pd.DataFrame([q for _, l in done for q in l], columns=["scale", "C"])
        out["chosen"] = {n: {f"{k:g}": float(v) for k, v in d.C.value_counts(normalize=True).sort_index().items()} for n, d in c.groupby("scale")}
    return out, ba


def inner(g, t):
    return per_participant(one_draw(without(g, t), 0, False, {})[0]).mean()


def nested(pool, gs, outer):
    """Rule (a) of exp62 in each variant: signal chosen for each participant from the accuracies of the others."""
    people = next(iter(outer.values())).index
    res = pool(delayed(inner)(g, t) for g in gs.values() for t in people)
    inn = {s: pd.DataFrame(res[i * len(people):(i + 1) * len(people)], index=people) for i, s in enumerate(gs)}
    out = {}
    for label, names in (("three", list(SIGNALS)), ("five", list(gs))):
        for v in VARIANTS:
            pick = pd.DataFrame({s: inn[s][v] for s in names}).idxmax(axis=1)
            out.setdefault(label, {})[v] = {**score(pd.Series({t: outer[pick[t]].loc[t, v] for t in people})), "chosen": pick.value_counts().to_dict()}
    return out


def order_hits(folds, label, weighted, scaled):
    hit = {}
    for t, z in folds.items():
        y, te = z["sub"].map(label).to_numpy(), (z["sub"] == t).to_numpy()
        x, sub = z.x.to_numpy(), z["sub"].to_numpy()[~te]
        m = np.ones(len(sub))
        if weighted:
            _, cell, n = np.unique(sub, return_inverse=True, return_counts=True)
            m = 1 / n[cell]
        for c in (0, 1):
            m[y[~te] == c] *= len(sub) / 2 / m[y[~te] == c].sum()
        mu = x[~te].mean() if scaled else 0.0
        w, b = line(x[~te] - mu, y[~te], m, 1, scaled)
        hit[t] = ((w * (x[te] - mu) + b > 0) == y[te]).mean()
    return pd.Series(hit)


def order_null(folds, label, seed):
    lab = pd.Series(np.random.default_rng(seed).permutation(label.to_numpy()), label.index)
    return [mean_ba(order_hits(folds, lab, *v), lab) for v in VARIANTS.values()]


def order_matched(pool, g):
    rng = np.random.default_rng(0)
    label = second_viewings(g, None, rng).groupby("sub").y.first()
    folds = {s: second_viewings(g, s, rng) for s in label.index}
    null = np.array(pool(delayed(order_null)(folds, label, s) for s in range(N_PERM)))
    out = {}
    for i, (k, v) in enumerate(VARIANTS.items()):
        hit = order_hits(folds, label, *v)
        a, b = (hit[label[hit.index] == c].to_numpy() for c in (0, 1))
        bs = [(rng.choice(a, len(a)).mean() + rng.choice(b, len(b)).mean()) / 2 for _ in range(5000)]
        out[k] = {"ba": mean_ba(hit, label), "ci95": [float(q) for q in np.percentile(bs, [2.5, 97.5])],
                  "p_permutation": float((1 + (null[:, i] >= mean_ba(hit, label) - 1e-12).sum()) / (N_PERM + 1))}
    return out


if __name__ == "__main__":
    index = recordings()
    used = index[index.eog & (index.experiment != 4)].reset_index(drop=True)
    i23 = used[used.experiment < 4]
    every = {s: signal_grams(used, "A", "eog", c) for s, c in (SIGNALS | SINGLE).items()}
    gs = {s: {k: d for k, d in g.items() if d["exp"] != 5} for s, g in every.items()}
    n = i23.groupby(["subject", "session"]).size()
    out = {"label": "exp66 fit of the threshold", "n_draws": N_DRAWS, "n_perm": N_PERM, "grid": GRID, "recordings_per_participant_and_condition": [int(n.min()), int(n.max())], "signals": {}}
    with Parallel(n_jobs=8) as pool:
        out["both_experiments"], ba = variants(pool, gs[TWO], True)
        out["own_experiment"], own = variants(pool, gs[TWO], True, within=True)
        out["own_experiment"]["by_experiment"] = {e: {v: float(own.loc[own.index.str.startswith(f"e{e}"), v].mean()) for v in VARIANTS} for e in "23"}
        print(out, flush=True)
        outer = {TWO: ba}
        for s, g in gs.items():
            if s != TWO:
                out["signals"][s], outer[s] = variants(pool, g)
        out["nested"] = nested(pool, gs, outer)
        print(out["signals"], out["nested"], flush=True)
        g5 = every[TWO]
        out["order_matched"] = {"all_videos": order_matched(pool, g5), "shared_videos": order_matched(pool, {k: d for k, d in g5.items() if k[0] == 5 or k in SHARED.values()})}
        print(out["order_matched"], flush=True)
        old, _ = build_cache()
        old = old[old.experiment.isin([2, 3])]
        out["signals"]["64 channels averaged"], full = variants(pool, grams(old, lambda r: np.load(CACHE / r.path, mmap_mode="r")))
        out["signals"]["CorrCA"], _ = variants(pool, corrca_groups(old), agg=np.sum, within=True)
        print({k: out["signals"][k] for k in ("64 channels averaged", "CorrCA")}, flush=True)
    assert set(full.index) == set(ba.index)
    out["two_ears_minus_64_channels"] = {v: {"mean": float((ba[v] - full[v]).mean()), "ci95": boot(ba[v] - full[v]), "n": len(ba)} for v in ("default", "scaled")}
    rio.write_json(ROOT / "results" / "bbbd_threshold.json", out)
