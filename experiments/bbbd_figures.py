"""Figures of paper/bbbd, drawn from results files. Called by exp42_bbbd_paper.py.

Drawn at the final printed width (160 mm) so that text stays at 7 to 8 pt, as vector PDF with
embedded fonts. Colours are from the Okabe-Ito palette, and every colour difference is
repeated by a marker, a line style or a label.
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import mne  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

R = Path(__file__).resolve().parent.parent / "results"
MM = 1 / 25.4
W = 160 * MM
ATT, DIS, INK, GREY, LIGHT = "#0072B2", "#D55E00", "#222222", "#767676", "#D9D9D9"
STYLE = {"font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"], "font.size": 7.5,
         "axes.labelsize": 7.5, "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
         "mathtext.fontset": "custom", "mathtext.rm": "Arial", "mathtext.it": "Arial:italic",
         "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6, "xtick.major.width": 0.6,
         "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5, "lines.linewidth": 1.2,
         "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "text.color": INK,
         "legend.frameon": False, "pdf.fonttype": 42}


def js(name):
    return json.loads((R / name).read_text())


def num(x):
    return f"{x:.2f}"


def panel(fig, x, y, letter):
    fig.text(x, y, letter, fontsize=10, fontweight="bold", va="top", ha="left")


def save(fig, out, name):
    fig.savefig(out / f"{name}.pdf", metadata={"CreationDate": None})
    plt.close(fig)


def head(ax):
    """The 64 BBBD positions seen from above, with the ear electrodes marked."""
    m = mne.channels.make_standard_montage("biosemi64").get_positions()["ch_pos"]
    xyz = np.array(list(m.values()))
    xyz = xyz / np.linalg.norm(xyz, axis=1, keepdims=True)
    # azimuthal equidistant projection, scaled so that the T7-T8 ring touches the head outline
    ang = np.arccos(np.clip(xyz[:, 2], -1, 1))
    xy = xyz[:, :2] / np.maximum(np.linalg.norm(xyz[:, :2], axis=1, keepdims=True), 1e-9) * (ang / (np.pi / 2))[:, None]
    pos = dict(zip(m, xy))
    ax.add_patch(Circle((0, 0), 1.12, fc="white", ec=INK, lw=1))
    ax.plot([-0.13, 0, 0.13], [1.11, 1.27, 1.11], color=INK, lw=1, solid_joinstyle="round")
    t = np.linspace(-1, 1, 40)
    for s in (-1, 1):
        ax.plot(s * (1.115 + 0.13 * np.sqrt(1 - t**2)), 0.27 * t, color=INK, lw=1)
    ax.scatter(xy[:, 0], xy[:, 1], s=5, color=LIGHT, edgecolors=GREY, linewidths=0.4)
    ax.plot(*zip(pos["T7"], pos["T8"]), color=ATT, lw=1.4, zorder=2)
    for c in ("T7", "T8"):
        ax.scatter(*pos[c], s=62, color=ATT, zorder=3)
        ax.text(*pos[c], c, color="white", fontsize=5.5, fontweight="bold", ha="center", va="center", zorder=4)
    for c in ("TP7", "TP8"):
        ax.scatter(*pos[c], s=26, color="white", edgecolors=ATT, linewidths=0.9, zorder=3)
        ax.text(pos[c][0] * 0.86, pos[c][1] - 0.13, c, color=ATT, fontsize=6, ha="center", va="top", zorder=4)
    ax.text(0, 0.07, "T7 − T8", ha="center", color=ATT, fontweight="bold", zorder=5,
            bbox=dict(fc="white", ec="none", pad=0.6))
    ax.set(xlim=(-1.4, 1.4), ylim=(-1.2, 1.32), aspect="equal")
    ax.axis("off")


def fig_method(out):
    d = pd.read_csv(R / "bbbd_example_signal.csv")
    fig = plt.figure(figsize=(W, 88 * MM))
    head(fig.add_axes([0.0, 0.385, 0.32, 0.6]))
    for k, (y, col, c, ls, lab) in enumerate(((0.73, "attentive_b", ATT, "-", "other attentive viewers"),
                                              (0.47, "distracted", DIS, "-", "distracted viewers"))):
        ax = fig.add_axes([0.38, y, 0.60, 0.2])
        ax.axhline(0, color=LIGHT, lw=0.6, zorder=0)
        ax.plot(d.t_s, d.attentive_a, color="#8C8C8C", lw=0.8)
        ax.plot(d.t_s, d[col], color=c, lw=0.9, ls=ls)
        r = np.corrcoef(d.attentive_a, d[col])[0, 1]
        ax.text(0.0, 1.1, "attentive viewers", color=GREY, fontweight="bold", transform=ax.transAxes)
        ax.text(0.235, 1.1, f"and {lab}", color=c, fontweight="bold", transform=ax.transAxes)
        ax.text(1, 1.1, f"$r$ = {num(r)}", transform=ax.transAxes, ha="right")
        ax.set(xlim=(d.t_s.min(), d.t_s.max()), ylim=(-2, 2), yticks=[-2, 0, 2])
        if k == 0:
            ax.tick_params(labelbottom=False)
    ax.set_xlabel("time in video (s)", labelpad=1)
    fig.text(0.34, 0.70, "mean two-ear signal (s.d.)", rotation=90, va="center", ha="center", fontsize=7.5)
    ax = fig.add_axes([0.0, -0.03, 1, 0.33])
    ax.set(xlim=(0, 160), ylim=(0, 30))
    ax.axis("off")
    steps = [("Stored reference", "mean T7 − T8 signal\nof other attentive\nviewers of the video", GREY),
             ("New viewer", "T7 − T8 signal while\nwatching the video;\nno calibration", INK),
             ("Similarity score", "correlation of the two\nsignals (ISC)", INK),
             ("Threshold", "one number, learned\nfrom other people", INK)]
    for i, (title, body, c) in enumerate(steps):
        x = 5 + i * 33
        ax.add_patch(FancyBboxPatch((x, 5), 26, 19, boxstyle="round,pad=0,rounding_size=1.5", fc="#F5F7F9", ec=c, lw=0.8))
        ax.text(x + 13, 20.4, title, ha="center", va="center", fontweight="bold")
        ax.text(x + 13, 12, body, ha="center", va="center", fontsize=6.5, linespacing=1.25)
        if i == 0:
            ax.text(x + 29.5, 14.5, "+", ha="center", va="center", fontsize=12)
        elif i < 3:
            ax.add_patch(FancyArrowPatch((x + 26.6, 14.5), (x + 32.4, 14.5), arrowstyle="-|>", mutation_scale=8, color=INK, lw=0.9))
    for y, c, t in ((19.5, ATT, "attentive"), (9.5, DIS, "distracted")):
        ax.add_patch(FancyArrowPatch((130.6, 14.5), (137, y), arrowstyle="-|>", mutation_scale=8, color=INK, lw=0.9))
        ax.add_patch(FancyBboxPatch((137.5, y - 3), 20, 6, boxstyle="round,pad=0,rounding_size=1.5", fc=c, ec="none"))
        ax.text(147.5, y - 0.1, t, ha="center", va="center", color="white", fontweight="bold")
    for x, y, s in ((0.005, 0.99, "a"), (0.32, 0.99, "b"), (0.005, 0.325, "c")):
        panel(fig, x, y, s)
    save(fig, out, "fig1_method")


def fig_accuracy(out):
    s = pd.read_csv(R / "bbbd_participant_isc.csv")
    om, fw, full = js("bbbd_omission.json"), js("bbbd_foldwise.json"), js("bbbd_full.json")["attention_decoding"]["full64"]
    trees, co, fu = js("bbbd_practical.json")["crosshead_T7T8"]["decoder_attention"], js("bbbd_controls.json"), js("bbbd_followup.json")
    pre = js("bbbd_preprocessing.json")
    eeg, net, rie, eyes = (js(f"bbbd_{k}.json") for k in ("eegnet", "tuned_eegnet", "tuned_riemann", "eyes"))

    def g(d):
        return d.get("isc_loso_ba", d.get("mean_ba", d.get("ba"))), d.get("ba_ci95", d.get("ci95"))

    isc = g(om["two_ear_averaged"])
    groups = [("Two-ear signal", [("ISC (proposed)", isc, None), ("Boosted trees", g(trees["loso"]), g(trees["pooled"])),
                                  ("EEGNet", g(eeg["loso"]), g(eeg["pooled"])), ("EEGNet, tuned", g(net), None)]),
              ("64-channel cap", [("CorrCA (ISC)", g(om["corrca_averaged"]), None), ("Riemannian, tuned", g(rie), None),
                                  ("Boosted trees", g(full["loso"]), g(full["pooled"]))]),
              ("Eye tracking", [("Gaze ISC", g(eyes["eyes"]), None)]),
              ("Two-ear ISC, further tests", [("Video left out of threshold", g(co["new_participant_and_video"]), None),
                                              ("No eye-movement correction", g(pre["eeg_only"]["same_recordings"]), None),
                                              ("EEG only, all recordings", g(pre["eeg_only"]["all_recordings"]), None),
                                              ("Mixed reference group", g(fw["unlabelled_reference"]), None),
                                              ("Local pairs at each ear", g(fw["one_ear"]), None),
                                              ("Viewing order matched", g(fu["order_matched"]), None),
                                              ("Order matched, same videos", g(pre["shared_videos"]["order_matched"]), None)])]

    fig = plt.figure(figsize=(W, 108 * MM))
    ax = fig.add_axes([0.085, 0.1, 0.315, 0.82])
    rng = np.random.default_rng(0)
    for x0, exps, c2, mk in ((0, [2, 3], DIS, "s"), (1.95, [5], "white", "o")):
        d = s[s.experiment.isin(exps)].dropna()
        ax.plot([x0, x0 + 1], d[["ses-01", "ses-02"]].T, color=GREY, lw=0.35, alpha=0.45, zorder=1)
        for x, col, c, m in ((x0, "ses-01", ATT, "o"), (x0 + 1, "ses-02", c2, mk)):
            ax.scatter(x + rng.uniform(-0.04, 0.04, len(d)), d[col], s=8, marker=m, color=c, linewidths=0.6 if c == "white" else 0,
                       edgecolors=ATT if c == "white" else "none", alpha=0.75, zorder=2)
            b = d[col].to_numpy()[rng.integers(0, len(d), (5000, len(d)))].mean(1)
            side = x + (-0.2 if x == x0 else 0.2)
            ax.errorbar(side, d[col].mean(), yerr=np.abs(np.percentile(b, [2.5, 97.5])[:, None] - d[col].mean()),
                        color=INK, marker="D", ms=3.2, lw=1, capsize=2)
        ax.text(x0 + 0.5, 1.0, f"{'Counting task second' if x0 == 0 else 'Attentive again'}\n$n$ = {len(d)}", ha="center", va="bottom",
                transform=ax.get_xaxis_transform(), fontweight="normal")
    ax.axhline(0, color=GREY, lw=0.6, ls=":")
    ax.set_xticks([0, 1, 1.95, 2.95], ["1st\nattentive", "2nd\ndistracted", "1st\nattentive", "2nd\nattentive"])
    ax.set(xlim=(-0.4, 3.35), ylabel="ISC of each participant")

    ax = fig.add_axes([0.675, 0.1, 0.265, 0.86])
    y, ticks = 0, []
    ax.axvspan(*isc[1], color=ATT, alpha=0.10, lw=0)
    for name, rows in groups:
        ax.text(-0.86, y, name, transform=ax.get_yaxis_transform(), fontweight="bold", va="center")
        y += 1
        for lab, (v, c), pooled in rows:
            main = lab.startswith("ISC")
            if pooled:
                ax.errorbar(pooled[0], y + 0.24, xerr=[[pooled[0] - pooled[1][0]], [pooled[1][1] - pooled[0]]], color=GREY, marker="o",
                            mfc="white", ms=3.6, lw=0.8)
            ax.errorbar(v, y - (0.14 if pooled else 0), xerr=[[v - c[0]], [c[1] - v]], color=ATT if main or name.endswith("tests") else INK,
                        marker="D" if main else "o", ms=5 if main else 3.8, lw=1.1)
            ax.text(1.04, y, num(v), transform=ax.get_yaxis_transform(), va="center", fontweight="bold" if main else "normal")
            ticks.append((y, lab))
            y += 1
        y += 0.35
    ax.axvline(0.5, color=INK, lw=0.7, ls=":")
    ax.text(0.5, -0.65, "chance", ha="center", va="bottom", fontsize=6.5, color=GREY)
    for yy, lab in ticks:
        ax.text(-0.82, yy, lab, transform=ax.get_yaxis_transform(), va="center")
    ax.set(ylim=(y - 0.7, -0.6), xlim=(0.39, 0.92), yticks=[], xticks=[0.4, 0.5, 0.6, 0.7, 0.8, 0.9], xlabel="balanced accuracy")
    ax.spines["left"].set_visible(False)
    h = [plt.Line2D([], [], color=INK, marker="o", ms=3.8, lw=1.1), plt.Line2D([], [], color=GREY, marker="o", mfc="white", ms=3.6, lw=0.8)]
    ax.legend(h, ["new people", "known people\n(inflated)"], loc="lower right", bbox_to_anchor=(1.03, 0.715), handlelength=1.6, fontsize=6.5)
    panel(fig, 0.0, 0.995, "a")
    panel(fig, 0.44, 0.995, "b")
    save(fig, out, "fig2_accuracy")


def fig_timecourse(out):
    """Every video of Experiments 2 and 3, so no example is chosen."""
    tc = pd.read_csv(R / "bbbd_isc_timecourse_attref.csv")
    fig, axes = plt.subplots(3, 4, figsize=(W, 105 * MM), sharey=True)
    w = tc.pivot_table(index=["experiment", "video", "t_mid_s"], columns="session", values="isc_mean").dropna()
    for ax, (e, v) in zip(axes.flat, tc.groupby(["experiment", "video"]).groups):
        for ses, c, ls in (("ses-01", ATT, "-"), ("ses-02", DIS, (0, (3, 1)))):
            d = tc[(tc.experiment == e) & (tc.video == v) & (tc.session == ses)]
            ax.fill_between(d.t_mid_s / 60, d.isc_mean - d.isc_sem, d.isc_mean + d.isc_sem, color=c, alpha=0.18, lw=0)
            ax.plot(d.t_mid_s / 60, d.isc_mean, color=c, ls=ls, lw=1.1)
        ax.axhline(0, color=GREY, lw=0.6, ls=":")
        q = w.loc[(e, v)]
        ax.set_title(f"Exp. {e}, video {int(v[-2:])}", fontsize=7.5, loc="left", pad=3)
        ax.text(1, 1.03, f"{100 * (q['ses-01'] > q['ses-02']).mean():.0f}%", transform=ax.transAxes, ha="right", color=GREY, fontsize=7)
        ax.set_xlim(0, d.t_mid_s.max() / 60 + 0.25)
        ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(1))
    key = axes.flat[-1]
    key.axis("off")
    for y, c, ls, lab in ((0.82, ATT, "-", "attentive"), (0.62, DIS, (0, (3, 1)), "distracted")):
        key.fill_between([0.02, 0.24], y - 0.05, y + 0.05, color=c, alpha=0.18, lw=0, transform=key.transAxes)
        key.plot([0.02, 0.24], [y, y], color=c, ls=ls, transform=key.transAxes)
        key.text(0.3, y, lab, va="center", transform=key.transAxes)
    key.text(0.02, 0.3, "%  share of windows in which\n     attentive is higher", va="center", color=GREY, transform=key.transAxes, fontsize=7)
    fig.supxlabel("time in video (min)", fontsize=7.5, y=0.012)
    fig.supylabel("two-ear ISC", fontsize=7.5, x=0.008)
    fig.tight_layout(pad=0.4, h_pad=1.0, w_pad=0.9, rect=(0.012, 0.02, 1, 1))
    save(fig, out, "fig3_timecourse")


def fig_ear(out):
    ce, c3, sa = js("ceegrid.json"), js("bbbd_followup.json")["ceegrid_three_blocks"], js("ear_saad.json")
    fig = plt.figure(figsize=(W, 62 * MM))
    ax = fig.add_axes([0.085, 0.17, 0.36, 0.75])
    for x, v, c, lab in ((0, ce["ba"], ce["ci95"], "10 min"), (1, c3["ba"], c3["ci95"], "30 min")):
        ax.errorbar(x, v, yerr=[[v - c[0]], [c[1] - v]], color=ATT, marker="o", ms=6, lw=1.4, capsize=3)
        ax.text(x + 0.1, v, num(v), va="center", fontweight="bold")
    for x, v in ((0, ce["shifted_reference"]["mean"]), (1, c3["shifted_reference"])):
        ax.scatter(x, v, marker="x", s=24, color=GREY, linewidths=1.2, zorder=3)
        ax.text(x + 0.1, v - 0.012, num(v), va="center", color=GREY)
    ax.axhline(0.5, color=INK, lw=0.7, ls=":", zorder=0)
    ax.text(1.62, 0.507, "chance", fontsize=6.5, color=GREY, ha="right", va="bottom")
    ax.set_xticks([0, 1], ["10 min", "30 min"])
    ax.set(xlim=(-0.5, 1.62), ylim=(0.42, 1), xlabel="length of listening", ylabel="attended speaker, balanced accuracy")
    h = [plt.Line2D([], [], color=ATT, marker="o", ms=5, lw=1.2), plt.Line2D([], [], color=GREY, marker="x", ms=4.5, lw=0, mew=1.2)]
    ax.legend(h, ["around-ear signal", "reference shifted in time"], loc="upper left", bbox_to_anchor=(-0.02, 1.05), handlelength=1.6)

    ax = fig.add_axes([0.6, 0.17, 0.36, 0.75])
    rng = np.random.default_rng(1)
    for x, k, c in ((0, "scalp T7-T8", GREY), (1, "around-ear", ATT), (2, "in-ear", ATT)):
        p = np.array([v[0] for v in sa[k]["per_participant"].values()])
        # participants share a few possible values, so equal ones are laid side by side
        for val in np.unique(p):
            n = int((p == val).sum())
            ax.scatter(x - 0.1 - 0.075 * np.arange(n), np.full(n, val), s=12, color=c, alpha=0.55, linewidths=0)
        v, ci = sa[k]["matching_accuracy"], sa[k]["ci95"]
        ax.errorbar(x + 0.1, v, yerr=[[v - ci[0]], [ci[1] - v]], color=c, marker="o", ms=6, lw=1.4, capsize=3)
        ax.text(x + 0.1, ci[1] + 0.015, num(v), ha="center", va="bottom", fontweight="bold")
    ax.axhline(sa["chance"], color=INK, lw=0.7, ls=":", zorder=0)
    ax.text(2.68, sa["chance"] + 0.008, "chance", fontsize=6.5, color=GREY, ha="right", va="bottom")
    ax.set_xticks([0, 1, 2], ["scalp\n(T7 − T8)", "around-ear", "in-ear"])
    ax.set(xlim=(-0.75, 2.68), ylim=(-0.04, 0.72), xlabel="electrodes", ylabel="correct lecture excerpt, share of cases")
    panel(fig, 0.0, 0.995, "a")
    panel(fig, 0.51, 0.995, "b")
    save(fig, out, "fig4_ear")


def fig_quiz(out, s):
    two, cc = js("bbbd_bipolar.json")["memory"]["crosshead_T7T8"], js("bbbd_corrca.json")["memory"]
    n = {e: v["n"] for e, v in js("bbbd_full.json")["memory"]["ear2"]["per_experiment"].items()}
    fig = plt.figure(figsize=(W, 66 * MM))
    ax = fig.add_axes([0.085, 0.16, 0.42, 0.78])
    x, y = s.isc_c.to_numpy(), 100 * s.acc_c.to_numpy()
    for e, m in ((2, "o"), (3, "s"), (4, "^"), (5, "D")):
        q = (s.experiment == e).to_numpy()
        ax.scatter(x[q], y[q], s=13, marker=m, color=ATT if e < 4 else "white", edgecolors="white" if e < 4 else ATT,
                   linewidths=0.4 if e < 4 else 0.7, alpha=0.85, label=f"Exp. {e}")
    xs, rng = np.linspace(x.min(), x.max(), 60), np.random.default_rng(0)
    fits = []
    for _ in range(2000):
        i = rng.integers(0, len(x), len(x))
        fits.append(np.polyval(np.polyfit(x[i], y[i], 1), xs))
    ax.fill_between(xs, *np.percentile(fits, [2.5, 97.5], axis=0), color=INK, alpha=0.12, lw=0, zorder=0)
    ax.plot(xs, np.polyval(np.polyfit(x, y, 1), xs), color=INK, lw=1.2)
    ax.axhline(0, color=LIGHT, lw=0.6, zorder=0)
    ax.axvline(0, color=LIGHT, lw=0.6, zorder=0)
    ax.text(0.02, 0.985, f"$ρ$ = {num(spearmanr(x, y).statistic)}, $n$ = {len(x)}", transform=ax.transAxes, va="top")
    ax.legend(loc="lower left", ncol=2, handletextpad=0.1, columnspacing=0.6, borderpad=0, bbox_to_anchor=(0, 0.0))
    ax.set(ylim=(-47, 36), xlabel="two-ear ISC, relative to others on the same video", ylabel="quiz score, relative to others (points)")

    ax = fig.add_axes([0.685, 0.16, 0.3, 0.78])
    rows = [(f"Exp. {e}  ($n$ = {n[e]})", two["per_experiment"][e], cc["per_experiment"][e], n[e]) for e in "2345"]
    rows.append((f"All  ($n$ = {len(s)})", two["rho_subject"], cc["rho_subject"], len(s)))
    for i, (_, a, b, k) in enumerate(rows):
        yy = i + (0.35 if i == 4 else 0)
        for v, dy, c, m, f in ((a, -0.13, ATT, "o", ATT), (b, 0.13, GREY, "s", "white")):
            # Fisher z with the Bonett-Wright variance for Spearman's rho, as in exp42
            lo, hi = np.tanh(np.arctanh(v) + np.array([-1, 1]) * 1.96 * np.sqrt(1.06 / (k - 3)))
            ax.errorbar(v, yy + dy, xerr=[[v - lo], [hi - v]], color=c, marker=m, mfc=f, ms=4.6 if i == 4 else 3.8, lw=1.4 if i == 4 else 1)
    ax.axhline(3.68, color=LIGHT, lw=0.6)
    ax.plot([0, 0], [-0.45, 4.8], color=INK, lw=0.7, ls=":")
    ax.set_yticks([0, 1, 2, 3, 4.35], [r[0] for r in rows])
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set(ylim=(4.8, -0.95), xlim=(-0.42, 0.85), xlabel="correlation with quiz score ($ρ$)")
    h = [plt.Line2D([], [], color=c, marker=m, mfc=f, ms=4, lw=1) for c, m, f in ((ATT, "o", ATT), (GREY, "s", "white"))]
    ax.legend(h, ["two ears", "64 channels (CorrCA)"], loc="upper center", ncol=2, handlelength=1.6, columnspacing=1, bbox_to_anchor=(0.36, 1.03))
    panel(fig, 0.0, 0.995, "a")
    panel(fig, 0.525, 0.995, "b")
    save(fig, out, "fig5_quiz")


def fig_practical(out):
    fw, om = js("bbbd_foldwise.json"), js("bbbd_omission.json")["two_ear_averaged"]
    whole = {"mean_ba": om["isc_loso_ba"], "ci95": om["ba_ci95"]}
    fig = plt.figure(figsize=(W, 58 * MM))
    for x0, key, ks, last, lab, letter in (
            (0.085, "reference_size", ("1", "2", "5", "10", "20"), "all", "attentive viewers in the reference", "a"),
            (0.585, "window", ("30", "60", "120"), "whole\nvideo", "length of viewing (s)", "b")):
        ax = fig.add_axes([x0, 0.21, 0.395, 0.71])
        res = [fw[key][k] for k in ks]
        xs, v = np.arange(len(ks)), [r["mean_ba"] for r in res]
        ax.fill_between(xs, [r["ci95"][0] for r in res], [r["ci95"][1] for r in res], color=ATT, alpha=0.15, lw=0)
        ax.plot(xs, v, color=ATT, marker="o", ms=4.5, lw=1.4)
        xw, c = len(ks) + 0.15, whole["ci95"]
        ax.errorbar(xw, whole["mean_ba"], yerr=[[whole["mean_ba"] - c[0]], [c[1] - whole["mean_ba"]]], color=INK, marker="D", ms=4.5, lw=1.2, capsize=2.5)
        for x, val in zip([*xs, xw], [*v, whole["mean_ba"]]):
            ax.annotate(num(val), (x, val), (0 if x != xw else 6, 5 if x != xw else 0), textcoords="offset points",
                        ha="center" if x != xw else "left", va="bottom" if x != xw else "center")
        ax.axhline(0.5, color=INK, lw=0.7, ls=":")
        ax.text(xw + 0.5, 0.504, "chance", fontsize=6.5, color=GREY, ha="right", va="bottom")
        ax.set_xticks([*xs, xw], [*ks, last])
        ax.set(xlim=(-0.3, xw + 0.55), ylim=(0.48, 0.8), yticks=[0.5, 0.6, 0.7, 0.8], ylabel="balanced accuracy")
        ax.set_xlabel(lab)
        ax.xaxis.set_label_coords(0.45, -0.19)
        panel(fig, x0 - 0.085, 0.995, letter)
    save(fig, out, "fig6_practical")


def fig_spectra(out):
    """Raw two-ear spectrum per experiment: median and 10th to 90th percentile of the recordings."""
    d = pd.read_csv(R / "bbbd_spectra.csv")
    fig, axes = plt.subplots(1, 4, figsize=(W, 50 * MM), sharey=True)
    for ax, (e, q) in zip(axes, d[(d.hz >= 1) & (d.hz <= 45)].groupby("experiment")):
        for x in (16, 32):
            ax.axvline(x, color=DIS, lw=0.7, ls=":")
        ax.fill_between(q.hz, q.q10, q.q90, color=ATT, alpha=0.18, lw=0)
        ax.plot(q.hz, q.q50, color=ATT, lw=1)
        ax.set_title(f"Exp. {e}", fontsize=7.5, loc="left", pad=3)
        ax.set(xlim=(1, 45), xticks=[1, 16, 32, 45], xlabel="frequency (Hz)")
    axes[0].set_ylabel("power (dB, µV²/Hz)")
    fig.tight_layout(pad=0.4, w_pad=0.8)
    save(fig, out, "figS1_spectra")


def draw(out, quiz_points):
    out.mkdir(exist_ok=True)
    with plt.rc_context(STYLE):
        fig_method(out)
        fig_accuracy(out)
        fig_timecourse(out)
        fig_ear(out)
        fig_quiz(out, quiz_points)
        fig_practical(out)
        fig_spectra(out)
