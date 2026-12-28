"""BBBD: tuned ear-level ISC classifier, everything chosen inside the training participants.

    python experiments/exp59_tuned_isc.py

Section 6, item 5, of docs/bbbd_upgrade_plan.md. Candidate features are ISCs against the attentive
reference, rebuilt without the held-out participant as in exp47: the two-ear ISC, the same in three
bands, five ear-adjacent derivations, both, and statistics of 30 s windows. Feature set, classifier and
penalty are chosen by grouped inner cross-validation on the training participants. The comparison
is the one-feature classifier on the same draws of the reference.
"""

import sys
import warnings

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.signal import butter, sosfiltfilt
from scipy.stats import wilcoxon
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from exp53_bbbd_tuned import CACHE, FS, ROOT, build_cache, boot
from exp47_bbbd_foldwise import grams, isc, members
from src import results_io as rio

warnings.filterwarnings("ignore", "Mean of empty slice")
PAIRS = [("T7", "T8"), ("FT7", "FT8"), ("TP7", "TP8"), ("T7", "TP7"), ("T8", "TP8")]
BANDS = [None, (1, 4), (4, 8), (8, 12)]
N_DRAWS = 10
# columns: derivation x band ISC (20), then mean, SD and lower quartile of the windowed two-ear ISC
SETS = {"two-ear": [0], "two-ear bands": [0, 1, 2, 3], "five derivations": [0, 4, 8, 12, 16],
        "derivations x bands": list(range(20)), "two-ear bands + windows": [0, 1, 2, 3, 20, 21, 22],
        "all": list(range(23))}
MODELS = {**{f"logistic {c:g}": LogisticRegression(C=c, max_iter=1000) for c in (.01, .1, 1, 10)},
          **{f"svm {c:g}": SVC(C=c) for c in (.3, 1, 3)}}


def signals(path, names):
    x = np.load(CACHE / path).astype(np.float64)
    out = []
    for a, b in PAIRS:
        y = x[:, names.index(a)] - x[:, names.index(b)]
        out += [y if k is None else sosfiltfilt(butter(4, k, "band", fs=FS, output="sos"), y) for k in BANDS]
    return np.stack(out, 1)


def features(whole, wins, test, rng):
    rows = []
    for g, d in whole.items():
        held = d["orig"] == test
        M = members(d["orig"], d["ses"], "attentive", test if held.any() else None, None, rng)
        keep = lambda v, axis: v  # noqa: E731
        f = np.arctanh(isc(d["G"], M, keep)[0]).T
        w = np.arctanh(isc(wins[g]["G"], M, keep)[:, 0])
        f = np.column_stack([f, w.mean(0), w.std(0), np.percentile(w, 25, axis=0)])
        f = f - np.nanmean(f[~held], 0)
        rows.append(pd.DataFrame(f).assign(sub=d["orig"], y=(d["ses"] == "ses-02").astype(int)))
    return pd.concat(rows).dropna()


def fold(whole, wins, test, seed):
    z = features(whole, wins, test, np.random.default_rng(seed))
    tr, te = z[z["sub"] != test], z[z["sub"] == test]
    X, y, g = tr[list(range(23))].to_numpy(), tr.y.to_numpy(), tr["sub"].to_numpy()
    best = (-1, None, None)
    splits = list(GroupKFold(5, shuffle=True, random_state=seed).split(X, y, g))
    for s, cols in SETS.items():
        for m, clf in MODELS.items():
            v = np.mean([balanced_accuracy_score(y[b], make_pipeline(StandardScaler(), clf).fit(X[a][:, cols], y[a]).predict(X[b][:, cols]))
                         for a, b in splits])
            if v > best[0]:
                best = (v, s, m)
    out = {"sub": test, "seed": seed, "y": te.y.to_numpy()}
    T = te[list(range(23))].to_numpy()
    tuned = make_pipeline(StandardScaler(), MODELS[best[2]]).fit(X[:, SETS[best[1]]], y)
    out["tuned"] = tuned.predict(T[:, SETS[best[1]]]) == out["y"]
    out["single"] = make_pipeline(StandardScaler(), LogisticRegression()).fit(X[:, [0]], y).predict(T[:, [0]]) == out["y"]
    return pd.DataFrame(out).assign(chosen=f"{best[1]} | {best[2]}")


def main():
    index, names = build_cache()
    d = index[index.experiment.isin([2, 3])]
    x = {p: signals(p, names) for p in d.path}
    whole = grams(d, lambda r: x[r.path])
    wins = grams(d, lambda r: x[r.path][:, :1], win=30)
    subs = sorted({s for v in whole.values() for s in v["orig"]})
    res = pd.concat(Parallel(n_jobs=8)(delayed(fold)(whole, wins, t, s) for s in range(N_DRAWS) for t in subs))
    ba = res.groupby(["sub", "seed", "y"])[["tuned", "single"]].mean().groupby("sub").mean()
    diff = ba.tuned - ba.single
    out = {"label": "BBBD tuned ear-level ISC, nested selection, leave one participant out", "n": int(len(ba)), "n_draws": N_DRAWS,
           "n_configurations": len(SETS) * len(MODELS),
           "tuned": {"ba": float(ba.tuned.mean()), "ci95": boot(ba.tuned)}, "single": {"ba": float(ba.single.mean()), "ci95": boot(ba.single)},
           "tuned_minus_single": {"mean": float(diff.mean()), "ci95": boot(diff), "p": float(wilcoxon(diff).pvalue)},
           "chosen": res.drop_duplicates(["sub", "seed"]).chosen.value_counts().to_dict(),
           "per_subject": {k: float(v) for k, v in ba.tuned.items()}}
    print({k: v for k, v in out.items() if k != "per_subject"}, flush=True)
    rio.write_json(ROOT / "results" / "bbbd_tuned_isc.json", out)


if __name__ == "__main__":
    main()
