"""Number macros, the simulation table and three figures used only by the Mathematics version
of the manuscript (paper/mathematics), drawn from results files only.

    python experiments/exp30_mathematics_outputs.py

The shared macros stay in paper/v2/numbers.tex (exp21); this script adds those for the
simulation (DEVIATIONS.md 15), the further decoders and mechanism checks (DEVIATIONS.md 16)
and the large-sample coverage of the random-intercept interval (Corollary 1).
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
import exp21_paper_numbers as pn  # noqa: E402
from src import evaluation as ev, results_io as rio  # noqa: E402

plt = pf.plt
R = ROOT / "results"
OUT = ROOT / "paper" / "mathematics"
CELLS = [("pooled", "none"), ("pooled", "ea"), ("loso", "none"), ("loso", "ea")]
CONTRASTS = {"a": (1, 1, -1, -1), "b": (1, -1, 1, -1), "theta": (1, -1, -1, 1)}
GENERATORS = [("plasmode", "plasmode", pf.INK, "o"), ("normal", "normal", pf.LOSO, "s"),
              ("t3", "$t_3$", pf.SESSION, "^"), ("lognormal", "lognormal", pf.POOLED, "D")]


def js(name):
    return json.loads((R / name).read_text())


def wide(name, subset=None):
    ps = pd.read_csv(R / f"ladder_{name}_per_subject.csv")
    if subset is not None:
        ps = ps[ps["subject"].isin(subset)]
    return ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])


def theta(w, m):
    return ((w[("pooled", "none")] - w[("loso", "none")]) - (w[("pooled", m)] - w[("loso", m)])).dropna().to_numpy()


def coverage_ratio(w, m):
    """r of Corollary 1 from the sample variances of the three within-subject contrasts."""
    y = w[[("pooled", "none"), ("pooled", m), ("loso", "none"), ("loso", m)]].dropna().to_numpy()
    va, vb, vt = (np.var(y @ np.array(c), ddof=1) for c in CONTRASTS.values())
    return float(np.sqrt((va + vb + vt) / (3 * vt)))


def condition(sim, generator, n, true_theta):
    return next(c for c in sim["conditions"]
                if c["generator"] == generator and c["n"] == n and c["true_theta"] == true_theta)


def numbers():
    dm, sim = js("decoders_mechanisms_cao.json"), js("simulation_operating_characteristics.json")
    s3, ba, ci = pn.s3, pn.ba, pn.ci
    n = []
    eeg = js("eegnet_cao.json")
    for tag, d in (("Lr", dm["decoders"]["logistic_band_power"]), ("Ts", dm["decoders"]["tangent_space_logistic"]),
                   ("Eeg", eeg)):
        n += [(f"{tag}Theta", s3(d["theta"]["mean"])), *ci(f"{tag}Theta", d["theta"]),
              (f"{tag}PooledEff", s3(d["pooled_effect"]["mean"])), *ci(f"{tag}PooledEff", d["pooled_effect"]),
              (f"{tag}LosoEff", s3(d["loso_effect"]["mean"])), *ci(f"{tag}LosoEff", d["loso_effect"])]
        n += [(f"{tag}{rung}{method}", ba(d["mean_ba"][f"{rung.lower()}/{key_m}"]))
              for rung in ("Pooled", "Loso") for method, key_m in (("None", "none"), ("EA", "ea"))]
    n += [("EegAboveChance", s3(eeg["loso_none_minus_chance"]["mean"])), *ci("EegAboveChance", eeg["loso_none_minus_chance"]),
          ("EegStopMedian", f"{eeg['stopping_epoch']['median']:.0f}")]
    onl = js("online_ea_cao.json")  # DEVIATIONS.md 19
    n += [("OnlTheta", s3(onl["theta"]["mean"])), *ci("OnlTheta", onl["theta"]),
          ("OnlPooledEff", s3(onl["pooled_effect"]["mean"])), *ci("OnlPooledEff", onl["pooled_effect"]),
          ("OnlLosoEff", s3(onl["loso_effect"]["mean"])), *ci("OnlLosoEff", onl["loso_effect"]),
          ("OnlMinus", s3(onl["online_minus_primary_theta"]["mean"])), *ci("OnlMinus", onl["online_minus_primary_theta"]),
          ("OnlLosoEA", ba(onl["mean_ba"]["loso/ea_online"])), ("OnlPooledEA", ba(onl["mean_ba"]["pooled/ea_online"]))]
    wis, feas = js("wearables_theta.json")["wisdm"], js("wearables_feasibility.json")  # DEVIATIONS.md 23
    boot = lambda d: {"ci95": d["ci95_bootstrap"]}
    n += [("WisTheta", s3(wis["theta"]["mean"])), *ci("WisTheta", boot(wis["theta"])),
          ("WisPooledEff", s3(wis["pooled_effect"]["mean"])), *ci("WisPooledEff", boot(wis["pooled_effect"])),
          ("WisLosoEff", s3(wis["subject_disjoint_effect"]["mean"])), *ci("WisLosoEff", boot(wis["subject_disjoint_effect"])),
          ("WisPooledNone", ba(wis["mean_ba"]["pooled/none"])), ("WisPooledZ", ba(wis["mean_ba"]["pooled/z"])),
          ("WisLosoNone", ba(wis["mean_ba"]["loso/none"])), ("WisLosoZ", ba(wis["mean_ba"]["loso/z"])),
          ("WisN", str(wis["n"])), ("WisClasses", str(feas["wisdm"]["classes"])),
          ("WisBelow", f"{100 * wis['theta']['share_of_subjects_below_zero']:.0f}"),
          ("WisRho", f"{wis['random_intercept']['rho']:.1f}"),
          ("WisSeRatio", f"{wis['random_intercept']['se_ratio_to_paired']:.1f}"),
          ("WisPermP", f"{wis['theta']['perm_p']:.4f}".replace("0.", ".", 1)),
          ("HarPooled", ba(feas["uci_har"]["pooled_mean_ba"])), ("WesadPooled", ba(feas["wesad"]["pooled_mean_ba"])),
          ("WearCeiling", ".95")]
    primary = dm["mechanisms"]["primary_refitted"]["theta"]["mean"]
    for tag, key in (("Floor", "ea_floor"), ("Band", "ea_per_band")):
        d = dm["mechanisms"][key]
        n += [(f"{tag}Theta", s3(d["theta"]["mean"])), *ci(f"{tag}Theta", d["theta"]),
              (f"{tag}Minus", s3(d["minus_primary"]["mean"])), *ci(f"{tag}Minus", d["minus_primary"]),
              (f"{tag}Pct", f"{100 * d['minus_primary']['mean'] / abs(primary):.0f}")]
    floor_loso = dm["mechanisms"]["ea_floor"]["loso_effect"]
    n += [("FloorLosoEff", s3(floor_loso["mean"])), *ci("FloorLosoEff", floor_loso),
          ("FloorFraction", f"{100 * dm['eigenvalue_floor_fraction_of_mean']:.0f}")]
    # paired t interval for the primary contrast, the interval the simulation finds closest to nominal
    th = theta(wide("cao"), "ea")
    half = stats.t.ppf(0.975, len(th) - 1) * th.std(ddof=1) / np.sqrt(len(th))
    n += [("CaoThetaEAtLo", s3(th.mean() - half)), ("CaoThetaEAtHi", s3(th.mean() + half))]
    # Corollary 1 on the primary dataset
    ratios = {m: coverage_ratio(wide("cao"), m) for m in ("ea", "ea_rest", "ra", "z")}
    n += [("CorRatioEA", f"{ratios['ea']:.2f}"), ("CorRatioMin", f"{min(ratios.values()):.2f}"),
          ("CorRatioMax", f"{max(ratios.values()):.2f}"),
          ("CorCoverEA", f"{2 * stats.norm.cdf(1.96 * ratios['ea']) - 1:.4f}".replace("0.", ".", 1))]
    # simulation (plasmode at the observed n unless named otherwise)
    z17, o17 = condition(sim, "plasmode", 17, "zero"), condition(sim, "plasmode", 17, "observed")
    plas = [condition(sim, "plasmode", k, "zero") for k in (14, 15, 17, 29)]
    logn = [condition(sim, "lognormal", k, "zero") for k in (14, 15, 17, 29)]
    pct = lambda v: f"{100 * v:.1f}"
    n += [("SimReps", f"{sim['replications']:,}".replace(",", "{,}")),
          ("SimCovBoot", pct(z17["coverage_bootstrap"])), ("SimCovT", pct(z17["coverage_t"])),
          ("SimCovMixed", pct(z17["coverage_mixed_model"])), ("SimTypeOne", pct(z17["rejection_rate_sign_flip"])),
          ("SimFalseD", pct(z17["decision_rows"]["D"])), ("SimFalseA", pct(z17["decision_rows"]["A"])),
          ("SimRowC", pct(z17["decision_rows"]["C"])), ("SimPowerD", pct(o17["decision_rows"]["D"])),
          ("SimCovBootMin", pct(min(c["coverage_bootstrap"] for c in plas))),
          ("SimCovBootMax", pct(max(c["coverage_bootstrap"] for c in plas))),
          ("SimCovMixedMin", pct(min(c["coverage_mixed_model"] for c in plas))),
          ("SimLognTypeOneMin", pct(min(c["rejection_rate_sign_flip"] for c in logn))),
          ("SimLognTypeOneMax", pct(max(c["rejection_rate_sign_flip"] for c in logn))),
          ("SimLognCovBootMin", pct(min(c["coverage_bootstrap"] for c in logn))),
          ("SimLognCovBootMax", pct(max(c["coverage_bootstrap"] for c in logn)))]
    # Theorem 1 and Corollary 1 across datasets (DEVIATIONS.md 17)
    cov = js("coverage_theory.json")["plug_in"]
    primary = next(row for row in cov if row["dataset"] == "cao" and row["method"] == "ea")
    eff = 2 * stats.norm.sf(1.96 * primary["r"])
    mantissa, exponent = f"{eff:.1e}".split("e")
    exact = [row["coverage_exact_z"] for row in cov]
    n += [("CovPairs", str(len(cov))), ("CovDatasets", str(len({row["dataset"].replace("stew_lohi", "stew").replace("stew_rating", "stew") for row in cov}))),  # STEW's two labellings are one dataset
          ("CovAbove", str(sum(row["rho"] > 1 for row in cov))),
          ("CovRhoMin", f"{min(row['rho'] for row in cov):.2f}"), ("CovRhoMax", f"{max(row['rho'] for row in cov):.2f}"),
          ("CovExactMin", f"{min(exact):.3f}".replace("0.", ".", 1)), ("CovExactMax", f"{max(exact):.4f}".replace("0.", ".", 1)),
          ("CovRhoPrimary", f"{primary['rho']:.2f}"), ("CovExactPrimary", f"{primary['coverage_exact_z']:.4f}".replace("0.", ".", 1)),
          ("CovEffAlpha", f"${mantissa} \\times 10^{{{int(exponent)}}}$")]
    # subjects for 80% power (DEVIATIONS.md 21)
    ss = js("sample_size.json")
    ss_primary = next(row for row in ss["plug_in"] if row["dataset"] == "cao" and row["method"] == "ea")
    half = ss["effects"].index(0.5)
    ratio = ss["ratio_random_intercept_to_paired"]["0.05"]
    n += [("SsPower", f"{100 * ss['power']:.0f}\\%"), ("SsAlpha", f"{ss['alpha']:.2f}".replace("0.", ".", 1)),
          ("SsEffectFive", "0.05"), ("SsEffectNine", "0.09"),  # keys of ss["plug_in"][...]["needed"]
          ("SsSdPrimary", f"{ss_primary['sd_theta']:.3f}".replace("0.", ".", 1)),
          ("SsPairedFive", str(ss_primary["needed"]["0.05"]["paired"])),
          ("SsMixedFive", str(ss_primary["needed"]["0.05"]["random_intercept"])),
          ("SsPairedNine", str(ss_primary["needed"]["0.09"]["paired"])),
          ("SsMixedNine", str(ss_primary["needed"]["0.09"]["random_intercept"])),
          ("SsRatioMedian", f"{ratio['median']:.1f}"), ("SsRatioMin", f"{ratio['min']:.1f}"),
          ("SsRatioMax", f"{ratio['max']:.1f}"), ("SsRhoMedian", f"{ss['rhos'][1]:.1f}"),
          ("SsHalfPaired", str(ss["curves"]["paired"][half])),
          ("SsHalfMedian", str(ss["curves"][f"{ss['rhos'][1]:.2f}"][half])),
          ("SsHalfPrimary", str(ss["curves"][f"{ss['rhos'][2]:.2f}"][half]))]
    return n


def tex():
    lines = ["% generated by experiments/exp30_mathematics_outputs.py from results files; do not edit"]
    for name, value in numbers():
        assert name.isalpha(), name
        lines.append(f"\\newcommand{{\\n{name}}}{{{value}}}")
    return "\n".join(lines) + "\n"


def simulation_table():
    """Decision-row frequencies of the preregistered rule, plasmode generator."""
    sim = js("simulation_operating_characteristics.json")
    head = {"zero": "$0$", "margin": "$\\delta$", "observed": f"${sim['observed_mean_theta']:+.3f}$"}
    rows = []
    for k in (14, 17, 29):
        for label in ("zero", "margin", "observed"):
            c = condition(sim, "plasmode", k, label)
            rows.append(f"{k} & {head[label]} & " + " & ".join(f"{c['decision_rows'][r]:.3f}" for r in "ABCDE")
                        + f" & {c['coverage_bootstrap']:.3f} & {c['coverage_t']:.3f} \\\\")
        rows.append("\\midrule")
    rows.pop()
    return "\n".join([
        "% generated by experiments/exp30_mathematics_outputs.py; do not edit",
        "\\begin{table}[H]",
        "\\caption{Operating characteristics of the decision rule (Definition~\\ref{def:rule}) under the plasmode "
        f"generator, from {sim['replications']:,} replications per row. Each row gives the proportion of replications "
        "read as each decision row, and the coverage of the 95\\% percentile bootstrap and paired $t$ intervals. "
        "For $n < 15$ only rows A and D are available, so every other interval reads as E. "
        "The last value of the true contrast is the estimate observed on the primary dataset.\\label{tab:simulation}}",
        "\\footnotesize",
        "\\setlength{\\tabcolsep}{5pt}",
        "\\begin{tabular}{rrccccccc}",
        "\\toprule",
        "$n$ & \\textbf{True} $\\theta$ & \\textbf{A} & \\textbf{B} & \\textbf{C} & \\textbf{D} & \\textbf{E} "
        "& \\textbf{Bootstrap} & \\textbf{Paired} $t$ \\\\",
        "\\midrule", *rows, "\\bottomrule", "\\end{tabular}", "\\end{table}", ""])


def save(fig, name):
    (OUT / "figures").mkdir(parents=True, exist_ok=True)
    rio.save_figure(fig, OUT / "figures" / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


def mean_ci(v):
    return ev.bootstrap_ci(np.asarray(v, float))


def fig_interaction():
    """The four cell means and the two routes to a negative theta (Remark 1)."""
    pre = js("cogbci_preflight.json")
    panels = [("cao", None, "(a) Vigilance, primary ($n$ = 17)\nloss on new subjects"),
              ("cogbci", pre["included_subjects"], "(b) Workload, COG-BCI (a)\ngain under pooling")]
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.6))
    for ax, (name, subset, title) in zip(axes, panels):
        w = wide(name, subset)[CELLS].dropna()
        for k, (m, colour, label) in enumerate((("none", pf.MUTED, "no alignment"), ("ea", pf.LOSO, "EA"))):
            pts = [mean_ci(w[(r, m)]) for r in ("pooled", "loso")]
            xs = np.array([0, 1]) + (k - 0.5) * 0.06
            ax.plot(xs, [p[0] for p in pts], color=colour, linewidth=1.6, label=label, zorder=2)
            for x, (mu, lo, hi) in zip(xs, pts):
                ax.errorbar(x, mu, yerr=[[mu - lo], [hi - mu]], fmt="o", ms=4.5, color=colour, capsize=0,
                            linewidth=1, markeredgecolor="white", markeredgewidth=0.6, zorder=3)
        d_pool = mean_ci(w[("pooled", "ea")] - w[("pooled", "none")])[0]
        d_loso = mean_ci(w[("loso", "ea")] - w[("loso", "none")])[0]
        ax.text(0.5, 0.98, f"$\\Delta^{{\\mathrm{{pooled}}}}$ = {d_pool:+.3f}   "
                f"$\\Delta^{{\\mathrm{{LOSO}}}}$ = {d_loso:+.3f}\n$\\theta$ = {d_loso - d_pool:+.3f}",
                transform=ax.transAxes, ha="center", va="top", fontsize=7)
        ax.set_xticks([0, 1], ["pooled", "LOSO"])
        ax.set_xlim(-0.35, 1.35)
        ax.set_title(title, fontsize=8)
        pf.grid(ax)
    axes[0].set_ylabel("Mean per-subject balanced accuracy")
    axes[0].set_ylim(0.45, 1.05)
    axes[1].set_ylim(0.25, 1.05)
    pf.chance(axes[0], 0.5, "chance")
    pf.chance(axes[1], 1 / 3, "chance")
    axes[0].legend(frameon=False, fontsize=7, loc="lower left")
    fig.tight_layout(w_pad=2)
    save(fig, "fig_interaction")


def fig_simulation():
    """Coverage and size of the inference for theta against the number of subjects."""
    sim = js("simulation_operating_characteristics.json")
    sizes = (14, 15, 17, 29)
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.4))
    specs = [("coverage_bootstrap", "(a) Percentile bootstrap", "Coverage of 95% interval"),
             ("coverage_t", "(b) Paired $t$", "Coverage of 95% interval"),
             ("rejection_rate_sign_flip", "(c) Sign-flip test", "Rejection rate at 5%")]
    for ax, (key, title, ylabel) in zip(axes, specs):
        for gen, label, colour, marker in GENERATORS:
            ys = [condition(sim, gen, k, "zero")[key] for k in sizes]
            ax.plot(sizes, ys, color=colour, marker=marker, ms=4, linewidth=1.2, label=label)
        target = 0.05 if key.startswith("rejection") else 0.95
        ax.axhline(target, color=pf.MUTED, linewidth=0.7, zorder=1)
        ax.set_title(title, fontsize=8)
        ax.set_xlabel("Subjects $n$")
        ax.set_ylabel(ylabel)
        ax.set_xticks((14, 17, 29))
        pf.grid(ax)
    mixed = [condition(sim, "plasmode", k, "zero")["coverage_mixed_model"] for k in sizes]
    axes[1].plot(sizes, mixed, color=pf.INK, linestyle="--", marker="o", mfc="white", ms=4, linewidth=1.0,
                 label="mixed model\n(plasmode)")
    for ax in axes[:2]:
        ax.set_ylim(0.8, 1.01)
    axes[2].set_ylim(0, 0.16)
    axes[1].legend(frameon=False, fontsize=6.5, loc="lower right")
    fig.tight_layout(w_pad=1.5)
    save(fig, "fig_simulation")


def forest_rows():
    """(group, label, mean, lo, hi, preregistered) for every theta shown in the forest plot."""
    cs, sec, dm = js("ladder_cao_summary.json"), js("secondary_family.json"), js("decoders_mechanisms_cao.json")
    rr, br = js("review_checks_robust_reference.json"), js("review_checks_balanced_reference.json")
    sv, cog = js("ladder_seed_vig_summary.json"), js("cogbci_replication_summary.json")
    t = lambda d: (d["mean"], *d["ci95"])
    rows = [("Primary dataset: band power, boosted trees", "EA, gradient-boosted trees (primary)", *t(cs["theta"]["ea"]), True),
            ("Primary dataset: band power, boosted trees", "EA-rest, never-scored prefix (S7)", *t(sec["S7_theta_ea_rest_cao"]), True),
            ("Primary dataset: band power, boosted trees", "Riemannian alignment (S1)", *t(sec["S1_theta_ra_cao"]), True),
            ("Primary dataset: band power, boosted trees", "z-scoring (S2)", *t(sec["S2_theta_z_cao"]), True),
            ("Primary dataset: other decoders, EA", "Logistic regression, band power", *t(dm["decoders"]["logistic_band_power"]["theta"]), False),
            ("Primary dataset: other decoders, EA", "Logistic regression, tangent space", *t(dm["decoders"]["tangent_space_logistic"]["theta"]), False),
            ("Primary dataset: other decoders, EA", "EEGNet, raw epochs", *t(js("eegnet_cao.json")["theta"]), False),
            ("Primary dataset: variants of the EA reference", "One reference per band", *t(dm["mechanisms"]["ea_per_band"]["theta"]), False),
            ("Primary dataset: variants of the EA reference", "Eigenvalues floored", *t(dm["mechanisms"]["ea_floor"]["theta"]), False),
            ("Primary dataset: variants of the EA reference", "High-variance epochs excluded",
             *t(rr["cao_robust_reference"]["theta_ea_robust_reference"]), False),
            ("Primary dataset: variants of the EA reference", "Class-balanced (diagnostic)", *t(br["theta"]["ea_balanced"]), False),
            ("Primary dataset: variants of the EA reference", "Updated online from past epochs", *t(js("online_ea_cao.json")["theta"]), False),
            ("Other datasets: EA, band power, boosted trees", "SEED-VIG", *t(sv["theta"]["ea"]), False),
            ("Other datasets: EA, band power, boosted trees", "COG-BCI (a)", *t(cog["a_all"]["C1_theta_ea_pooled"]), True),
            ("Other datasets: EA, band power, boosted trees", "COG-BCI (b)", *t(cog["b_independent"]["C1_theta_ea_pooled"]), True)]
    for label, name in (("pBCI 2021", "pbci"), ("STEW lo/hi", "stew_lohi"), ("STEW rating", "stew_rating")):
        rows.append(("Other datasets: EA, band power, boosted trees", label, *mean_ci(theta(wide(name), "ea")), False))
    wis = js("wearables_theta.json")["wisdm"]["theta"]
    rows.append(("Wearable data: per-subject z-scoring, tuned decoder", "WISDM (watch accelerometer)",
                 wis["mean"], *wis["ci95_bootstrap"], False))
    return rows


def fig_forest():
    rows = forest_rows()
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    y, ticks, labels, group = 0, [], [], None
    for g, label, mu, lo, hi, prereg in rows:
        if g != group:
            y -= 0.6 if group is not None else 0
            ax.text(-0.235, y - 0.05, g, fontsize=7.5, fontweight="bold", va="bottom", ha="left",
                    transform=ax.get_yaxis_transform())
            y -= 0.75
            group = g
        colour = pf.LOSO if hi < 0 else pf.INK
        ax.plot([lo, hi], [y, y], color=colour, linewidth=1.3, zorder=2)
        ax.plot(mu, y, "o", ms=5, color=colour, mfc=colour if prereg else "white", mew=1.1, zorder=3)
        ticks.append(y)
        labels.append(label)
        y -= 1
    ax.axvspan(-0.04, 0.04, color=pf.HAIR, alpha=0.6, linewidth=0, zorder=0)
    ax.axvline(0, color=pf.MUTED, linewidth=0.8, zorder=1)
    ax.set_yticks(ticks, labels, fontsize=7)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_ylim(y + 0.4, 0.4)
    ax.set_xlabel(r"$\theta$ with 95% subject-bootstrap interval   ($\theta < 0$: the method widens the gap)")
    ax.xaxis.grid(True, color=pf.HAIR, linewidth=0.5)
    ax.set_axisbelow(True)
    handles = [plt.Line2D([], [], marker="o", color=pf.INK, mfc=pf.INK, linestyle="", label="preregistered"),
               plt.Line2D([], [], marker="o", color=pf.INK, mfc="white", linestyle="", label="post hoc or descriptive"),
               plt.Rectangle((0, 0), 1, 1, color=pf.HAIR, label=r"equivalence margin $\pm\delta$")]
    ax.legend(handles=handles, frameon=False, fontsize=6.5, loc="lower right")
    save(fig, "fig_forest")


if __name__ == "__main__":
    with rio.atomic_open(OUT / "numbers_extra.tex", "w", encoding="utf-8") as fh:
        fh.write(tex())
    (OUT / "tables").mkdir(exist_ok=True)
    with rio.atomic_open(OUT / "tables" / "simulation.tex", "w", encoding="utf-8") as fh:
        fh.write(simulation_table())
    fig_interaction()
    fig_simulation()
    fig_forest()
    print(f"wrote {OUT / 'numbers_extra.tex'} ({len(numbers())} macros), the simulation table and three figures")
