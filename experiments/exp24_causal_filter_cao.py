"""Causal-filter check on Cao requested by the third internal review round (DEVIATIONS.md 10).
Post hoc and exploratory: nothing here changes a preregistered estimate, row or claim.

    python experiments/exp24_causal_filter_cao.py

The frozen pipeline band-passes each recording with a zero-phase FIR whose kernel reaches
about 1.65 s either side of a sample, so activity after deviation onset (the visual response
and, on alert trials, the steering response) leaks backwards into the 3-s pre-onset window.
Alert reaction times are short and drowsy ones long, so the leak may differ by class. Here the
same 1-45 Hz band-pass is applied as a minimum-phase (causal) filter, which takes no input
from after a sample, and theta for EA and S6 are re-estimated on otherwise identical epochs.
"""

import json
import sys
from pathlib import Path

import mne
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import exp14_ladder as ex  # noqa: E402
from src import cao_data as cd, features, ladder as ld, results_io as rio  # noqa: E402


def causal_features():
    keep = set(json.loads((ROOT / "results" / "cao_inclusion.json").read_text())["primary_subjects"])
    rows, feats = [], {"none": [], "ea": []}
    for rec in cd.list_recordings():
        subject, day = cd.subject_and_day(rec)
        if subject not in keep:
            continue
        data, _, sr = cd.load_eeg(rec)
        data = mne.filter.filter_data(data.T.astype(np.float64), sr, ld.L_FREQ, ld.H_FREQ,
                                      phase="minimum", verbose=False).T
        n = int(round(cd.EPOCH_SECONDS * sr))
        trials = cd.trial_table(*cd.read_events(rec))
        trials["label"] = cd.label_trials(trials)
        trials = trials[trials["label"].notna() & (trials["onset"] >= cd.EPOCH_SECONDS)]
        epochs = ex._windows(data, trials["onset"].to_numpy() - cd.EPOCH_SECONDS, n, sr)
        feats["none"].append(features.band_power(epochs, sr))
        feats["ea"].append(features.band_power(epochs @ ld._inv_sqrt(ld._ea_reference(epochs)), sr))
        rows.append(pd.DataFrame({"y": trials["label"].astype(int).to_numpy(), "subject": subject,
                                  "day": day, "session": rec, "time": trials["onset"].to_numpy()}))
        print(f"causal features {rec}", flush=True)
    return pd.concat(rows, ignore_index=True), {m: np.concatenate(v) for m, v in feats.items()}


if __name__ == "__main__":
    d, X = causal_features()
    d0, _ = ex.load("cao")
    assert np.array_equal(d[["subject", "time"]].to_numpy(), d0[["subject", "time"]].to_numpy())
    y, scored = d["y"].to_numpy(), (d["time"] >= ex.BASELINE_SECONDS).to_numpy()
    rows = []
    for rung in ("pooled", "loso"):
        for seed in (ld.SEEDS if rung == "pooled" else [0]):
            sp = list(ld.splits(rung, d, seed))
            for method in ("none", "ea"):
                ba = ld.subject_ba(d, ld.oof_predict(X[method], y, sp), scored)
                rows.append(pd.DataFrame({"rung": rung, "method": method, "subject": ba.index, "ba": ba.values}))
            if rung == "loso":
                ba = ld.subject_ba(d, ld.oof_predict(d[["time"]].to_numpy(), y, sp), scored)
                rows.append(pd.DataFrame({"rung": rung, "method": "time_on_task", "subject": ba.index, "ba": ba.values}))
    w = pd.concat(rows).groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"]).dropna()
    t = ex.describe(ex.theta(w, "ea"))
    t["decision_row_if_read_as_primary"] = ld.decision_row(*t["ci95"], ex.DELTA, t["n"])
    out = {"label": "post hoc, exploratory; third internal review round (DEVIATIONS.md 10)",
           "filter": "1-45 Hz FIR band-pass, minimum phase (causal), MNE defaults otherwise",
           "theta_ea": t,
           "S6_eeg_minus_time_on_task_loso": ex.describe(w[("loso", "none")] - w[("loso", "time_on_task")]),
           "mean_ba": {f"{r}/{m}": float(w[(r, m)].mean()) for r, m in w.columns}}
    rio.write_json(ROOT / "results" / "review_checks_causal_filter.json", out)
    print(json.dumps(out, indent=1, default=str))
