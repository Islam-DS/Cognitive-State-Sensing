"""Live lectures: is two-ear ISC lower before a listener reports mind wandering?

    python experiments/exp55_lectures.py

Section 5 of docs/bbbd_upgrade_plan.md, exploratory. Dhindsa et al. 2019 (OSF ywztx): 15 people at
two live lectures, EEG recorded together, 13 usable probes each (1 attentive, 2 mind wandering, 3
unsure). For each probe, ISC of T7-T8 in the preceding 30 s against the mean of the other listeners.

The release does not state the channel order. It was inferred before any ISC was computed: rows
front to back, left to right within a row, gives a correlation of -.91 between channel similarity
and electrode distance, against -.73 for the alternative order found in a third-party repository.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import butter, resample_poly, sosfiltfilt
from scipy.stats import wilcoxon

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import boot  # noqa: E402

DATA = ROOT / "Datasets" / "LiveLectures"
ORDER = "Fp1 Fpz Fp2 F7 F3 F4 F8 T7 C3 C4 T8 P7 P8 O1 Oz O2".split()
FS, WIN = 256, 30


def load(s):
    """Windows (probe, time) at 32 Hz before the 13 answered probes, and the answers."""
    with np.load(DATA / f"MWEEG_Subject_{s}.npz") as d:
        x = d["EEG"][ORDER.index("T7")] - d["EEG"][ORDER.index("T8")]
        t, y = d["TriggerTime"], d["TriggerValues"]
    probes = np.flatnonzero(t == 10)
    assert len(probes) == len(y) == 13
    x = sosfiltfilt(butter(4, (1, 45), "band", fs=FS, output="sos"), x - np.median(x))
    w = np.stack([resample_poly(x[p - WIN * FS:p], 1, 8) for p in probes])
    w -= w.mean(1, keepdims=True)
    return w / np.linalg.norm(w, axis=1, keepdims=True), y


def main():
    W, Y = map(np.stack, zip(*[load(s) for s in range(15)]))
    # unit-norm windows, so that one listener's artefact cannot dominate the reference
    isc = np.array([[np.corrcoef(W[s, p], np.delete(W[:, p], s, 0).mean(0))[0, 1] for p in range(13)] for s in range(15)])
    shift = np.array([[np.mean([np.corrcoef(np.roll(W[s, p], k), np.delete(W[:, p], s, 0).mean(0))[0, 1]
                                for k in range(5 * 32, 25 * 32, 32)]) for p in range(13)] for s in range(15)])
    d = [isc[s, Y[s] == 1].mean() - isc[s, Y[s] == 2].mean() for s in range(15)
         if (Y[s] == 1).sum() >= 2 and (Y[s] == 2).sum() >= 2]
    m = pd.Series((isc - shift).mean(1))
    out = {"label": "Live lectures: T7-T8 ISC before attentive and mind-wandering reports", "exploratory": True,
           "channel_order": "inferred, see docstring", "answers": {str(k): int((Y == k).sum()) for k in (1, 2, 3)},
           "isc": {"mean": float(isc.mean()), "minus_shifted": float(m.mean()), "ci95": boot(m), "p": float(wilcoxon(m).pvalue)},
           "attentive_minus_wandering": {"mean": float(np.mean(d)), "ci95": boot(pd.Series(d)),
                                         "p": float(wilcoxon(d).pvalue), "n": len(d), "n_positive": int(np.sum(np.array(d) > 0))}}
    print(out, flush=True)
    rio.write_json(ROOT / "results" / "live_lectures.json", out)


if __name__ == "__main__":
    main()
