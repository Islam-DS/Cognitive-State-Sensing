"""Checks requested by the sixth internal review round (DEVIATIONS.md 12). Post hoc and
exploratory: nothing here changes a preregistered estimate, row or claim.

    python experiments/exp26_reference_composition.py

1. Cao. Deviation 11 refitted the EA reference without each recording's high-variance epochs.
   Variance on a drowsiness task may track the drowsy class, so the refit may also have
   changed each reference's class mix. This reports the class make-up of the excluded epochs
   against all analysed epochs, and the paired per-subject difference between theta with the
   robust reference and the primary theta, with a subject-bootstrap interval.
2. COG-BCI. Cz was not recorded for participants 1-9, which may mean a different online
   reference for them. EA's LOSO effect is reported separately for participants 1-9 and
   10-29 from the existing per-subject results.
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
from exp25_robust_reference import MAD_CUTOFF  # noqa: E402
from src import cao_data as cd, features, ladder as ld, results_io as rio  # noqa: E402


def cao_composition():
    keep = set(json.loads((ROOT / "results" / "cao_inclusion.json").read_text())["primary_subjects"])
    X, excluded = [], []
    for rec in cd.list_recordings():
        subject, _ = cd.subject_and_day(rec)
        if subject not in keep:
            continue
        data, _, sr = cd.load_eeg(rec)
        data = ld.bandpass(data, sr)
        n = int(round(cd.EPOCH_SECONDS * sr))
        trials = cd.trial_table(*cd.read_events(rec))
        trials["label"] = cd.label_trials(trials)
        trials = trials[trials["label"].notna() & (trials["onset"] >= cd.EPOCH_SECONDS)]
        epochs = ex._windows(data, trials["onset"].to_numpy() - cd.EPOCH_SECONDS, n, sr)
        centred = epochs - epochs.reshape(-1, epochs.shape[-1]).mean(axis=0)
        logp = np.log((centred ** 2).sum(axis=(1, 2)))
        mad = 1.4826 * np.median(np.abs(logp - np.median(logp)))
        inlier = logp <= np.median(logp) + MAD_CUTOFF * mad
        excluded.append(~inlier)
        X.append(features.band_power(epochs @ ld._inv_sqrt(ld._ea_reference(epochs[inlier])), sr))
        print(f"composition {rec}", flush=True)
    d, X0 = ex.load("cao")
    X, excluded = np.concatenate(X), np.concatenate(excluded)
    assert len(X) == len(d)
    y, scored = d["y"].to_numpy(), (d["time"] >= ex.BASELINE_SECONDS).to_numpy()
    feats = {"none": X0["none"], "ea": X0["ea"], "ea_robust": X}
    rows = []
    for rung in ("pooled", "loso"):
        for seed in (ld.SEEDS if rung == "pooled" else [0]):
            sp = list(ld.splits(rung, d, seed))
            for method in feats:
                ba = ld.subject_ba(d, ld.oof_predict(feats[method], y, sp), scored)
                rows.append(pd.DataFrame({"rung": rung, "method": method, "subject": ba.index, "ba": ba.values}))
    w = pd.concat(rows).groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"]).dropna()
    by_rec = pd.DataFrame({"session": d["session"], "drowsy": y == 1, "excluded": excluded})
    per_rec = by_rec.groupby("session").apply(lambda g: pd.Series({
        "drowsy_fraction_all": g["drowsy"].mean(),
        "drowsy_fraction_excluded": g.loc[g["excluded"], "drowsy"].mean() if g["excluded"].any() else np.nan,
        "n_excluded": int(g["excluded"].sum())}))
    with_excl = per_rec.dropna()
    return {"n_excluded": int(excluded.sum()),
            "drowsy_fraction_all_epochs": float((y == 1).mean()),
            "drowsy_fraction_excluded_epochs": float((y[excluded] == 1).mean()),
            "recordings_with_exclusions": int(len(with_excl)),
            "excluded_minus_all_drowsy_fraction_per_recording": ex.describe(
                with_excl["drowsy_fraction_excluded"] - with_excl["drowsy_fraction_all"]),
            "theta_ea_primary_refit": ex.describe(ex.theta(w, "ea")),
            "theta_ea_robust": ex.describe(ex.theta(w, "ea_robust")),
            "theta_robust_minus_primary": ex.describe(ex.theta(w, "ea_robust") - ex.theta(w, "ea")),
            "per_recording": {k: {c: (None if pd.isna(v) else float(v)) for c, v in row.items()}
                              for k, row in per_rec.iterrows()}}


def cogbci_reference_groups():
    ps = pd.read_csv(ROOT / "results" / "ladder_cogbci_per_subject.csv")
    wide = ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])
    out = {}
    for name, subjects in (("participants_1_9", range(1, 10)), ("participants_10_29", range(10, 30))):
        w = wide.loc[wide.index.intersection(list(subjects))]
        out[name] = {"loso_effect_ea": ex.describe(w[("loso", "ea")] - w[("loso", "none")]),
                     "pooled_effect_ea": ex.describe(w[("pooled", "ea")] - w[("pooled", "none")]),
                     "loso_none_mean": float(w[("loso", "none")].mean())}
    return out


if __name__ == "__main__":
    out = {"label": "post hoc, exploratory; sixth internal review round (DEVIATIONS.md 12)",
           "cogbci_by_participant_group": cogbci_reference_groups(), "cao_reference_composition": cao_composition()}
    rio.write_json(ROOT / "results" / "review_checks_reference_composition.json", out)
    print(json.dumps({k: v for k, v in out["cao_reference_composition"].items() if k != "per_recording"}, indent=1)[:3000])
    print(json.dumps(out["cogbci_by_participant_group"], indent=1))
