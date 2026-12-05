"""Publication-quality versions of the project's four headline figures, for direct
embedding in the paper. Reuses the numbers already computed and saved by the experiment
scripts (results/*.json) rather than recomputing anything: this is a presentation pass,
not a new analysis. Visual language matches the project's artifact summary: the same three
colors mean the same three things everywhere (honest / leaky / block-split), so a reader
who has seen one figure reads the rest for free.
"""

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src import results_io as rio  # noqa: E402

HONEST = "#1B5FA8"
LEAKY = "#C96A1F"
BLOCK = "#1E9E7D"
INK = "#161B22"
MUTED = "#5B6572"
GRID = "#DCE1E4"
BG = "#FFFFFF"

TITLE_FONT = "Georgia" if "Georgia" in {f.name for f in fm.fontManager.ttflist} else "serif"
BODY_FONT = "Segoe UI" if "Segoe UI" in {f.name for f in fm.fontManager.ttflist} else "sans-serif"

plt.rcParams.update({
    "font.family": BODY_FONT,
    "text.color": INK, "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED, "figure.facecolor": BG, "axes.facecolor": BG,
    "savefig.facecolor": BG, "axes.linewidth": 0.8, "font.size": 11,
})


def style_axes(ax, y_pct=True):
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    if y_pct:
        ax.set_ylim(0, 1.02)
        ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
        ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])


def title(ax, text):
    # Short factual label only (dataset / method): the interpretive sentence a reader
    # would call a "title" lives in the external caption (figures/captions.md), matching
    # how these plots read in the target journals: the image carries data and method,
    # the narrative claim is text the author writes and can revise independently.
    ax.set_title(text, fontfamily=TITLE_FONT, fontsize=12.5, fontweight="bold",
                 color=INK, pad=12, loc="left")


def panel_letter(ax, letter):
    ax.text(-0.04, 1.10, letter, transform=ax.transAxes, fontsize=15, fontweight="bold",
             fontfamily=TITLE_FONT, color=INK, ha="left", va="bottom")


def sig_label(p):
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return "n.s."


def sig_bracket(ax, x1, x2, y, p, height=0.028, color=INK, label_override=None):
    # label_override is used for the two comparisons (STEW lo/hi partition gap, CL-Drive
    # behind-ear vs. frontal) whose nominal p-value does not survive the paper's own
    # Bonferroni threshold (0.05/26, Section 3.9): an unqualified star there would read
    # as significant to anyone who has not cross-checked the Methods section.
    label = label_override if label_override is not None else sig_label(p)
    small = label in ("n.s.", "uncorrected")
    ax.plot([x1, x1, x2, x2], [y - height, y, y, y - height], color=color, linewidth=1.0,
             zorder=6, clip_on=False)
    ax.text((x1 + x2) / 2, y + height * 0.35, label, ha="center", va="bottom",
             fontsize=11 if not small else 8.5, color=color, zorder=6,
             fontweight="bold" if not small else "normal", clip_on=False)


def savefig(fig, name):
    rio.save_figure(fig, OUT / f"{name}.png", dpi=300, bbox_inches="tight")
    rio.save_figure(fig, OUT / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {name}.png / {name}.pdf")


def paired_panel(ax, conditions, subject_values, chance=None, ylim=(0, 1.02), rng_seed=0,
                  jitter=0.0, point_size=34, mean_marker_size=150):
    """conditions: [(label, color), ...] in x order. subject_values: dict label -> {subject: value}.
    Every subject present in every condition gets a thin line across the x positions (the
    per-subject trajectory a bar chart discards) with each condition's mean overlaid as a
    larger marker with a 95% CI whisker. This is the standard paired repeated-measures
    convention in the field (cf. Del Pup et al. 2025, arXiv:2505.13021, Fig. 2), not a
    stylistic choice.
    """
    labels = [c[0] for c in conditions]
    common = sorted(set.intersection(*(set(subject_values[l]) for l in labels)))
    rng = np.random.default_rng(rng_seed)
    xs_jitter = {s: rng.uniform(-jitter, jitter) for s in common}

    for s in common:
        ys = [subject_values[l][s] for l in labels]
        xs = [i + xs_jitter[s] for i in range(len(labels))]
        ax.plot(xs, ys, color=GRID, linewidth=0.9, zorder=2, alpha=0.85)

    for i, (label, color) in enumerate(conditions):
        vals = np.array([subject_values[label][s] for s in common])
        xs = [i + xs_jitter[s] for s in common]
        ax.scatter(xs, vals, s=point_size, color=color, alpha=0.55, zorder=3,
                    edgecolor="none")
        mean = vals.mean()
        ci = 1.96 * vals.std(ddof=1) / np.sqrt(len(vals))
        ax.errorbar([i], [mean], yerr=[[ci], [ci]], fmt="D", color=color, markersize=8,
                     markeredgecolor=BG, markeredgewidth=1.3, elinewidth=2, capsize=5,
                     zorder=5)

    if chance is not None:
        ax.axhline(chance, color=MUTED, linewidth=1, linestyle=(0, (3, 2)), zorder=1)

    ax.set_xlim(-0.5, len(labels) - 0.5)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_ylim(*ylim)
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    return common


# Figure 1: the gap
def figure_1_the_gap():
    seedvig = pd.read_csv(RESULTS / "seed_vig_partition_gap_per_subject.csv")
    seedvig_honest = dict(zip(seedvig["subject"], seedvig["loso_balanced_accuracy"]))
    seedvig_leaky = dict(zip(seedvig["subject"], seedvig["pooled_balanced_accuracy"]))

    stew = pd.read_csv(RESULTS / "stew_partition_gap_per_subject.csv")

    cld = pd.read_csv(RESULTS / "cl_drive_per_subject.csv")
    cld_honest = dict(zip(cld[cld.montage == "all_4"].subject, cld[cld.montage == "all_4"].balanced_accuracy))
    cld_leaky = dict(zip(cld[cld.montage == "all_4_pooled"].subject, cld[cld.montage == "all_4_pooled"].balanced_accuracy))

    panels = [
        ("SEED-VIG", "drowsy vs. alert", seedvig_honest, seedvig_leaky, 0.5),
        ("STEW — rating", "3-level workload",
         dict(zip(stew[stew.framing == "rating"].subject, stew[stew.framing == "rating"].loso_accuracy)),
         dict(zip(stew[stew.framing == "rating"].subject, stew[stew.framing == "rating"].pooled_accuracy)),
         1 / 3),
        ("STEW — lo/hi", "rest vs. task",
         dict(zip(stew[stew.framing == "lohi"].subject, stew[stew.framing == "lohi"].loso_accuracy)),
         dict(zip(stew[stew.framing == "lohi"].subject, stew[stew.framing == "lohi"].pooled_accuracy)),
         0.5),
        ("CL-Drive", "load while driving", cld_honest, cld_leaky, 1 / 3),
    ]

    # partition-effect p-values (paired Wilcoxon signed-rank, honest vs. leaky, per dataset)
    p_values = [9.54e-6, 1.19e-7, 0.0027, 0.000534]
    # STEW lo/hi's p=.0027 does not survive the paper's Bonferroni threshold (0.05/26
    # \approx .0019, Section 3.9) and is reported there as uncorrected; the bracket says so
    # rather than showing an unqualified "**".
    label_overrides = [None, None, "uncorrected", None]
    letters = ["a", "b", "c", "d"]

    fig, axes = plt.subplots(1, 4, figsize=(13, 4.6), sharey=True)
    for ax, (label, task, honest, leaky, chance), p, override, letter in zip(
        axes, panels, p_values, label_overrides, letters
    ):
        common = paired_panel(ax, [("Subject-disjoint\n(LOSO)", HONEST), ("Subject-available\n(pooled)", LEAKY)],
                      {"Subject-disjoint\n(LOSO)": honest, "Subject-available\n(pooled)": leaky}, chance=chance)
        for spine in ("top", "right", "left"):
            ax.spines[spine].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(length=0)
        ax.set_title(f"{label}", fontfamily=TITLE_FONT, fontsize=12.5, fontweight="bold",
                      color=INK, pad=(22 if task else 10))
        ax.text(0.5, 1.0, task, transform=ax.transAxes, ha="center", va="bottom",
                 fontsize=9, color=MUTED, style="italic")
        panel_letter(ax, letter)
        top = max(max(honest[s] for s in common), max(leaky[s] for s in common))
        sig_bracket(ax, 0, 1, min(top + 0.10, 0.985), p, label_override=override)

    axes[0].set_ylim(0, 1.05)
    axes[0].set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    axes[0].set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    axes[0].set_ylabel("Balanced accuracy", fontsize=10.5)

    handles = [
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=HONEST, markersize=8, alpha=0.7, label="Subject-disjoint, one dot per subject"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=LEAKY, markersize=8, alpha=0.7, label="Subject-available, one dot per subject"),
        plt.Line2D([0], [0], marker="D", color=INK, markersize=7, label="Mean ± 95% CI"),
        plt.Line2D([0], [0], color=MUTED, linewidth=1, linestyle=(0, (3, 2)), label="Chance"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=9.5,
               bbox_to_anchor=(0.5, -0.02))
    fig.subplots_adjust(top=0.86, bottom=0.20, wspace=0.12)
    savefig(fig, "fig1_the_gap")


# Figure 2: framing effect
def figure_2_framing():
    # p-values are for each bar's own underlying paired Wilcoxon test (partition effect,
    # honest vs. leaky, per framing); the framing effect is a between-framing comparison
    # on the honest arm only and is reported as an estimate, not tested here.
    #
    # The three bars are not the same quantity: the rating partition effect (+0.389) is the
    # paired per-subject accuracy gap used for that comparison's significance test (the
    # corresponding group-level BA difference is +0.449, Section 4.1); the lo/hi partition
    # effect (+0.100) is a case where BA and paired accuracy coincide, for this balanced
    # binary framing; the framing effect (+0.349) is a separate, descriptive group-level BA
    # difference between framings, not a partition effect and not directly tested here (the
    # paired per-subject accuracy version of the framing effect, +0.2889, is tested in
    # Section 4.5). The y-axis is labelled generically for this reason.
    bars = [
        ("Partition effect\n(rating framing)", 0.389, LEAKY, 1.19e-7, None),
        ("Partition effect\n(lo/hi framing)", 0.100, LEAKY, 0.0027, "uncorrected"),
        ("Framing effect\n(LOSO only)", 0.349, HONEST, None, None),
    ]
    fig, ax = plt.subplots(figsize=(6.2, 4.4))
    xs = np.arange(len(bars))
    for x, (label, val, color, p, override) in zip(xs, bars):
        ax.bar(x, val, width=0.55, color=color, zorder=3)
        ax.text(x, val + 0.012, f"+{val:.3f}", ha="center", va="bottom", fontsize=11,
                 fontweight="bold", color=color)
        if p is not None:
            marker = override if override is not None else sig_label(p)
            small = marker in ("n.s.", "uncorrected")
            ax.text(x, val + 0.045, marker, ha="center", va="bottom",
                     fontsize=11 if not small else 8.5,
                     fontweight="bold" if not small else "normal", color=color)
    ax.set_xticks(xs)
    ax.set_xticklabels([b[0] for b in bars], fontsize=10)
    ax.set_ylim(0, 0.47)
    ax.set_yticks([0, 0.1, 0.2, 0.3, 0.4])
    ax.set_yticklabels(["0", "0.10", "0.20", "0.30", "0.40"])
    ax.set_ylabel("Change in performance")
    style_axes(ax, y_pct=False)
    title(ax, "STEW — partition effect vs. framing effect")
    savefig(fig, "fig2_framing_effect")


# Figure 3: mechanism
def figure_3_mechanism():
    # exp07 persisted only summary statistics, not per-subject arrays: recomputed fresh
    # here (same fixed seeds, same shared harness) rather than rerunning the experiment
    # script; cheap for GBT on SEED-VIG (a couple of minutes)
    from sklearn.ensemble import HistGradientBoostingClassifier
    from src import evaluation as ev, seed_vig_dataset

    def model_factory():
        return HistGradientBoostingClassifier(max_iter=200, random_state=0)

    X, perclos, groups, recordings = seed_vig_dataset.build()
    y = (perclos >= 0.5).astype(int)
    block_ids = ev.compute_block_ids(recordings, 15)

    loso = ev.run_loso(X, y, groups, model_factory)
    _, pooled_random = ev.run_pooled_cv(X, y, groups, model_factory)
    _, pooled_block = ev.run_pooled_cv_blocked(X, y, groups, block_ids, model_factory)

    subject_values = {
        "LOSO\n(subject-disjoint)": {s: m["balanced_accuracy"] for s, m in loso.items()},
        "Block split\n(adjacency removed)": {s: m["balanced_accuracy"] for s, m in pooled_block.items()},
        "Random pooled\n(subject-available)": {s: m["balanced_accuracy"] for s, m in pooled_random.items()},
    }

    fig, ax = plt.subplots(figsize=(7.2, 5.3))
    common = paired_panel(ax, [("LOSO\n(subject-disjoint)", HONEST), ("Block split\n(adjacency removed)", BLOCK),
                       ("Random pooled\n(subject-available)", LEAKY)], subject_values, ylim=(0, 1.12), chance=0.5)
    ax.text(2.4, 0.505, "chance", fontsize=9, color=MUTED, va="bottom", ha="right", style="italic")
    ax.set_ylabel("Balanced accuracy", fontsize=10.5)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    top = max(max(v[s] for s in common) for v in subject_values.values())
    sig_bracket(ax, 0, 1, top + 0.05, 3.15e-5)
    sig_bracket(ax, 0, 2, top + 0.12, 9.54e-6)
    title(ax, "SEED-VIG — LOSO vs. block split vs. random pooled")
    savefig(fig, "fig3_mechanism")


# Figure 4: earbud
def figure_4_earbud():
    seedvig = pd.read_csv(RESULTS / "exp04_per_subject.csv")
    seedvig = seedvig[seedvig.condition.str.startswith("partB_")]
    seedvig_conditions = [
        ("17ch\n(full)", "partB_17ch", HONEST), ("Ear\n6ch", "partB_ear_6", BLOCK),
        ("Ear\n2ch", "partB_ear_2", BLOCK), ("Non-ear\n6ch", "partB_nonear_6", LEAKY),
        ("Non-ear\n2ch", "partB_nonear_2", LEAKY),
    ]
    seedvig_values = {
        label: dict(zip(seedvig[seedvig.condition == cond].subject,
                          seedvig[seedvig.condition == cond].balanced_accuracy_mean))
        for label, cond, _ in seedvig_conditions
    }

    cld = pd.read_csv(RESULTS / "cl_drive_per_subject.csv")
    cld_conditions = [("All 4\nchannels", "all_4", HONEST), ("Behind-ear\nTP9, TP10", "behind_ear", BLOCK),
                        ("Frontal\nAF7, AF8", "frontal", LEAKY)]
    cld_values = {
        label: dict(zip(cld[cld.montage == m].subject, cld[cld.montage == m].balanced_accuracy))
        for label, m, _ in cld_conditions
    }

    fig, axes = plt.subplots(1, 2, figsize=(12, 5.6))
    common0 = paired_panel(axes[0], [(l, c) for l, _, c in seedvig_conditions], seedvig_values,
                  chance=0.5, ylim=(0.3, 1.12), point_size=26)
    axes[0].set_yticks([0.3, 0.5, 0.7, 0.9])
    axes[0].set_yticklabels(["30%", "50%", "70%", "90%"])
    axes[0].set_ylabel("Balanced accuracy", fontsize=10.5)
    axes[0].set_title("SEED-VIG — research montage, EEGNet, LOSO", fontsize=11, color=MUTED,
                        style="italic", pad=10)
    panel_letter(axes[0], "a")
    sig_bracket(axes[0], 1, 3, 0.98, 0.000426)   # ear-6 vs. non-ear-6
    sig_bracket(axes[0], 2, 4, 1.06, 0.785)      # ear-2 vs. non-ear-2 (n.s.)

    common1 = paired_panel(axes[1], [(l, c) for l, _, c in cld_conditions], cld_values,
                  chance=1 / 3, ylim=(0.15, 0.98), point_size=26)
    axes[1].set_yticks([0.2, 0.4, 0.6, 0.8])
    axes[1].set_yticklabels(["20%", "40%", "60%", "80%"])
    axes[1].set_title("CL-Drive — consumer Muse hardware, LOSO", fontsize=11, color=MUTED,
                        style="italic", pad=10)
    panel_letter(axes[1], "b")
    top1 = max(max(v[s] for s in common1) for v in cld_values.values())
    # nominal p=.0385: does not survive the paper's Bonferroni threshold (Section 3.9) and
    # its CI includes zero (Section 4.7); labelled explicitly rather than starred, so the
    # figure cannot be read alone as evidence of behind-ear superiority
    sig_bracket(axes[1], 1, 2, top1 + 0.08, 0.0385, label_override="uncorrected")   # behind-ear vs. frontal

    handles = [
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=HONEST, markersize=8, alpha=0.7, label="Full / all-channel montage"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=BLOCK, markersize=8, alpha=0.7, label="Ear-adjacent / behind-ear"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=LEAKY, markersize=8, alpha=0.7, label="Non-ear / frontal contrast"),
        plt.Line2D([0], [0], marker="D", color=INK, markersize=7, label="Mean ± 95% CI"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=9.5,
               bbox_to_anchor=(0.5, -0.02))
    fig.subplots_adjust(top=0.86, bottom=0.20, wspace=0.2)
    savefig(fig, "fig4_earbud_channels")


# Figure 5: identity probe
def figure_5_identity():
    d = json.load(open(RESULTS / "seed_vig_identity_probe_summary.json"))
    full_bacc = d["full_feature_model"]["balanced_accuracy"]
    uniform_chance = d["uniform_chance_21way"]
    majority_baseline = d["majority_class_baseline_21way"]
    per_channel = d["per_channel"]

    EAR = {"FT7", "FT8", "T7", "T8", "TP7", "TP8"}
    order = sorted(per_channel, key=lambda c: per_channel[c]["accuracy"])
    values = [per_channel[c]["accuracy"] for c in order]
    colors = [BLOCK if c in EAR else MUTED for c in order]

    fig = plt.figure(figsize=(9.5, 5.2))
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 1.5], wspace=0.35)

    # panel A: the headline stat. Three bars, not two (AUDIT.md P10): uniform chance (1/21)
    # is the correct reference for balanced accuracy, the metric plotted here and used
    # throughout this project; the majority-class baseline is a distinct, raw-accuracy
    # quantity (the largest subject's share of the test split) that was previously the
    # only reference shown and was mislabelled "21-way chance" against this same
    # balanced-accuracy bar. Both are now shown, separately and correctly named.
    axA = fig.add_subplot(gs[0])
    bars = [
        ("Uniform\n21-way chance", uniform_chance, MUTED),
        ("Majority-class\nbaseline", majority_baseline, MUTED),
        ("Full feature\nvector (BA)", full_bacc, HONEST),
    ]
    xs = np.arange(len(bars))
    for x, (label, val, color) in zip(xs, bars):
        axA.bar(x, val, width=0.5, color=color, zorder=3)
        # offset is small enough that the 99.3% bar's label clears the axes top (1.08)
        # with room left for the title's pad below; the label still sits clearly above
        # its bar for the two small bars, where headroom was never the issue
        axA.text(x, val + 0.012, f"{val:.1%}", ha="center",
                  va="bottom", fontsize=12, fontweight="bold", color=color)
    axA.set_xticks(xs)
    axA.set_xticklabels([b[0] for b in bars], fontsize=9.5)
    axA.set_ylim(0, 1.08)
    axA.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    axA.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    style_axes(axA)
    # pad raised from 10 to 22: at the default pad, the 99.3% bar's bold value label
    # (anchored just above the bar, close to the 1.08 axes ceiling) overlapped this title
    axA.set_title("Identity classification (21-way)", fontfamily=TITLE_FONT, fontsize=12.5,
                   fontweight="bold", color=INK, pad=22)
    # panel_letter()'s fixed axes-fraction y=1.10 was calibrated for pad=10; at this
    # panel's taller pad=22 the title sits higher, so the letter needs the same upward
    # adjustment here specifically (panel b's letter is matched to this same y below, so
    # the two line up): panel_letter() itself is untouched, so every other figure's
    # lettering is unaffected
    axA.text(-0.04, 1.20, "a", transform=axA.transAxes, fontsize=15, fontweight="bold",
              fontfamily=TITLE_FONT, color=INK, ha="left", va="bottom")

    # panel B: per-channel breakdown
    axB = fig.add_subplot(gs[1])
    ys = np.arange(len(order))
    axB.barh(ys, values, height=0.68, color=colors, zorder=3)
    # this panel plots raw accuracy (not BA), so the majority-class baseline, not uniform
    # 1/21 chance, is the correct reference line here (AUDIT.md P10)
    axB.axvline(majority_baseline, color=MUTED, linewidth=1, linestyle=(0, (3, 2)), zorder=2)
    axB.text(majority_baseline + 0.01, len(order) - 1.5, "majority baseline", fontsize=8.5,
              color=MUTED, style="italic", va="center")
    axB.set_yticks(ys)
    axB.set_yticklabels(order, fontsize=9.5)
    axB.set_xlim(0, 0.72)
    axB.set_xticks([0, 0.25, 0.5])
    axB.set_xticklabels(["0%", "25%", "50%"])
    for spine in ("top", "right", "left"):
        axB.spines[spine].set_visible(False)
    axB.spines["bottom"].set_color(GRID)
    axB.tick_params(length=0)
    axB.xaxis.grid(True, color=GRID, linewidth=0.8, zorder=0)
    axB.set_axisbelow(True)
    axB.set_title("Identity accuracy, single channel (teal = ear-adjacent)",
                   fontfamily=TITLE_FONT, fontsize=12.5, fontweight="bold", color=INK, pad=10)
    # matches panel a's letter height (axes-fraction y=1.20, set above for panel a's taller
    # title) rather than the shared panel_letter()'s default 1.10, so "a" and "b" land at
    # the same vertical position; axA and axB share one gridspec row, so the same
    # axes-fraction y maps to the same figure position in both. panel_letter() itself is
    # untouched, so every other figure's lettering is unaffected.
    axB.text(-0.04, 1.20, "b", transform=axB.transAxes, fontsize=15, fontweight="bold",
              fontfamily=TITLE_FONT, color=INK, ha="left", va="bottom")

    fig.subplots_adjust(top=0.82)
    savefig(fig, "fig5_identity_probe")


# Figure 6: model robustness
def figure_6_model_robustness():
    seedvig = pd.read_csv(RESULTS / "seed_vig_partition_gap_per_subject.csv")
    gbt_values = {
        "LOSO\n(subject-disjoint)": dict(zip(seedvig.subject, seedvig.loso_balanced_accuracy)),
        "Pooled\n(subject-available)": dict(zip(seedvig.subject, seedvig.pooled_balanced_accuracy)),
    }

    eegnet = pd.read_csv(RESULTS / "exp04_per_subject.csv")
    eegnet_values = {
        "LOSO\n(subject-disjoint)": dict(zip(eegnet[eegnet.condition == "partB_17ch"].subject,
                          eegnet[eegnet.condition == "partB_17ch"].balanced_accuracy_mean)),
        "Pooled\n(subject-available)": dict(zip(eegnet[eegnet.condition == "partA_pooled_17ch"].subject,
                             eegnet[eegnet.condition == "partA_pooled_17ch"].balanced_accuracy_mean)),
    }

    fig, axes = plt.subplots(1, 2, figsize=(9, 5.4), sharey=True)
    p_values = {"Band power + GBT": 9.54e-6, "Raw signal + EEGNet": 1.91e-6}
    letters = {"Band power + GBT": "a", "Raw signal + EEGNet": "b"}
    for ax, values, model_name in [(axes[0], gbt_values, "Band power + GBT"),
                                     (axes[1], eegnet_values, "Raw signal + EEGNet")]:
        common = paired_panel(ax, [("LOSO\n(subject-disjoint)", HONEST), ("Pooled\n(subject-available)", LEAKY)], values,
                                ylim=(0, 1.10), chance=0.5)
        ax.set_title(model_name, fontsize=11.5, color=MUTED, style="italic", pad=10)
        panel_letter(ax, letters[model_name])
        top = max(max(v[s] for s in common) for v in values.values())
        sig_bracket(ax, 0, 1, min(top + 0.08, 1.02), p_values[model_name])
    axes[0].set_ylabel("Balanced accuracy", fontsize=10.5)
    axes[0].set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    axes[0].set_yticklabels(["0%", "25%", "50%", "75%", "100%"])

    handles = [
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=HONEST, markersize=8, alpha=0.7, label="Subject-disjoint, one dot per subject"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=LEAKY, markersize=8, alpha=0.7, label="Subject-available, one dot per subject"),
        plt.Line2D([0], [0], marker="D", color=INK, markersize=7, label="Mean ± 95% CI"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=9.5,
               bbox_to_anchor=(0.5, -0.02))
    fig.subplots_adjust(top=0.86, bottom=0.18, wspace=0.1)
    savefig(fig, "fig6_model_robustness")


# Figure 7: montage schematic
def draw_head(ax, title_text):
    head = plt.Circle((0, 0), 1.0, fill=False, color=INK, linewidth=1.3, zorder=2)
    ax.add_patch(head)
    nose = plt.Polygon([(-0.08, 0.98), (0, 1.12), (0.08, 0.98)], closed=True,
                        fill=True, facecolor=BG, edgecolor=INK, linewidth=1.3, zorder=3)
    ax.add_patch(nose)
    for side in (-1, 1):
        ear = plt.Polygon([(side * 1.03, 0.12), (side * 1.13, 0.04), (side * 1.13, -0.04),
                            (side * 1.03, -0.12)], closed=True, fill=True, facecolor=BG,
                           edgecolor=INK, linewidth=1.3, zorder=1)
        ax.add_patch(ear)
    ax.text(0, 1.24, title_text, ha="center", fontsize=11, fontweight="bold", color=INK,
             fontfamily=TITLE_FONT)
    ax.set_xlim(-1.55, 1.55)
    ax.set_ylim(-1.2, 1.4)
    ax.set_aspect("equal")
    ax.axis("off")


DIAGONAL_OUTWARD = {"FT7", "FT8", "TP7", "TP8"}  # flank T7/T8 closely: push these outward
                                                   # too, not just up/down, or they crowd
                                                   # the ear notch and each other


def place_electrodes(ax, positions, groups, group_colors, label_offset=0.13):
    for name, (x, y) in positions.items():
        color = group_colors[groups.get(name, "other")]
        ax.scatter([x], [y], s=170, color=color, edgecolor=BG, linewidth=1.3, zorder=4)
        if abs(y) < 0.05:
            # equatorial electrodes (T7/T8/TP9/TP10): label sideways, away from the head,
            # so it never lands on the ear notch or the neighbouring row above it
            dx = label_offset * 1.3 if x >= 0 else -label_offset * 1.3
            ax.text(x + dx, y, name, ha="left" if x >= 0 else "right", va="center",
                     fontsize=8.3, fontweight="bold", color=INK, zorder=5)
        elif name in DIAGONAL_OUTWARD:
            dy = label_offset if y >= 0 else -label_offset
            dx = label_offset * 0.9 if x >= 0 else -label_offset * 0.9
            va = "bottom" if y >= 0 else "top"
            ax.text(x + dx, y + dy, name, ha="left" if x >= 0 else "right", va=va,
                     fontsize=8.3, fontweight="bold", color=INK, zorder=5)
        else:
            dy = label_offset if y >= 0 else -label_offset
            va = "bottom" if y >= 0 else "top"
            ax.text(x, y + dy, name, ha="center", va=va, fontsize=8.3, fontweight="bold",
                     color=INK, zorder=5)


def figure_7_montage_schematic():
    # approximate 10-20 / 10-10 positions: a schematic for orientation, not a clinically
    # precise digitisation. TP9/TP10 sit low, near the mastoid, slightly outside the main
    # 10-20 ring, which is where they physically are.
    seedvig_pos = {
        "FT7": (-0.87, 0.24), "FT8": (0.87, 0.24), "T7": (-1.00, 0.00), "T8": (1.00, 0.00),
        "TP7": (-0.87, -0.24), "TP8": (0.87, -0.24),
        "CP1": (-0.24, -0.27), "CP2": (0.24, -0.27),
        "P1": (-0.26, -0.47), "PZ": (0.00, -0.48), "P2": (0.26, -0.47),
        "PO3": (-0.33, -0.68), "POZ": (0.00, -0.70), "PO4": (0.33, -0.68),
        "O1": (-0.28, -0.88), "OZ": (0.00, -0.92), "O2": (0.28, -0.88),
    }
    seedvig_groups = {c: "ear" for c in ["FT7", "FT8", "T7", "T8", "TP7", "TP8"]}
    seedvig_groups.update({c: "contrast" for c in ["CP1", "CP2", "PO3", "PO4", "O1", "O2"]})
    seedvig_colors = {"ear": BLOCK, "contrast": LEAKY, "other": "#B7BEC6"}

    cldrive_pos = {"TP9": (-1.06, -0.14), "TP10": (1.06, -0.14),
                    "AF7": (-0.62, 0.66), "AF8": (0.62, 0.66)}
    cldrive_groups = {"TP9": "ear", "TP10": "ear", "AF7": "contrast", "AF8": "contrast"}
    cldrive_colors = {"ear": BLOCK, "contrast": LEAKY, "other": "#B7BEC6"}

    fig, axes = plt.subplots(1, 2, figsize=(9.5, 5.8))
    draw_head(axes[0], "SEED-VIG — 17-channel research cap")
    place_electrodes(axes[0], seedvig_pos, seedvig_groups, seedvig_colors)
    panel_letter(axes[0], "a")
    draw_head(axes[1], "CL-Drive — 4-channel Muse device")
    place_electrodes(axes[1], cldrive_pos, cldrive_groups, cldrive_colors)
    panel_letter(axes[1], "b")

    handles = [
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=BLOCK, markersize=11,
                    label="Ear-adjacent / behind-ear"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=LEAKY, markersize=11,
                    label="Non-ear / frontal contrast"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor="#B7BEC6", markersize=11,
                    label="Recorded, not in either contrast"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=9.5,
               bbox_to_anchor=(0.5, -0.02))
    fig.subplots_adjust(top=0.86, bottom=0.14, wspace=0.05)
    savefig(fig, "fig7_montage_schematic")


if __name__ == "__main__":
    figure_1_the_gap()
    figure_2_framing()
    figure_3_mechanism()
    figure_4_earbud()
    figure_5_identity()
    figure_6_model_robustness()
    figure_7_montage_schematic()
