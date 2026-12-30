"""Numbers and figures for the BBBD earable paper (paper/bbbd), generated from results files.

    python experiments/exp42_bbbd_paper.py
"""

import json
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2, wilcoxon
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parent.parent
R, OUT = ROOT / "results", ROOT / "paper" / "bbbd"
sys.path.insert(0, str(ROOT / "experiments"))
from bbbd_figures import draw  # noqa: E402
from bbbd_statistics import write as write_tests  # noqa: E402
from exp39_bbbd_full import TESTED, boot, quiz  # noqa: E402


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
    pre, pren = js("bbbd_preprocessing.json"), js("bbbd_preprocessing_nested.json")
    # without EOG regression, averaged over the same 100 draws as the accuracy it is compared with (exp64)
    eo = pre["eeg_only"]
    ne = {**ref["no_eog"], "isc_loso_ba": eo["same_recordings"]["ba"], "ba_ci95": eo["same_recordings"]["ci95"]}
    mon = {**mon, "one_ear": {**mon["one_ear"], **fw["one_ear"]},
           "full64_average": {**mon["full64_average"], **fw["full64_average"]},
           "corrca": {**mon["corrca"], **fw["corrca"]}}
    ref = {**ref, "unlabelled_reference": fw["unlabelled_reference"], "reference_size": fw["reference_size"],
           "window": fw["window"], "condition_reference_ba": fw["condition_reference"]["isc_loso_ba"]}
    n = [("NSubjMem", str(m1["n_subjects"])), ("NSubjAtt", str(a2["n_attention"])),
         ("NFiles", str(sum(d["with_eog"] - len(pre["spectra"][e]["flat_recordings"]) for e, d in pre["flow"].items()))),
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
         ("SvCutoff", f"{js('seed_vig_channel_reduction_summary.json')['perclos_cutoff']:.1f}"), ("NSubjAll", str(sum(part[f"exp{e}"]["eeg"] for e in (2, 3, 4, 5)))),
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
         ("RepRatio", f"{a2['ratio']:.1f}"), ("RepOneP", pv(one["repeat_viewing"]["excess_p_mannwhitney"])),
         ("SvPooled", f2(sv["pooled_vs_auto"]["new_mean"])), ("SvLoso", f2(sv["loso_vs_auto"]["new_mean"])),
         ("SvEarSix", f2(red["ear_6"]["mean_balanced_accuracy"])), ("SvEarTwo", f2(red["ear_2"]["mean_balanced_accuracy"])),
         ("SvFull", f2(red["17_full"]["mean_balanced_accuracy"])),
         ("SvEarDiff", f3(ear["ear6_minus_full"]["mean"])), ("SvEarDiffLo", f3(ear["ear6_minus_full"]["ci95"][0])),
         ("SvEarDiffHi", f3(ear["ear6_minus_full"]["ci95"][1])),
         ("StewLohiPooled", f2(stew["lohi"]["pooled"]["balanced_accuracy"])), ("StewLohiLoso", f2(stew["lohi"]["loso"]["balanced_accuracy"])),
         ("StewRatingPooled", f2(stew["rating"]["pooled"]["balanced_accuracy"])),
         ("StewRatingLoso", f2(stew["rating"]["loso"]["balanced_accuracy"])), ("StewRatingChance", f2(stew["rating"]["balanced_accuracy_chance"])),
         ("StewPrev", f2(stew["rating"]["majority_class_prevalence"])), ("StewRaw", f2(stew["rating"]["loso"]["accuracy"])),
         ("StewRatingLo", f2(stew["rating"]["loso_balanced_accuracy_ci"][1])), ("StewRatingHi", f2(stew["rating"]["loso_balanced_accuracy_ci"][2])),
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
    # paired comparison of two-ear ISC with each trained decoder on the same new viewers
    isc_ps = pd.Series(om["two_ear_averaged"]["per_subject"])
    for key, dec in (("Tree", two["decoder_attention"]["loso"]), ("Eeg", eeg["loso"])):
        dd = (isc_ps - pd.Series(dec["per_subject"])).dropna()
        p_cmp = float(wilcoxon(dd).pvalue)
        family.append(p_cmp)
        lo, hi = boot(dd)
        n += [(f"Cmp{key}Diff", f2(dd.mean())), (f"Cmp{key}Lo", f2(lo)), (f"Cmp{key}Hi", f2(hi)),
              (f"Cmp{key}P", pv(p_cmp)), (f"Cmp{key}Share", pct((dd > 0).mean())), (f"Cmp{key}N", str(len(dd)))]
    holm = multipletests(family, method="holm")[1]
    n += [("HolmN", str(len(family))), ("HolmMax", pv(max(holm)))]
    for k, i in (("MemOne", 0), ("MemTwo", 1), ("AttTwo", 5), ("RepExcess", 8), ("CmpTree", 9), ("CmpEeg", 10)):
        n.append((f"{k}Holm", pv(holm[i])))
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
    # external ear-EEG datasets, controls and tuned decoders (exp50 to exp56), docs/bbbd_upgrade_plan.md
    sa, ce, co, ey = js("ear_saad.json"), js("ceegrid.json"), js("bbbd_controls.json"), js("bbbd_eyes.json")
    tr, te, ll, ed = js("bbbd_tuned_riemann.json"), js("bbbd_tuned_eegnet.json"), js("live_lectures.json"), js("edugage.json")

    def with_ci(key, v, c, f=f2):
        return [(key, f(v)), (f"{key}Lo", f(c[0])), (f"{key}Hi", f(c[1]))]

    for k, d in (("In", sa["in-ear"]), ("Ar", sa["around-ear"]), ("Sc", sa["scalp T7-T8"])):
        n += with_ci(f"Saad{k}", d["matching_accuracy"], d["ci95"]) + [(f"Saad{k}P", pv(d["p_permutation"])), (f"Saad{k}Isc", f3(d["isc"])),
                                                                     (f"Saad{k}IscP", pv(d["isc_p_shift"]))]
    rep = co["repetition"]
    n += with_ci("SaadInR", sa["in-ear"]["r_with_scalp"]["mean"], sa["in-ear"]["r_with_scalp"]["ci95"])
    n += with_ci("SaadArR", sa["around-ear"]["r_with_scalp"]["mean"], sa["around-ear"]["r_with_scalp"]["ci95"])
    n += with_ci("CeBa", ce["ba"], ce["ci95"]) + [("CeP", pv(ce["p_permutation"])), ("CeShift", f2(ce["shifted_reference"]["mean"])), ("CeN", str(ce["n"]))]
    n += [("SaadN", str(sa["n_participants"])), ("SaadChance", f2(sa["chance"]))]
    n += with_ci("NewVid", co["new_participant_and_video"]["ba"], co["new_participant_and_video"]["ci95"])
    n += [("RepFirst", pct(rep["called_distracted_first"])), ("RepSecond", pct(rep["called_distracted_second"])),
          ("RepBa", f2(rep["ba_first_vs_second"])), ("RepClsP", pv(rep["p"]))]
    for k in ("eyes", "ear", "both"):
        n += with_ci(f"Gaze{k.title()}", ey[k]["ba"], ey[k]["ci95"])
    n += with_ci("GazeAdd", ey["both_minus_eyes"]["mean"], ey["both_minus_eyes"]["ci95"], f3)
    n += with_ci("GazeDiff", ey["eyes_minus_ear"]["mean"], ey["eyes_minus_ear"]["ci95"])
    n += [("GazeAddP", pv(ey["both_minus_eyes"]["p"])), ("GazeN", str(ey["n"])), ("GazeRec", str(ey["n_recordings"]))]
    for k, d in (("Rie", tr), ("Net", te)):
        # against the draw-averaged ISC accuracy, as for the untuned decoders
        dd = (isc_ps - pd.Series(d["per_subject"])).dropna()
        n += with_ci(f"Tun{k}", d["ba"], d["ci95"]) + with_ci(f"Tun{k}Diff", dd.mean(), boot(dd)) + [(f"Tun{k}P", pv(float(wilcoxon(dd).pvalue)))]
    lw = ll["attentive_minus_wandering"]
    n += [("LecIsc", f3(ll["isc"]["minus_shifted"])), ("LecIscP", pv(ll["isc"]["p"])), ("LecN", str(lw["n"])), ("LecP", pv(lw["p"]))]
    n += with_ci("LecDiff", lw["mean"], lw["ci95"], f3)
    n += [("EduN", str(ed["n"])), ("EduIscP", pv(ed["isc_minus_shifted"]["p"]))]
    # the three primary tests of the external analyses are corrected as their own family
    ext = multipletests([sa["in-ear"]["p_permutation"], ce["p_permutation"], ey["both_minus_eyes"]["p"]], method="holm")[1]
    n += [("SaadHolm", f3(ext[0])), ("CeHolm", f3(ext[1])), ("GazeHolm", f3(ext[2]))]
    # follow-up analyses, section 6 of the plan (exp57 to exp59), with their own Holm family
    fu, dl, ti = js("bbbd_followup.json"), js("edugage_delay.json"), js("bbbd_tuned_isc.json")
    om2, c3, ni = fu["order_matched"], fu["ceegrid_three_blocks"], fu["non_inferiority"]
    n += with_ci("OrdBa", om2["ba"], om2["ci95"]) + with_ci("CeThree", c3["ba"], c3["ci95"])
    n += [("CeThreeShift", f2(c3["shifted_reference"]))]
    for k, d in (("Rie", ni["riemann"]), ("Cc", ni["corrca"])):
        n += with_ci(f"Ni{k}", d["difference"], d["ci95"]) + [(f"Ni{k}Margin", f2(d["margin"])), (f"Ni{k}P", pv(d["p_one_sided"]))]
    n += with_ci("TiBa", ti["tuned"]["ba"], ti["tuned"]["ci95"]) + [("TiSingle", f2(ti["single"]["ba"])), ("TiConfigs", str(ti["n_configurations"]))]
    n += with_ci("TiDiff", ti["tuned_minus_single"]["mean"], ti["tuned_minus_single"]["ci95"], f3)
    raw = [om2["p_permutation"], c3["p_permutation"], ni["riemann"]["p_one_sided"], dl["isc_minus_shifted"]["p"], ti["tuned_minus_single"]["p"]]
    for k, p0, p1 in zip(("Ord", "CeThree", "NiRie", "EduLag", "Ti"), raw, multipletests(raw, method="holm")[1]):
        n += [(f"{k}RawP", pv(p0)), (f"{k}Holm", pv(p1))]
    for k, d in (("EduRho", ed["rho_with_rating"]), ("EduLagRho", dl["rho_with_rating"])):
        n += [(k, f2(d["mean"])), (f"{k}P", pv(d["p"]))]
    # third round, section 7 of the plan (exp61): exploratory, no correction
    rv = js("bbbd_revision.json")
    # one bootstrap interval per difference in the paper: those of exp57 where it already computed them
    for k in ("riemann", "corrca"):
        rv["paired"][k]["ci95"] = ni[k]["ci95"]
    for k, d in rv["paired"].items():
        n += with_ci(f"Pd{k.title().replace('_', '')}", d["mean"], d["ci95"]) + [(f"Pd{k.title().replace('_', '')}P", pv(d["p"]))]
    st, letters = rv["ds004015"], {"jaeger2020": "A", "holtze2021": "B", "all": "All"}
    for s_, c in st["listeners"].items():
        n += [(f"St{letters[s_]}N", str(c["left"] + c["right"])), (f"St{letters[s_]}Left", str(c["left"])), (f"St{letters[s_]}Right", str(c["right"]))]
    lines = []
    for m, mk in (("10", "Ten"), ("30", "Thirty")):
        for src, sk, lab in (("all", "Any", "all other listeners"), ("other", "Other", "other study only"), ("same", "Same", "own study only")):
            d = st[f"{m}_min_references_{src}"]
            for g, gk in letters.items():
                n += with_ci(f"St{mk}{sk}{gk}", d[g]["ba"], d[g]["ci95"]) + [(f"St{mk}{sk}{gk}P", pv(d[g]["p_permutation"]))]
            lines.append(f"{m} min & {lab} & " + " & ".join(
                f"{f2(d[g]['ba'])} [{f2(d[g]['ci95'][0])}, {f2(d[g]['ci95'][1])}] & ${pv(d[g]['p_permutation'])}$" for g in ("all", "jaeger2020", "holtze2021")) + " \\\\")
    by_study = lines
    # fourth round, section 8 of the plan (exp62): choice of signal inside the folds, no beamforming references
    se, om3 = js("bbbd_selection.json"), js("bbbd_omnidirectional.json")
    n += with_ci("Nest", se["inner_accuracy"]["ba"], se["inner_accuracy"]["ci95"])
    n += [("NestTwo", str(se["inner_accuracy"]["chosen"]["two ears, T7-T8"])), ("NestExcess", f2(se["excess_over_repetition"]["ba"])),
          ("NestExcessTwo", str(se["excess_over_repetition"]["chosen"]["two ears, T7-T8"])),
          ("SelP", pv(se["distraction_over_repetition"]["p_adjusted_for_selection"])),
          ("OneFrontBa", f2(se["fixed"]["one ear, FT7-TP7 and FT8-TP8"]["ba"]))]
    # fifth round, section 9 of the plan (exp63): permutation test that repeats the choice of signal
    ne, cb = (js("bbbd_nested_permutation.json")[k] for k in ("nested", "cluster_bootstrap"))
    n += [("NestClusterLo", f2(cb["nested_ci95"][0])), ("NestClusterHi", f2(cb["nested_ci95"][1])),
          ("NestBootShare", pct(cb["two_ears_chosen_share"])), ("NestBootAll", pct(cb["two_ears_chosen_for_all"]))]
    n += [("NestPermP", pv(ne["p_permutation"])), ("NestNullHi", f2(ne["null_95"])), ("NestNullMax", f2(ne["null_max"]))]
    for s_, k in (("one ear, T7-TP7 and T8-TP8", "One"), ("one ear, FT7-TP7 and FT8-TP8", "OneFront")):
        n += [(f"{k}DropDis", f3(se["distraction_over_repetition"]["drop_distraction"][s_])), (f"{k}DropRep", f3(se["distraction_over_repetition"]["drop_repetition"][s_]))]
    for src, k in (("all", "Any"), ("other", "Other"), ("same", "Same")):
        n += with_ci(f"Omni{k}", om3[src]["ba"], om3[src]["ci95"]) + [(f"Omni{k}P", pv(om3[src]["p_permutation"]))]
    # seventh round, section 11 of the plan (exp64): preprocessing, EEG only, wider choice, shared videos
    err, sh, wide = pre["raw_error"], pre["shared_videos"], pren["five candidates"]
    n += [("RawN", str(err["n_recordings"])), ("RawErr", pct(1 - err["accuracy"])), ("RawErrAtt", pct(1 - err["attentive_correct"])), ("RawErrDis", pct(1 - err["distracted_correct"]))]
    n += [("FlowNoEog", str(sum(d["recordings"] - d["with_eog"] for d in pre["flow"].values()))), ("EegOnlyN", str(eo["all_recordings"]["n"])), ("EegOnlyRec", str(eo["all_recordings"]["recordings"]))]
    n += with_ci("EegOnlyBa", eo["all_recordings"]["ba"], eo["all_recordings"]["ci95"]) + with_ci("EogDiff", eo["with_minus_without"]["mean"], eo["with_minus_without"]["ci95"], f3)
    n += [("NPermSens", str(pren["n_perm"])), ("EogDiffP", pv(eo["with_minus_without"]["p"])), ("WideTwo", str(wide["chosen"]["two ears, T7-T8"])), ("WideBa", f2(wide["ba"])), ("WideP", pv(wide["p_permutation"]))]
    n += [("WideBaLo", f2(wide["ci95"][0])), ("WideBaHi", f2(wide["ci95"][1])), ("EegOnlyTwo", str(pren["EEG only, all recordings"]["chosen"]["two ears, T7-T8"])),
          ("EegOnlyNest", f2(pren["EEG only, all recordings"]["ba"])), ("EegOnlyNestP", pv(pren["EEG only, all recordings"]["p_permutation"])),
          *[(f"EegOnlySub{k}", f2(v)) for k, v in zip("AB", eo["participants_without_any_eog"].values(), strict=True)]]
    acc = [d["accuracy"]["ba"] for d in pre["pipelines"].values()]
    n += [("PipeBaMin", f3(min(acc))), ("PipeBaMax", f3(max(acc)))]
    for k, d in (("Two", "two_ear_16"), ("Worst", "worst_channel_16")):
        n.append((f"Line{k}", f"{100 * max(pre['spectra'][e][d]['share_above_3db'] for e in '45'):.0f}"))
    n += with_ci("ShDropDis", sh["drop_distraction"], sh["drop_distraction_ci95"], f3) + with_ci("ShDropRep", sh["drop_repeat"], sh["drop_repeat_ci95"], f3)
    n += with_ci("ShExcess", sh["excess_equal_video_weight"]["mean"], sh["excess_equal_video_weight"]["ci95"], f3) + with_ci("ShOrd", sh["order_matched"]["ba"], sh["order_matched"]["ci95"])
    n += [("ShRatio", f"{sh['ratio']:.1f}"), ("ShP", pv(sh["p"])), ("ShOrdP", pv(sh["order_matched"]["p_permutation"])), ("ShNDis", str(sh["n"][0])), ("ShNAtt", str(sh["n"][1])),
          ("ShOrdNDis", str(sh["order_matched"]["n_distracted"])), ("ShOrdNAtt", str(sh["order_matched"]["n_attentive"]))]
    # eighth round, section 12 of the plan (exp65): all ear signals, participants in two experiments, muscle, bands, influence
    ro = js("bbbd_robustness.json")
    sl, tw, mu, inf = ro["selection"], ro["two_experiments"], ro["muscle"], ro["influence"]
    # the p corrected for the choice among five signals takes the place of the raw one in the main family
    n += [("SelFiveP", pv(sl["p_adjusted_five"])), ("SelSixP", pv(sl["p_adjusted_six"])), ("SelJoint", pv(multipletests([sl["p_adjusted_five"] if i == 8 else p for i, p in enumerate(family)], method="holm")[1][8]))]
    free = tw["without_penalty"]
    for k, d in (("Own", tw["own_experiment_only"]), ("OwnA", tw["own_experiment_by_experiment"]["2"]), ("OwnB", tw["own_experiment_by_experiment"]["3"]), ("OwnNest", tw["nested_own_experiment"]),
                 ("Rem", tw["matched_participants_removed"]), ("FreeAll", free["all"]), ("FreeOwn", free["own_experiment_only"]), ("FreeRem", free["matched_participants_removed"])):
        n += with_ci(k, d["ba"], d["ci95"])
    n += [("OwnNestTwo", str(tw["nested_own_experiment"]["chosen_two_ears"])), ("OvPairs", str(tw["pairs"])), ("OvSame", str(tw["strongest"][0]["identical"])), ("OvTotal", str(js("bbbd_overlap.json")["2-3"]["pairs"])),
          ("OvMedian", f"{tw['matched_participants_removed']['median_removed']:.0f}"), ("OvMax", str(tw["matched_participants_removed"]["max_removed"]))]
    amp, high = mu["measures"]["amplitude"], mu["measures"]["high"]
    n += [("AmpLess", pct(1 - amp["ratio"])), ("AmpP", pv(amp["p"])), ("HighP", pv(high["p"])), ("AmpRho", f2(amp["rho_with_fall"])), ("HighRho", f2(high["rho_with_fall"])), ("HighRhoP", pv(high["rho_p"]))]
    n += with_ci("AmpAlone", amp["accuracy_alone"]["ba"], amp["accuracy_alone"]["ci95"]) + with_ci("HighAlone", high["accuracy_alone"]["ba"], high["accuracy_alone"]["ci95"])
    for k, d in (("ExA", mu["excluded"]["three_robust_sd"]), ("ExB", mu["excluded"]["highest_tenth"])):
        n += with_ci(k, d["accuracy"]["ba"], d["accuracy"]["ci95"]) + [(f"{k}Rec", str(d["recordings_out"])), (f"{k}Att", str(d["attentive_out"])), (f"{k}Dis", str(d["distracted_out"])), (f"{k}N", str(d["accuracy"]["n"]))]
    for k, d in zip(("Low", "Mid", "High"), ro["bands"].values(), strict=True):
        n += with_ci(f"Band{k}", d["accuracy_without_penalty"]["ba"], d["accuracy_without_penalty"]["ci95"]) + with_ci(f"Band{k}Fall", d["fall"], d["fall_ci95"], f3) + [(f"Band{k}Pen", f2(d["accuracy"]["ba"]))]
    n += [("InfPartLo", f2(inf["participant_left_out"][0])), ("InfPartHi", f2(inf["participant_left_out"][1])), ("InfVidLo", f2(inf["video_left_out"][0])), ("InfVidHi", f2(inf["video_left_out"][1])),
          ("InfVideoMin", f2(min(inf["per_video"].values()))), ("InfVideoMax", f2(max(inf["per_video"].values()))), ("InfTop", f2(inf["without_best_five"])), ("InfAbove", pct(inf["share_above_half"])), ("InfBelow", pct(inf["share_below_half"]))]
    # ninth round, section 13 of the plan (exp66): weights, scale and penalty of the threshold
    th = js("bbbd_threshold.json")
    both_, own_, om_, kinds = th["both_experiments"], th["own_experiment"], th["order_matched"], {"default": "Def", "weighted": "Wei", "scaled": "Sca", "weighted and scaled": "Ws"}
    # one bootstrap interval per accuracy in the paper: those of the analyses where it was first computed
    for d, known in ((both_, {"ba": a2["isc_loso_ba"], "ci95": a2["ba_ci95"]}), (own_, tw["own_experiment_only"])):
        assert abs(d["default"]["ba"] - known["ba"]) < 1e-4  # exp66 solves to convergence, scikit-learn stops a little earlier
        d["default"]["ci95"] = d["raw C=1"]["ci95"] = known["ci95"]
    th["nested"]["three"]["default"]["ci95"] = se["inner_accuracy"]["ci95"]
    for v, k in list(kinds.items())[1:]:
        n += with_ci(f"Th{k}", both_[v]["ba"], both_[v]["ci95"]) + with_ci(f"Th{k}Own", own_[v]["ba"], own_[v]["ci95"]) + [(f"Th{k}Rec", pct(both_[v]["recordings_changed"])), (f"Th{k}People", str(both_[v]["participants_changed_over_5_points"]))]
        n += with_ci(f"Th{k}Change", both_[v]["change"], both_[v]["change_ci95"], f3) + with_ci(f"Th{k}Nest", th["nested"]["three"][v]["ba"], th["nested"]["three"][v]["ci95"])
    n += [("ThRecMin", str(th["recordings_per_participant_and_condition"][0])), ("ThRecMax", str(th["recordings_per_participant_and_condition"][1])),
          ("ThNestTwo", str(min(d["chosen"]["two ears, T7-T8"] for q in th["nested"].values() for d in q.values()))), ("ThSmall", f2(both_["raw C=0.01"]["ba"])), ("ThInner", f2(both_["raw C chosen"]["ba"])), ("ThInnerOwn", f2(own_["raw C chosen"]["ba"]))]
    grid_hi = [d[f"{s} C={c}"]["ba"] for d in (both_, own_) for s, cs in (("raw", (10, 100, 1000)), ("scaled", (0.01, 0.1, 1, 10, 100, 1000))) for c in cs]
    n += [("ThGridLo", f2(min(grid_hi))), ("ThGridHi", f2(max(grid_hi)))]
    for s, k in (("one ear, T7-TP7 and T8-TP8", "One"), ("one ear, FT7-TP7 and FT8-TP8", "Front"), ("T7 and T8 averaged", "Mean"), ("six channels averaged", "Six"), ("64 channels averaged", "Full"), ("CorrCA", "Cc")):
        n += [(f"ThSig{k}", f2(th["signals"][s]["scaled"]["ba"])), (f"ThSig{k}Def", f2(th["signals"][s]["default"]["ba"]))]
    for v, k in (("default", "ThFullDef"), ("scaled", "ThFull")):
        n += with_ci(k, th["two_ears_minus_64_channels"][v]["mean"], th["two_ears_minus_64_channels"][v]["ci95"], f3)
    # Holm over the four order-matched tests, one per variant, and the other four tests of the follow-up family
    four = [om2["p_permutation"], *(om_["all_videos"][v]["p_permutation"] for v in list(kinds)[1:])]
    low, joint_four = min(four), multipletests(four + raw[1:], method="holm")[1][:4]
    n += [("ThOrdLo", f2(min(d["ba"] for d in om_["all_videos"].values()))), ("ThOrdHi", f2(max(d["ba"] for d in om_["all_videos"].values()))), ("ThOrdP", pv(low)), ("ThOrdHolm", pv(min(joint_four))), ("ThOrdHolmHi", pv(max(joint_four))), *((f"ThOrdHolm{k}", pv(p)) for k, p in zip(kinds.values(), joint_four, strict=True)),
          ("ThShLo", f2(min(d["ba"] for d in om_["shared_videos"].values()))), ("ThShHi", f2(max(d["ba"] for d in om_["shared_videos"].values())))]
    n += [(f"Ver{k}", version(p)) for k, p in (("Mne", "mne"), ("Sklearn", "scikit-learn"), ("Scipy", "scipy"),
                                                ("Numpy", "numpy"), ("Pandas", "pandas"))]
    OUT.mkdir(exist_ok=True)
    (OUT / "numbers.tex").write_text("".join(f"\\newcommand{{\\n{k}}}{{{v}}}\n" for k, v in n), encoding="utf-8")
    (OUT / "tables").mkdir(exist_ok=True)

    head = ["\\begin{tabular}{llcccccc}", "\\toprule",
            " & & \\multicolumn{2}{c}{All listeners} & \\multicolumn{2}{c}{Study A} & \\multicolumn{2}{c}{Study B} \\\\",
            "\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}\\cmidrule(lr){7-8}",
            "Listening & References from & accuracy & $p$ & accuracy & $p$ & accuracy & $p$ \\\\", "\\midrule"]
    (OUT / "tables" / "around_ear_by_study.tex").write_text(
        "\n".join(head + by_study + ["\\bottomrule", "\\end{tabular}"]) + "\n", encoding="utf-8")

    write_tests(js, family, pv, OUT / "tables" / "tests.tex", ROOT / "docs" / "bbbd_statistical_audit.md")

    def table(name, head, lines):
        (OUT / "tables" / f"{name}.tex").write_text("\n".join(head + lines + ["\\bottomrule", "\\end{tabular}"]) + "\n", encoding="utf-8")

    def full_ci(v, c, f=f2):
        return f"{f(v)} [{f(c[0])}, {f(c[1])}]"

    # flow of recordings from the release to the analysis
    listed = {"2": 31, "3": 29, "4": 43, "5": 48}  # rows of participants.tsv in the release
    lines = []
    for e, d in pre["flow"].items():
        flat = len(pre["spectra"][e]["flat_recordings"])
        lines.append([e, listed[e], d["participants"], d["recordings"], d["recordings"] - d["with_eog"], flat, d["with_eog"] - flat, d["participants_kept"], part[f"exp{e}"]["quiz"]])
    lines.append(["All", *np.sum([r[1:] for r in lines], axis=0)])
    table("flow", ["\\begin{tabular}{@{}lrrrrrrrr@{}}", "\\toprule", " & \\multicolumn{3}{c}{In the release} & \\multicolumn{2}{c}{Recordings left out} & \\multicolumn{3}{c}{Analysed} \\\\",
                   "\\cmidrule(lr){2-4}\\cmidrule(lr){5-6}\\cmidrule(l){7-9}", "Exp. & participants & with EEG & EEG recordings & no EOG file & flat signal & recordings & participants & with quiz \\\\", "\\midrule"],
          [("\\midrule\n" if r[0] == "All" else "") + " & ".join(map(str, r)) + " \\\\" for r in lines])

    # one column per notch-filter pipeline
    P, N = pre["pipelines"], {"A": se["inner_accuracy"], "B": pren["B and D"], "C": pren["C"], "D": pren["B and D"]}
    nested_p = {"A": ne["p_permutation"], **{k: N[k]["p_permutation"] for k in "BCD"}}
    rows = [("ISC, attentive / distracted", lambda k, d: f"{f3(d['isc_attentive'])} / {f3(d['isc_distracted'])}"), ("ISC difference", lambda k, d: full_ci(d["difference"], d["difference_ci95"], f3)),
            ("ISC fall, second attentive viewing (Exp.~5)", lambda k, d: f3(d["repeat_drop"])), ("Accuracy, two ears", lambda k, d: full_ci(d["accuracy"]["ba"], d["accuracy"]["ci95"])),
            ("Accuracy, signal chosen in the folds", lambda k, d: full_ci(N[k]["ba"], N[k]["ci95"])), ("\\quad folds that chose two ears", lambda k, d: f"{N[k]['chosen']['two ears, T7-T8']} of {a2['n_attention']}"),
            ("\\quad permutation $p$", lambda k, d: f"${pv(nested_p[k])}$"), ("Accuracy without eye-movement correction", lambda k, d: full_ci(d["accuracy_no_eog"]["ba"], d["accuracy_no_eog"]["ci95"])),
            ("Boosted trees, two ears", lambda k, d: full_ci(d["trees"]["ba"], d["trees"]["ci95"])), ("Two-ear ISC minus boosted trees", lambda k, d: full_ci(d["accuracy_minus_trees"]["mean"], d["accuracy_minus_trees"]["ci95"])),
            ("Quiz $\\rho$, local pairs ($p$)", lambda k, d: f"{f2(d['quiz_one_ear']['rho'])} ({f3(d['quiz_one_ear']['p'])})"), ("Quiz $\\rho$, two ears ($p$)", lambda k, d: f"{f2(d['quiz_two_ears']['rho'])} ({f3(d['quiz_two_ears']['p'])})")]
    table("notch", ["\\begin{tabular}{@{}lcccc@{}}", "\\toprule", " & A: 16 and 32 Hz & B: none & C: 32 Hz & D: 16 and 32 Hz \\\\", "Notch filters & in all experiments & & in all experiments & in Exp. 4 and 5 only \\\\", "\\midrule"],
          [f"{name} & " + " & ".join(f(k, P[k]) for k in "ABCD") + " \\\\" for name, f in rows])

    titles = {"task-stim01": "Why are Stars Star-Shaped", "task-stim02": "The Immune System Explained", "task-stim03": "Are We All Related"}
    table("shared_videos", ["\\begin{tabular}{@{}lcccc@{}}", "\\toprule", " & \\multicolumn{2}{c}{Second viewing with counting task} & \\multicolumn{2}{c}{Second viewing attentive (Exp.~5)} \\\\",
                            "\\cmidrule(lr){2-3}\\cmidrule(l){4-5}", "Video & participants & fall of ISC & participants & fall of ISC \\\\", "\\midrule"],
          [f"{titles[v]} (Exp.~{3 if v == 'task-stim03' else 2}) & {d['n'][0]} & {f3(d['distraction'])} & {d['n'][1]} & {f3(d['second_attentive'])} \\\\" for v, d in sh["per_video"].items()])

    table("overlap", ["\\begin{tabular}{@{}llcccc@{}}", "\\toprule", "Experiment 2 & Experiment 3 & Age difference (years) & Same field of study & Identical answers (of 18) & Missing answers \\\\", "\\midrule"],
          [f"{d['id_a'][3:]} & {d['id_b'][3:]} & {d['age_difference']} & {d['field']} & {d['identical']} & {d['missing']} \\\\" for d in tw["strongest"]])
    labels = {"amplitude": "Amplitude T7$-$T8 ($\\mu$V)", "amplitude_t7": "Amplitude T7 ($\\mu$V)", "amplitude_t8": "Amplitude T8 ($\\mu$V)", "high": "Power 30--45 Hz, T7$-$T8 ($\\mu$V$^2$)"}
    dist = lambda v: f"{v[1]:.1f} [{v[0]:.1f}, {v[2]:.1f}]"  # noqa: E731
    table("muscle", ["\\begin{tabular}{@{}lcccccc@{}}", "\\toprule", "Measure & Attentive & Distracted & Ratio [95\\% CI] & $p$ & Accuracy alone [95\\% CI] & $\\rho$ with fall of ISC ($p$) \\\\", "\\midrule"],
          [f"{labels[k]} & {dist(d['attentive_p5_p50_p95'])} & {dist(d['distracted_p5_p50_p95'])} & {full_ci(d['ratio'], d['ratio_ci95'])} & {pv(d['p'])} & {full_ci(d['accuracy_alone']['ba'], d['accuracy_alone']['ci95'])} & "
           f"${f2(d['rho_with_fall']).replace('-0.', '-.')}$ ({f2(d['rho_p'])}) \\\\" for k, d in mu["measures"].items()])

    titled = {"default": "As in the paper", "weighted": "Equal weight of participants and conditions", "scaled": "Scaled scores", "weighted and scaled": "Equal weight and scaled scores"}
    of = lambda d: full_ci(d["ba"], d["ci95"])  # noqa: E731
    order = lambda v, q: f"{f2(om_[q][v]['ba'])} ({f3(om_[q][v]['p_permutation'])})"  # noqa: E731
    table("threshold", ["\\begin{tabular}{@{}lccccccc@{}}", "\\toprule", " & Both & Own & Signal chosen & Predictions & \\multicolumn{3}{c}{Order matched} \\\\", "\\cmidrule(l){6-8}",
                        "Threshold & experiments & experiment & in the folds & changed (\\%) & all videos ($p$) & $p$, eight tests & shared videos ($p$) \\\\", "\\midrule"],
          [f"{t} & {of(both_[v])} & {of(own_[v])} & {of(th['nested']['three'][v])} & {'--' if v == 'default' else pct(both_[v]['recordings_changed'])} & "
           + " & ".join([order(v, "all_videos"), f3(p), order(v, "shared_videos")]) + " \\\\" for (v, t), p in zip(titled.items(), joint_four, strict=True)])
    table("penalty", ["\\begin{tabular}{@{}lcccc@{}}", "\\toprule", " & \\multicolumn{2}{c}{Scores not scaled} & \\multicolumn{2}{c}{Scaled scores} \\\\", "\\cmidrule(lr){2-3}\\cmidrule(l){4-5}",
                      "$C$ & both experiments & own experiment & both experiments & own experiment \\\\", "\\midrule"],
          [f"{t} & " + " & ".join(of(d[f"{s} C{c}"]) for s in ("raw", "scaled") for d in (both_, own_)) + " \\\\"
           for t, c in [*((f"{g:g}", f"={g:g}") for g in th["grid"]), ("chosen in the training data", " chosen")]])
    folds = lambda d, s, c: round(d["chosen"][s].get(f"{c:g}", 0) * a2["n_attention"])  # noqa: E731
    table("chosen_penalty", ["\\begin{tabular}{@{}llcccccc@{}}", "\\toprule", " & & \\multicolumn{6}{c}{Participants for whom $C$ was} \\\\", "\\cmidrule(l){3-8}",
                             "Scores & Training data & " + " & ".join(f"{c:g}" for c in th["grid"]) + " \\\\", "\\midrule"],
          [f"{t} & {q} & " + " & ".join(str(folds(d, s, c)) for c in th["grid"]) + " \\\\" for s, t in (("raw", "Not scaled"), ("scaled", "Scaled")) for d, q in ((both_, "both experiments"), (own_, "own experiment"))])

    # participants and recordings actually analysed, counted from the ISC table itself
    isc = pd.read_csv(R / "bbbd_isc_bipolar.csv").query("montage == 'crosshead_T7T8'")
    design = {2: ("attentive", "distracted (counting)", "after attentive viewing"),
              3: ("attentive", "distracted (counting)", "after each attentive video"),
              4: ("attentive, videos 4--6", "attentive, videos 1--3", "after session 2"),
              5: ("attentive", "same videos, attentive, questions shown and paid", "after session 2")}
    lines = []
    for e, (s1, s2, q) in design.items():
        d = isc[isc.experiment == e].dropna()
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
              "$p$, uncorrected & & " + " & ".join(f"${pv(m['p_subject'])}$" for m in mems) + " \\\\"]
    head = ["\\begin{tabular}{lccccc}", "\\toprule",
            " & & & & \\multicolumn{2}{c}{64 channels} \\\\", "\\cmidrule(lr){5-6}",
            " & Participants & Local pairs & Two ears & average & CorrCA \\\\", "\\midrule"]
    (OUT / "tables" / "quiz_per_experiment.tex").write_text(
        "\n".join(head + lines + ["\\bottomrule", "\\end{tabular}"]) + "\n", encoding="utf-8")

    def ci(v):
        return f"{f2(v['mean_ba'])} [{f2(v['ci95'][0])}, {f2(v['ci95'][1])}]"

    rows_att = [("Two ears, T7$-$T8", a2, two["decoder_attention"], eeg),
                ("Local pairs, T7$-$TP7, T8$-$TP8", mon["one_ear"], one["decoder_attention"], None),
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

    draw(OUT / "figures", subject_points("crosshead_T7T8"))


if __name__ == "__main__":
    main()
