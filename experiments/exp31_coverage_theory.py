"""Finite-sample coverage of the random-intercept Wald interval for the interaction of a complete
2 x 2 within-subject design (Theorem 1 of the Mathematics version), and its plug-in value for
every dataset and method of the study (DEVIATIONS.md 17). Fits no model.

    python experiments/exp31_coverage_theory.py

Under normality the interaction mean is independent of the sample covariance of the three
within-subject contrasts, and n times the squared model-based standard error is a weighted sum
of chi-square variables whose weights are the eigenvalues of that covariance. The coverage is
therefore the probability that a quadratic form in normal variables is negative, computed with
Imhof's (1961) method.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import exp20_paper_figures as pf  # noqa: E402  (palette and matplotlib settings)
from src import results_io as rio  # noqa: E402
from src.interaction import CONTRASTS, coverage  # noqa: E402

plt = pf.plt
R = ROOT / "results"
DATASETS = [("cao", "Primary (vigilance)"), ("seed_vig", "SEED-VIG"), ("pbci", "pBCI 2021"),
            ("cogbci", "COG-BCI (a)"), ("stew_lohi", "STEW lo/hi"), ("stew_rating", "STEW rating"),
            ("cl_drive", "CL-Drive")]
METHODS = ("ea", "ea_rest", "ra", "z")
NO_REST = {"stew_lohi", "stew_rating", "cl_drive"}  # no rest recording: their EA-rest rows repeat EA


def limit(omega, crit=1.96):
    r = np.sqrt(np.trace(omega) / (3 * omega[2, 2]))
    return float(r), float(2 * stats.norm.cdf(crit * r) - 1)


def cells(name, method):
    ps = pd.read_csv(R / f"ladder_{name}_per_subject.csv")
    if name == "cogbci":
        keep = json.loads((R / "cogbci_preflight.json").read_text())["included_subjects"]
        ps = ps[ps["subject"].isin(keep)]
    w = ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])
    cols = [("pooled", "none"), ("pooled", method), ("loso", "none"), ("loso", method)]
    return w[cols].dropna().to_numpy() if all(c in w.columns for c in cols) else np.empty((0, 4))


def plug_in():
    rows = []
    for name, label in DATASETS:
        for m in METHODS:
            if m == "ea_rest" and name in NO_REST:
                continue
            y = cells(name, m)
            if len(y) < 5:
                continue
            omega = np.cov(y @ CONTRASTS.T, rowvar=False)
            n = len(y)
            r, lim = limit(omega)
            rows.append({"dataset": name, "label": label, "method": m, "n": n,
                         "s2_protocol": omega[0, 0], "s2_method": omega[1, 1], "s2_interaction": omega[2, 2],
                         "rho": (omega[0, 0] + omega[1, 1]) / (2 * omega[2, 2]), "r": r, "coverage_limit_z": lim,
                         "coverage_exact_z": coverage(omega, n, 1.96),
                         "coverage_exact_t": coverage(omega, n, stats.t.ppf(0.975, 3 * (n - 1)))})
    return rows


def curves(rhos, sizes):
    """Coverage against rho for a diagonal contrast covariance with equal protocol and method variances."""
    out = {}
    for n in sizes:
        out[str(n)] = [coverage(np.diag([rho, rho, 1.0]), n, 1.96) for rho in rhos]
    out["limit"] = [2 * stats.norm.cdf(1.96 * np.sqrt((2 * rho + 1) / 3)) - 1 for rho in rhos]
    return out


def figure(rows, rhos, curve):
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    for key, colour, label in (("10", "#9AA4AE", "$n = 10$"), ("17", pf.MUTED, "$n = 17$"),
                               ("limit", pf.INK, r"$n \to \infty$")):
        ax.plot(rhos, curve[key], color=colour, linewidth=1.3, label=label, zorder=2)
    for row in rows:
        primary = row["dataset"] == "cao"
        ax.plot(row["rho"], row["coverage_exact_z"], "o", ms=5 if primary else 4,
                color=pf.LOSO if primary else pf.POOLED, mfc=pf.LOSO if primary else "white", mew=1, zorder=3)
    ax.axhline(0.95, color=pf.MUTED, linewidth=0.7, linestyle=":", zorder=1)
    ax.axvline(1.0, color=pf.MUTED, linewidth=0.7, zorder=1)
    ax.set_xscale("log")
    ax.set_xlabel(r"$\rho = (\sigma_a^2 + \sigma_b^2)\,/\,(2\sigma_\theta^2)$")
    ax.set_ylabel("Coverage of nominal 95% interval")
    ax.set_ylim(0.55, 1.01)
    ax.text(0.02, 0.04, "anti-conservative", transform=ax.transAxes, fontsize=7, color=pf.MUTED)
    ax.text(0.98, 0.04, "conservative", transform=ax.transAxes, fontsize=7, color=pf.MUTED, ha="right")
    handles = ax.get_legend_handles_labels()[0] + [
        plt.Line2D([], [], marker="o", color=pf.LOSO, linestyle="", label="primary dataset"),
        plt.Line2D([], [], marker="o", color=pf.POOLED, mfc="white", linestyle="", label="other datasets")]
    ax.legend(handles=handles, frameon=False, fontsize=6.5, loc="center right", bbox_to_anchor=(1.0, 0.35))
    pf.grid(ax)
    out = ROOT / "paper" / "mathematics" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    rio.save_figure(fig, out / "fig_coverage.pdf", bbox_inches="tight")
    plt.close(fig)


def main():
    rows = plug_in()
    rhos = np.geomspace(0.1, 30, 80)
    curve = curves(rhos, (10, 17))
    rio.write_json(R / "coverage_theory.json", {"label": "post hoc, descriptive; DEVIATIONS.md 17",
                                                 "plug_in": rows, "rho_grid": rhos.tolist(), "curves": curve})
    figure(rows, rhos, curve)
    for row in rows:
        print(f"{row['label']:20s} {row['method']:8s} n={row['n']:2d} rho={row['rho']:6.2f} "
              f"exact_z={row['coverage_exact_z']:.4f} exact_t={row['coverage_exact_t']:.4f} limit={row['coverage_limit_z']:.4f}")


if __name__ == "__main__":
    main()
