"""BBBD: EEGNet as the deep trained decoder for attentive versus distracted viewing.

    python experiments/exp44_bbbd_eegnet.py

Same question as the gradient-boosted tree of exp41, on the two-ear derivation T7-T8, 4 s
epochs at 128 Hz cached by exp43. EEGNet uses the project's fixed, unsearched braindecode
defaults and early stopping (src/eegnet_train.py). Leave-one-student-out holds out four
further training students for early stopping; the pooled arm keeps recordings, not
students, apart, as for the tree. Epoch probabilities are averaged per recording and
balanced accuracy is computed per student, as everywhere else in the BBBD analyses.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.model_selection import StratifiedGroupKFold

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import eegnet_train as et, results_io as rio  # noqa: E402
from exp39_bbbd_full import boot  # noqa: E402
from exp43_bbbd_corrca import CACHE  # noqa: E402


def score(subject, file, y, p):
    u = pd.DataFrame({"s": subject, "f": file, "y": y, "p": p}).groupby(["s", "f"]).mean().reset_index()
    u["hit"] = (u.p > 0.5) == u.y
    ba = u.groupby(["s", "y"]).hit.mean().groupby("s").mean()
    return {"mean_ba": float(ba.mean()), "ci95": boot(ba), "n": int(len(ba)),
            "per_subject": {str(k): float(v) for k, v in ba.items()}}


def run(X, y, subject, file, train, val, test, device):
    Xtr, Xva, Xte = et.normalize(X[train], X[val], X[test])
    model, _, _, stop = et.fit_eegnet(Xtr, y[train], Xva, y[val], X.shape[1], 0, device)
    return et.predict(model, Xte, device)[1], stop


def main():
    d = np.load(CACHE / "epochs.npz")
    X, y, subject, file = d["X"][:, :1], d["y"].astype(np.int64), d["subject"], d["recording"]
    device = "cuda" if torch.cuda.is_available() else "cpu"
    subjects = sorted(set(subject))
    codes = np.array([subjects.index(s) for s in subject])
    out = {"label": "BBBD EEGNet, attentive versus distracted, two-ear T7-T8", "channels": [str(d["channels"][0])]}

    p, stops = np.full(len(y), np.nan), []
    for k in range(len(subjects)):
        tr, va, te = et.loso_fold_indices(codes, k, seed=k)
        p[te], s = run(X, y, subject, file, tr, va, te, device)
        stops.append(s)
        print(f"loso {k + 1}/{len(subjects)} stop {s}", flush=True)
    out["loso"] = {**score(subject, file, y, p), "median_stopping_epoch": float(np.median(stops))}
    print("loso", out["loso"], flush=True)

    p = np.full(len(y), np.nan)
    rng = np.random.default_rng(0)
    for trval, te in StratifiedGroupKFold(5, shuffle=True, random_state=0).split(X, y, file):
        files = np.unique(file[trval])
        val_files = rng.choice(files, len(files) // 5, replace=False)
        va = trval[np.isin(file[trval], val_files)]
        tr = trval[~np.isin(file[trval], val_files)]
        assert not set(file[tr]) & set(file[te]) and not set(file[va]) & set(file[te])
        p[te], _ = run(X, y, subject, file, tr, va, te, device)
    out["pooled"] = score(subject, file, y, p)
    print("pooled", out["pooled"], flush=True)
    rio.write_json(ROOT / "results" / "bbbd_eegnet.json", out)


if __name__ == "__main__":
    main()
