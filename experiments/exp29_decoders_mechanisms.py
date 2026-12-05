"""Further decoders and two mechanism checks on the primary dataset (DEVIATIONS.md 16).
Post hoc and exploratory: nothing here changes a preregistered estimate, row or claim.

    python experiments/exp29_decoders_mechanisms.py

Decoders, each without and with EA (the primary reference): logistic regression on the
standardised log band power, and tangent-space logistic regression on per-epoch Ledoit-Wolf
covariances. Mechanism checks with the primary gradient-boosted tree and band power: EA fitted
separately within each feature band, and EA with the reference's eigenvalues floored at 10% of
their mean. The reading rules are fixed in DEVIATIONS.md 16.
"""

import json
import sys
import warnings
from pathlib import Path

import mne
import numpy as np
import pandas as pd
from pyriemann.estimation import Covariances
from pyriemann.tangentspace import TangentSpace
from sklearn.base import clone
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import exp14_ladder as ex  # noqa: E402
from src import cao_data as cd, features, ladder as ld, results_io as rio  # noqa: E402

FLOOR = 0.10  # eigenvalues raised to at least this fraction of their mean


def floored_inv_sqrt(R):
    w, V = np.linalg.eigh(R)
    w = np.maximum(w, FLOOR * w.mean())
    return (V / np.sqrt(w)) @ V.T


def recording_features():
    keep = set(json.loads((ROOT / "results" / "cao_inclusion.json").read_text())["primary_subjects"])
    out = {"cov_none": [], "cov_ea": [], "ea_floor": [], "ea_per_band": []}
    covariances = Covariances(estimator="lwf")
    for rec in cd.list_recordings():
        subject, _ = cd.subject_and_day(rec)
        if subject not in keep:
            continue
        raw, _, sr = cd.load_eeg(rec)
        n = int(round(cd.EPOCH_SECONDS * sr))
        trials = cd.trial_table(*cd.read_events(rec))
        trials["label"] = cd.label_trials(trials)
        trials = trials[trials["label"].notna() & (trials["onset"] >= cd.EPOCH_SECONDS)]
        starts = trials["onset"].to_numpy() - cd.EPOCH_SECONDS
        epochs = ex._windows(ld.bandpass(raw, sr), starts, n, sr)
        R = ld._ea_reference(epochs)
        out["cov_none"].append(covariances.transform(epochs.transpose(0, 2, 1)))
        out["cov_ea"].append(covariances.transform((epochs @ ld._inv_sqrt(R)).transpose(0, 2, 1)))
        out["ea_floor"].append(features.band_power(epochs @ floored_inv_sqrt(R), sr))
        n_ch = epochs.shape[2]
        per_band = np.empty((len(epochs), n_ch * len(features.BANDS)))
        for b, (lo, hi) in enumerate(features.BANDS.values()):
            band = mne.filter.filter_data(raw.T.astype(np.float64), sr, lo, hi, verbose=False).T
            band_epochs = ex._windows(band, starts, n, sr)
            whitened = band_epochs @ ld._inv_sqrt(ld._ea_reference(band_epochs))
            cols = np.arange(n_ch) * len(features.BANDS) + b
            per_band[:, cols] = features.band_power(whitened, sr)[:, cols]
        out["ea_per_band"].append(per_band)
        print(f"features {rec}", flush=True)
    return {k: np.concatenate(v) for k, v in out.items()}


def oof(model, X, y, split_list):
    pred = np.full(len(y), np.nan)
    for train, test in split_list:
        pred[test] = clone(model).fit(X[train], y[train]).predict(X[test])
    return pred


def wide_ba(d, arms, y, scored):
    """arms: {name: (model or None for the primary GBT, X)} -> per-subject BA, (rung, name) columns."""
    rows = []
    for rung in ("pooled", "loso"):
        for seed in (ld.SEEDS if rung == "pooled" else [0]):
            sp = list(ld.splits(rung, d, seed))
            for name, (model, X) in arms.items():
                pred = ld.oof_predict(X, y, sp) if model is None else oof(model, X, y, sp)
                ba = ld.subject_ba(d, pred, scored)
                rows.append(pd.DataFrame({"rung": rung, "method": name, "subject": ba.index, "ba": ba.values}))
        print(f"fitted {rung}", flush=True)
    return pd.concat(rows).groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"]).dropna()


def summary(w, method):
    t = ex.describe(ex.theta(w, method))
    t["decision_row_if_read_as_primary"] = ld.decision_row(*t["ci95"], ex.DELTA, t["n"])
    return {"theta": t,
            "pooled_effect": ex.describe(w[("pooled", method)] - w[("pooled", "none")]),
            "loso_effect": ex.describe(w[("loso", method)] - w[("loso", "none")]),
            "mean_ba": {f"{r}/{m}": float(w[(r, m)].mean()) for r, m in w.columns if m in ("none", method)}}


def decoder_reading(t):
    lo, hi = t["ci95"]
    return "replicates the widening" if hi < 0 else "reverses it" if lo > 0 else "does not replicate the widening"


def mechanism_reading(diff, variant):
    (dlo, dhi), (vlo, vhi) = diff["ci95"], variant["ci95"]
    if dlo > 0 and (vlo <= 0 <= vhi or vlo > -ex.DELTA):
        return "supports this mechanism as a main contributor"
    if dlo <= 0 <= dhi and vhi < 0:
        return "does not support this mechanism as a main contributor"
    return "inconclusive"


def main():
    extra = recording_features()
    d, X0 = ex.load("cao")
    assert all(len(v) == len(d) for v in extra.values())
    y, scored = d["y"].to_numpy(), (d["time"] >= ex.BASELINE_SECONDS).to_numpy()
    logistic = LogisticRegression(max_iter=1000)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        lr = wide_ba(d, {"none": (make_pipeline(StandardScaler(), logistic), X0["none"]),
                         "ea": (make_pipeline(StandardScaler(), logistic), X0["ea"])}, y, scored)
        ts = wide_ba(d, {"none": (make_pipeline(TangentSpace(metric="riemann"), logistic), extra["cov_none"]),
                         "ea": (make_pipeline(TangentSpace(metric="riemann"), logistic), extra["cov_ea"])}, y, scored)
        gbt = wide_ba(d, {"none": (None, X0["none"]), "ea": (None, X0["ea"]),
                          "ea_floor": (None, extra["ea_floor"]), "ea_per_band": (None, extra["ea_per_band"])}, y, scored)
    decoders = {"logistic_band_power": summary(lr, "ea"), "tangent_space_logistic": summary(ts, "ea")}
    for v in decoders.values():
        v["reading"] = decoder_reading(v["theta"])
    primary = ex.theta(gbt, "ea")
    mechanisms = {"primary_refitted": summary(gbt, "ea")}
    for name in ("ea_floor", "ea_per_band"):
        m = summary(gbt, name)
        m["minus_primary"] = ex.describe(ex.theta(gbt, name) - primary)
        m["reading"] = mechanism_reading(m["minus_primary"], m["theta"])
        mechanisms[name] = m
    out = {"label": "post hoc, exploratory; DEVIATIONS.md 16", "eigenvalue_floor_fraction_of_mean": FLOOR,
           "decoders": decoders, "mechanisms": mechanisms}
    rio.write_json(ROOT / "results" / "decoders_mechanisms_cao.json", out)
    print(json.dumps(out, indent=1, default=str)[:6000])


if __name__ == "__main__":
    main()
