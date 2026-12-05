"""The method-by-protocol interaction contrast from per-subject scores, its inference, and
planning quantities. Depends on NumPy and SciPy only, so it can be copied into another project.

    from src.interaction import interaction_report
    report = interaction_report(cells)

cells is an (n_subjects, 4) array of per-subject scores in the order pooled without the method,
pooled with it, subject-disjoint without it, subject-disjoint with it. theta is the method's
subject-disjoint effect minus its pooled effect; a negative theta means the method widens the
gap between the two protocols.
"""

import numpy as np
from scipy import integrate, stats

# rows: protocol contrast a_i, method contrast b_i, interaction contrast theta_i
CONTRASTS = np.array([[1, 1, -1, -1], [1, -1, 1, -1], [1, -1, -1, 1]], float)


def imhof_below_zero(weights, dofs, noncentrality=None):
    """P(sum_j w_j X_j < 0) for independent X_j ~ noncentral chi-square(dofs_j, noncentrality_j)
    (Imhof 1961, eqs. 3.2 and 2.4)."""
    w, h = np.asarray(weights, float), np.asarray(dofs, float)
    lam = np.zeros_like(w) if noncentrality is None else np.asarray(noncentrality, float)

    def integrand(u):
        wu2 = (w * u) ** 2
        angle = 0.5 * np.sum(h * np.arctan(w * u) + lam * w * u / (1 + wu2))
        scale = np.prod((1 + wu2) ** (h / 4)) * np.exp(0.5 * np.sum(lam * wu2 / (1 + wu2)))
        return np.sin(angle) / (u * scale)

    with np.errstate(over="ignore"):  # the integrand underflows to zero far out in u, as it should
        value, _ = integrate.quad(integrand, 0, np.inf, limit=500)
    return 0.5 - value / np.pi


def _kappa(omega, n, crit):
    return crit ** 2 / (3 * omega[2, 2] * (n - 1))


def coverage(omega, n, crit=1.96):
    """Exact coverage of the random-intercept interval theta_bar +/- crit * sqrt(tr(S) / (3n))
    when the three contrasts are N(., omega)."""
    eig = np.linalg.eigvalsh(omega)
    return imhof_below_zero(np.r_[1.0, -_kappa(omega, n, crit) * eig], np.r_[1.0, np.full(3, n - 1.0)])


def random_intercept_power(omega, theta, n, crit=1.96):
    """Exact probability that the random-intercept interval excludes zero when the true
    interaction is theta (equal to its size when theta = 0)."""
    eig = np.linalg.eigvalsh(omega)
    below = imhof_below_zero(np.r_[1.0, -_kappa(omega, n, crit) * eig], np.r_[1.0, np.full(3, n - 1.0)],
                             np.r_[n * theta ** 2 / omega[2, 2], np.zeros(3)])
    return 1 - below


def paired_power(theta, sd, n, alpha=0.05):
    """Exact power of the two-sided paired t test of theta = 0 under normality."""
    df, nc = n - 1, theta / sd * np.sqrt(n)
    t = stats.t.ppf(1 - alpha / 2, df)
    return float(stats.nct.sf(t, df, nc) + stats.nct.cdf(-t, df, nc))


def subjects_needed(power_at, target=0.8, n_max=1000):
    """Smallest n >= 3 with power_at(n) >= target, or None. Power is monotone in n for both tests."""
    lo, hi = 3, n_max
    if power_at(hi) < target:
        return None
    while lo < hi:
        mid = (lo + hi) // 2
        lo, hi = (mid + 1, hi) if power_at(mid) < target else (lo, mid)
    return lo


def _bootstrap(values, n_boot, seed):
    means = np.random.default_rng(seed).choice(values, size=(n_boot, len(values)), replace=True).mean(axis=1)
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]


def interaction_report(cells, n_boot=10000, seed=0):
    """theta, its two components and the random-intercept diagnostics from per-subject scores.
    Subjects with a missing cell are dropped, since the results assume a complete design."""
    y = np.asarray(cells, float)
    y = y[~np.isnan(y).any(axis=1)]
    n = len(y)
    if n < 3:
        raise ValueError("need at least three subjects with all four cells")
    a, b, theta = (y @ CONTRASTS.T).T
    omega = np.cov(np.c_[a, b, theta], rowvar=False)
    rho = (omega[0, 0] + omega[1, 1]) / (2 * omega[2, 2])
    se_paired = theta.std(ddof=1) / np.sqrt(n)
    se_mixed = np.sqrt(np.trace(omega) / (3 * n))
    t_crit = stats.t.ppf(0.975, n - 1)

    def effect(v):
        return {"mean": float(v.mean()), "ci95_bootstrap": _bootstrap(v, n_boot, seed)}

    return {
        "n": n,
        "theta": {**effect(theta), "ci95_paired_t": [float(theta.mean() - t_crit * se_paired),
                                                     float(theta.mean() + t_crit * se_paired)],
                  "share_of_subjects_below_zero": float(np.mean(theta < 0))},
        "pooled_effect": effect(y[:, 1] - y[:, 0]),
        "subject_disjoint_effect": effect(y[:, 3] - y[:, 2]),
        "random_intercept": {
            "rho": float(rho),
            "direction": "conservative" if rho > 1 else "anti-conservative" if rho < 1 else "exact",
            "se_ratio_to_paired": float(se_mixed / se_paired),
            "coverage_of_nominal_95_z": float(coverage(omega, n, 1.96)),
            "coverage_of_nominal_95_t": float(coverage(omega, n, stats.t.ppf(0.975, 3 * (n - 1)))),
        },
    }
