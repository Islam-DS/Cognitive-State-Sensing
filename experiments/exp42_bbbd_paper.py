"""Numbers and figures for the BBBD earable paper (paper/bbbd), generated from results files.

    python experiments/exp42_bbbd_paper.py
"""

import json
import sys
from importlib.metadata import version
from pathlib import Path

import matplotlib
import matplotlib.ticker
import numpy as np
import pandas as pd
from scipy.stats import chi2, spearmanr
from statsmodels.stats.multitest import multipletests

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
R, OUT = ROOT / "results", ROOT / "paper" / "bbbd"
sys.path.insert(0, str(ROOT / "experiments"))
from exp39_bbbd_full import TESTED, quiz  # noqa: E402

ISC_C, DEC_C, EEG_C, POOL_C, INK = "#1f5f8b", "#c0612b", "#d9a441", "#9aa3ab", "#2b2f33"
DIS_C = "#c0612b"


def js(name):
    return json.loads((R / name).read_text())


def f3(x):
    return f"{x:.3f}".replace("0.", ".", 1) if abs(x) < 1 else f"{x:.3f}"


def f2(x):
    return f"{x:.2f}".replace("0.", ".", 1)


def pct(x):
    return f"{100 * x:.0f}"


def pv(p):
    if p < 1e-3:
        e = int(np.floor(np.log10(p)))
        m = round(p / 10**e)
        if m == 10:
            m, e = 1, e + 1
        return f"{m} \\times 10^{{{e}}}"
    return f3(p)


def subject_points(deriv):
    isc = pd.read_csv(R / "bbbd_isc_bipolar.csv").query("montage == @deriv").dropna()
    t = pd.concat([isc[(isc.experiment == e) & (isc.session == s)].merge(quiz(e), on=["subject", "video"])
                   for e, s in TESTED.items()])
    cell = t.groupby(["experiment", "video"])
    t["isc_c"], t["acc_c"] = t.isc - cell.isc.transform("mean"), t.acc - cell.acc.transform("mean")
    return t.groupby(["experiment", "subject"])[["isc_c", "acc_c"]].mean().reset_index()


def main():
    full, bip, pr = js("bbbd_full.json"), js("bbbd_bipolar.json"), js("bbbd_practical.json")
    sv, stew = js("ladder_seed_vig_summary.json")["overlap_with_legacy"], js("stew_partition_gap_summary.json")["framings"]
    # ear subsets under the same pipeline as the 17-channel SEED-VIG figures (exp49)
    ear = js("seed_vig_ear_ladder.json")
    red = {k: ear[k] for k in ("17_full", "ear_6", "ear_4", "ear_2")}
    one, two = pr["primary_T7TP7_T8TP8"], pr["crosshead_T7T8"]
    m1, m2 = bip["memory"]["unilateral_T7TP7_T8TP8"], bip["memory"]["crosshead_T7T8"]
    # attention results all use the attentive reference of exp45/exp46, which never uses the
    # label of the recording being scored; the quiz analyses are unchanged (see exp45)
    ref, mon = js("bbbd_reference.json"), js("bbbd_reference_montages.json")
    # every balanced accuracy comes from exp47, where references are rebuilt inside each
    # leave-one-participant-out fold; differences, ratios and quiz statistics need no training
    fw, om = js("bbbd_foldwise.json"), js("bbbd_omission.json")
    # the two-ear and CorrCA accuracies are averaged over 100 draws of the omitted reference
    # participant (exp48); the other configurations use the single draw of exp47
    fw = {**fw, "two_ear": om["two_ear_averaged"], "corrca": om["corrca_averaged"]}
    a2, dep, part = {**ref["eog"], **fw["two_ear"]}, fw["dependence"], ref["participants"]
    ne = {**ref["no_eog"], **fw["no_eog"]}
    mon = {**mon, "one_ear": {**mon["one_ear"], **fw["one_ear"]},
           "full64_average": {**mon["full64_average"], **fw["full64_average"]},
           "corrca": {**mon["corrca"], **fw["corrca"]}}
    ref = {**ref, "unlabelled_reference": fw["unlabelled_reference"], "reference_size": fw["reference_size"],
           "window": fw["window"], "condition_reference_ba": fw["condition_reference"]["isc_loso_ba"]}
    n = [("NSubjMem", str(m1["n_subjects"])), ("NSubjAtt", str(a2["n_attention"])),
         ("NFiles", str(264 + 332 + 256 + 279)),
         ("MemRhoOne", f2(m1["rho_subject"])), ("MemPOne", pv(m1["p_subject"])),
         ("MemRhoTwo", f2(m2["rho_subject"])), ("MemPTwo", pv(m2["p_subject"])),
         ("MemRhoFull", f2(mon["full64_average"]["quiz_rho"])), ("MemPFull", pv(mon["full64_average"]["quiz_p"])),
         ("MemRhoOneMin", f2(min(m1["per_experiment"].values()))), ("MemRhoOneMax", f2(max(m1["per_experiment"].values()))),
         ("MemRhoTwoMin", f2(min(m2["per_experiment"].values()))), ("MemRhoTwoMax", f2(max(m2["per_experiment"].values()))),
         ("AttDiffTwo", f3(a2["attention_diff"])), ("AttDiffTwoLo", f3(a2["diff_ci95"][0])),
         ("AttDiffTwoHi", f3(a2["diff_ci95"][1])), ("AttPTwo", pv(a2["diff_wilcoxon_p"])), ("AttShareTwo", pct(a2["share_positive"])),
         ("IscBaTwo", f2(a2["isc_loso_ba"])), ("IscBaTwoLo", f2(a2["ba_ci95"][0])), ("IscBaTwoHi", f2(a2["ba_ci95"][1])),
         ("CondBa", f2(ref["condition_reference_ba"])), ("UnlBa", f2(ref["unlabelled_reference"]["isc_loso_ba"])),
         ("UnlBaLo", f2(ref["unlabelled_reference"]["ba_ci95"][0])), ("UnlBaHi", f2(ref["unlabelled_reference"]["ba_ci95"][1])),
         ("NoEogBa", f2(ne["isc_loso_ba"])), ("NoEogBaLo", f2(ne["ba_ci95"][0])), ("NoEogBaHi", f2(ne["ba_ci95"][1])),
         ("NoEogDiff", f3(ne["attention_diff"])), ("NoEogRho", f2(ne["quiz_rho"])), ("NoEogP", pv(ne["quiz_p"])),
         ("NoEogRatio", f"{ne['ratio']:.1f}"),
         ("BaClusterLo", f2(dep["ba_ci95_cluster"][0])), ("BaClusterHi", f2(dep["ba_ci95_cluster"][1])),
         ("DiffClusterLo", f3(dep["diff_ci95_cluster"][0])), ("DiffClusterHi", f3(dep["diff_ci95_cluster"][1])),
         ("RhoClusterLo", f2(dep["rho_ci95_cluster"][0])), ("RhoClusterHi", f2(dep["rho_ci95_cluster"][1])),
         ("RatioClusterLo", f"{dep['ratio_ci95_cluster'][0]:.1f}"), ("RatioClusterHi", f"{dep['ratio_ci95_cluster'][1]:.1f}"),
         ("DiffPermP", pv(dep["diff_p_permutation"])), ("RhoPermP", f3(ref["dependence"]["rho_p_permutation"])),
         ("BaPermP", pv(dep["ba_p_permutation"])), ("BaNullHi", f2(dep["ba_null_95"])),
         ("NBootCluster", str(dep["n_boot"])), ("NPerm", str(dep["n_perm"])), ("NPermQuiz", "10000"),
         ("GlobalBa", f2(ref["eog"]["isc_loso_ba"])), ("SingleDrawBa", f2(js("bbbd_foldwise.json")["two_ear"]["isc_loso_ba"])),
         ("OmSeedSd", f3(om["random_seeds"]["sd"])), ("OmSeedMin", f2(om["random_seeds"]["min"])),
         ("OmSeedMax", f2(om["random_seeds"]["max"])), ("OmAll", f2(om["all_omissions"]["mean_ba"])),
         ("OmWorst", f2(om["all_omissions"]["mean_of_worst"])), ("OmBest", f2(om["all_omissions"]["mean_of_best"])),
         ("OmUnchanged", pct(om["all_omissions"]["share_participants_unchanged"])), ("OmNone", f2(om["no_omission"]["mean_ba"])),
         ("SvCutoff", f"{js('seed_vig_channel_reduction_summary.json')['perclos_cutoff']:.1f}"), ("NSubjAll", str(sum(part[f"exp{e}"]["eeg"] for e in (2, 3, 4, 5)))), ("ErrTwo", pct(1 - a2["isc_loso_ba"])),
         ("ShareStudent", pct(part["share_student"])), ("AgeMin", str(part["age_min"])), ("AgeMax", str(part["age_max"])),
         ("DecBaTwo", f2(two["decoder_attention"]["loso"]["mean_ba"])), ("DecBaTwoLo", f2(two["decoder_attention"]["loso"]["ci95"][0])),
         ("DecBaTwoHi", f2(two["decoder_attention"]["loso"]["ci95"][1])),
         ("DecPoolTwo", f2(two["decoder_attention"]["pooled"]["mean_ba"])),
         ("DecPoolFull", f2(full["attention_decoding"]["full64"]["pooled"]["mean_ba"])),
         ("DecLosoFull", f2(full["attention_decoding"]["full64"]["loso"]["mean_ba"])),
         ("IscBaOne", f2(mon["one_ear"]["isc_loso_ba"])),
         ("RefFive", f2(ref["reference_size"]["5"]["mean_ba"])), ("RefTen", f2(ref["reference_size"]["10"]["mean_ba"])),
         ("RefOne", f2(ref["reference_size"]["1"]["mean_ba"])),
         ("RefFiveLo", f2(ref["reference_size"]["5"]["ci95"][0])), ("RefFiveHi", f2(ref["reference_size"]["5"]["ci95"][1])),
         ("RefFiveRho", f2(two["reference_size"]["5"]["memory_rho"])),
         ("WinSixty", f2(ref["window"]["60"]["mean_ba"])), ("WinOneTwenty", f2(ref["window"]["120"]["mean_ba"])),
         ("WinThirty", f2(ref["window"]["30"]["mean_ba"])),
         ("WinSixtyLo", f2(ref["window"]["60"]["ci95"][0])), ("WinSixtyHi", f2(ref["window"]["60"]["ci95"][1])),
         ("RepDrop", f3(a2["repeat_drop"])), ("RepDropLo", f3(a2["repeat_ci95"][0])), ("RepDropHi", f3(a2["repeat_ci95"][1])),
         ("RepN", str(part["exp5"]["eeg"])), ("RepExcessP", pv(mon["two_ear_repeat_mannwhitney_p"])),
         ("RepRatio", f"{a2['ratio']:.1f}"),
         ("SvPooled", f2(sv["pooled_vs_auto"]["new_mean"])), ("SvLoso", f2(sv["loso_vs_auto"]["new_mean"])),
         ("SvEarSix", f2(red["ear_6"]["mean_balanced_accuracy"])), ("SvEarTwo", f2(red["ear_2"]["mean_balanced_accuracy"])),
         ("SvFull", f2(red["17_full"]["mean_balanced_accuracy"])),
         ("SvEarDiff", f3(ear["ear6_minus_full"]["mean"])), ("SvEarDiffLo", f3(ear["ear6_minus_full"]["ci95"][0])),
         ("SvEarDiffHi", f3(ear["ear6_minus_full"]["ci95"][1])),
         ("StewLohiPooled", f2(stew["lohi"]["pooled"]["balanced_accuracy"])), ("StewLohiLoso", f2(stew["lohi"]["loso"]["balanced_accuracy"])),
         ("StewRatingPooled", f2(stew["rating"]["pooled"]["balanced_accuracy"])),
         ("StewRatingLoso", f2(stew["rating"]["loso"]["balanced_accuracy"])), ("StewRatingChance", f2(stew["rating"]["chance"])),
         ("NStew", str(stew["lohi"]["partition_effect"]["n_subjects"]))]
    n += [("SvEarFour", f2(red["ear_4"]["mean_balanced_accuracy"])), ("NSv", "21"),
          ("SingleShare", pct(mon["one_ear"]["share_positive"])),
          ("NBoot", "5000")]
    cc, eeg = js("bbbd_corrca.json"), js("bbbd_eegnet.json")
    # the CorrCA attention figures, like all attention figures, use the attentive reference
    ccd = mon["corrca"]
    ccb = {"mean_ba": ccd["isc_loso_ba"], "ci95": ccd["ba_ci95"], "n": ccd["n"]}
    n += [("CcRho", f2(cc["memory"]["rho_subject"])), ("CcP", pv(cc["memory"]["p_subject"])),
          ("CcBa", f2(ccb["mean_ba"])), ("CcBaLo", f2(ccb["ci95"][0])), ("CcBaHi", f2(ccb["ci95"][1])),
          ("CcGamma", f"{cc['gamma']:.1f}".replace("0.", ".")), ("CcK", str(cc["n_components"])),
          # share of the full-cap benchmark retained at the ear: above-chance accuracy, and rho
          ("RetainAtt", pct((a2["isc_loso_ba"] - 0.5) / (ccb["mean_ba"] - 0.5))),
          ("RetainRho", pct(m2["rho_subject"] / cc["memory"]["rho_subject"])),
          ("EegLoso", f2(eeg["loso"]["mean_ba"])), ("EegLosoLo", f2(eeg["loso"]["ci95"][0])),
          ("EegLosoHi", f2(eeg["loso"]["ci95"][1])), ("EegPool", f2(eeg["pooled"]["mean_ba"])),
          ("EegStop", f"{eeg['loso']['median_stopping_epoch']:.0f}")]
    # every test reported in the paper forms one family for Holm's correction
    family = [m1["p_subject"], m2["p_subject"], mon["full64_average"]["quiz_p"], cc["memory"]["p_subject"],
              mon["one_ear"]["diff_wilcoxon_p"], a2["diff_wilcoxon_p"],
              mon["full64_average"]["diff_wilcoxon_p"], ccd["diff_wilcoxon_p"],
              mon["two_ear_repeat_mannwhitney_p"]]
    holm = multipletests(family, method="holm")[1]
    n += [("HolmN", str(len(family))), ("HolmMax", pv(max(holm)))]
    tc = pd.read_csv(R / "bbbd_isc_timecourse_attref.csv")
    w = tc.pivot_table(index=["experiment", "video", "t_mid_s"], columns="session", values="isc_mean").dropna()
    above = (w["ses-01"] > w["ses-02"]).groupby(level=[0, 1]).mean()
    # descriptive: the share of windows per video, each video weighted equally; windows overlap
    n += [("TcShare", pct(above.mean())), ("TcVideos", str(len(above))),
          ("TcMin", pct(above.min())), ("TcMax", pct(above.max()))]
    # heterogeneity of the two-ear quiz association across experiments: Cochran's Q on Fisher z,
    # with the Bonett-Wright variance 1.06 / (n - 3) for Spearman's rho
    nper = full["memory"]["ear2"]["per_experiment"]
    z = np.array([np.arctanh(m2["per_experiment"][e]) for e in ("2", "3", "4", "5")])
    wz = np.array([(nper[e]["n"] - 3) / 1.06 for e in ("2", "3", "4", "5")])
    q = float(np.sum(wz * (z - np.sum(wz * z) / wz.sum()) ** 2))
    n += [("HetQ", f"{q:.1f}"), ("HetP", f3(chi2.sf(q, 3)))]
    n += [(f"Ver{k}", version(p)) for k, p in (("Mne", "mne"), ("Sklearn", "scikit-learn"), ("Scipy", "scipy"),
                                                ("Numpy", "numpy"), ("Pandas", "pandas"))]
    OUT.mkdir(exist_ok=True)
    (OUT / "numbers.tex").write_text("".join(f"\\newcommand{{\\n{k}}}{{{v}}}\n" for k, v in n), encoding="utf-8")
    (OUT / "tables").mkdir(exist_ok=True)

    # participants and recordings actually analysed, counted from the ISC table itself
    isc = pd.read_csv(R / "bbbd_isc_bipolar.csv").query("montage == 'crosshead_T7T8'")
    design = {2: ("attentive", "distracted (counting)", "after attentive viewing"),
              3: ("attentive", "distracted (counting)", "after each attentive video"),
              4: ("attentive, videos 4--6", "attentive, videos 1--3", "after session 2"),
              5: ("attentive", "repeat, attentive, incentive", "after session 2")}
    lines = []
    for e, (s1, s2, q) in design.items():
        d = isc[isc.experiment == e]
        lines.append(f"{e} & {d.subject.nunique()} & {d.video.nunique()} & {len(d)} & {s1} & {s2} & {q} \\\\")
    head = ["\\begin{tabular}{cccclll}", "\\toprule",
            "Exp. & Participants & Videos & Recordings & Session 1 & Session 2 & Quiz \\\\", "\\midrule"]
    (OUT / "tables" / "participants.tex").write_text(
        "\n".join(head + lines + ["\\bottomrule", "\\end{tabular}"]) + "\n", encoding="utf-8")

    # quiz association per experiment, for every derivation reported
    # the 64-channel average uses the average reference, as for attention (exp46)
    f64 = mon["full64_average"]
    mems = [m1, m2, {"rho_subject": f64["quiz_rho"], "p_subject": f64["quiz_p"],
                     "per_experiment": f64["quiz_rho_per_experiment"]}, cc["memory"]]
    nper = full["memory"]["ear2"]["per_experiment"]
    lines = [f"Experiment {e} & {nper[e]['n']} & " + " & ".join(f2(m["per_experiment"][e]) for m in mems) + " \\\\"
             for e in ("2", "3", "4", "5")]
    lines += ["\\midrule", f"All, centred & {m1['n_subjects']} & " + " & ".join(f2(m["rho_subject"]) for m in mems) + " \\\\",
              "$p$ & & " + " & ".join(f"${pv(m['p_subject'])}$" for m in mems) + " \\\\"]
    head = ["\\begin{tabular}{lccccc}", "\\toprule",
            " & & & & \\multicolumn{2}{c}{64 channels} \\\\", "\\cmidrule(lr){5-6}",
            " & Participants & One ear & Two ears & average & CorrCA \\\\", "\\midrule"]
    (OUT / "tables" / "quiz_per_experiment.tex").write_text(
        "\n".join(head + lines + ["\\bottomrule", "\\end{tabular}"]) + "\n", encoding="utf-8")

    def ci(v):
        return f"{f2(v['mean_ba'])} [{f2(v['ci95'][0])}, {f2(v['ci95'][1])}]"

    rows_att = [("Two ears, T7$-$T8", a2, two["decoder_attention"], eeg),
                ("One ear, T7$-$TP7, T8$-$TP8", mon["one_ear"], one["decoder_attention"], None),
                ("64 channels, average", mon["full64_average"], full["attention_decoding"]["full64"], None),
                ("64 channels, CorrCA", ccd, None, None)]
    lines = []
    for name, a, dec, nn in rows_att:
        cls = {"mean_ba": a["isc_loso_ba"], "ci95": a["ba_ci95"]}
        cells = [f"{f3(a['attention_diff'])} [{f3(a['diff_ci95'][0])}, {f3(a['diff_ci95'][1])}]", pct(a["share_positive"]),
                 ci(cls), ci(dec["loso"]) if dec else "--", ci(dec["pooled"]) if dec else "--",
                 ci(nn["loso"]) if nn else "--", ci(nn["pooled"]) if nn else "--"]
        lines.append(f"{name} & " + " & ".join(cells) + " \\\\")
    head = ["\\begin{tabular}{lccccccc}", "\\toprule",
            " & \\multicolumn{2}{c}{ISC difference} & ISC & \\multicolumn{2}{c}{Boosted trees} & \\multicolumn{2}{c}{EEGNet} \\\\",
            "\\cmidrule(lr){2-3}\\cmidrule(lr){4-4}\\cmidrule(lr){5-6}\\cmidrule(lr){7-8}",
            "Derivation & mean [CI] & \\% $>0$ & new viewers & new viewers & pooled CV & new viewers & pooled CV \\\\",
            "\\midrule"]
    (OUT / "tables" / "attention.tex").write_text(
        "\n".join(head + lines + ["\\bottomrule", "\\end{tabular}"]) + "\n", encoding="utf-8")

    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
    (OUT / "figures").mkdir(exist_ok=True)

    # attention is claimed only for the two-ear derivation, where it exceeds the repeat-viewing effect
    fig, ax = plt.subplots(figsize=(3.6, 2.7))
    dec64 = full["attention_decoding"]["full64"]
    groups = [("two ears (T7−T8)", [({"mean_ba": a2["isc_loso_ba"], "ci95": a2["ba_ci95"]}, ISC_C), (two["decoder_attention"]["loso"], DEC_C),
                                    (eeg["loso"], EEG_C), (two["decoder_attention"]["pooled"], POOL_C)]),
              ("64-channel cap", [(ccb, ISC_C), (dec64["loso"], DEC_C), (None, EEG_C), (dec64["pooled"], POOL_C)])]
    names = ["ISC, new viewers (64 ch: CorrCA)", "boosted trees, new viewers", "EEGNet, new viewers",
             "boosted trees, pooled CV"]
    for gi, (label, bars) in enumerate(groups):
        for bi, (v, c) in enumerate(bars):
            if v is None:
                continue
            x = gi + (bi - 1.5) * 0.2
            ax.bar(x, v["mean_ba"] - 0.5, 0.17, bottom=0.5, color=c, label=names[bi] if gi == 0 else None)
            ax.errorbar(x, v["mean_ba"], yerr=[[v["mean_ba"] - v["ci95"][0]], [v["ci95"][1] - v["mean_ba"]]],
                        color=INK, lw=0.8, capsize=2)
    ax.axhline(0.5, color=INK, lw=0.6, ls=":")
    ax.set_xticks([0, 1], [g[0] for g in groups])
    ax.set_ylim(0.45, 1.12)
    ax.set_yticks([0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    ax.set_ylabel("balanced accuracy")
    ax.legend(frameon=False, fontsize=6.2, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.03),
              handlelength=1, columnspacing=0.8)
    fig.tight_layout()
    fig.savefig(OUT / "figures" / "fig1_attention.pdf")

    fig, axes = plt.subplots(1, 2, figsize=(5.2, 2.2), sharey=True)
    ks = [1, 2, 5, 10, 20]
    for ax, xs, res in ((axes[0], ks, [ref["reference_size"][str(k)] for k in ks]),
                        (axes[1], [30, 60, 120], [ref["window"][w] for w in ("30", "60", "120")])):
        ax.fill_between(xs, [r["ci95"][0] for r in res], [r["ci95"][1] for r in res], color=ISC_C, alpha=0.15, lw=0)
        ax.plot(xs, [r["mean_ba"] for r in res], marker="o", ms=3, lw=1.5, color=ISC_C)
    axes[0].set_xscale("log")
    axes[0].set_xticks(ks, [str(k) for k in ks])
    axes[0].minorticks_off()
    axes[0].set_xlabel("attentive viewers in the reference")
    axes[0].set_ylabel("balanced accuracy, new viewers")
    axes[1].set_xticks([30, 60, 120])
    axes[1].set_xlabel("viewing window (s)")
    for ax in axes:
        ax.axhline(0.5, color=INK, lw=0.6, ls=":")
    fig.tight_layout()
    fig.savefig(OUT / "figures" / "fig2_practical.pdf")

    s = subject_points("crosshead_T7T8")
    fig, ax = plt.subplots(figsize=(3.0, 2.5))
    ax.scatter(s.isc_c, 100 * s.acc_c, s=9, color=ISC_C, alpha=0.75, linewidths=0)
    b = np.polyfit(s.isc_c, 100 * s.acc_c, 1)
    xs = np.linspace(s.isc_c.min(), s.isc_c.max(), 10)
    ax.plot(xs, np.polyval(b, xs), color=INK, lw=1)
    ax.set_xlabel("ISC, two-ear derivation\n(relative to others on the same video)")
    ax.set_ylabel("quiz accuracy relative to\nothers on the same video (points)")
    ax.text(0.03, 0.95, f"ρ = {spearmanr(s.isc_c, s.acc_c).statistic:.2f}, n = {len(s)}", transform=ax.transAxes, va="top", color=INK)
    fig.tight_layout()
    fig.savefig(OUT / "figures" / "fig3_quiz.pdf")

    # every video of Experiments 2 and 3, so no example is chosen
    vids = list(tc.groupby(["experiment", "video"]).groups)
    fig, axes = plt.subplots(3, 4, figsize=(7.0, 4.6), sharey=True)
    for ax, (e, v) in zip(axes.flat, vids):
        for ses, c, lab in (("ses-01", ISC_C, "attentive"), ("ses-02", DIS_C, "distracted")):
            d = tc[(tc.experiment == e) & (tc.video == v) & (tc.session == ses)]
            ax.fill_between(d.t_mid_s, d.isc_mean - d.isc_sem, d.isc_mean + d.isc_sem, color=c, alpha=0.2, lw=0)
            ax.plot(d.t_mid_s, d.isc_mean, color=c, lw=1, label=lab)
        ax.set_title(f"Exp. {e}, video {int(v[-2:])}", fontsize=7, color=INK)
        ax.axhline(0, color=INK, lw=0.5, ls=":")
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(3, integer=True))
    for ax in axes.flat[len(vids):]:
        ax.axis("off")
    axes.flat[len(vids) - 1].legend(frameon=False, fontsize=7, loc="upper left", bbox_to_anchor=(1.15, 1))
    for ax in axes[:, 0]:
        ax.set_ylabel("ISC, two ears")
    for ax in axes[-1]:
        ax.set_xlabel("time in video (s)")
    fig.tight_layout()
    fig.savefig(OUT / "figures" / "fig4_timecourse.pdf")


if __name__ == "__main__":
    main()
