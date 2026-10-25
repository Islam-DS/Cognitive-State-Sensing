"""Every number quoted in the manuscript prose, generated from results files as LaTeX macros
(paper/v2/numbers.tex), so that no result is typed by hand.

    python experiments/exp21_paper_numbers.py
"""

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"
sys.path.insert(0, str(ROOT))
OUT = ROOT / "paper" / "v2" / "numbers.tex"


def js(name):
    return json.loads((R / name).read_text())


def ba_mean(dataset, rung, method, subset=None):
    ps = pd.read_csv(R / f"ladder_{dataset}_per_subject.csv")
    if subset is not None:
        ps = ps[ps["subject"].isin(subset)]
    ps = ps[(ps["rung"] == rung) & (ps["method"] == method)]
    return ps.groupby("subject")["ba"].mean().mean()


def group_ba(dataset, rung, method):
    g = pd.read_csv(R / f"ladder_{dataset}_group.csv")
    return g[(g["rung"] == rung) & (g["method"] == method)]["group_ba"].mean()


def ba(v):   # balanced accuracy, leading dot
    return f"{v:.3f}".replace("0.", ".", 1)


def ba4(v):
    return f"{v:.4f}".replace("0.", ".", 1)


def s3(v):   # signed difference, for math mode
    return f"{v:+.3f}"


def u3(v):   # unsigned magnitude
    return f"{abs(v):.3f}"


def s2(v):
    return f"{v:+.2f}"


def pv(v, digits=4):
    return "<.0001" if v < 1e-4 else f"{v:.{digits}f}".replace("0.", ".", 1)


def ci(prefix, t, fmt=s3):
    return [(prefix + "Lo", fmt(t["ci95"][0])), (prefix + "Hi", fmt(t["ci95"][1]))]


def numbers():
    cs, sec, cog = js("ladder_cao_summary.json"), js("secondary_family.json"), js("cogbci_replication_summary.json")
    sv, ph = js("ladder_seed_vig_summary.json"), js("posthoc_alignment_cao.json")
    b_set = list(range(16, 30))
    th = cs["theta"]
    n = []
    # Cao primary (C1)
    n += [("CaoPooledNone", ba(ba_mean("cao", "pooled", "none"))), ("CaoPooledEA", ba(ba_mean("cao", "pooled", "ea"))),
          ("CaoLosoNone", ba(ba_mean("cao", "loso", "none"))), ("CaoLosoEA", ba(ba_mean("cao", "loso", "ea"))),
          ("CaoGapNone", ba(ba_mean("cao", "pooled", "none") - ba_mean("cao", "loso", "none"))),
          ("CaoGapEA", ba(ba_mean("cao", "pooled", "ea") - ba_mean("cao", "loso", "ea"))),
          ("CaoThetaEA", s3(th["ea"]["mean"])), *ci("CaoThetaEA", th["ea"]),
          ("CaoThetaEAp", pv(th["ea"]["perm_p"])),
          ("CaoThetaEAmm", s3(th["ea"]["mixed_model"]["theta"])),
          ("CaoThetaEAmmLo", s3(th["ea"]["mixed_model"]["ci95"][0])), ("CaoThetaEAmmHi", s3(th["ea"]["mixed_model"]["ci95"][1])),
          ("CaoWidenEA", u3(th["ea"]["mean"])), ("CaoWidenEALo", u3(th["ea"]["ci95"][1])), ("CaoWidenEAHi", u3(th["ea"]["ci95"][0]))]
    # S7
    s7 = sec["S7_theta_ea_rest_cao"]
    n += [("CaoThetaRest", s3(s7["mean"])), *ci("CaoThetaRest", s7), ("CaoThetaRestHolm", pv(s7["holm_p"], 3)),
          ("CaoLosoRest", ba(ba_mean("cao", "loso", "ea_rest"))), ("CaoPooledRest", ba(ba_mean("cao", "pooled", "ea_rest"))),
          ("CaoWidenRest", u3(s7["mean"])), ("CaoWidenRestLo", u3(s7["ci95"][1])), ("CaoWidenRestHi", u3(s7["ci95"][0]))]
    # S3
    s3_ = sec["S3_identity_rung_reduction_ea_cao"]
    n += [("CaoIdentityEA", s3(s3_["mean"])), *ci("CaoIdentityEA", s3_), ("CaoIdentityEAHolm", pv(s3_["holm_p"])),
          ("CaoIdentityFrac", s2(s3_["fraction"])), ("CaoIdentityFracLo", s2(s3_["fraction_ci95"][0])),
          ("CaoIdentityFracHi", s2(s3_["fraction_ci95"][1]))]
    # S4, S5 (pBCI)
    s4, s5 = sec["S4_session_minus_loso_pbci"], sec["S5_theta_ea_session_pbci"]
    n += [("PbciSession", s3(s4["mean"])), *ci("PbciSession", s4), ("PbciSessionHolm", pv(s4["holm_p"], 3)),
          ("PbciSessionPlain", u3(s4["mean"])), ("PbciSessionPlainLo", u3(s4["ci95"][0])), ("PbciSessionPlainHi", u3(s4["ci95"][1])),
          ("PbciEAsession", f"{s5['mean']:+.4f}"), *ci("PbciEAsession", s5), ("PbciEAsessionHolm", pv(s5["holm_p"], 3)),
          ("PbciLosoNone", ba(ba_mean("pbci", "loso", "none"))), ("PbciLosoZ", ba(ba_mean("pbci", "loso", "z")))]
    # COG-BCI replication
    a, b = cog["a_all"], cog["b_independent"]
    n += [("CogPooledNoneA", ba(a["mean_pooled_none"])), ("CogPooledNoneB", ba(b["mean_pooled_none"])),
          ("CogPooledEAA", ba(a["mean_ba"]["pooled/ea"])), ("CogLosoNoneA", ba(a["mean_ba"]["loso/none"])),
          ("CogLosoEAA", ba(a["mean_ba"]["loso/ea"]))]
    for tag, o in (("A", a), ("B", b)):
        for key, name in (("C1_theta_ea_pooled", "Ea"), ("C2_theta_ea_rest_pooled", "Rest"),
                          ("C4_session_minus_loso", "Session"), ("C5_theta_ea_session", "EAsession")):
            t = o[key]
            n += [(f"Cog{name}{tag}", s3(t["mean"])), *ci(f"Cog{name}{tag}", t)]
            if "mixed_model" in t:
                n += [(f"Cog{name}{tag}mmLo", s3(t["mixed_model"]["ci95"][0])),
                      (f"Cog{name}{tag}mmHi", s3(t["mixed_model"]["ci95"][1]))]
    n += [("CogWidenEaA", u3(a["C1_theta_ea_pooled"]["mean"])), ("CogWidenEaALo", u3(a["C1_theta_ea_pooled"]["ci95"][1])),
          ("CogWidenEaAHi", u3(a["C1_theta_ea_pooled"]["ci95"][0]))]
    # baselines (S6, D2)
    s6 = sec["S6_eeg_minus_time_on_task_loso_cao"]
    n += [("CaoTotLoso", ba(ba_mean("cao", "loso", "time_on_task"))), ("CaoEEGminusTot", s3(s6["mean"])),
          *ci("CaoEEGminusTot", s6), ("CaoEEGminusTotHolm", pv(s6["holm_p"])), ("CaoEEGminusTotPlain", u3(s6["mean"])),
          ("CaoPriorGroupPooled", ba(group_ba("cao", "pooled", "subject_prior"))),
          ("CaoEEGGroupPooled", ba(group_ba("cao", "pooled", "none")))]
    # S2, S1, SEED-VIG z
    s2_, s1 = sec["S2_theta_z_cao"], sec["S1_theta_ra_cao"]
    n += [("CaoThetaZ", s3(s2_["mean"])), *ci("CaoThetaZ", s2_), ("CaoThetaZHolm", pv(s2_["holm_p"], 3)),
          ("CaoThetaRA", s3(s1["mean"])), *ci("CaoThetaRA", s1), ("CaoThetaRAp", pv(s1["perm_p"], 3)),
          ("CaoThetaRAHolm", pv(s1["holm_p"], 3)),
          ("SvThetaZ", s3(sv["theta"]["z"]["mean"])), *ci("SvThetaZ", sv["theta"]["z"])]
    # SEED-VIG exploratory-confirmatory (E1, E2, E4)
    ov = sv["overlap_with_legacy"]
    n += [("SvLosoNew", ba4(ov["loso_vs_auto"]["new_mean"])), ("SvLosoLegacy", ba4(ov["loso_vs_auto"]["legacy_mean"])),
          ("SvLosoR", f"{ov['loso_vs_auto']['per_subject_r']:.3f}".replace("0.", ".", 1)),
          ("SvPooledNew", ba4(ov["pooled_vs_auto"]["new_mean"])), ("SvPooledLegacy", ba4(ov["pooled_vs_auto"]["legacy_mean"])),
          ("SvThetaEA", s3(sv["theta"]["ea"]["mean"])), *ci("SvThetaEA", sv["theta"]["ea"]),
          ("SvTotLoso", ba(sv["mean_ba"]["loso/time_on_task"])),
          ("SvEEGminusTot", s3(sv["S6_eeg_minus_time_on_task_loso"]["mean"])),
          *ci("SvEEGminusTot", sv["S6_eeg_minus_time_on_task_loso"])]
    # post hoc (X1-X3)
    n += [("PhPriorBiasNone", s3(ph["mean_p_drowsy_minus_true_fraction"][0])),
          ("PhPriorBiasEA", s3(ph["mean_p_drowsy_minus_true_fraction"][1])),
          ("PhPriorErrNone", ba(ph["mean_abs_prior_error"][0])), ("PhPriorErrEA", ba(ph["mean_abs_prior_error"][1]))]
    # reduced adjacency (D3)
    bb = cs["block_boundary"]
    n += [("CaoNearPct", f"{100 * bb['fraction_scored_block_test_epochs_within_90s_of_training']:.1f}"),
          ("CaoBlockAll", ba(bb["none_all_vs_far"][0])), ("CaoBlockFar", ba(bb["none_all_vs_far"][1])),
          ("SvNearPct", f"{100 * sv['block_boundary']['fraction_scored_block_test_epochs_within_90s_of_training']:.1f}")]
    # Cao held-out day against LOSO on the multi-day subjects (descriptive, D1)
    day_subjects = pd.read_csv(R / "ladder_cao_per_subject.csv").query("rung == 'session'")["subject"].unique()
    from src import evaluation as ev
    ps_cao = pd.read_csv(R / "ladder_cao_per_subject.csv").groupby(["subject", "rung", "method"])["ba"].mean()
    day_minus_loso = (ps_cao.xs(("session", "none"), level=("rung", "method"))
                      - ps_cao.xs(("loso", "none"), level=("rung", "method"))).dropna()
    _, lo, hi = ev.bootstrap_ci(day_minus_loso.to_numpy())
    n += [("CaoDayMinusLoso", s3(day_minus_loso.mean())), ("CaoDayMinusLosoLo", s3(lo)), ("CaoDayMinusLosoHi", s3(hi))]
    # theta for z and RA on the MATB data (post hoc, descriptive)
    pre = js("cogbci_preflight.json")
    for tag, name, subset in (("Pbci", "pbci", None), ("CogA", "cogbci", pre["included_subjects"])):
        w = pd.read_csv(R / f"ladder_{name}_per_subject.csv")
        if subset is not None:
            w = w[w["subject"].isin(subset)]
        w = w.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])
        for m, mt in (("z", "Z"), ("ra", "RA")):
            th = ((w[("pooled", "none")] - w[("loso", "none")]) - (w[("pooled", m)] - w[("loso", m)])).dropna()
            _, lo, hi = ev.bootstrap_ci(th.to_numpy())
            n += [(f"{tag}Theta{mt}", s3(th.mean())), (f"{tag}Theta{mt}Lo", s3(lo)), (f"{tag}Theta{mt}Hi", s3(hi))]
    # EA's paired effect on the reduced-adjacency rung (post hoc)
    blk = (ps_cao.xs(("block", "ea"), level=("rung", "method"))
           - ps_cao.xs(("block", "none"), level=("rung", "method"))).dropna()
    _, lo, hi = ev.bootstrap_ci(blk.to_numpy())
    n += [("CaoBlockEffEA", s3(blk.mean())), ("CaoBlockEffEALo", s3(lo)), ("CaoBlockEffEAHi", s3(hi))]
    # descriptive post hoc theta where none was preregistered: STEW (both framings), pBCI EA-rest
    for tag, name, method in (("StewLohiTheta", "stew_lohi", "ea"), ("StewRatingTheta", "stew_rating", "ea"),
                              ("PbciThetaRest", "pbci", "ea_rest")):
        w = pd.read_csv(R / f"ladder_{name}_per_subject.csv").groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])
        th = ((w[("pooled", "none")] - w[("loso", "none")]) - (w[("pooled", method)] - w[("loso", method)])).dropna()
        _, lo, hi = ev.bootstrap_ci(th.to_numpy())
        n += [(tag, s3(th.mean())), (tag + "Lo", s3(lo)), (tag + "Hi", s3(hi))]
    wc = pd.read_csv(R / "ladder_cao_per_subject.csv").groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])
    th_cao = ((wc[("pooled", "none")] - wc[("loso", "none")]) - (wc[("pooled", "ea")] - wc[("loso", "ea")])).dropna()
    n += [("CaoThetaSD", f"{th_cao.std(ddof=1):.3f}")]
    # pBCI theta for EA: not preregistered, reported once as a post hoc reading
    pb = pd.read_csv(R / "ladder_pbci_per_subject.csv").groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])
    pb_theta = ((pb[("pooled", "none")] - pb[("loso", "none")]) - (pb[("pooled", "ea")] - pb[("loso", "ea")])).dropna()
    _, lo, hi = ev.bootstrap_ci(pb_theta.to_numpy())
    n += [("PbciThetaEA", s3(pb_theta.mean())), ("PbciThetaEALo", s3(lo)), ("PbciThetaEAHi", s3(hi))]
    n += [("CaoDayNoneMulti", ba(ba_mean("cao", "session", "none"))),
          ("CaoLosoNoneMulti", ba(ba_mean("cao", "loso", "none", subset=day_subjects))),
          ("CaoMultiN", str(len(day_subjects)))]
    # post hoc review checks (DEVIATIONS.md 8)
    rc = js("review_checks.json")
    for key, tag in (("cao", "Cao"), ("cogbci_a", "CogA"), ("pbci", "Pbci")):
        e = rc["protocol_effects"][key]["ea"]
        n += [(f"{tag}PooledEffEA", s3(e["pooled_effect"]["mean"])), *ci(f"{tag}PooledEffEA", e["pooled_effect"]),
              (f"{tag}LosoEffEA", s3(e["loso_effect"]["mean"])), *ci(f"{tag}LosoEffEA", e["loso_effect"])]
    rest_loso = rc["protocol_effects"]["cogbci_a"]["ea_rest"]["loso_effect"]
    n += [("CogARestLosoEff", s3(rest_loso["mean"])), *ci("CogARestLosoEff", rest_loso)]
    far = rc["far_epoch_S3"]["cao"]
    n += [("CaoIdentityEAAll", s3(far["S3_all_block_epochs"]["mean"])),
          ("CaoIdentityEAFar", s3(far["S3_far_block_epochs"]["mean"])), *ci("CaoIdentityEAFar", far["S3_far_block_epochs"])]
    sens = rc["cao_ocular_muscle_sensitivity"]
    for key, tag in (("all_features", "All"), ("no_delta_gamma", "NoDG"), ("no_frontopolar_temporal", "NoFT")):
        t = sens[key]["theta_ea"]
        n += [(f"CaoThetaEA{tag}", s3(t["mean"])), *ci(f"CaoThetaEA{tag}", t)]
    mantissa, exponent = f"{rc['pbci_rank']['min_ratio']:.1e}".split("e")
    n += [("PbciMinRank", str(rc["pbci_rank"]["min_rank"])),
          ("PbciMinRatio", f"${mantissa} \\times 10^{{{int(exponent)}}}$"),
          ("CaoBlockNone", ba(far["mean_ba"]["block/none"])), ("CaoBlockEA", ba(far["mean_ba"]["block/ea"]))]
    sv_eff = rc["protocol_effects"]["seed_vig"]["ea"]["loso_effect"]
    n += [("SvLosoEffEA", s3(sv_eff["mean"])), *ci("SvLosoEffEA", sv_eff),
          ("SvWidenMax", u3(sv["theta"]["ea"]["ci95"][0]))]
    # post hoc review checks, round 2 (DEVIATIONS.md 9)
    r2 = js("review_checks_round2.json")
    order, move = r2["cogbci_run_order"], r2["cao_response_in_window"]
    frac = move["fraction_scored_with_response_in_window"]
    n += [("CogOrderRepeats", str(order["identical_session_pairs"])), ("CogOrderPairs", str(order["session_pairs"])),
          ("CogNeverRepN", str(order["C4_never_repeat"]["n"])),
          ("CogSessionNeverRep", s3(order["C4_never_repeat"]["mean"])), *ci("CogSessionNeverRep", order["C4_never_repeat"]),
          ("CogEAsessionNeverRep", s3(order["C5_never_repeat"]["mean"])), *ci("CogEAsessionNeverRep", order["C5_never_repeat"]),
          ("CaoMoveFracAlert", f"{100 * frac['alert']:.1f}"), ("CaoMoveFracDrowsy", f"{100 * frac['drowsy']:.1f}"),
          ("CaoThetaEANoMove", s3(move["theta_ea_without_flagged"]["mean"])), *ci("CaoThetaEANoMove", move["theta_ea_without_flagged"]),
          ("CaoEEGminusTotNoMove", s3(move["S6_without_flagged"]["mean"])), *ci("CaoEEGminusTotNoMove", move["S6_without_flagged"])]
    # PREREG section 10 (exploratory-confirmatory)
    s10 = js("section10_summary.json")
    for key, tag in (("lohi_loso_ea_minus_none", "StewLohiEA"), ("rating_loso_ea_minus_none", "StewRatingEA"),
                     ("lohi_loso_ra_minus_none", "StewLohiRA"), ("lohi_loso_z_minus_none", "StewLohiZ")):
        e = s10["stew"][key]
        n += [(tag, s3(e["mean"])), *ci(tag, e), (tag + "Holm", pv(e["holm_p_within_dataset"], 3))]
    for key, tag in (("theta_ea", "ClThetaEA"), ("theta_z", "ClThetaZ")):
        e = s10["cl_drive"][key]
        n += [(tag, s3(e["mean"])), *ci(tag, e)]
    s3sv = sv["identity_rung_S3"]["ea"]
    n += [("SvIdentityEA", s3(s3sv["mean"])), *ci("SvIdentityEA", s3sv),
          ("SvIdentityFracPct", f"{100 * sv['identity_rung_S3']['ea_fraction_of_identity_rung']:.0f}"),
          ("SvBlockAll", ba(sv["block_boundary"]["none_all_vs_far"][0])), ("SvBlockFar", ba(sv["block_boundary"]["none_all_vs_far"][1]))]
    n += [("CogLosoZA", ba(ba_mean("cogbci", "loso", "z"))), ("CogLosoZB", ba(ba_mean("cogbci", "loso", "z", subset=b_set))),
          ("CogLosoNoneB", ba(ba_mean("cogbci", "loso", "none", subset=b_set)))]
    # Holm over the preregistered STEW family (EA only, two framings), for comparison with Deviation 5's family of 6
    p_ea = sorted([s10["stew"]["lohi_loso_ea_minus_none"]["perm_p"], s10["stew"]["rating_loso_ea_minus_none"]["perm_p"]])
    holm2 = [min(1.0, 2 * p_ea[0])]
    holm2.append(max(holm2[0], min(1.0, p_ea[1])))
    n += [("StewHolmTwoLo", pv(holm2[0], 3)), ("StewHolmTwoHi", pv(holm2[1], 3))]
    n += [("StewRatingLosoNone", ba(s10["stew_rating_mean_ba"]["loso/none"])),
          ("StewRatingLosoEA", ba(s10["stew_rating_mean_ba"]["loso/ea"]))]
    rq2 = js("rq2_seed_vig.json")
    n += [("RqTwo", s3(rq2["mean"])), *ci("RqTwo", rq2), ("RqTwoLoMag", u3(rq2["ci95"][0]))]
    n += [("StewLohiPooledNone", ba(s10["stew_lohi_mean_ba"]["pooled/none"])),
          ("StewRatingPooledNone", ba(s10["stew_rating_mean_ba"]["pooled/none"]))]
    n += [("ClLosoNone", ba(s10["cl_drive_mean_ba"]["loso/none"])),
          ("ClLosoPrior", ba(s10["cl_drive_mean_ba"]["loso/subject_prior"]))]
    # reference robustness (DEVIATIONS.md 11)
    rr = js("review_checks_robust_reference.json")
    cr, pr = rr["cao_robust_reference"], rr["pbci_reference"]
    share = cr["top5pct_epoch_share_of_reference_trace"]
    n += [("CaoTopShareMedian", f"{100 * share['median']:.0f}"), ("CaoTopShareMax", f"{100 * share['max']:.0f}"),
          ("CaoRefRejected", str(cr["epochs_rejected_from_reference"]["total"])),
          ("CaoThetaEARobust", s3(cr["theta_ea_robust_reference"]["mean"])),
          *ci("CaoThetaEARobust", cr["theta_ea_robust_reference"]),
          ("PbciShrinkMax", f"{pr['shrinkage_range'][1]:.4f}".replace("0.", ".", 1)),
          ("PbciCondMin", f"{pr['condition_number_range'][0]:,.0f}".replace(",", "{,}")),
          ("PbciCondMax", f"{pr['condition_number_range'][1]:,.0f}".replace(",", "{,}"))]
    n += [("CaoWidenRobust", u3(cr["theta_ea_robust_reference"]["mean"]))]
    # reference composition (DEVIATIONS.md 12)
    rc2 = js("review_checks_reference_composition.json")
    comp, grp = rc2["cao_reference_composition"], rc2["cogbci_by_participant_group"]
    dmix, rdiff = comp["excluded_minus_all_drowsy_fraction_per_recording"], comp["theta_robust_minus_primary"]
    n += [("CaoExclDrowsyPct", f"{100 * comp['drowsy_fraction_excluded_epochs']:.0f}"),
          ("CaoAllDrowsyPct", f"{100 * comp['drowsy_fraction_all_epochs']:.0f}"),
          ("CaoExclMix", s2(dmix["mean"])), ("CaoExclMixLo", s2(dmix["ci95"][0])), ("CaoExclMixHi", s2(dmix["ci95"][1])),
          ("CaoRobustMinusPrimary", s3(rdiff["mean"])), *ci("CaoRobustMinusPrimary", rdiff),
          ("CaoRobustMinusPrimaryp", pv(rdiff["perm_p"], 3))]
    for key, tag in (("participants_1_9", "Early"), ("participants_10_29", "Late")):
        e = grp[key]["loso_effect_ea"]
        n += [(f"CogLosoEff{tag}", s3(e["mean"])), *ci(f"CogLosoEff{tag}", e)]
    # causal-filter check (DEVIATIONS.md 10)
    cf = js("review_checks_causal_filter.json")
    n += [("CaoThetaEACausal", s3(cf["theta_ea"]["mean"])), *ci("CaoThetaEACausal", cf["theta_ea"]),
          ("CaoEEGminusTotCausal", s3(cf["S6_eeg_minus_time_on_task_loso"]["mean"])),
          *ci("CaoEEGminusTotCausal", cf["S6_eeg_minus_time_on_task_loso"])]
    # class-balanced reference (DEVIATIONS.md 13)
    br = js("review_checks_balanced_reference.json")
    bal, size, bdiff = br["theta"]["ea_balanced"], br["theta"]["ea_size_matched"], br["paired_differences"]
    n += [("CaoThetaEABal", s3(bal["mean"])), *ci("CaoThetaEABal", bal),
          ("CaoThetaEASize", s3(size["mean"])), *ci("CaoThetaEASize", size),
          ("CaoBalMinusSize", s3(bdiff["balanced_minus_size_matched"]["mean"])),
          # a bound that rounds to zero at three decimals is shown to four, as in the tables
          *ci("CaoBalMinusSize", bdiff["balanced_minus_size_matched"],
              fmt=lambda v: f"{v:+.4f}" if abs(v) < 0.0005 else s3(v)),
          ("CaoBalOneClass", str(len(br["recordings_with_one_class"]))),
          ("CaoBalRecordings", str(br["recordings"]))]
    return n


def tex():
    lines = ["% generated by experiments/exp21_paper_numbers.py from results files; do not edit"]
    for name, value in numbers():
        assert name.isalpha(), name
        lines.append(f"\\newcommand{{\\n{name}}}{{{value}}}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    from src import results_io as rio
    with rio.atomic_open(OUT, "w", encoding="utf-8") as fh:
        fh.write(tex())
    print(f"wrote {OUT} ({len(numbers())} macros)")
