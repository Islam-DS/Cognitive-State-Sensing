"""Subjects needed to detect theta with the paired and the random-intercept test (DEVIATIONS.md 21).
Fits no model; every number is exact under normality for the stated covariance.

    python experiments/exp35_sample_size.py
"""

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import exp20_paper_figures as pf  # noqa: E402  (palette and matplotlib settings)
import exp31_coverage_theory as ct  # noqa: E402
from src import results_io as rio  # noqa: E402
from src.interaction import CONTRASTS, paired_power, random_intercept_power, subjects_needed  # noqa: E402

plt = pf.plt
POWER = 0.8
EFFECTS = (0.03, 0.05, 0.09)


def needed(omega, theta):
    sd = np.sqrt(omega[2, 2])
    return {"paired": subjects_needed(lambda n: paired_power(theta, sd, n), POWER),
            "random_intercept": subjects_needed(lambda n: random_intercept_power(omega, theta, n), POWER)}


def curves(rhos, effects):
    out = {"paired": [needed(np.eye(3), d)["paired"] for d in effects]}
    for rho in rhos:
        out[f"{rho:.2f}"] = [needed(np.diag([rho, rho, 1.0]), d)["random_intercept"] for d in effects]
    return out


def plug_in():
    rows = []
    for row in json.loads((ROOT / "results" / "coverage_theory.json").read_text())["plug_in"]:
        omega = np.cov(ct.cells(row["dataset"], row["method"]) @ CONTRASTS.T, rowvar=False)
        rows.append({"dataset": row["dataset"], "method": row["method"], "rho": row["rho"],
                     "sd_theta": float(np.sqrt(omega[2, 2])),
                     "needed": {f"{t:.2f}": needed(omega, t) for t in EFFECTS}})
        print(f"{row['label']:20s} {row['method']:8s} rho={row['rho']:6.2f} "
              + " ".join(f"{t}: {v['paired']}/{v['random_intercept']}" for t, v in
                         ((t, rows[-1]['needed'][f'{t:.2f}']) for t in EFFECTS)), flush=True)
    return rows


def figure(effects, curve, rhos):
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    ax.plot(effects, curve["paired"], color=pf.INK, linewidth=1.5, label="paired $t$ test", zorder=3)
    for (rho, label), colour, style in zip(rhos, ("#9AA4AE", pf.POOLED, pf.LOSO), (":", "--", "-")):
        ax.plot(effects, curve[f"{rho:.2f}"], color=colour, linewidth=1.3, linestyle=style,
                label=f"random intercept, {label}", zorder=2)
    ax.set_yscale("log")
    ax.set_yticks([5, 10, 20, 50, 100, 200])
    ax.set_yticklabels(["5", "10", "20", "50", "100", "200"])
    ax.set_xlabel(r"Standardised effect $|\theta| / \sigma_\theta$")
    ax.set_ylabel("Subjects for 80% power")
    ax.legend(frameon=False, fontsize=6.5, loc="upper right")
    pf.grid(ax)
    out = ROOT / "paper" / "mathematics" / "figures"
    rio.save_figure(fig, out / "fig_sample_size.pdf", bbox_inches="tight")
    plt.close(fig)


def main():
    rows = plug_in()
    rho_all = np.array([r["rho"] for r in rows])
    primary = next(r["rho"] for r in rows if r["dataset"] == "cao" and r["method"] == "ea")
    rhos = [(1.0, r"$\rho = 1$"), (float(np.median(rho_all)), rf"$\rho = {np.median(rho_all):.1f}$ (median)"),
            (primary, rf"$\rho = {primary:.1f}$ (primary)")]
    effects = np.round(np.arange(0.3, 1.501, 0.05), 2)
    curve = curves([r for r, _ in rhos], effects)
    ratio = {f"{t:.2f}": [r["needed"][f"{t:.2f}"]["random_intercept"] / r["needed"][f"{t:.2f}"]["paired"]
                          for r in rows if None not in r["needed"][f"{t:.2f}"].values()] for t in EFFECTS}
    rio.write_json(ROOT / "results" / "sample_size.json", {
        "label": "descriptive planning figures, exact under normality; DEVIATIONS.md 21", "power": POWER,
        "alpha": 0.05, "rhos": [r for r, _ in rhos], "effects": effects.tolist(), "curves": curve,
        "plug_in": rows,
        "ratio_random_intercept_to_paired": {k: {"median": float(np.median(v)), "min": float(min(v)),
                                                 "max": float(max(v)), "pairs": len(v)} for k, v in ratio.items()}})
    figure(effects, curve, rhos)


if __name__ == "__main__":
    main()
