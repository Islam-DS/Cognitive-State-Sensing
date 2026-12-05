"""EA with a reference updated online, on the primary dataset (DEVIATIONS.md 19). Post hoc and
exploratory: nothing here changes a preregistered estimate.

    python experiments/exp33_online_ea.py

The k-th epoch of a recording is whitened with the Ledoit-Wolf covariance of epochs 1 to k, so
no epoch is aligned with information from its future. Features, decoder, splits and scoring are
those of the primary pipeline.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import exp14_ladder as ex  # noqa: E402
import exp29_decoders_mechanisms as dm  # noqa: E402
from src import cao_data as cd, features, ladder as ld, results_io as rio  # noqa: E402


def online_features():
    keep = set(json.loads((ROOT / "results" / "cao_inclusion.json").read_text())["primary_subjects"])
    out = []
    for rec in cd.list_recordings():
        subject, _ = cd.subject_and_day(rec)
        if subject not in keep:
            continue
        raw, _, sr = cd.load_eeg(rec)
        n = int(round(cd.EPOCH_SECONDS * sr))
        trials = cd.trial_table(*cd.read_events(rec))
        trials["label"] = cd.label_trials(trials)
        trials = trials[trials["label"].notna() & (trials["onset"] >= cd.EPOCH_SECONDS)]
        assert trials["onset"].is_monotonic_increasing
        epochs = ex._windows(ld.bandpass(raw, sr), trials["onset"].to_numpy() - cd.EPOCH_SECONDS, n, sr)
        aligned = np.stack([epochs[k] @ ld._inv_sqrt(ld._ea_reference(epochs[:k + 1])) for k in range(len(epochs))])
        out.append(features.band_power(aligned, sr))
        print(f"online reference {rec}", flush=True)
    return np.concatenate(out)


def main():
    d, X0 = ex.load("cao")
    X = online_features()
    assert len(X) == len(d)
    y, scored = d["y"].to_numpy(), (d["time"] >= ex.BASELINE_SECONDS).to_numpy()
    w = dm.wide_ba(d, {"none": (None, X0["none"]), "ea": (None, X0["ea"]), "ea_online": (None, X)}, y, scored)
    out = dm.summary(w, "ea_online")
    out["reading"] = dm.decoder_reading(out["theta"]).replace("replicates", "the online reference keeps")
    out["primary_ea_refitted"] = dm.summary(w, "ea")["theta"]
    out["online_minus_primary_theta"] = ex.describe(ex.theta(w, "ea_online") - ex.theta(w, "ea"))
    out["mean_ba"] = {f"{r}/{m}": float(w[(r, m)].mean()) for r, m in w.columns}
    out["label"] = "post hoc, exploratory; DEVIATIONS.md 19"
    out["per_subject"] = {f"{r}/{m}": w[(r, m)].round(6).to_dict() for r, m in w.columns}
    rio.write_json(ROOT / "results" / "online_ea_cao.json", out)
    print(json.dumps({k: out[k] for k in ("theta", "pooled_effect", "loso_effect", "online_minus_primary_theta",
                                          "mean_ba", "reading")}, indent=1, default=str))


if __name__ == "__main__":
    main()
