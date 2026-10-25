"""Vector figures for the manuscript, drawn from results files only.

    python experiments/exp20_paper_figures.py

One estimand per axis; chance lines at each dataset's own chance level; colours from the
project palette (validated for colour-vision deficiency with the dataviz validator: worst
all-pairs CVD delta-E 11.2). Pooled is orange, LOSO blue, held-out day/session teal.
"""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import evaluation as ev, results_io as rio  # noqa: E402

OUT = ROOT / "paper" / "v2" / "figures"
POOLED, LOSO, SESSION = "#C96A1F", "#1B5FA8", "#1E9E7D"
INK, MUTED, HAIR = "#161B22", "#5B6572", "#DCE1E4"
METHODS = [("none", "No alignment"), ("ea", "EA"), ("ea_rest", "EA-rest"), ("ra", "RA"), ("z", "z-score")]

plt.rcParams.update({"font.family": "sans-serif", "font.size": 8, "axes.edgecolor": MUTED,
                     "axes.linewidth": 0.6, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.labelcolor": INK, "text.color": INK, "pdf.fonttype": 42,
                     "axes.spines.top": False, "axes.spines.right": False})


def wide(name):
    ps = pd.read_csv(ROOT / "results" / f"ladder_{name}_per_subject.csv")
    return ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])


def ci(values):
    mean, lo, hi = ev.bootstrap_ci(np.asarray(values, float))
    return mean, lo, hi


def chance(ax, level, label, side="right"):
    ax.axhline(level, color=MUTED, linewidth=0.7, zorder=1.5)
    x, dx, ha = (1.0, -2, "right") if side == "right" else (0.0, 2, "left")
    ax.annotate(label, (x, level), xycoords=("axes fraction", "data"), xytext=(dx, 2),
                textcoords="offset points", ha=ha, va="bottom", fontsize=6.5, color=MUTED)


def grid(ax):
    ax.yaxis.grid(True, color=HAIR, linewidth=0.5)
    ax.set_axisbelow(True)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    rio.save_figure(fig, OUT / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


def fig_paired_slopes():
    """Cao: per-subject BA, pooled vs LOSO, one panel per alignment method."""
    w = wide("cao")
    w = w.loc[w[[(r, m) for r in ("pooled", "loso") for m, _ in METHODS]].dropna().index]
    summary = json.loads((ROOT / "results" / "ladder_cao_summary.json").read_text())
    fig, axes = plt.subplots(1, 5, figsize=(7.2, 2.4), sharey=True)
    for ax, (m, label) in zip(axes, METHODS):
        p, l = w[("pooled", m)].to_numpy(), w[("loso", m)].to_numpy()
        for a, b in zip(p, l):
            ax.plot([0, 1], [a, b], color=MUTED, linewidth=0.5, alpha=0.6, zorder=1)
        ax.scatter(np.zeros(len(p)), p, s=12, color=POOLED, edgecolor="white", linewidth=0.5, zorder=2)
        ax.scatter(np.ones(len(l)), l, s=12, color=LOSO, edgecolor="white", linewidth=0.5, zorder=2)
        for x, v, c in ((-0.18, p, POOLED), (1.18, l, LOSO)):
            mean, lo, hi = ci(v)
            ax.errorbar(x, mean, yerr=[[mean - lo], [hi - mean]], fmt="D", ms=4, color=c, capsize=0, linewidth=1)
        title = label if m == "none" else f"{label}\n$\\theta$ = {summary['theta'][m]['mean']:+.3f}"
        ax.set_title(title, fontsize=8)
        ax.set_xticks([0, 1], ["pooled", "LOSO"])
        ax.set_xlim(-0.45, 1.45)
        chance(ax, 0.5, "chance" if m == "z" else "")
        grid(ax)
    axes[0].set_ylabel("Balanced accuracy (per subject)")
    axes[0].set_ylim(0.3, 1.0)
    save(fig, "fig1_cao_paired_slopes")


def fig_protocols():
    """Schematic of the four splits: which epochs of which subject are tested, and what each lets leak."""
    rng = np.random.default_rng(3)
    n_sub, n_t = 4, 12  # subjects 1 and 2 recorded on two days, split at the middle
    panels = [("Pooled", "same person and\nneighbouring epochs"),
              ("Reduced adjacency", "same person,\nother blocks"),
              ("Held-out day", "same person,\nother day"),
              ("Leave-one-subject-out", "nothing from\nthe test person")]
    pooled = rng.random((n_sub, n_t)) < 0.2
    block = np.zeros((n_sub, n_t), bool)
    for s in range(n_sub):
        start = 3 * ((s + 1) % 4)
        block[s, start:start + 3] = True
    day = np.zeros((n_sub, n_t), bool)
    day[0, n_t // 2:] = True
    loso = np.zeros((n_sub, n_t), bool)
    loso[0] = True
    fig, axes = plt.subplots(1, 4, figsize=(7.2, 1.9))
    for ax, (title, leak), test in zip(axes, panels, (pooled, block, day, loso)):
        for s in range(n_sub):
            for t in range(n_t):
                ax.add_patch(plt.Rectangle((t + 0.06, n_sub - 1 - s + 0.1), 0.88, 0.8, linewidth=0,
                                           color=LOSO if test[s, t] else HAIR))
        for s in (0, 1):
            ax.plot([n_t / 2, n_t / 2], [n_sub - 1 - s + 0.02, n_sub - s - 0.02], color=INK, linewidth=0.9)
        ax.set_xlim(0, n_t)
        ax.set_ylim(-0.1, n_sub)
        ax.set_yticks([n_sub - 0.5 - s for s in range(n_sub)], [f"S{s + 1}" for s in range(n_sub)], fontsize=6.5)
        ax.set_xticks([])
        ax.tick_params(length=0)
        for side in ("left", "bottom"):
            ax.spines[side].set_visible(False)
        ax.set_title(title, fontsize=8)
        ax.set_xlabel("time →  (| = new recording day)", fontsize=6, color=MUTED)
        ax.text(0.5, -0.42, "test person's data in training:\n" + leak, transform=ax.transAxes, ha="center",
                va="top", fontsize=6.5, color=INK)
    handles = [plt.Rectangle((0, 0), 1, 1, color=HAIR), plt.Rectangle((0, 0), 1, 1, color=LOSO)]
    fig.legend(handles, ["training epochs", "test epochs (one fold)"], loc="upper center", ncol=2, frameon=False,
               fontsize=7, bbox_to_anchor=(0.5, 1.1))
    fig.text(0.5, -0.2, r"gap = BA(pooled) $-$ BA(LOSO);   $\theta$ = gap(no alignment) $-$ gap(with alignment);   "
             r"$\theta < 0$: alignment widens the gap", ha="center", fontsize=7.5, color=INK)
    fig.tight_layout(w_pad=1.2)
    save(fig, "fig_protocols")


def fig_effects():
    """Alignment's effect on pooled and on LOSO BA, per dataset, each with its paired 95% CI (post hoc)."""
    eff = json.loads((ROOT / "results" / "review_checks.json").read_text())["protocol_effects"]
    rows = [("cao", "Cao (vigilance)"), ("seed_vig", "SEED-VIG (vigilance)"), ("pbci", "pBCI 2021 (workload)"),
            ("cogbci_a", "COG-BCI (a) (workload)"), ("cogbci_b", "COG-BCI (b)‡ (workload)")]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.3), sharey=True)
    for ax, (method, title) in zip(axes, (("ea", "EA"), ("ea_rest", "EA-rest"))):
        ax.axvline(0, color=MUTED, linewidth=0.7, zorder=1.5)
        for i, (key, _) in enumerate(rows):
            y = len(rows) - 1 - i
            for dy, arm, colour in ((0.15, "pooled_effect", POOLED), (-0.15, "loso_effect", LOSO)):
                e = eff[key][method][arm]
                ax.errorbar(e["mean"], y + dy, xerr=[[e["mean"] - e["ci95"][0]], [e["ci95"][1] - e["mean"]]],
                            fmt="o", ms=4.5, color=colour, capsize=0, linewidth=1.1, zorder=3)
        ax.set_yticks(range(len(rows)), [r[1] for r in reversed(rows)], fontsize=7)
        ax.set_ylim(-0.6, len(rows) - 0.4)
        ax.set_title(title, fontsize=8)
        ax.set_xlabel("Change in balanced accuracy (method $-$ none)", fontsize=7)
        ax.xaxis.grid(True, color=HAIR, linewidth=0.5)
        ax.set_axisbelow(True)
    handles = [plt.Line2D([], [], marker="o", ls="", color=POOLED), plt.Line2D([], [], marker="o", ls="", color=LOSO)]
    fig.legend(handles, ["effect on pooled BA", "effect on subject-disjoint (LOSO) BA"], loc="upper center", ncol=2,
               frameon=False, fontsize=7, bbox_to_anchor=(0.55, 1.08))
    fig.tight_layout()
    save(fig, "fig_effects")


def fig_overview():
    """Every dataset: mean per-subject BA per protocol, without alignment and with EA."""
    df = pd.read_csv(ROOT / "results" / "paper_master_summary.csv")
    order = ["pooled", "red. adj.", "held-out", "LOSO"]
    df["protocol"] = df["protocol"].replace({"held-out day": "held-out", "held-out session": "held-out"})
    datasets = list(dict.fromkeys(df["dataset"]))
    chance_of = {"pBCI 2021": [1 / 3], "COG-BCI (a)": [1 / 3], r"COG-BCI (b)$^\ddagger$": [1 / 3],
                 "CL-Drive": [1 / 3, 1 / 2]}  # per-subject chance, 1/k; CL-Drive subjects have two or three classes
    fig, axes = plt.subplots(2, 4, figsize=(7.2, 3.6), sharey=True)
    for ax, dataset in zip(axes.flat, datasets):
        g = df[df["dataset"] == dataset]
        label = dataset.replace(r"$^\ddagger$", "‡")
        present = [p for p in order if p in set(g["protocol"])]
        for off, (method, name, colour) in zip((-0.08, 0.08), (("none", "No alignment", INK), ("EA", "EA", SESSION))):
            r = g[g["method"] == method].set_index("protocol").reindex(present)
            x = np.arange(len(present)) + off
            ax.plot(x, r["mean"], "-", color=colour, linewidth=0.9, zorder=2)
            for xi, (_, row) in zip(x, r.iterrows()):
                small = row["n_subjects"] < 5  # no interval below five subjects, as in the tables
                ax.plot(xi, row["mean"], "o", ms=4, color=colour, mfc="white" if small else colour, zorder=3,
                        label=name if xi == x[0] else None)
                if not small:
                    ax.plot([xi, xi], [row["lo"], row["hi"]], color=colour, linewidth=1, zorder=2)
        for level in chance_of.get(dataset, [0.5]):
            ax.axhline(level, color=MUTED, linewidth=0.7, linestyle="--", zorder=1)
        ax.set_xticks(range(len(present)), [p.replace("red. adj.", "red.\nadj.") for p in present], fontsize=6.5)
        ax.set_xlim(-0.5, len(present) - 0.5)
        ax.set_title(label, fontsize=7.5)
        grid(ax)
    for ax in axes[:, 0]:
        ax.set_ylabel("Balanced accuracy")
    axes[0, 0].set_ylim(0.25, 1.02)
    axes[0, 0].plot([], [], color=MUTED, linewidth=0.7, linestyle="--", label="chance")
    axes[0, 0].plot([], [], "o", ms=4, color=INK, mfc="white", ls="", label="fewer than 5 subjects (no CI)")
    axes[0, 0].legend(frameon=False, fontsize=6.5, loc="lower left")
    fig.tight_layout()
    save(fig, "fig_overview")


def fig_baselines():
    """Cao: per-subject BA of EEG and the two non-EEG baselines (a); group-level BA (b)."""
    w = wide("cao")
    rng = np.random.default_rng(0)
    series = [("none", "EEG", INK), ("time_on_task", "time on\ntask", MUTED), ("subject_prior", "subject\nprior", MUTED)]
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.5), gridspec_kw={"width_ratios": [1, 1, 0.8]})
    for ax, rung, title in ((axes[0], "loso", "a  LOSO, per subject"), (axes[1], "pooled", "b  Pooled, per subject")):
        for i, (m, label, colour) in enumerate(series):
            v = w[(rung, m)].dropna().to_numpy()
            ax.scatter(i + rng.uniform(-0.12, 0.12, len(v)), v, s=10, color=colour, alpha=0.7, edgecolor="none")
            mean, lo, hi = ci(v)
            ax.errorbar(i + 0.25, mean, yerr=[[mean - lo], [hi - mean]], fmt="D", ms=4, color=colour, capsize=0)
        ax.set_xticks(range(3), [s[1] for s in series])
        ax.set_ylim(0.3, 1.0)
        chance(ax, 0.5, "chance")
        ax.set_title(title, loc="left", fontsize=8)
        grid(ax)
    axes[0].set_ylabel("Balanced accuracy (per subject)")
    g = pd.read_csv(ROOT / "results" / "ladder_cao_group.csv")
    g = g[g["rung"] == "pooled"].groupby("method")["group_ba"].mean()
    c = axes[2]
    for i, (m, label) in enumerate((("none", "EEG"), ("subject_prior", "subject\nprior"))):
        c.plot([i], [g[m]], "o", color=INK if m == "none" else MUTED, ms=6)
        c.annotate(f"{g[m]:.3f}", (i, g[m]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=7)
    c.set_xticks([0, 1], ["EEG", "subject\nprior"])
    c.set_xlim(-0.5, 1.8)
    c.set_ylim(0.3, 1.0)
    c.set_ylabel("Balanced accuracy (all epochs pooled)")
    chance(c, 0.5, "chance")
    c.set_title("c  Pooled, group level", loc="left", fontsize=8)
    grid(c)
    fig.tight_layout()
    save(fig, "fig3_cao_baselines")


def fig_replication():
    """One panel per preregistered estimand; one row per dataset; never pooled."""
    cao = json.loads((ROOT / "results" / "ladder_cao_summary.json").read_text())["theta"]
    sec = json.loads((ROOT / "results" / "secondary_family.json").read_text())
    cog = json.loads((ROOT / "results" / "cogbci_replication_summary.json").read_text())
    a, b = cog["a_all"], cog["b_independent"]
    panels = [
        (r"$\theta$, EA (pooled $-$ LOSO)", [("Cao", cao["ea"]), ("COG-BCI (a)", a["C1_theta_ea_pooled"]),
                                               ("COG-BCI (b)‡", b["C1_theta_ea_pooled"])]),
        (r"$\theta$, EA-rest", [("Cao", cao["ea_rest"]), ("COG-BCI (a)", a["C2_theta_ea_rest_pooled"]),
                                ("COG-BCI (b)‡", b["C2_theta_ea_rest_pooled"])]),
        ("held-out session $-$ LOSO", [("pBCI 2021", sec["S4_session_minus_loso_pbci"]),
                                       ("COG-BCI (a)", a["C4_session_minus_loso"]),
                                       ("COG-BCI (b)‡", b["C4_session_minus_loso"])]),
        (r"$\theta$, EA, session rung", [("pBCI 2021", sec["S5_theta_ea_session_pbci"]),
                                         ("COG-BCI (a)", a["C5_theta_ea_session"]),
                                         ("COG-BCI (b)‡", b["C5_theta_ea_session"])]),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(7.2, 2.2), sharey=False)
    for ax, (title, rows) in zip(axes, panels):
        ax.axvspan(-0.04, 0.04, color=HAIR, zorder=0)
        ax.axvline(0, color=MUTED, linewidth=0.7, zorder=1.5)
        for i, (label, t) in enumerate(rows):
            y = len(rows) - 1 - i
            ax.errorbar(t["mean"], y, xerr=[[t["mean"] - t["ci95"][0]], [t["ci95"][1] - t["mean"]]], fmt="o",
                        ms=4.5, color=INK, mfc="white" if "‡" in label else INK, capsize=0, linewidth=1, zorder=3)
        ax.set_yticks(range(len(rows)), [r[0] for r in reversed(rows)], fontsize=7)
        ax.set_ylim(-0.6, len(rows) - 0.4)
        ax.set_title(title, fontsize=7.5)
        ax.xaxis.grid(True, color=HAIR, linewidth=0.5)
        ax.set_axisbelow(True)
        ax.tick_params(axis="x", labelsize=7)
    axes[0].set_xlabel("Difference in balanced accuracy", fontsize=7)
    fig.tight_layout()
    save(fig, "fig5_replication")


if __name__ == "__main__":
    fig_protocols()
    fig_paired_slopes()
    fig_effects()
    fig_replication()
    fig_baselines()
    fig_overview()
    print("figures written to", OUT)
