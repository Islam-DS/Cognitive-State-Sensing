"""Operating characteristics of the inference for the contrast theta (DEVIATIONS.md 15).
Post hoc and descriptive; it touches no EEG data.

    python experiments/exp28_simulation.py

A plasmode generator resamples the observed per-subject four-cell vectors of the primary dataset
(pooled and LOSO, without and with EA), shifted along the interaction contrast so that the mean
contrast equals a chosen true value; three parametric generators draw the contrasts directly,
scaled to the observed standard deviation. For each generator and sample size it reports the
coverage of the 95% percentile bootstrap and paired t intervals, the coverage of the
random-intercept mixed-model Wald interval (plasmode only, from the closed form of
Proposition 3), the rejection rate of the sign-flip test under a true contrast of zero, and the
distribution of decision rows.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import ladder as ld, results_io as rio  # noqa: E402

N_REP, N_BOOT, N_FLIP = 2000, 10000, 10000
SIZES = (14, 15, 17, 29)
DELTA = 0.04
CONTRAST = np.array([1.0, -1.0, -1.0, 1.0])  # theta_i over (pooled none, pooled EA, LOSO none, LOSO EA)
PROTOCOL = np.array([1.0, 1.0, -1.0, -1.0])
METHOD = np.array([1.0, -1.0, 1.0, -1.0])


def observed_cells():
    ps = pd.read_csv(ROOT / "results" / "ladder_cao_per_subject.csv")
    wide = ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])
    return wide[[("pooled", "none"), ("pooled", "ea"), ("loso", "none"), ("loso", "ea")]].dropna().to_numpy()


def generator(name, cells, sd):
    """Returns draw(rng, n, true_theta) -> (theta_i, a_i, b_i); a and b only for the plasmode."""
    mean_theta = (cells @ CONTRAST).mean()

    def plasmode(rng, n, true_theta):
        # adding a multiple of the contrast vector shifts each theta_i by (true - observed mean)
        y = cells[rng.integers(0, len(cells), n)] + (true_theta - mean_theta) / 4 * CONTRAST
        return y @ CONTRAST, y @ PROTOCOL, y @ METHOD

    noise = {"normal": lambda rng, n: rng.standard_normal(n),
             "t3": lambda rng, n: rng.standard_t(3, n) / np.sqrt(3.0),
             "lognormal": lambda rng, n: (rng.lognormal(0.0, 1.0, n) - np.exp(0.5)) / np.sqrt((np.e - 1) * np.e)}
    if name == "plasmode":
        return plasmode
    return lambda rng, n, true_theta: (true_theta + sd * noise[name](rng, n), None, None)


def one_condition(draw, n, true_theta, rng, with_mixed):
    covered = {"bootstrap": 0, "t": 0, "mixed": 0}
    rejected, rows = 0, {r: 0 for r in "ABCDE"}
    t_crit = stats.t.ppf(0.975, n - 1)
    for _ in range(N_REP):
        theta, a, b = draw(rng, n, true_theta)
        mean = theta.mean()
        boot = theta[rng.integers(0, n, (N_BOOT, n))].mean(axis=1)
        lo, hi = np.percentile(boot, [2.5, 97.5])
        covered["bootstrap"] += lo <= true_theta <= hi
        se = theta.std(ddof=1) / np.sqrt(n)
        covered["t"] += abs(mean - true_theta) <= t_crit * se
        if with_mixed:
            se_mixed = np.sqrt((a.var(ddof=1) + b.var(ddof=1) + theta.var(ddof=1)) / (3 * n))
            covered["mixed"] += abs(mean - true_theta) <= 1.96 * se_mixed
        signs = rng.choice(np.array([-1.0, 1.0]), size=(N_FLIP, n))
        p = np.mean(np.abs((signs * theta).mean(axis=1)) >= abs(mean))
        rejected += p <= 0.05
        rows[ld.decision_row(lo, hi, DELTA, n)] += 1
    out = {"coverage_bootstrap": covered["bootstrap"] / N_REP, "coverage_t": covered["t"] / N_REP,
           "rejection_rate_sign_flip": rejected / N_REP, "decision_rows": {k: v / N_REP for k, v in rows.items()}}
    if with_mixed:
        out["coverage_mixed_model"] = covered["mixed"] / N_REP
    return out


def main():
    cells = observed_cells()
    theta_obs = cells @ CONTRAST
    sd, observed = float(theta_obs.std(ddof=1)), float(theta_obs.mean())
    results = {"label": "post hoc, descriptive; DEVIATIONS.md 15", "replications": N_REP, "bootstrap_resamples": N_BOOT,
               "sign_flips": N_FLIP, "observed_mean_theta": observed, "observed_sd_theta": sd, "n_observed": len(cells),
               "conditions": []}
    rng = np.random.default_rng(20261104)
    for name in ("plasmode", "normal", "t3", "lognormal"):
        draw = generator(name, cells, sd)
        for n in SIZES:
            for label, true_theta in (("zero", 0.0), ("margin", DELTA), ("observed", observed)):
                res = one_condition(draw, n, true_theta, rng, with_mixed=(name == "plasmode"))
                results["conditions"].append({"generator": name, "n": n, "true_theta": label, **res})
                print(name, n, label, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res.items()}, flush=True)
    rio.write_json(ROOT / "results" / "simulation_operating_characteristics.json", results)


if __name__ == "__main__":
    main()
