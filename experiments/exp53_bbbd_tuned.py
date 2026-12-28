"""BBBD: tuned trained decoders as stronger comparators for attentive versus distracted viewing.

    python experiments/exp53_bbbd_tuned.py riemann
    python experiments/exp53_bbbd_tuned.py eegnet

Section 4 of docs/bbbd_upgrade_plan.md. Both decoders leave one participant out and choose their
settings from training participants only.

riemann: one covariance matrix per recording and band on all 64 channels, tangent space at the
training mean, logistic regression. The band set and penalty are chosen by grouped inner
cross-validation.
eegnet: the two-ear derivation in 30 s windows, four configurations, the one with the lowest loss
on ten held-out training participants is applied to the test participant.

Each is compared with the ISC classifier of exp47 by participant.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from joblib import Parallel, delayed
from pyriemann.estimation import Covariances
from pyriemann.tangentspace import TangentSpace
from scipy.signal import butter, sosfiltfilt
from scipy.stats import wilcoxon
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import eegnet_train as et, results_io as rio  # noqa: E402
from exp39_bbbd_full import boot  # noqa: E402
from exp43_bbbd_corrca import CACHE, build_cache  # noqa: E402
from exp47_bbbd_foldwise import fold_ba, grams  # noqa: E402

FS, WIN, N_VAL = 32, 30, 10
BANDS = {"broad": [(1, 15)], "bank": [(1, 4), (4, 8), (8, 12), (12, 15)]}
PENALTIES = [1e-4, 1e-3, 1e-2, 1e-1, 1.0]
CONFIGS = [{"lr": lr, "F1": f, "drop_prob": d, "kernel_length": 16}
           for lr in (1e-3, 3e-4) for f, d in ((8, .25), (16, .5))]


def covariances(path):
    x = np.load(CACHE / path).astype(np.float64).T
    bands = sorted({b for v in BANDS.values() for b in v})
    y = [sosfiltfilt(butter(4, b, "band", fs=FS, output="sos"), x) for b in bands]
    return dict(zip(bands, Covariances("oas").transform(np.stack(y))))


def tangent(covs, tr, te):
    a, b = zip(*[(t.transform(c[tr]), t.transform(c[te]))
                 for c in covs for t in [TangentSpace(metric="riemann").fit(c[tr])]])
    s = StandardScaler().fit(np.hstack(a))
    a, b = s.transform(np.hstack(a)), s.transform(np.hstack(b))
    # an L2 penalty is unchanged by rotation, so the fit in the row space of the training data is
    # the same as in the full space, with hundreds of columns instead of thousands
    V = np.linalg.svd(a, full_matrices=False)[2].T
    return a @ V, b @ V


def riemann_fold(covs, y, sub, test):
    tr, te = np.flatnonzero(sub != test), np.flatnonzero(sub == test)
    score = {}
    for i, j in GroupKFold(5).split(tr, y[tr], sub[tr]):
        for name, bands in BANDS.items():
            a, b = tangent([covs[k] for k in bands], tr[i], tr[j])
            for c in PENALTIES:
                p = LogisticRegression(C=c, max_iter=2000).fit(a, y[tr[i]]).predict(b)
                score.setdefault((name, c), []).append(balanced_accuracy_score(y[tr[j]], p))
    name, c = max(score, key=lambda k: np.mean(score[k]))
    a, b = tangent([covs[k] for k in BANDS[name]], tr, te)
    p = LogisticRegression(C=c, max_iter=2000).fit(a, y[tr]).predict_proba(b)[:, 1]
    return te, p, f"{name} {c:g}"


def eegnet_fold(X, y, sub, test, seed):
    rng = np.random.default_rng(seed)
    pool = sorted(set(sub) - {test})
    val = np.isin(sub, rng.choice(pool, N_VAL, replace=False))
    te = sub == test
    tr = ~val & ~te
    Xtr, Xva, Xte = et.normalize(X[tr], X[val], X[te])
    best = None
    for cfg in CONFIGS:
        model, _, vl, _ = et.fit_eegnet(Xtr, y[tr], Xva, y[val], 1, seed, "cuda", **cfg)
        if best is None or min(vl) < best[0]:
            best = (min(vl), et.predict(model, Xte, "cuda")[1], f"lr {cfg['lr']:g} F1 {cfg['F1']}")
    return np.flatnonzero(te), best[1], best[2]


def score(sub, rec, y, p):
    u = pd.DataFrame({"s": sub, "f": rec, "y": y, "p": p}).groupby(["s", "f"]).mean().reset_index()
    u["hit"] = (u.p > .5) == u.y
    return u.groupby(["s", "y"]).hit.mean().groupby("s").mean()


def main(which):
    index, names = build_cache()
    d = index[index.experiment.isin([2, 3])].reset_index(drop=True)
    i7, i8 = names.index("T7"), names.index("T8")
    two_ear = lambda path: (lambda x: np.asarray(x[:, i7] - x[:, i8]))(np.load(CACHE / path, mmap_mode="r"))  # noqa: E731
    y, sub = (d.session == "ses-02").to_numpy().astype(np.int64), d.subject.to_numpy()
    if which == "riemann":
        c = Parallel(n_jobs=4)(delayed(covariances)(p) for p in d.path)
        covs = {b: np.stack([x[b] for x in c]) for b in c[0]}
        rec = np.arange(len(d))
        folds = Parallel(n_jobs=2, verbose=20)(delayed(riemann_fold)(covs, y, sub, t) for t in sorted(set(sub)))
    else:
        w = [two_ear(p) for p in d.path]
        w = [x[:len(x) // (WIN * FS) * WIN * FS].reshape(-1, 1, WIN * FS) for x in w]
        rec = np.repeat(np.arange(len(d)), [len(x) for x in w])
        X, y, sub = np.concatenate(w).astype(np.float32), y[rec], sub[rec]
        folds = []
        for k, t in enumerate(sorted(set(sub))):
            folds.append(eegnet_fold(X, y, sub, t, k))
            print(f"fold {k + 1} {folds[-1][2]}", flush=True)
    p = np.full(len(y), np.nan)
    for te, q, _ in folds:
        p[te] = q
    ba = score(sub, rec, y, p)
    ref = fold_ba(grams(d, lambda r: two_ear(r.path))).reindex(ba.index)
    diff = ref - ba
    out = {"label": f"BBBD tuned {which}, leave one participant out", "ba": float(ba.mean()), "ci95": boot(ba),
           "n": int(len(ba)), "chosen": pd.Series([f[2] for f in folds]).value_counts().to_dict(),
           "isc_ba": float(ref.mean()), "isc_minus_decoder": float(diff.mean()), "isc_minus_decoder_ci95": boot(diff),
           "p": float(wilcoxon(diff).pvalue), "per_subject": {k: float(v) for k, v in ba.items()}}
    print({k: v for k, v in out.items() if k != "per_subject"}, flush=True)
    rio.write_json(ROOT / "results" / f"bbbd_tuned_{which}.json", out)


if __name__ == "__main__":
    main(sys.argv[1])
