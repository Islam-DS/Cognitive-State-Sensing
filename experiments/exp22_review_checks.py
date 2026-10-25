"""Checks raised by the internal adversarial review of paper/v2 (DEVIATIONS.md 8). Post hoc and
exploratory: nothing here changes a preregistered estimate, row or claim.

    python experiments/exp22_review_checks.py

1. EA's pooled and LOSO effects separately, as paired subject-level differences. theta tests
   only their difference, so a statement that pooled BA "rose" needs its own interval.
2. The S3 difference under EA scored on far-from-training block epochs only, the same control
   the paper reports for the unaligned decoder.
3. Ocular and muscle sensitivity on Cao: theta for EA with the delta and gamma features
   removed, and with the frontopolar, lateral-frontal and temporal channels' features removed.
   Features are dropped after alignment, so the whitening still mixes all 30 channels.
4. Numerical rank of each pBCI 2021 alignment unit (subject-session, all three MATB levels),
   since the release is average-referenced and ICA-cleaned.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import exp14_ladder as ex  # noqa: E402
from src import cao_data as cd, features, ladder as ld, results_io as rio  # noqa: E402

OCULAR_MUSCLE = {"FP1", "FP2", "F7", "F8", "FT7", "FT8", "T3", "T4", "T5", "T6", "TP7", "TP8"}


def wide_of(dataset):
    ps = pd.read_csv(ROOT / "results" / f"ladder_{dataset}_per_subject.csv")
    return ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])


def protocol_effects(w, method):
    cols = [(r, m) for r in ("pooled", "loso") for m in ("none", method)]
    w = w[cols].dropna()
    return {"n": int(len(w)),
            "pooled_effect": ex.describe(w[("pooled", method)] - w[("pooled", "none")]),
            "loso_effect": ex.describe(w[("loso", method)] - w[("loso", "none")]),
            "n_pooled_up": int((w[("pooled", method)] > w[("pooled", "none")]).sum()),
            "n_loso_down": int((w[("loso", method)] < w[("loso", "none")]).sum())}


def effects():
    pre = json.loads((ROOT / "results" / "cogbci_preflight.json").read_text())
    cog = wide_of("cogbci")
    sets = {"cao": wide_of("cao"), "seed_vig": wide_of("seed_vig"), "pbci": wide_of("pbci"),
            "cogbci_a": cog.loc[cog.index.intersection(pre["included_subjects"])],
            "cogbci_b": cog.loc[cog.index.intersection(pre["independent_subjects"])]}
    return {name: {m: protocol_effects(w, m) for m in ("ea", "ea_rest")} for name, w in sets.items()}


def far_epoch_s3():
    out = {}
    for dataset in ("cao", "seed_vig"):
        w = wide_of(dataset)
        cols = [("block", m) for m in ("none", "ea", "none_far", "ea_far")] + [("loso", "none"), ("loso", "ea")]
        # a list of tuples would select the product of the level values, so select one by one
        w = pd.DataFrame({c: w[c] for c in cols}).dropna()
        far = (w[("block", "none_far")] - w[("loso", "none")]) - (w[("block", "ea_far")] - w[("loso", "ea")])
        out[dataset] = {"S3_all_block_epochs": ex.describe(ex.theta(w, "ea", upper="block")),
                        "S3_far_block_epochs": ex.describe(far),
                        "mean_ba": {f"{r}/{m}": float(w[(r, m)].mean()) for r, m in cols}}
    return out


def cao_sensitivity():
    d, X = ex.load("cao")
    _, names, _ = cd.load_eeg(cd.list_recordings()[0])
    assert len(names) == 30 and X["none"].shape[1] == 30 * len(features.BANDS)
    cols = pd.MultiIndex.from_product([[n.upper() for n in names], list(features.BANDS)])
    variants = {"all_features": np.ones(len(cols), bool),
                "no_delta_gamma": ~cols.get_level_values(1).isin(["delta", "gamma"]),
                "no_frontopolar_temporal": ~cols.get_level_values(0).isin(OCULAR_MUSCLE)}
    scored = (d["time"] >= ex.BASELINE_SECONDS).to_numpy()
    y = d["y"].to_numpy()
    out = {}
    for name, keep in variants.items():
        rows = []
        for rung in ("pooled", "loso"):
            for seed in (ld.SEEDS if rung == "pooled" else [0]):
                sp = list(ld.splits(rung, d, seed))
                for method in ("none", "ea"):
                    ba = ld.subject_ba(d, ld.oof_predict(X[method][:, keep], y, sp), scored)
                    rows.append(pd.DataFrame({"rung": rung, "method": method, "subject": ba.index, "ba": ba.values}))
            print(f"cao sensitivity {name} {rung}", flush=True)
        w = pd.concat(rows).groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"]).dropna()
        t = ex.describe(ex.theta(w, "ea"))
        t["decision_row_if_read_as_primary"] = ld.decision_row(*t["ci95"], ex.DELTA, t["n"])
        out[name] = {"n_features": int(keep.sum()), "theta_ea": t,
                     "mean_ba": {f"{r}/{m}": float(w[(r, m)].mean()) for r, m in w.columns}}
    return out


def pbci_rank():
    ranks = {}
    for subject_dir in sorted((ROOT / "Datasets" / "pBCI2021" / "extracted").glob("P*")):
        for session in (1, 2):
            data = [np.asarray(loadmat(f, squeeze_me=True, variable_names=["data"])["data"], float)
                    for f in sorted((subject_dir / f"S{session}" / "eeg").glob("*MATB*.set"))]
            x = np.concatenate([a.reshape(a.shape[0], -1) for a in data], axis=1)
            s = np.linalg.svd(x - x.mean(axis=1, keepdims=True), compute_uv=False)
            ranks[f"{subject_dir.name}_S{session}"] = {"channels": int(x.shape[0]),
                                                       "rank": int((s > s[0] * 1e-7).sum()),
                                                       "min_over_max_singular": float(s[-1] / s[0])}
    return {"per_unit": ranks, "min_rank": min(r["rank"] for r in ranks.values()),
            "min_ratio": min(r["min_over_max_singular"] for r in ranks.values())}


if __name__ == "__main__":
    out = {"label": "post hoc, exploratory; internal review checks (DEVIATIONS.md 8)",
           "protocol_effects": effects(), "far_epoch_S3": far_epoch_s3(), "pbci_rank": pbci_rank()}
    out["cao_ocular_muscle_sensitivity"] = cao_sensitivity()
    rio.write_json(ROOT / "results" / "review_checks.json", out)
    print(json.dumps({k: v for k, v in out.items() if k != "pbci_rank"}, indent=1)[:6000])
