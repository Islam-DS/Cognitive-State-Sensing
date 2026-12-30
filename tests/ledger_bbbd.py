"""Results ledger for paper/bbbd. Run: python tests/ledger_bbbd.py

Reads each major value straight from its result file, formats it, and compares it with the macro that
the manuscript and the supplement print. Independent of exp42, which writes the macros. Writes
docs/bbbd_results_ledger.md and exits non-zero on any mismatch.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "paper" / "bbbd"
macros = dict(re.findall(r"\\newcommand\{\\n(\w+)\}\{(.*)\}", (PAPER / "numbers.tex").read_text(encoding="utf-8")))
text = {f: (PAPER / f"{f}.tex").read_text(encoding="utf-8") for f in ("main", "supplement")}

# section, result, macro, result file, path inside it, format
ROWS = [
    ("BBBD, viewing conditions", [
        ("Two-ear accuracy", "IscBaTwo", "bbbd_omission", "two_ear_averaged/isc_loso_ba", 2),
        ("lower limit", "IscBaTwoLo", "bbbd_omission", "two_ear_averaged/ba_ci95/0", 2),
        ("upper limit", "IscBaTwoHi", "bbbd_omission", "two_ear_averaged/ba_ci95/1", 2),
        ("ISC difference", "AttDiffTwo", "bbbd_reference", "eog/attention_diff", 3),
        ("Accuracy, permutation p", "BaPermP", "bbbd_foldwise", "dependence/ba_p_permutation", "p"),
        ("Video left out of threshold", "NewVid", "bbbd_controls", "new_participant_and_video/ba", 2),
        ("No eye-movement correction, same recordings", "NoEogBa", "bbbd_preprocessing", "eeg_only/same_recordings/ba", 2),
        ("EEG only, all recordings", "EegOnlyBa", "bbbd_preprocessing", "eeg_only/all_recordings/ba", 2),
        ("EEG only, participants", "EegOnlyN", "bbbd_preprocessing", "eeg_only/all_recordings/n", 0),
        ("EEG only, recordings", "EegOnlyRec", "bbbd_preprocessing", "eeg_only/all_recordings/recordings", 0),
        ("Gain from eye-movement correction", "EogDiff", "bbbd_preprocessing", "eeg_only/with_minus_without/mean", 3),
        ("its p", "EogDiffP", "bbbd_preprocessing", "eeg_only/with_minus_without/p", "p"),
        ("Recordings classified", "RawN", "bbbd_preprocessing", "raw_error/n_recordings", 0),
        ("Mixed reference", "UnlBa", "bbbd_foldwise", "unlabelled_reference/isc_loso_ba", 2),
        ("One ear", "IscBaOne", "bbbd_foldwise", "one_ear/isc_loso_ba", 2),
        *[(f"Own experiment only, {n}", f"Own{m}", "bbbd_robustness", f"two_experiments/own_experiment_only/{q}", 2) for n, m, q in (("accuracy", "", "ba"), ("lower limit", "Lo", "ci95/0"), ("upper limit", "Hi", "ci95/1"))],
        ("Own experiment only, no penalty", "FreeOwn", "bbbd_robustness", "two_experiments/without_penalty/own_experiment_only/ba", 2),
        ("Matched participants removed", "Rem", "bbbd_robustness", "two_experiments/matched_participants_removed/ba", 2),
        ("Threshold with equal weights", "ThWei", "bbbd_threshold", "both_experiments/weighted/ba", 2),
        ("Threshold with scaled scores", "ThSca", "bbbd_threshold", "both_experiments/scaled/ba", 2),
        ("the same, own experiment, equal weights", "ThWeiOwn", "bbbd_threshold", "own_experiment/weighted/ba", 2),
        ("the same, own experiment, scaled", "ThScaOwn", "bbbd_threshold", "own_experiment/scaled/ba", 2),
        ("Equal weights, signal chosen in the folds", "ThWeiNest", "bbbd_threshold", "nested/three/weighted/ba", 2),
        ("Predictions changed by equal weights, %", "ThWeiRec", "bbbd_threshold", "both_experiments/weighted/recordings_changed", "%"),
        *[(f"Two ears minus 64-channel average, {v} threshold: {q}", f"{m}{e}", "bbbd_threshold", f"two_ears_minus_64_channels/{v}/{path}", 3) for v, m in (("default", "ThFullDef"), ("scaled", "ThFull"))
          for q, e, path in (("difference", "", "mean"), ("lower limit", "Lo", "ci95/0"), ("upper limit", "Hi", "ci95/1"))],
        ("64-channel average, scaled scores", "ThSigFull", "bbbd_threshold", "signals/64 channels averaged/scaled/ba", 2),
        ("Amplitude alone", "AmpAlone", "bbbd_robustness", "muscle/measures/amplitude/accuracy_alone/ba", 2),
        ("30 to 45 Hz power alone", "HighAlone", "bbbd_robustness", "muscle/measures/high/accuracy_alone/ba", 2),
        ("Noisy recordings excluded, rule 1", "ExA", "bbbd_robustness", "muscle/excluded/three_robust_sd/accuracy/ba", 2),
        ("Noisy recordings excluded, rule 2", "ExB", "bbbd_robustness", "muscle/excluded/highest_tenth/accuracy/ba", 2),
        ("Fall of ISC, five signals, p", "SelFiveP", "bbbd_robustness", "selection/p_adjusted_five", "p"),
        ("Fall of ISC, six signals, p", "SelSixP", "bbbd_robustness", "selection/p_adjusted_six", "p")]),
    ("BBBD, viewing order", [
        ("Order-matched accuracy", "OrdBa", "bbbd_followup", "order_matched/ba", 2),
        ("lower limit", "OrdBaLo", "bbbd_followup", "order_matched/ci95/0", 2),
        ("upper limit", "OrdBaHi", "bbbd_followup", "order_matched/ci95/1", 2),
        ("uncorrected p", "OrdRawP", "bbbd_followup", "order_matched/p_permutation", "p"),
        ("ISC drop, repetition", "RepDrop", "bbbd_reference", "eog/repeat_drop", 3),
        ("First viewings called distracted, %", "RepFirst", "bbbd_controls", "repetition/called_distracted_first", "%"),
        ("Second viewings called distracted, %", "RepSecond", "bbbd_controls", "repetition/called_distracted_second", "%"),
        *[(f"Shared videos, {n}", m, "bbbd_preprocessing", f"shared_videos/{q}", f) for n, m, q, f in
          (("fall with counting task", "ShDropDis", "drop_distraction", 3), ("fall in second attentive viewing", "ShDropRep", "drop_repeat", 3), ("p", "ShP", "p", "p"),
           ("difference, equal video weight", "ShExcess", "excess_equal_video_weight/mean", 3), ("order-matched accuracy", "ShOrd", "order_matched/ba", 2),
           ("order-matched, lower limit", "ShOrdLo", "order_matched/ci95/0", 2), ("order-matched, upper limit", "ShOrdHi", "order_matched/ci95/1", 2), ("order-matched, p", "ShOrdP", "order_matched/p_permutation", "p"))],
        ("Distraction against repetition, one ear, p", "RepOneP", "bbbd_practical", "primary_T7TP7_T8TP8/repeat_viewing/excess_p_mannwhitney", "p")]),
    ("BBBD, choice of signal", [
        ("Accuracy, chosen by inner accuracy", "Nest", "bbbd_selection", "inner_accuracy/ba", 2),
        ("Folds that chose two ears", "NestTwo", "bbbd_selection", "inner_accuracy/chosen/two ears, T7-T8", 0),
        ("Accuracy, chosen by excess over repetition", "NestExcess", "bbbd_selection", "excess_over_repetition/ba", 2),
        ("Distraction over repetition, selection-adjusted p", "SelP", "bbbd_selection", "distraction_over_repetition/p_adjusted_for_selection", "p"),
        ("Accuracy, permutation p with the choice repeated", "NestPermP", "bbbd_nested_permutation", "nested/p_permutation", "p"),
        ("Nested accuracy, cluster interval, low", "NestClusterLo", "bbbd_nested_permutation", "cluster_bootstrap/nested_ci95/0", 2),
        ("Nested accuracy, cluster interval, high", "NestClusterHi", "bbbd_nested_permutation", "cluster_bootstrap/nested_ci95/1", 2),
        ("Two ears chosen across resamples, %", "NestBootShare", "bbbd_nested_permutation", "cluster_bootstrap/two_ears_chosen_share", "%"),
        ("Resamples that chose two ears for all, %", "NestBootAll", "bbbd_nested_permutation", "cluster_bootstrap/two_ears_chosen_for_all", "%"),
        ("Accuracy, five candidates", "WideBa", "bbbd_preprocessing_nested", "five candidates/ba", 2),
        ("Folds that chose two ears, five candidates", "WideTwo", "bbbd_preprocessing_nested", "five candidates/chosen/two ears, T7-T8", 0),
        ("Five candidates, permutation p", "WideP", "bbbd_preprocessing_nested", "five candidates/p_permutation", "p"),
        ("EEG only, all recordings, nested accuracy", "EegOnlyNest", "bbbd_preprocessing_nested", "EEG only, all recordings/ba", 2),
        ("Permuted accuracy, 95th percentile", "NestNullHi", "bbbd_nested_permutation", "nested/null_95", 2),
        ("Permuted accuracy, largest", "NestNullMax", "bbbd_nested_permutation", "nested/null_max", 2)]),
    ("BBBD, quiz", [
        ("Two-ear rho", "MemRhoTwo", "bbbd_bipolar", "memory/crosshead_T7T8/rho_subject", 2),
        ("uncorrected p", "MemPTwo", "bbbd_bipolar", "memory/crosshead_T7T8/p_subject", "p"),
        ("One-ear rho", "MemRhoOne", "bbbd_bipolar", "memory/unilateral_T7TP7_T8TP8/rho_subject", 2),
        ("CorrCA rho", "CcRho", "bbbd_corrca", "memory/rho_subject", 2)]),
    ("BBBD, requirements", [
        *[(f"{k} reference viewers", m, "bbbd_foldwise", f"reference_size/{k}/mean_ba", 2) for k, m in (("1", "RefOne"), ("5", "RefFive"), ("10", "RefTen"))],
        ("60-s window", "WinSixty", "bbbd_foldwise", "window/60/mean_ba", 2)]),
    ("BBBD, other methods", [
        ("CorrCA", "CcBa", "bbbd_omission", "corrca_averaged/isc_loso_ba", 2),
        ("Riemannian, tuned", "TunRie", "bbbd_tuned_riemann", "ba", 2),
        ("Boosted trees, two ears", "DecBaTwo", "bbbd_practical", "crosshead_T7T8/decoder_attention/loso/mean_ba", 2),
        ("Boosted trees, 64 channels", "DecLosoFull", "bbbd_full", "attention_decoding/full64/loso/mean_ba", 2),
        ("Boosted trees, 64 channels, pooled", "DecPoolFull", "bbbd_full", "attention_decoding/full64/pooled/mean_ba", 2),
        ("EEGNet", "EegLoso", "bbbd_eegnet", "loso/mean_ba", 2),
        ("EEGNet, tuned", "TunNet", "bbbd_tuned_eegnet", "ba", 2),
        *[(f"Two-ear ISC minus {k}", f"Pd{m}", "bbbd_revision", f"paired/{k}/mean", 2) for k, m in
          (("trees", "Trees"), ("eegnet", "Eegnet"), ("eegnet_tuned", "EegnetTuned"), ("riemann", "Riemann"), ("corrca", "Corrca"), ("eyes", "Eyes"), ("eyes_and_ear", "EyesAndEar"))]]),
    ("BBBD, comparison against a margin, post hoc", [
        *[(f"{k}: {q}", f"Ni{m}{s}", "bbbd_followup", f"non_inferiority/{k}/{path}", f) for k, m in (("riemann", "Rie"), ("corrca", "Cc"))
          for q, s, path, f in (("difference", "", "difference", 2), ("lower limit", "Lo", "ci95/0", 2), ("upper limit", "Hi", "ci95/1", 2),
                                ("margin", "Margin", "margin", 2), ("one-sided p", "P", "p_one_sided", "p"))]]),
    ("Eye tracking", [
        ("Gaze ISC", "GazeEyes", "bbbd_eyes", "eyes/ba", 2), ("Gaze and ear", "GazeBoth", "bbbd_eyes", "both/ba", 2),
        ("Two ears, same recordings", "GazeEar", "bbbd_eyes", "ear/ba", 2), ("Gain over gaze", "GazeAdd", "bbbd_eyes", "both_minus_eyes/mean", 3),
        ("p of the gain", "GazeAddP", "bbbd_eyes", "both_minus_eyes/p", "p"), ("Recordings", "GazeRec", "bbbd_eyes", "n_recordings", 0)]),
    ("Around-ear speaker, ds004015", [
        ("10 min", "CeBa", "ceegrid", "ba", 2), ("10 min, uncorrected p", "CeP", "ceegrid", "p_permutation", "p"),
        ("30 min", "CeThree", "bbbd_followup", "ceegrid_three_blocks/ba", 2),
        ("30 min, uncorrected p", "CeThreeRawP", "bbbd_followup", "ceegrid_three_blocks/p_permutation", "p"),
        ("30 min, shifted reference", "CeThreeShift", "bbbd_followup", "ceegrid_three_blocks/shifted_reference", 2),
        ("10 min, other study only", "StTenOtherAll", "bbbd_revision", "ds004015/10_min_references_other/all/ba", 2),
        ("30 min, other study only", "StThirtyOtherAll", "bbbd_revision", "ds004015/30_min_references_other/all/ba", 2),
        *[(f"30 min, no beamforming, {k} references", f"Omni{m}", "bbbd_omnidirectional", f"{k}/ba", 2) for k, m in (("all", "Any"), ("other", "Other"), ("same", "Same"))],
        ("10 min, own study only", "StTenSameAll", "bbbd_revision", "ds004015/10_min_references_same/all/ba", 2),
        ("30 min, own study only", "StThirtySameAll", "bbbd_revision", "ds004015/30_min_references_same/all/ba", 2)]),
    ("Ear-SAAD", [
        *[(f"{k}, {q}", f"Saad{m}{s}", "ear_saad", f"{k}/{path}", f) for k, m in (("scalp T7-T8", "Sc"), ("around-ear", "Ar"), ("in-ear", "In"))
          for q, s, path, f in (("accuracy", "", "matching_accuracy", 2), ("uncorrected p", "P", "p_permutation", "p"))],
        ("around-ear, r with scalp", "SaadArR", "ear_saad", "around-ear/r_with_scalp/mean", 2),
        ("in-ear, r with scalp", "SaadInR", "ear_saad", "in-ear/r_with_scalp/mean", 2)]),
    ("Negative results", [
        ("Live lectures, difference", "LecDiff", "live_lectures", "attentive_minus_wandering/mean", 3),
        ("Live lectures, p", "LecP", "live_lectures", "attentive_minus_wandering/p", "p"),
        ("Headband, shared signal, p", "EduIscP", "edugage", "isc_minus_shifted/p", "p"),
        ("Headband, after delay estimation, p", "EduLagRawP", "edugage_delay", "isc_minus_shifted/p", "p"),
        ("Tuned ear classifier, gain", "TiDiff", "bbbd_tuned_isc", "tuned_minus_single/mean", 3),
        ("Tuned ear classifier, uncorrected p", "TiRawP", "bbbd_tuned_isc", "tuned_minus_single/p", "p")]),
    ("SEED-VIG and STEW", [
        ("SEED-VIG, new people", "SvLoso", "ladder_seed_vig_summary", "overlap_with_legacy/loso_vs_auto/new_mean", 2),
        ("SEED-VIG, known people", "SvPooled", "ladder_seed_vig_summary", "overlap_with_legacy/pooled_vs_auto/new_mean", 2),
        ("SEED-VIG, six ear channels", "SvEarSix", "seed_vig_ear_ladder", "ear_6/mean_balanced_accuracy", 2),
        *[(f"STEW {k}, {a}", f"Stew{k.title()}{b}", "stew_partition_gap_summary", f"framings/{k}/{c}/balanced_accuracy", 2)
          for k in ("lohi", "rating") for a, b, c in (("new people", "Loso", "loso"), ("known people", "Pooled", "pooled"))],
        ("STEW rating, ordinary accuracy, new people", "StewRaw", "stew_partition_gap_summary", "framings/rating/loso/accuracy", 2),
        ("STEW rating, share of the largest class", "StewPrev", "stew_partition_gap_summary", "framings/rating/majority_class_prevalence", 2)]),
]
# corrected p-values, recomputed here with Holm's step-down rule from the uncorrected ones
FAMILIES = {
    "planned": [("SaadHolm", "ear_saad", "in-ear/p_permutation"), ("CeHolm", "ceegrid", "p_permutation"), ("GazeHolm", "bbbd_eyes", "both_minus_eyes/p")],
    "follow-up": [("OrdHolm", "bbbd_followup", "order_matched/p_permutation"), ("CeThreeHolm", "bbbd_followup", "ceegrid_three_blocks/p_permutation"),
                  ("NiRieHolm", "bbbd_followup", "non_inferiority/riemann/p_one_sided"), ("EduLagHolm", "edugage_delay", "isc_minus_shifted/p"),
                  ("TiHolm", "bbbd_tuned_isc", "tuned_minus_single/p")],
    "follow-up with four thresholds": [("ThOrdHolmDef", "bbbd_followup", "order_matched/p_permutation"), *[(m, "bbbd_threshold", f"order_matched/all_videos/{v}/p_permutation") for v, m in (("weighted", "ThOrdHolmWei"), ("scaled", "ThOrdHolmSca"), ("weighted and scaled", "ThOrdHolmWs"))],
                                       (None, "bbbd_followup", "ceegrid_three_blocks/p_permutation"), (None, "bbbd_followup", "non_inferiority/riemann/p_one_sided"),
                                       (None, "edugage_delay", "isc_minus_shifted/p"), (None, "bbbd_tuned_isc", "tuned_minus_single/p")],
    "main": [("MemOneHolm", "bbbd_bipolar", "memory/unilateral_T7TP7_T8TP8/p_subject"), ("MemTwoHolm", "bbbd_bipolar", "memory/crosshead_T7T8/p_subject"),
             (None, "bbbd_reference_montages", "full64_average/quiz_p"), (None, "bbbd_corrca", "memory/p_subject"),
             (None, "bbbd_reference_montages", "one_ear/diff_wilcoxon_p"), ("AttTwoHolm", "bbbd_reference", "eog/diff_wilcoxon_p"),
             (None, "bbbd_reference_montages", "full64_average/diff_wilcoxon_p"), (None, "bbbd_reference_montages", "corrca/diff_wilcoxon_p"),
             ("RepExcessHolm", "bbbd_reference_montages", "two_ear_repeat_mannwhitney_p"), ("CmpTreeHolm", "bbbd_revision", "paired/trees/p"),
             ("CmpEegHolm", "bbbd_revision", "paired/eegnet/p")]}


def value(file, path):
    v = json.loads((ROOT / "results" / f"{file}.json").read_text())
    for k in path.split("/"):
        v = v[int(k)] if isinstance(v, list) else v[k]
    return v


def same(v, printed, fmt):
    """The macro equals the raw value rounded to the precision at which it is printed."""
    m = re.fullmatch(r"(\d+) \\times 10\^\{(-?\d+)\}", printed)
    if m:
        return abs(v / 10 ** int(m[2]) - int(m[1])) <= 0.5 + 1e-9
    digits = {"%": 0, "p": 3}.get(fmt, fmt)
    return abs((100 * v if fmt == "%" else v) - float(printed)) <= 0.5 * 10 ** -digits + 1e-9


def holm(ps):
    order, out, top = sorted(range(len(ps)), key=ps.__getitem__), [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        top = max(top, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = top
    return out


rows, bad = [], []


def add(section, name, macro, v, source, fmt):
    ok = same(v, macros[macro], fmt)
    used = [macros[macro] if re.search(rf"\\n{macro}\{{\}}", text[f]) else "not quoted" for f in text]
    if not ok:
        bad.append(f"{macro}: prints {macros[macro]}, result file has {v}")
    rows.append(f"| {section} | {name} | {used[0]} | {used[1]} | {v:.6g} (`{source}`) | {macros[macro] if ok else 'MISMATCH'} |")


for section, items in ROWS:
    for name, macro, file, path, fmt in items:
        add(section, name, macro, value(file, path), f"{file}.json: {path}", fmt)
for fam, items in FAMILIES.items():
    for (macro, file, path), p in zip(items, holm([value(f, q) for _, f, q in items])):
        if macro:
            add(f"Holm, {fam} family of {len(items)}", path, macro, p, f"from {file}.json", "p")

four = [macros[f"ThOrdHolm{k}"] for k in ("Def", "Wei", "Sca", "Ws")]
if [min(four), max(four)] != [macros["ThOrdHolm"], macros["ThOrdHolmHi"]]:
    bad.append("ThOrdHolm, ThOrdHolmHi: not the range of the four corrected values")
joint = holm([value("bbbd_robustness", "selection/p_adjusted_five") if m == "RepExcessHolm" else value(f, q) for m, f, q in FAMILIES["main"]])
add("Final value", "Fall of ISC, corrected for five signals and the main family", "SelJoint", joint[8], "from bbbd_robustness.json: selection/p_adjusted_five, in the main family", "p")

(ROOT / "docs" / "bbbd_results_ledger.md").write_text(
    "# Results ledger, paper/bbbd\n\nWritten by `python tests/ledger_bbbd.py`. Each value is read from its result file and compared with "
    "what the manuscript and the supplement print. \"Not quoted\" means that the document does not give the value in its text; it may appear in a generated table or a figure.\n\n"
    "| Section | Result | Main paper | Supplement | Result file | Verified |\n|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n", encoding="utf-8")
print(f"{len(rows)} values compared, {len(bad)} mismatches")
print("\n".join(bad))
sys.exit(bool(bad))
