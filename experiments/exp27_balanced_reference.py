"""Class-balanced reference check on Cao requested by external pre-submission review
(DEVIATIONS.md 13). Post hoc and exploratory: nothing here changes a preregistered estimate,
row or claim.

    python experiments/exp27_balanced_reference.py

For each included recording with both classes, the EA reference is refitted on a class-balanced
subsample (every minority-class epoch and as many drawn from the majority class) and, as a
control for the smaller and so noisier reference, on a size-matched random subsample drawn
regardless of class. Recordings with one class keep the primary reference in both arms. Every
epoch is whitened with each reference and theta for EA is re-estimated on otherwise identical
epochs; draws are repeated with five seeds and per-subject BA is averaged over them. Balancing
uses every recording's labels, the test subject's included, so it is a diagnostic probe of
the class-mix route, not a deployable method. The reading rule is fixed in DEVIATIONS.md 13.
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
from src import cao_data as cd, features, ladder as ld, results_io as rio  # noqa: E402

DRAWS = range(5)
ARMS = ("ea_balanced", "ea_size_matched")


def reference_features():
    """Band-power features per (arm, draw), in the order of the cached Cao ladder epochs."""
    keep = set(json.loads((ROOT / "results" / "cao_inclusion.json").read_text())["primary_subjects"])
    X = {(arm, draw): [] for arm in ARMS for draw in DRAWS}
    counts, fallback = {}, []
    for k, rec in enumerate(cd.list_recordings()):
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
        labels = trials["label"].to_numpy()
        alert, drowsy = np.flatnonzero(labels == cd.ALERT), np.flatnonzero(labels == cd.DROWSY)
        m = min(len(alert), len(drowsy))
        counts[rec] = {"alert": int(len(alert)), "drowsy": int(len(drowsy))}
        if m == 0:
            fallback.append(rec)
        for draw in DRAWS:
            rng = np.random.default_rng([draw, k])
            if m == 0:
                subsets = {arm: np.arange(len(epochs)) for arm in ARMS}
            else:
                minority, majority = (alert, drowsy) if len(alert) <= len(drowsy) else (drowsy, alert)
                subsets = {"ea_balanced": np.concatenate([minority, rng.choice(majority, m, replace=False)]),
                           "ea_size_matched": rng.choice(len(epochs), 2 * m, replace=False)}
            for arm, idx in subsets.items():
                W = ld._inv_sqrt(ld._ea_reference(epochs[idx]))
                X[(arm, draw)].append(features.band_power(epochs @ W, sr))
        print(f"references {rec}", flush=True)
    return {key: np.concatenate(v) for key, v in X.items()}, counts, fallback


def per_subject_ba(d, feats, y, scored):
    rows = []
    for rung in ("pooled", "loso"):
        for seed in (ld.SEEDS if rung == "pooled" else [0]):
            sp = list(ld.splits(rung, d, seed))
            for (method, draw), X in feats.items():
                ba = ld.subject_ba(d, ld.oof_predict(X, y, sp), scored)
                rows.append(pd.DataFrame({"rung": rung, "method": method, "draw": draw,
                                          "subject": ba.index, "ba": ba.values}))
        print(f"fitted {rung}", flush=True)
    return pd.concat(rows).groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"]).dropna()


def reading(diff, balanced):
    """The rule fixed in DEVIATIONS.md 13 before the run."""
    (dlo, dhi), (blo, bhi) = diff["ci95"], balanced["ci95"]
    if dlo > 0 and (blo <= 0 <= bhi or blo > -ex.DELTA):
        return "supports the class-mix route as a main contributor"
    if dlo <= 0 <= dhi and bhi < 0:
        return "does not support the class-mix route as a main contributor"
    return "inconclusive"


if __name__ == "__main__":
    extra, counts, fallback = reference_features()
    d, X0 = ex.load("cao")
    assert all(len(X) == len(d) for X in extra.values())
    y, scored = d["y"].to_numpy(), (d["time"] >= ex.BASELINE_SECONDS).to_numpy()
    feats = {("none", 0): X0["none"], ("ea", 0): X0["ea"], **extra}
    w = per_subject_ba(d, feats, y, scored)
    t = {m: ex.theta(w, m) for m in ("ea",) + ARMS}
    summary = {m: ex.describe(v) for m, v in t.items()}
    for m in summary:
        summary[m]["decision_row_if_read_as_primary"] = ld.decision_row(*summary[m]["ci95"], ex.DELTA, summary[m]["n"])
    diffs = {"balanced_minus_size_matched": ex.describe(t["ea_balanced"] - t["ea_size_matched"]),
             "balanced_minus_primary": ex.describe(t["ea_balanced"] - t["ea"]),
             "size_matched_minus_primary": ex.describe(t["ea_size_matched"] - t["ea"])}
    out = {"label": "post hoc, exploratory; external pre-submission review (DEVIATIONS.md 13)",
           "draws": len(DRAWS), "recordings": len(counts), "recordings_with_one_class": fallback,
           "class_counts": counts, "theta": summary, "paired_differences": diffs,
           "reading": reading(diffs["balanced_minus_size_matched"], summary["ea_balanced"]),
           "mean_ba": {f"{r}/{m}": float(w[(r, m)].mean()) for r, m in w.columns}}
    rio.write_json(ROOT / "results" / "review_checks_balanced_reference.json", out)
    print(json.dumps({k: v for k, v in out.items() if k != "class_counts"}, indent=1, default=str))
