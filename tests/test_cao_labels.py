"""Synthetic check of the Cao reaction-time labelling, run before the code touched any Cao
file (PREREG.md section 13). Run: python tests/test_cao_labels.py"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import cao_data as cd  # noqa: E402

# response latency per trial, one deviation every 10 s; trial 3 has no response
onsets = np.arange(0, 200, 10.0)
rts = np.array([0.5] * 10 + [0.6, 0.7, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0])
rts[3] = np.nan

codes, times = [], []
for t, rt, side in zip(onsets, rts, ["251", "252"] * 10):
    codes.append(side), times.append(t)
    if not np.isnan(rt):
        codes.append("253"), times.append(t + rt)
        codes.append("254"), times.append(t + rt + 0.5)

trials = cd.trial_table(np.array(times), np.array(codes))
assert len(trials) == 20
assert np.allclose(trials["local_rt"].to_numpy(), rts, equal_nan=True)

labels = cd.label_trials(trials).to_numpy()
alert_rt = np.nanpercentile(rts, 5)                      # 0.5
assert np.isclose(alert_rt, 0.5)
assert np.isnan(labels[0])                               # nothing in the preceding 90 s
assert np.isnan(labels[3])                               # no response onset
assert labels[1] == cd.ALERT                             # rt 0.5, global 0.5 < 0.75
assert np.isnan(labels[12])                              # rt 2.0 > 1.25 but global mean < 1.25
assert labels[19] == cd.DROWSY                           # rt 2.0, global over [100,190) = 1.7 > 1.25
window = rts[(onsets >= 190 - 90) & (onsets < 190)]
assert np.isclose(np.nanmean(window), 1.7)
print("cao label tests passed")
