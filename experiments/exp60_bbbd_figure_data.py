"""BBBD: participant scores and one stretch of signal for the figures of paper/bbbd.

    python experiments/exp60_bbbd_figure_data.py

No new result is computed here. The scores are those of exp45, averaged per participant and
viewing, and the script stops if their mean difference is not the published one. The signal
example is chosen by rule: the first video of Experiment 2, and in it the 15 s window whose
similarity between two halves of the attentive viewers is the median over all windows.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp43_bbbd_corrca import build_cache  # noqa: E402
from exp45_bbbd_reference import FS, corr, isc_table, signals  # noqa: E402

WIN = 15 * FS


def main():
    index, names = build_cache()
    sig = signals(index[index.experiment.isin([2, 3, 5])], names)
    scores = isc_table(sig).groupby(["experiment", "subject", "session"]).isc.mean().unstack()
    published = json.loads((ROOT / "results" / "bbbd_reference.json").read_text())["eog"]
    diff = (scores["ses-01"] - scores["ses-02"]).dropna()
    for exps, key in (([2, 3], "attention_diff"), ([5], "repeat_drop")):
        assert np.isclose(diff[diff.index.get_level_values(0).isin(exps)].mean(), published[key], atol=1e-6), key
    rio.write_csv(ROOT / "results" / "bbbd_participant_isc.csv", scores.reset_index())

    keys = [k for k in sig if k[0] == 2 and k[3] == "task-stim01"]
    n = min(len(sig[k]) for k in keys)
    att, dis = (np.stack([sig[k][:n] for k in sorted(keys) if k[2] == s]) for s in ("ses-01", "ses-02"))
    # z-scored so that no single viewer with a large amplitude dominates the average
    att, dis = ((x - x.mean(1, keepdims=True)) / x.std(1, keepdims=True) for x in (att, dis))
    a, b, d = att[::2].mean(0), att[1::2].mean(0), dis[1::2].mean(0)
    starts = np.arange(0, n - WIN + 1, FS)
    r = np.array([corr(a[s:s + WIN], b[s:s + WIN]) for s in starts])
    s = starts[np.argsort(r)[len(r) // 2]]
    rio.write_csv(ROOT / "results" / "bbbd_example_signal.csv", pd.DataFrame(
        {"t_s": np.arange(s, s + WIN) / FS, "attentive_a": a[s:s + WIN], "attentive_b": b[s:s + WIN], "distracted": d[s:s + WIN]}))
    print("viewers per average", len(att[::2]), len(att[1::2]), len(dis[1::2]), "window starts at", s / FS, "s")
    print("window r", corr(a[s:s + WIN], b[s:s + WIN]), corr(a[s:s + WIN], d[s:s + WIN]),
          "whole video r", corr(a, b), corr(a, d))


if __name__ == "__main__":
    main()
