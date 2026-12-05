"""EEGNet on the primary dataset, without and with EA, under the pooled and LOSO protocols
(DEVIATIONS.md 18). Post hoc and exploratory: nothing here changes a preregistered estimate.

    python experiments/exp32_eegnet_cao.py

The epochs, labels and EA reference are those of the primary pipeline; the network and its
training settings are those of src/eegnet_train.py, unchanged. Early stopping uses data from the
training portion of each fold only.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import exp14_ladder as ex  # noqa: E402
import exp29_decoders_mechanisms as dm  # noqa: E402
from src import cao_data as cd, eegnet_train as et, evaluation as ev, ladder as ld, results_io as rio  # noqa: E402

TARGET_RATE = 128  # EEGNet's default kernel lengths assume about 128 Hz
POOLED_VAL_FRACTION = et.POOLED_VAL_FRACTION


def epochs_by_method():
    """(n, channels, samples) float32 arrays at 128 Hz, in the row order of ex.load('cao')."""
    keep = set(json.loads((ROOT / "results" / "cao_inclusion.json").read_text())["primary_subjects"])
    out = {"none": [], "ea": []}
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
        aligned = epochs @ ld._inv_sqrt(ld._ea_reference(epochs))
        for name, x in (("none", epochs), ("ea", aligned)):
            x = resample_poly(x, TARGET_RATE, int(round(sr)), axis=1)
            out[name].append(x.transpose(0, 2, 1).astype(np.float32))
        print(f"epochs {rec}", flush=True)
    return {k: np.concatenate(v) for k, v in out.items()}


def fit_predict(X, y, train, test, seed, groups, device, loso_subject=None):
    if loso_subject is None:
        perm = np.random.default_rng(seed).permutation(train)
        n_val = int(len(perm) * POOLED_VAL_FRACTION)
        val, fit = perm[:n_val], perm[n_val:]
    else:
        fit_mask, val_mask, _ = et.loso_fold_indices(groups, loso_subject, seed)
        fit, val = np.flatnonzero(fit_mask), np.flatnonzero(val_mask)
        assert loso_subject not in set(groups[fit]) | set(groups[val])
    assert not set(fit) & set(test) and not set(val) & set(test)
    Xf, Xv, Xt = et.normalize(X[fit], X[val], X[test])
    model, _, _, stop = et.fit_eegnet(Xf, y[fit], Xv, y[val], X.shape[1], seed, device)
    pred, _ = et.predict(model, Xt, device)
    return pred, stop


def main():
    torch.backends.cudnn.deterministic, torch.backends.cudnn.benchmark = True, False
    device = "cuda" if torch.cuda.is_available() else "cpu"
    epochs = epochs_by_method()
    d, _ = ex.load("cao")
    assert all(len(v) == len(d) for v in epochs.values())
    y, groups = d["y"].to_numpy().astype(np.int64), d["subject"].to_numpy()
    scored = (d["time"] >= ex.BASELINE_SECONDS).to_numpy()
    rows, stops = [], []
    for rung in ("pooled", "loso"):
        for seed in (ld.SEEDS if rung == "pooled" else [0]):
            sp = list(ld.splits(rung, d, seed))
            for method, X in epochs.items():
                pred = np.full(len(y), np.nan)
                for train, test in sp:
                    subject = groups[test][0] if rung == "loso" else None
                    pred[test], stop = fit_predict(X, y, train, test, seed, groups, device, subject)
                    stops.append(stop)
                ba = ld.subject_ba(d, pred, scored)
                rows.append(pd.DataFrame({"rung": rung, "method": method, "seed": seed,
                                          "subject": ba.index, "ba": ba.values}))
                print(f"{rung} seed {seed} {method}: mean BA {ba.mean():.3f}", flush=True)
    ps = pd.concat(rows)
    w = ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"]).dropna()
    out = dm.summary(w, "ea")
    loso_none = ex.describe(w[("loso", "none")] - 0.5)
    informative = loso_none["ci95"][0] > 0
    out["reading"] = dm.decoder_reading(out["theta"]) if informative else "uninformative: LOSO accuracy without alignment not above chance"
    out.update({"label": "post hoc, exploratory; DEVIATIONS.md 18", "device": device,
                "loso_none_minus_chance": loso_none, "informative": bool(informative),
                "stopping_epoch": {"median": float(np.median(stops)), "min": int(min(stops)), "max": int(max(stops))},
                "per_subject": {f"{r}/{m}": w[(r, m)].round(6).to_dict() for r, m in w.columns}})
    rio.write_json(ROOT / "results" / "eegnet_cao.json", out)
    print(json.dumps({k: out[k] for k in ("theta", "pooled_effect", "loso_effect", "mean_ba", "reading")}, indent=1, default=str))


if __name__ == "__main__":
    main()
