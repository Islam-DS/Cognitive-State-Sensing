"""SEED-VIG: the ear-adjacent channel subsets under the main (ladder) pipeline.

    python experiments/exp49_seed_vig_ear_ladder.py

exp03 compared the six ear-adjacent channels with all 17 using an earlier pipeline without
band-pass filtering or the 300-s exclusion. Here the comparison is repeated on the features of
exp14 (1-45 Hz band-pass, 8-s epochs, PERCLOS >= 0.5, first 300 s unscored, no alignment), with
each subset selecting its channels' columns, so that every condition is processed identically.
Leave-one-subject-out only; balanced accuracy per subject, averaged over subjects.
"""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import evaluation as ev, ladder as ld, results_io as rio  # noqa: E402
from exp14_ladder import BASELINE_SECONDS, load  # noqa: E402

CHANNELS = ["FT7", "FT8", "T7", "T8", "TP7", "TP8", "CP1", "CP2", "P1", "PZ", "P2", "PO3", "POZ", "PO4", "O1", "OZ", "O2"]
SUBSETS = {"17_full": CHANNELS, "ear_6": CHANNELS[:6], "ear_4": ["T7", "T8", "TP7", "TP8"], "ear_2": ["T7", "T8"]}
N_BANDS = 5


def main():
    d, X = load("seed_vig")
    X, y = X["none"], d["y"].to_numpy()
    scored = (d["time"] >= BASELINE_SECONDS).to_numpy()
    split = list(ld.splits("loso", d))
    out, per = {"label": "SEED-VIG ear-adjacent subsets, ladder pipeline, LOSO"}, {}
    for name, chans in SUBSETS.items():
        cols = [CHANNELS.index(c) * N_BANDS + b for c in chans for b in range(N_BANDS)]
        ba = ld.subject_ba(d, ld.oof_predict(X[:, cols], y, split), scored).dropna()
        per[name] = ba
        mean, lo, hi = ev.bootstrap_ci(ba.to_numpy())
        out[name] = {"n_channels": len(chans), "mean_balanced_accuracy": float(mean), "ci95": [float(lo), float(hi)],
                     "n_subjects": int(len(ba))}
        print(name, out[name], flush=True)
    diff = (per["ear_6"] - per["17_full"]).dropna()
    mean, lo, hi = ev.bootstrap_ci(diff.to_numpy())
    out["ear6_minus_full"] = {"mean": float(mean), "ci95": [float(lo), float(hi)]}
    print("ear6 - full", out["ear6_minus_full"], flush=True)
    rio.write_json(ROOT / "results" / "seed_vig_ear_ladder.json", out)


if __name__ == "__main__":
    main()
