"""PREREG.md section 8: the secondary family S1-S7, Holm-corrected as a family of 7
(Addendum A), computed from the saved per-subject ladder results. No model is fitted here.

S4 and S5 use pBCI 2021, the rest Cao. Values that the frozen Cao summary already holds are
recomputed and checked against it, so this script cannot silently differ from the run.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

from src import evaluation as ev, ladder as ld, results_io as rio  # noqa: E402
from exp14_ladder import DELTA, describe, theta  # noqa: E402


def wide(dataset):
    ps = pd.read_csv(ROOT / "results" / f"ladder_{dataset}_per_subject.csv")
    return ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])


def fraction_ci(num, den, n_boot=10000, seed=0):
    """Bootstrap CI of mean(num) / mean(den), resampling subjects; None if den's CI spans 0."""
    rng = np.random.default_rng(seed)
    num, den = num.to_numpy(), den.to_numpy()
    idx = rng.integers(0, len(num), (n_boot, len(num)))
    den_means = den[idx].mean(axis=1)
    if np.percentile(den_means, 2.5) <= 0 <= np.percentile(den_means, 97.5):
        return None
    ratios = num[idx].mean(axis=1) / den_means
    return [float(np.percentile(ratios, 2.5)), float(np.percentile(ratios, 97.5))]


def main():
    cao, pbci = wide("cao"), wide("pbci")
    cao = cao.loc[cao[[(r, m) for r in ("pooled", "block", "loso") for m in ld.METHODS]].dropna().index]
    pb = pbci.loc[pbci[[(r, m) for r in ("session", "loso") for m in ("none", "ea")]].dropna().index]

    tests = {
        "S7_theta_ea_rest_cao": theta(cao, "ea_rest"),
        "S1_theta_ra_cao": theta(cao, "ra"),
        "S2_theta_z_cao": theta(cao, "z"),
        "S3_identity_rung_reduction_ea_cao": theta(cao, "ea", upper="block"),
        "S4_session_minus_loso_pbci": pb[("session", "none")] - pb[("loso", "none")],
        "S5_theta_ea_session_pbci": theta(pb, "ea", upper="session"),
        "S6_eeg_minus_time_on_task_loso_cao": cao[("loso", "none")] - cao[("loso", "time_on_task")],
    }
    out = {name: describe(v) for name, v in tests.items()}
    reject, p_holm, _, _ = multipletests([out[k]["perm_p"] for k in out], alpha=0.05, method="holm")
    for k, r, p in zip(out, reject, p_holm):
        out[k]["holm_p"], out[k]["holm_reject_at_05"] = float(p), bool(r)
        out[k]["decision_row"] = ld.decision_row(*out[k]["ci95"], DELTA, out[k]["n"])
    identity = cao[("block", "none")] - cao[("loso", "none")]
    out["S3_identity_rung_reduction_ea_cao"]["fraction"] = float(tests["S3_identity_rung_reduction_ea_cao"].mean() / identity.mean())
    out["S3_identity_rung_reduction_ea_cao"]["fraction_ci95"] = fraction_ci(tests["S3_identity_rung_reduction_ea_cao"], identity)
    out["S4_session_minus_loso_pbci"]["inside_pm_0.04"] = bool(-DELTA < out["S4_session_minus_loso_pbci"]["ci95"][0]
                                                                and out["S4_session_minus_loso_pbci"]["ci95"][1] < DELTA)
    out["family"] = {"size": 7, "method": "Holm", "alpha": 0.05, "source": "PREREG Addendum A"}

    frozen = json.loads((ROOT / "results" / "ladder_cao_summary.json").read_text())
    checks = {"S7_theta_ea_rest_cao": frozen["theta"]["ea_rest"], "S1_theta_ra_cao": frozen["theta"]["ra"],
              "S2_theta_z_cao": frozen["theta"]["z"], "S3_identity_rung_reduction_ea_cao": frozen["identity_rung_S3"]["ea"],
              "S6_eeg_minus_time_on_task_loso_cao": frozen["S6_eeg_minus_time_on_task_loso"]}
    for k, f in checks.items():
        assert np.allclose([out[k]["mean"], *out[k]["ci95"], out[k]["perm_p"]], [f["mean"], *f["ci95"], f["perm_p"]], atol=1e-12), k
    rio.write_json(ROOT / "results" / "secondary_family.json", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
