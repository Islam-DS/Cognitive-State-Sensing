"""Follow-up analyses: order-matched attention, around-ear blocks, non-inferiority to 64 channels.

    python experiments/exp57_followup.py

Section 6, items 1 to 3, of docs/bbbd_upgrade_plan.md, written after the first-round results.
"""

import json
import sys
import warnings

import mne
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import wilcoxon
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

from exp52_ceegrid import DATA, FS, N_DRAWS, ROOT, SECONDS, ba
from exp39_bbbd_full import boot
from exp43_bbbd_corrca import CACHE, build_cache
from exp47_bbbd_foldwise import corrca_groups, fold_ba, grams, isc, members
from src import results_io as rio

warnings.filterwarnings("ignore", "Mean of empty slice")
N_PERM = 5000


def second_viewings(groups, test, rng):
    """ISC of second viewings, minus the mean ISC of the training participants' first viewings."""
    out = []
    for (e, v), d in groups.items():
        held = d["orig"] == test
        r = isc(d["G"], members(d["orig"], d["ses"], "attentive", test if held.any() else None, None, rng), np.nanmean)[0]
        two = d["ses"] == "ses-02"
        out.append(pd.DataFrame({"sub": d["orig"][two], "y": int(e != 5), "x": (r - np.nanmean(r[~two & ~held]))[two]}))
    return pd.concat(out).dropna()


def threshold_accuracy(folds, label):
    """Per-participant share of second viewings classified correctly; label maps participant to group."""
    hit, score = {}, {}
    for t, z in folds.items():
        y = z["sub"].map(label).to_numpy()
        te = (z["sub"] == t).to_numpy()
        clf = LogisticRegression(class_weight="balanced").fit(z[["x"]].to_numpy()[~te], y[~te])
        hit[t] = (clf.predict(z[["x"]].to_numpy()[te]) == y[te]).mean()
        score[t] = z.x[te].mean()
    return pd.Series(hit), pd.Series(score)


def mean_ba(hit, label):
    g = hit.index.map(label)
    return float((hit[g == 0].mean() + hit[g == 1].mean()) / 2)


def order_matched():
    index, names = build_cache()
    i7, i8 = names.index("T7"), names.index("T8")
    g = grams(index[index.experiment.isin([2, 3, 5])],
              lambda r: (lambda x: x[:, i7] - x[:, i8])(np.load(CACHE / r.path, mmap_mode="r")))
    rng = np.random.default_rng(0)
    every = second_viewings(g, None, rng)
    label = every.groupby("sub").y.first()
    folds = {t: second_viewings(g, t, rng) for t in label.index}
    hit, score = threshold_accuracy(folds, label)
    obs = mean_ba(hit, label)

    def permuted(seed):
        lab = pd.Series(np.random.default_rng(seed).permutation(label.to_numpy()), index=label.index)
        return mean_ba(threshold_accuracy(folds, lab)[0], lab)

    null = np.array(Parallel(n_jobs=8)(delayed(permuted)(s) for s in range(N_PERM // 5)))
    g0, g1 = hit[label[hit.index] == 0].to_numpy(), hit[label[hit.index] == 1].to_numpy()
    bs = [(rng.choice(g0, len(g0)).mean() + rng.choice(g1, len(g1)).mean()) / 2 for _ in range(5000)]
    return {"ba": obs, "ci95": [float(v) for v in np.percentile(bs, [2.5, 97.5])],
            "attentive_correct": float(g0.mean()), "distracted_correct": float(g1.mean()),
            "auc_participants": float(roc_auc_score(label[score.index], -score)),
            "p_permutation": float((1 + (null >= obs).sum()) / (len(null) + 1)), "null_mean": float(null.mean()),
            "n_attentive": len(g0), "n_distracted": len(g1), "n_perm": len(null)}


def load_blocks(sub):
    """Left-minus-right signal of blocks 1 to 5, NaN where a block is missing or cut short."""
    f = next((DATA / sub / "eeg").glob("*_eeg.set"))
    ev = pd.read_csv(next((DATA / sub / "eeg").glob("*_events.tsv")), sep="\t")
    raw = mne.io.read_raw_eeglab(f, verbose="error")
    t = ev.onset[ev.value == "StartTrigger"].to_numpy(float)
    end = np.append(t[1:], raw.times[-1])
    out = np.full((5, SECONDS * FS), np.nan)
    for b in range(5):
        if end[b] - t[b] < SECONDS + 10:
            continue
        r = raw.copy().crop(t[b] - 10, t[b] + SECONDS + 10).load_data(verbose="error")
        r.filter(1, 45, verbose="error").resample(FS, verbose="error")
        x = r.get_data()[:, 10 * FS:(10 + SECONDS) * FS] * 1e6
        sd = 1.4826 * np.median(np.abs(x - np.median(x, 1, keepdims=True)), 1)
        good = (sd > 0.5) & (sd < 3 * np.median(sd))
        left = np.array([c.startswith("L") for c in raw.ch_names])
        y = x[good & left].mean(0) - x[good & ~left].mean(0)
        out[b] = (y - y.mean()) / np.linalg.norm(y - y.mean())
    return out


def blocks_accuracy(G, chosen, side, seed, C=None):
    rng, C = np.random.default_rng(seed), G if C is None else C
    hit = np.zeros(len(side))
    for i in range(len(side)):
        pools = {b: [np.flatnonzero((side == s) & (np.arange(len(side)) != i) & ~np.isnan(np.diagonal(G[b]))) for s in (0, 1)]
                 for b in chosen[i]}
        for _ in range(N_DRAWS):
            r = np.zeros(2)
            for b, pool in pools.items():
                k = min(map(len, pool))
                for s in (0, 1):
                    j = rng.choice(pool[s], k, replace=False)
                    r[s] += C[b][i, j].sum() / np.sqrt(G[b][np.ix_(j, j)].sum())
            hit[i] += (r[1] > r[0]) == side[i]
    return hit / N_DRAWS


def ceegrid_blocks():
    info = pd.read_csv(DATA / "participants.tsv", sep="\t")
    side = (info.attended_ch == "right").to_numpy().astype(int)
    chosen = info[["first_bl", "second_bl", "third_bl"]].to_numpy() - 1
    X = np.stack(Parallel(n_jobs=3)(delayed(load_blocks)(s) for s in info.participant_id))
    missing = [(i, b) for i in range(len(side)) for b in chosen[i] if np.isnan(X[i, b]).any()]
    chosen = [[b for b in c if (i, b) not in missing] for i, c in enumerate(chosen)]
    G = [X[:, b] @ X[:, b].T for b in range(5)]
    hit = blocks_accuracy(G, chosen, side, 0)
    obs = ba(hit, side)

    def permuted(seed):
        s = np.random.default_rng(seed).permutation(side)
        return ba(blocks_accuracy(G, chosen, s, seed), s)

    def shifted(seed):
        k = int(np.random.default_rng(seed).integers(10 * FS, X.shape[2] - 10 * FS))
        return ba(blocks_accuracy(G, chosen, side, seed, [X[:, b] @ np.roll(X[:, b], k, 1).T for b in range(5)]), side)

    null = np.array(Parallel(n_jobs=8)(delayed(permuted)(s) for s in range(1, N_PERM + 1)))
    shift = np.array([shifted(s) for s in range(50)])
    rng = np.random.default_rng(0)
    bs = [np.mean([rng.choice(hit[side == s], (side == s).sum()).mean() for s in (0, 1)]) for _ in range(5000)]
    return {"ba": obs, "ci95": [float(v) for v in np.percentile(bs, [2.5, 97.5])],
            "p_permutation": float((1 + (null >= obs).sum()) / (N_PERM + 1)), "null_mean": float(null.mean()),
            "shifted_reference": float(shift.mean()), "n": len(side), "missing_blocks": len(missing)}


def non_inferiority():
    om = json.loads((ROOT / "results" / "bbbd_omission.json").read_text())
    rie = json.loads((ROOT / "results" / "bbbd_tuned_riemann.json").read_text())
    ear, out = pd.Series(om["two_ear_averaged"]["per_subject"]), {}
    # exp48 kept only the mean of the CorrCA draws, so one draw is recomputed per participant
    index = build_cache()[0]
    cc = fold_ba(corrca_groups(index[index.experiment.isin([2, 3])]), agg=np.sum, within=True)
    for name, d, ci in (("riemann", rie["per_subject"], rie["ci95"]),
                        ("corrca", cc, om["corrca_averaged"]["ba_ci95"])):
        x, margin = (ear - pd.Series(d)).dropna(), (ci[0] - 0.5) / 2
        lo, hi = boot(x)
        out[name] = {"difference": float(x.mean()), "ci95": [lo, hi], "margin": margin, "n": len(x),
                     "non_inferior": bool(lo > -margin), "p_one_sided": float(wilcoxon(x + margin, alternative="greater").pvalue)}
    return out


if __name__ == "__main__":
    out = {"label": "Follow-up analyses, plan section 6 items 1 to 3"}
    for name, f in (("non_inferiority", non_inferiority), ("order_matched", order_matched), ("ceegrid_three_blocks", ceegrid_blocks)):
        out[name] = f()
        print(name, out[name], flush=True)
    rio.write_json(ROOT / "results" / "bbbd_followup.json", out)
