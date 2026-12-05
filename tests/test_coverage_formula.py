"""Check of the finite-sample coverage formula (Theorem 1 of the Mathematics manuscript) against
Monte Carlo draws from a multivariate normal model. Run: python tests/test_coverage_formula.py

The four-cell covariance is the sample covariance of the primary dataset's cells for EA, and
also a version scaled to make the interaction contrast dominate, so that both the conservative
and the anti-conservative case are checked.
"""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "experiments"))

import exp31_coverage_theory as ct  # noqa: E402

REPS = 400_000


def monte_carlo(sigma, n, crit, rng):
    y = rng.multivariate_normal(np.zeros(4), sigma, size=(REPS, n))
    w = y @ ct.CONTRASTS.T
    theta_bar = w[..., 2].mean(axis=1)
    q = w.var(axis=1, ddof=1).sum(axis=1)
    return np.mean(np.abs(theta_bar) <= crit * np.sqrt(q / (3 * n)))


def main():
    rng = np.random.default_rng(1)
    observed = np.cov(ct.cells("cao", "ea"), rowvar=False)
    theta_dir = np.outer(ct.CONTRASTS[2], ct.CONTRASTS[2]) / 4
    cases = [("observed", observed), ("interaction-dominated", 0.05 * observed + 0.01 * theta_dir)]
    failures = []
    for label, sigma in cases:
        omega = ct.CONTRASTS @ sigma @ ct.CONTRASTS.T
        for n in (8, 17):
            exact, mc = ct.coverage(omega, n, 1.96), monte_carlo(sigma, n, 1.96, rng)
            ok = abs(exact - mc) < 4 * np.sqrt(mc * (1 - mc) / REPS) + 1e-4
            print(f"{label:22s} n={n:2d} rho={(omega[0, 0] + omega[1, 1]) / (2 * omega[2, 2]):6.2f} "
                  f"exact={exact:.4f} monte_carlo={mc:.4f} {'ok' if ok else 'MISMATCH'}")
            if not ok:
                failures.append((label, n))
    if failures:
        sys.exit(f"FAIL: {failures}")
    print("the exact coverage formula agrees with Monte Carlo in every case")


if __name__ == "__main__":
    main()
