"""Reference-robustness checks requested by the fifth internal review round (DEVIATIONS.md 11).
Post hoc and exploratory: nothing here changes a preregistered estimate, row or claim.

    python experiments/exp25_robust_reference.py

1. Cao. The frozen EA reference is one covariance over the concatenated samples of a
   recording's analysed epochs, with no artefact rejection, so a few high-variance epochs
   (electrode pops, movement) can dominate it. For each recording this reports the share of
   the reference's trace contributed by its top 5% of epochs by variance. It then refits the
   reference without the epochs whose log total variance exceeds the recording's median by
   more than 3 scaled MADs, whitens every epoch with that reference, and re-estimates theta
   for EA on otherwise identical epochs. The rejected epochs are excluded from the reference
   only, not from training or scoring.
2. pBCI 2021. For each subject-session alignment unit, the Ledoit-Wolf shrinkage intensity
   and the condition number of the reference actually used.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat
from sklearn.covariance import LedoitWolf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import exp14_ladder as ex  # noqa: E402
from src import cao_data as cd, features, ladder as ld, results_io as rio  # noqa: E402

TOP_FRACTION = 0.05
MAD_CUTOFF = 3.0


def cao_robust():
    keep = set(json.loads((ROOT / "results" / "cao_inclusion.json").read_text())["primary_subjects"])
    X, concentration, rejected, channels = [], {}, {}, None
    for rec in cd.list_recordings():
        subject, _ = cd.subject_and_day(rec)
        if subject not in keep:
            continue
        data, names, sr = cd.load_eeg(rec)
        channels = channels or names
        data = ld.bandpass(data, sr)
        n = int(round(cd.EPOCH_SECONDS * sr))
        trials = cd.trial_table(*cd.read_events(rec))
        trials["label"] = cd.label_trials(trials)
        trials = trials[trials["label"].notna() & (trials["onset"] >= cd.EPOCH_SECONDS)]
        epochs = ex._windows(data, trials["onset"].to_numpy() - cd.EPOCH_SECONDS, n, sr)
        centred = epochs - epochs.reshape(-1, epochs.shape[-1]).mean(axis=0)
        power = (centred ** 2).sum(axis=(1, 2))
        top = np.sort(power)[::-1][:max(1, int(np.ceil(TOP_FRACTION * len(power))))]
        concentration[rec] = float(top.sum() / power.sum())
        logp = np.log(power)
        mad = 1.4826 * np.median(np.abs(logp - np.median(logp)))
        inlier = logp <= np.median(logp) + MAD_CUTOFF * mad
        rejected[rec] = int((~inlier).sum())
        X.append(features.band_power(epochs @ ld._inv_sqrt(ld._ea_reference(epochs[inlier])), sr))
        print(f"robust reference {rec}", flush=True)
    d, X0 = ex.load("cao")
    X = np.concatenate(X)
    assert len(X) == len(d)
    y, scored = d["y"].to_numpy(), (d["time"] >= ex.BASELINE_SECONDS).to_numpy()
    feats = {"none": X0["none"], "ea": X0["ea"], "ea_robust": X}
    rows = []
    for rung in ("pooled", "loso"):
        for seed in (ld.SEEDS if rung == "pooled" else [0]):
            sp = list(ld.splits(rung, d, seed))
            for method in ("none", "ea_robust"):
                ba = ld.subject_ba(d, ld.oof_predict(feats[method], y, sp), scored)
                rows.append(pd.DataFrame({"rung": rung, "method": method, "subject": ba.index, "ba": ba.values}))
    w = pd.concat(rows).groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"]).dropna()
    t = ex.describe(ex.theta(w, "ea_robust"))
    t["decision_row_if_read_as_primary"] = ld.decision_row(*t["ci95"], ex.DELTA, t["n"])
    conc = np.array(list(concentration.values()))
    return {"channels": channels,
            "top5pct_epoch_share_of_reference_trace": {"median": float(np.median(conc)), "min": float(conc.min()),
                                                       "max": float(conc.max()), "per_recording": concentration},
            "epochs_rejected_from_reference": {"total": int(sum(rejected.values())), "per_recording": rejected},
            "theta_ea_robust_reference": t,
            "mean_ba": {f"{r}/{m}": float(w[(r, m)].mean()) for r, m in w.columns}}


def pbci_shrinkage():
    units = {}
    for subject_dir in sorted((ex.PBCI).glob("P*")):
        for session in (1, 2):
            data = [np.asarray(loadmat(f, squeeze_me=True, variable_names=["data"])["data"], float)
                    for f in sorted((subject_dir / f"S{session}" / "eeg").glob("*MATB*.set"))]
            x = np.concatenate([a.reshape(a.shape[0], -1) for a in data], axis=1).T
            lw = LedoitWolf().fit(x)
            w = np.linalg.eigvalsh(lw.covariance_)
            units[f"{subject_dir.name}_S{session}"] = {"shrinkage": float(lw.shrinkage_),
                                                       "condition_number": float(w[-1] / w[0])}
    s = np.array([u["shrinkage"] for u in units.values()])
    c = np.array([u["condition_number"] for u in units.values()])
    return {"per_unit": units, "shrinkage_range": [float(s.min()), float(s.max())],
            "condition_number_range": [float(c.min()), float(c.max())]}


if __name__ == "__main__":
    out = {"label": "post hoc, exploratory; fifth internal review round (DEVIATIONS.md 11)",
           "pbci_reference": pbci_shrinkage(), "cao_robust_reference": cao_robust()}
    rio.write_json(ROOT / "results" / "review_checks_robust_reference.json", out)
    print(json.dumps({"pbci": {k: v for k, v in out["pbci_reference"].items() if k != "per_unit"},
                      "cao": {k: v for k, v in out["cao_robust_reference"].items()
                              if k not in ("channels",)}}, indent=1, default=str)[:3000])
