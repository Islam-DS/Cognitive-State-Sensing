"""Regularised Euclidean alignment on the primary dataset: post hoc, exploratory.

    python experiments/exp37_regularised_ea.py

Exp29 found that flooring the reference's eigenvalues removed part of the subject-disjoint
loss. This asks whether a variant of EA keeps the pooled gain without the loss on new
subjects. The variants are fixed before any is scored:

    shrink_a   R_a = (1 - a) R + a (tr R / C) I, a in 0.25, 0.5, 0.75; a = 1 keeps only the
               recording's overall power scale and so isolates the level-removal hypothesis
    concat     unaligned and EA band power side by side, so the tree can use either

A variant counts as not harming new subjects when its LOSO change against no alignment has
a 95% interval whose lower end lies above -delta and a non-negative mean.
"""

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import exp14_ladder as ex  # noqa: E402
import exp29_decoders_mechanisms as m29  # noqa: E402
from src import cao_data as cd, features, ladder as ld, results_io as rio  # noqa: E402

ALPHAS = (0.25, 0.5, 0.75, 1.0)
CACHE = ROOT / "results" / "regularised_ea_cache.npz"


def shrunk(R, a):
    return (1 - a) * R + a * np.trace(R) / len(R) * np.eye(len(R))


def recording_features():
    if CACHE.exists():
        z = np.load(CACHE)
        return {k: z[k] for k in z.files}
    keep = set(json.loads((ROOT / "results" / "cao_inclusion.json").read_text())["primary_subjects"])
    out = {f"shrink_{a}": [] for a in ALPHAS}
    for rec in cd.list_recordings():
        subject, _ = cd.subject_and_day(rec)
        if subject not in keep:
            continue
        raw, _, sr = cd.load_eeg(rec)
        n = int(round(cd.EPOCH_SECONDS * sr))
        trials = cd.trial_table(*cd.read_events(rec))
        trials["label"] = cd.label_trials(trials)
        trials = trials[trials["label"].notna() & (trials["onset"] >= cd.EPOCH_SECONDS)]
        epochs = ex._windows(ld.bandpass(raw, sr), trials["onset"].to_numpy() - cd.EPOCH_SECONDS, n, sr)
        R = ld._ea_reference(epochs)
        for a in ALPHAS:
            out[f"shrink_{a}"].append(features.band_power(epochs @ ld._inv_sqrt(shrunk(R, a)), sr))
        print(f"features {rec}", flush=True)
    out = {k: np.concatenate(v) for k, v in out.items()}
    np.savez(CACHE, **out)
    return out


def main():
    d, X0 = ex.load("cao")
    extra = recording_features()
    assert all(len(v) == len(d) for v in extra.values())
    y, scored = d["y"].to_numpy(), (d["time"] >= ex.BASELINE_SECONDS).to_numpy()
    arms = {"none": (None, X0["none"]), "ea": (None, X0["ea"]),
            "concat": (None, np.hstack([X0["none"], X0["ea"]]))}
    arms.update({k: (None, v) for k, v in extra.items()})
    w = m29.wide_ba(d, arms, y, scored)
    out = {"label": "post hoc, exploratory; variants fixed before scoring", "alphas": list(ALPHAS),
           "delta": ex.DELTA, "variants": {}}
    for name in [k for k in arms if k != "none"]:
        s = m29.summary(w, name)
        lo = s["loso_effect"]
        s["no_harm_to_new_subjects"] = bool(lo["ci95"][0] > -ex.DELTA and lo["mean"] >= 0)
        out["variants"][name] = s
    w.to_csv(ROOT / "results" / "regularised_ea_per_subject.csv")
    rio.write_json(ROOT / "results" / "regularised_ea_cao.json", out)
    for name, s in out["variants"].items():
        print(name, {k: round(v, 3) for k, v in s["mean_ba"].items()},
              "theta", round(s["theta"]["mean"], 3), np.round(s["theta"]["ci95"], 3),
              "loso", round(s["loso_effect"]["mean"], 3), np.round(s["loso_effect"]["ci95"], 3),
              "no_harm", s["no_harm_to_new_subjects"])


if __name__ == "__main__":
    main()
