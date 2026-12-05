"""Check of Proposition 1 of the Mathematics manuscript on the primary dataset.
Run: python tests/test_mixed_model_identity.py

For each method, the random-intercept mixed model's interaction estimate must equal minus the mean
paired contrast theta, and its standard error must equal sqrt((s_a^2 + s_b^2 + s_theta^2) / (3n)).
"""

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parent.parent
TOL = 1e-6


def main():
    ps = pd.read_csv(ROOT / "results" / "ladder_cao_per_subject.csv")
    wide = ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])
    failures = []
    for m in ("ea", "ea_rest", "ra", "z"):
        cells = wide[[("pooled", "none"), ("pooled", m), ("loso", "none"), ("loso", m)]].dropna()
        y, n = cells.to_numpy(), len(cells)
        a, b, theta = (y @ np.array(d) for d in ((1, 1, -1, -1), (1, -1, 1, -1), (1, -1, -1, 1)))
        long = pd.DataFrame([dict(subject=s, protocol=p, method=k, ba=cells.loc[s, (p, k)])
                             for s in cells.index for p in ("pooled", "loso") for k in ("none", m)])
        long["protocol"] = pd.Categorical(long["protocol"], ["loso", "pooled"])
        long["method"] = pd.Categorical(long["method"], ["none", m])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = smf.mixedlm("ba ~ protocol * method", long, groups=long["subject"]).fit(reml=True)
        term = f"protocol[T.pooled]:method[T.{m}]"
        se = np.sqrt((a.var(ddof=1) + b.var(ddof=1) + theta.var(ddof=1)) / (3 * n))
        if abs(fit.params[term] + theta.mean()) > TOL:
            failures.append(f"{m}: estimate {fit.params[term]:.6f} != -mean(theta) {-theta.mean():.6f}")
        if fit.cov_re.iloc[0, 0] > 0 and abs(fit.bse[term] - se) > TOL:
            failures.append(f"{m}: standard error {fit.bse[term]:.6f} != {se:.6f}")
    if failures:
        print("FAIL\n" + "\n".join(failures))
        sys.exit(1)
    print("the random-intercept identity (Proposition 1 of the Mathematics version) holds on the primary dataset for all four methods")


if __name__ == "__main__":
    main()
