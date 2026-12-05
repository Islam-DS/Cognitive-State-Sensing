"""Checks of src/interaction.py. Run: python tests/test_interaction_tool.py

1. On the primary dataset's cells for EA it returns the theta, interval, rho and exact coverage
   that the analysis scripts report.
2. Its exact power of the random-intercept test and of the paired t test agrees with Monte Carlo
   draws from a multivariate normal model, in a conservative and an anti-conservative case.
"""

import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import exp31_coverage_theory as ct  # noqa: E402
from src import evaluation as ev  # noqa: E402
from src.interaction import CONTRASTS, interaction_report, paired_power, random_intercept_power  # noqa: E402

REPS = 200_000


def reproduces_primary():
    y = ct.cells("cao", "ea")
    report = interaction_report(y)
    theta = y @ CONTRASTS[2]
    mean, lo, hi = ev.bootstrap_ci(theta)
    row = next(r for r in json.loads((ROOT / "results" / "coverage_theory.json").read_text())["plug_in"]
               if r["dataset"] == "cao" and r["method"] == "ea")
    checks = {"theta": np.isclose(report["theta"]["mean"], mean),
              "interval": np.allclose(report["theta"]["ci95_bootstrap"], [lo, hi]),
              "rho": np.isclose(report["random_intercept"]["rho"], row["rho"]),
              "coverage": np.isclose(report["random_intercept"]["coverage_of_nominal_95_z"], row["coverage_exact_z"]),
              "decomposition": np.isclose(report["theta"]["mean"], report["subject_disjoint_effect"]["mean"]
                                          - report["pooled_effect"]["mean"])}
    print(f"primary dataset, EA: theta {report['theta']['mean']:+.4f} rho {report['random_intercept']['rho']:.2f} "
          + " ".join(f"{k}={'ok' if v else 'MISMATCH'}" for k, v in checks.items()))
    return [k for k, v in checks.items() if not v]


def power_matches(sigma, theta, n, rng):
    shift = np.linalg.lstsq(CONTRASTS, np.array([0, 0, theta]), rcond=None)[0]
    y = rng.multivariate_normal(shift, sigma, size=(REPS, n))
    w = y @ CONTRASTS.T
    tbar, q = w[..., 2].mean(axis=1), w.var(axis=1, ddof=1).sum(axis=1)
    mc_mixed = np.mean(np.abs(tbar) > 1.96 * np.sqrt(q / (3 * n)))
    t_stat = tbar / (w[..., 2].std(axis=1, ddof=1) / np.sqrt(n))
    mc_paired = np.mean(np.abs(t_stat) > stats.t.ppf(0.975, n - 1))
    omega = CONTRASTS @ sigma @ CONTRASTS.T
    exact_mixed = random_intercept_power(omega, theta, n)
    exact_paired = paired_power(theta, np.sqrt(omega[2, 2]), n)
    tol = lambda p: 4 * np.sqrt(p * (1 - p) / REPS) + 1e-4  # noqa: E731
    ok = abs(exact_mixed - mc_mixed) < tol(mc_mixed) and abs(exact_paired - mc_paired) < tol(mc_paired)
    rho = (omega[0, 0] + omega[1, 1]) / (2 * omega[2, 2])
    print(f"rho={rho:6.2f} n={n:2d} theta={theta:+.3f} mixed exact={exact_mixed:.4f} mc={mc_mixed:.4f} "
          f"paired exact={exact_paired:.4f} mc={mc_paired:.4f} {'ok' if ok else 'MISMATCH'}")
    return ok


def main():
    failures = reproduces_primary()
    rng = np.random.default_rng(2)
    observed = np.cov(ct.cells("cao", "ea"), rowvar=False)
    theta_dir = np.outer(CONTRASTS[2], CONTRASTS[2]) / 4
    for label, sigma in (("observed", observed), ("interaction-dominated", 0.05 * observed + 0.01 * theta_dir)):
        sd = np.sqrt((CONTRASTS @ sigma @ CONTRASTS.T)[2, 2])
        for n, theta in ((10, 0.5 * sd), (17, 0.8 * sd)):
            if not power_matches(sigma, theta, n, rng):
                failures.append((label, n))
    if failures:
        sys.exit(f"FAIL: {failures}")
    print("the tool reproduces the primary analysis, and its power formulas agree with Monte Carlo")


if __name__ == "__main__":
    main()
