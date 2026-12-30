"""BBBD: attention accuracy with every reference rebuilt inside each leave-one-participant-out fold.

    python experiments/exp47_bbbd_foldwise.py

In exp45 and exp46 each recording's ISC was computed once, against a reference that excluded
only the recording's own participant, and the ISC values were then split into
leave-one-participant-out folds. A training participant's reference therefore contained the
held-out participant's attentive viewing, so held-out EEG reached the training features. Here
every reference is rebuilt inside each fold from the training participants alone. A training
recording is compared with the other training participants; the held-out recording is compared
with the training participants with one of them, drawn at random, left out, so that the two
references have the same size. The per-video centring and the logistic threshold are fitted on
the fold's training rows, as before.

An ISC is the correlation of a centred signal with the mean of other centred signals, so it
follows from the Gram matrix of a video's recordings. That makes it cheap to rebuild every
reference in every fold, bootstrap resample and permutation, and so the cluster bootstrap and
the permutation test are run on the complete pipeline: reference construction, centring,
threshold fitting, leave-one-participant-out prediction and balanced accuracy.
"""

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import boot  # noqa: E402
from exp43_bbbd_corrca import CACHE, build_cache, cell_covariances, fold_filters  # noqa: E402
from exp45_bbbd_reference import FS, REF_SES, paired, quiz_points, signals  # noqa: E402

N_BOOT, N_PERM, SEED = 5000, 10000, 0
warnings.filterwarnings("ignore", "Mean of empty slice")


def grams(index, load, win=None, step=None):
    """Per (experiment, video): participant, session and the Gram matrices of the centred
    signals, shape (windows, channels, n, n). `load` gives a (time, channels) array per row."""
    out = {}
    for (e, task), d in index.groupby(["experiment", "video"]):
        X = [load(r) for r in d.itertuples()]
        L = min(len(x) for x in X)
        X = np.stack([np.asarray(x[:L], dtype=np.float64).reshape(L, -1) for x in X])
        w = L if win is None else win * FS
        G = []
        for s0 in range(0, L - w + 1, w if step is None else step * FS):
            x = X[:, s0:s0 + w] - X[:, s0:s0 + w].mean(1, keepdims=True)
            G.append(np.einsum("ntc,mtc->cnm", x, x))
        out[(e, task)] = {"exp": e, "orig": d.subject.to_numpy(), "sub": d.subject.to_numpy(),
                          "ses": d.session.to_numpy(), "G": np.stack(G)}
    return out


def members(orig, ses, rule, test=None, k=None, rng=None):
    """Row i marks the recordings averaged into recording i's reference."""
    ref = REF_SES if (ses == REF_SES).any() else ses[0]
    M = orig[:, None] != orig[None, :]
    if rule == "attentive":
        M &= (ses == ref)[None, :]
    elif rule == "condition":
        M &= ses[:, None] == ses[None, :]
    if test is not None:
        M &= (orig != test)[None, :]
    if k is not None:
        for i in range(len(M)):
            idx = np.flatnonzero(M[i])
            if len(idx) > k:
                M[i, rng.choice(idx, len(idx) - k, replace=False)] = False
    elif test is not None:
        # a training recording's reference lacks its own participant and the held-out one
        for i in np.flatnonzero(orig == test):
            M[i, rng.choice(np.flatnonzero(M[i]))] = False
    return M


def isc(G, M, agg):
    """ISC of each recording with the mean of its reference, per window: shape (windows, n)."""
    M = M.astype(np.float64)
    num = np.einsum("wcij,ij->wci", G, M)
    den = np.einsum("ij,wcjk,ik->wci", M, G, M)
    with np.errstate(invalid="ignore", divide="ignore"):
        return agg(num / np.sqrt(np.einsum("wcii->wci", G) * den), axis=1)


def fold_scores(groups, rule="attentive", k=None, agg=np.nanmean, within=False, rng=None, drop=None):
    """Leave-one-participant-out scores with every reference rebuilt without the held-out participant: per fold, ISC centred
    per video, condition and participant of the training recordings, and the same with the video for the held-out ones.
    `within` restricts training to the held-out participant's experiment, as the per-experiment CorrCA filters require.
    `drop` names, per held-out participant, others who are kept out of references, centring and threshold."""
    rng = rng or np.random.default_rng(SEED)
    fixed = {g: isc(d["G"], members(d["orig"], d["ses"], rule, k=k, rng=rng), agg)
             for g, d in groups.items() if not isinstance(d["G"], dict)}
    exp_of = {o: d["exp"] for d in groups.values() for o in d["orig"]}
    for t in sorted(exp_of):
        tr, te = [], []
        for g, d in groups.items():
            if within and d["exp"] != exp_of[t]:
                continue
            held, out = d["orig"] == t, np.isin(d["orig"], (drop or {}).get(t, []))
            if isinstance(d["G"], dict):
                r = isc(d["G"][t], members(d["orig"], d["ses"], rule, t, k, rng), agg)
            elif held.any() or out.any():
                r = isc(d["G"], members(d["orig"], d["ses"], rule, t if held.any() else None, k, rng) & ~out, agg)
            else:
                r = fixed[g]
            y = np.broadcast_to((d["ses"] == "ses-02").astype(int), r.shape)
            sub = np.broadcast_to(d["sub"], r.shape)
            ok = ~np.isnan(r)
            a, b = ok & ~held & ~out, ok & held
            if not a.any():
                continue
            mu = r[a].mean()
            tr.append((r[a] - mu, y[a], sub[a]))
            if b.any():
                te.append((r[b] - mu, y[b], sub[b], np.full(b.sum(), f"{g[0]}-{g[1]}")))
        if te:
            yield [np.concatenate(c) for c in zip(*tr)], [np.concatenate(c) for c in zip(*te)]


def fold_hits(groups, *args, C=1.0, **kwargs):
    """Per recording: correct or not, with the threshold fitted on the training scores of each fold."""
    hits = []
    for (x, y, _), (tx, ty, s, v) in fold_scores(groups, *args, **kwargs):
        clf = LogisticRegression(C=C).fit(x[:, None], y)
        hits.append(pd.DataFrame({"sub": s, "video": v, "y": ty, "hit": clf.predict(tx[:, None]) == ty}))
    return pd.concat(hits)


def fold_ba(groups, *args, **kwargs):
    """Per-participant balanced accuracy of fold_hits."""
    return fold_hits(groups, *args, **kwargs).groupby(["sub", "y"]).hit.mean().groupby("sub").mean()


def table(groups, rule):
    """Whole-video ISC per recording against references that exclude only its own participant."""
    rows = []
    for (e, task), d in groups.items():
        r = isc(d["G"], members(d["orig"], d["ses"], rule), np.nanmean)[0]
        rows += [{"experiment": e, "subject": s, "session": ss, "video": task, "isc": v}
                 for s, ss, v in zip(d["sub"], d["ses"], r)]
    return pd.DataFrame(rows).dropna()


def subset(groups, exps):
    return {g: d for g, d in groups.items() if d["exp"] in exps}


def resample(groups, rng):
    """Participants drawn with replacement within experiment; copies keep their original identity."""
    pick = {e: rng.choice(sorted({o for d in subset(groups, [e]).values() for o in d["orig"]}),
                          len({o for d in subset(groups, [e]).values() for o in d["orig"]}))
            for e in {d["exp"] for d in groups.values()}}
    out = {}
    for g, d in groups.items():
        idx, sub = [], []
        for c, s in enumerate(pick[d["exp"]]):
            j = np.flatnonzero(d["orig"] == s)
            idx += list(j)
            sub += [f"{s}#{c}"] * len(j)
        idx = np.array(idx, dtype=int)
        out[g] = {"exp": d["exp"], "orig": d["orig"][idx], "sub": np.array(sub), "ses": d["ses"][idx],
                  "G": d["G"][..., idx[:, None], idx[None, :]]}
    return out


def boot_stats(groups, seed):
    rng = np.random.default_rng(seed)
    b = resample(groups, rng)
    att = table(b, "attentive")
    q = quiz_points(table(b, "condition"))
    d, rep = paired(att, [2, 3]).mean(), paired(att, [5]).mean()
    return [d, fold_ba(subset(b, [2, 3]), rng=rng).mean(), rep, d / rep, spearmanr(q.isc_c, q.acc_c).statistic]


def perm_stats(groups, seed):
    """Condition labels swapped within randomly chosen participants; the whole pipeline is rerun."""
    rng = np.random.default_rng(seed)
    ids = sorted({o for d in groups.values() for o in d["orig"]})
    swap = [s for s in ids if rng.random() < 0.5]
    flip = {g: {**d, "ses": np.where(np.isin(d["orig"], swap), np.where(d["ses"] == "ses-01", "ses-02", "ses-01"), d["ses"])}
            for g, d in groups.items()}
    return paired(table(flip, "attentive"), [2, 3]).mean(), fold_ba(flip, rng=rng).mean()


def summary(ba):
    return {"isc_loso_ba": float(ba.mean()), "ba_ci95": boot(ba), "n": int(len(ba))}


def corrca_groups(index):
    """Per video, the Gram matrices of the CorrCA components fitted without each participant."""
    cov, cells = cell_covariances(index)
    filters = {}
    for e, j, W in fold_filters(index, cov, cells):
        filters.setdefault(e, {})[j] = W
    out = {}
    for (e, task), d in index.groupby(["experiment", "video"]):
        X = [np.load(CACHE / p, mmap_mode="r") for p in d.path]
        L = min(len(x) for x in X)
        X = np.stack([np.asarray(x[:L], dtype=np.float64) for x in X])
        X -= X.mean(1, keepdims=True)
        G = {}
        for j, W in filters[e].items():
            Y = X @ W
            G[j] = np.einsum("ntc,mtc->cnm", Y, Y)[None]
        out[(e, task)] = {"exp": e, "orig": d.subject.to_numpy(), "sub": d.subject.to_numpy(),
                          "ses": d.session.to_numpy(), "G": G}
    return out


def main():
    index, names = build_cache()
    i7, i8, it7, ip7, it8, ip8 = (names.index(c) for c in ("T7", "T8", "T7", "TP7", "T8", "TP8"))
    cached = lambda f: (lambda r: f(np.load(CACHE / r.path, mmap_mode="r")))  # noqa: E731
    two_ear = cached(lambda x: x[:, i7] - x[:, i8])
    idx = index[index.experiment.isin([2, 3, 4, 5])]
    i23 = index[index.experiment.isin([2, 3])]
    out = {"label": "BBBD attention accuracy with references rebuilt inside each leave-one-participant-out fold"}

    g_all = grams(idx, two_ear)
    g23 = subset(g_all, [2, 3])
    ba = fold_ba(g23)
    out["two_ear"] = summary(ba)
    print("two ear", out["two_ear"], flush=True)
    out["unlabelled_reference"] = summary(fold_ba(g23, "unlabelled"))
    out["condition_reference"] = summary(fold_ba(g23, "condition"))
    noeog = signals(i23, names, eog=False)
    out["no_eog"] = summary(fold_ba(grams(i23, lambda r: noeog[(r.experiment, r.subject, r.session, r.video)])))
    out["one_ear"] = summary(fold_ba(grams(i23, cached(lambda x: np.stack([x[:, it7] - x[:, ip7], x[:, it8] - x[:, ip8]], 1)))))
    out["full64_average"] = summary(fold_ba(grams(i23, cached(lambda x: x))))
    print("montages", {k: out[k] for k in ("unlabelled_reference", "condition_reference", "no_eog", "one_ear", "full64_average")}, flush=True)
    out["corrca"] = summary(fold_ba(corrca_groups(i23), agg=np.sum, within=True))
    print("corrca", out["corrca"], flush=True)

    out["reference_size"] = {}
    for k in (1, 2, 5, 10, 20):
        reps = [fold_ba(g23, k=k, rng=np.random.default_rng(SEED + r)) for r in range(10)]
        b = pd.concat(reps, axis=1).mean(1)
        out["reference_size"][k] = {"mean_ba": float(b.mean()), "ci95": boot(b)}
    out["window"] = {}
    for w in (30, 60, 120):
        b = fold_ba(grams(i23, two_ear, win=w))
        out["window"][w] = {"mean_ba": float(b.mean()), "ci95": boot(b)}
    print("practical", out["reference_size"], out["window"], flush=True)

    seeds = np.random.SeedSequence(SEED).generate_state(N_BOOT + N_PERM)
    stats = np.array(Parallel(n_jobs=-1, batch_size=16)(delayed(boot_stats)(g_all, s) for s in seeds[:N_BOOT]))
    ci = np.percentile(stats, [2.5, 97.5], axis=0).T
    dep = {f"{k}_ci95_cluster": [float(x) for x in c] for k, c in zip(("diff", "ba", "repeat", "ratio", "rho"), ci)}
    print("bootstrap", dep, flush=True)
    obs_diff = paired(table(g23, "attentive"), [2, 3]).mean()
    null = np.array(Parallel(n_jobs=-1, batch_size=16)(delayed(perm_stats)(g23, s) for s in seeds[N_BOOT:]))
    dep["diff_p_permutation"] = float((1 + np.sum(np.abs(null[:, 0]) >= abs(obs_diff))) / (N_PERM + 1))
    dep["ba_p_permutation"] = float((1 + np.sum(null[:, 1] >= ba.mean())) / (N_PERM + 1))
    dep["ba_null_mean"], dep["ba_null_95"] = float(null[:, 1].mean()), float(np.percentile(null[:, 1], 95))
    dep.update({"n_boot": N_BOOT, "n_perm": N_PERM})
    out["dependence"] = dep
    print("dependence", dep, flush=True)
    rio.write_json(ROOT / "results" / "bbbd_foldwise.json", out)


if __name__ == "__main__":
    main()
