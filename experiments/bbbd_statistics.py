"""Table of every statistical test in paper/bbbd, for the supplement and docs/bbbd_statistical_audit.md.

Called by exp42_bbbd_paper.py. Raw p values come from the result files; the corrected ones are Holm's
within each family of tests.
"""

from statsmodels.stats.multitest import multipletests

WILCOXON, SWAP = "Wilcoxon signed-rank, participants", "conditions swapped within participants"


def tests(js, family):
    """Name, null hypothesis, procedure, resamples, p, status; one list per family (None: uncorrected)."""
    fw, sel, nest, fu, rv, ref = (js(f"bbbd_{k}.json") for k in ("foldwise", "selection", "nested_permutation", "followup", "revision", "reference"))
    ey, co, ti, pre, pn, om, ro, th = (js(f"bbbd_{k}.json") for k in ("eyes", "controls", "tuned_isc", "preprocessing", "preprocessing_nested", "omnidirectional", "robustness", "threshold"))
    sa, ce, dl, ed, ll = (js(f"{k}.json") for k in ("ear_saad", "ceegrid", "edugage_delay", "edugage", "live_lectures"))
    # the value for five signals takes the place of the raw one in the main family
    joint = float(multipletests([ro["selection"]["p_adjusted_five"] if i == 8 else p for i, p in enumerate(family)], method="holm")[1][8])
    quiz, isc = "no relation between ISC and quiz score", "ISC equal in both viewings"
    main = [("Quiz relation, local pairs", quiz, "Spearman", "--", "primary in plan"), ("Quiz relation, two ears", quiz, "Spearman", "--", "secondary in plan"),
            ("Quiz relation, 64-channel average", quiz, "Spearman", "--", "secondary in plan"), ("Quiz relation, CorrCA", quiz, "Spearman", "--", "benchmark, added"),
            ("ISC difference, local pairs", isc, WILCOXON, "--", "secondary in plan"), ("ISC difference, two ears", isc, WILCOXON, "--", "signal chosen after results"),
            ("ISC difference, 64-channel average", isc, WILCOXON, "--", "secondary in plan"), ("ISC difference, CorrCA", isc, WILCOXON, "--", "benchmark, added"),
            ("Fall of ISC, counting task against second attentive viewing", "same fall in both groups", "Mann-Whitney, participants", "--", "exploratory; signal chosen after results"),
            ("Two-ear ISC against boosted trees", "equal accuracy", WILCOXON, "--", "added in review"), ("Two-ear ISC against EEGNet", "equal accuracy", WILCOXON, "--", "added in review")]
    o3, cb = fu["order_matched"], fu["ceegrid_three_blocks"]
    planned = [("In-ear excerpt matching", "excerpt not identifiable (1/6)", "excerpts permuted within listeners", "10000", sa["in-ear"]["p_permutation"], "planned"),
               ("Attended speaker, 10 min", "accuracy at chance", "attended side permuted across listeners", str(ce["n_perm"]), ce["p_permutation"], "planned"),
               ("Gain of ear over gaze", "equal accuracy", WILCOXON, "--", ey["both_minus_eyes"]["p"], "planned")]
    follow = [("Order-matched accuracy", "accuracy at chance", "group permuted across participants", str(o3["n_perm"]), o3["p_permutation"], "after first external results"),
              ("Attended speaker, 30 min", "accuracy at chance", "attended side permuted across listeners", "5000", cb["p_permutation"], "same listeners as 10 min"),
              ("Margin, Riemannian decoder", "loss at least the margin", "one-sided Wilcoxon", "--", fu["non_inferiority"]["riemann"]["p_one_sided"], "margin set post hoc"),
              ("Headband signal after delay estimation", "ISC equal to time-shifted ISC", WILCOXON, "--", dl["isc_minus_shifted"]["p"], "after first external results"),
              ("Tuned classifier near the ears", "no gain", WILCOXON, "--", ti["tuned_minus_single"]["p"], "after first external results")]
    lone = [("Accuracy, two-ear signal fixed", "conditions exchangeable", f"{SWAP}; references, centring, threshold repeated", str(fw["dependence"]["n_perm"]), fw["dependence"]["ba_p_permutation"], "ignores choice of signal"),
            ("Accuracy, signal chosen in the folds", "conditions exchangeable", "as above, choice of signal repeated", str(nest["n_perm"]), nest["nested"]["p_permutation"], "in review"),
            ("Same, five candidate signals", "conditions exchangeable", "as above", str(pn["n_perm"]), pn["five candidates"]["p_permutation"], "in review"),
            ("Same, no notch filter", "conditions exchangeable", "as above", str(pn["n_perm"]), pn["B and D"]["p_permutation"], "in review"),
            ("Same, EEG only, all recordings", "conditions exchangeable", "as above", str(pn["n_perm"]), pn["EEG only, all recordings"]["p_permutation"], "in review"),
            ("Fall of ISC, counting task against second attentive viewing, corrected for three signals", "groups exchangeable", "largest Mann-Whitney statistic, group permuted", "10000",
             sel["distraction_over_repetition"]["p_adjusted_for_selection"], "groups not randomised"),
            *[(f"Same, corrected for {w} signals", "groups exchangeable", "as above", str(ro["selection"]["n_perm"]), ro["selection"][f"p_adjusted_{w}"], "groups not randomised") for w in ("five", "six")],
            ("\\textbf{Same, corrected for five signals and for the main family of 11 tests: the value in the main text}", "groups exchangeable", "value for five signals in place of the raw one, then Holm", str(ro["selection"]["n_perm"]),
             joint, "final value; exploratory"),
            *[(f"{n}, second against first viewing", "equal in both viewings", WILCOXON, "--", ro["muscle"]["measures"][k]["p"], "in review") for k, n in (("amplitude", "Amplitude T7-T8"), ("high", "Power 30 to 45 Hz"))],
            ("Same fall, three shared videos", "same fall in both groups", "Mann-Whitney, participants", "--", pre["shared_videos"]["p"], "in review"),
            ("Order-matched accuracy, three shared videos", "accuracy at chance", "group permuted across participants", "1000", pre["shared_videos"]["order_matched"]["p_permutation"], "in review"),
            *[(f"Order-matched accuracy, {n}, {v}", "accuracy at chance", "group permuted across participants", str(th["n_perm"]), th["order_matched"][k][v]["p_permutation"], "in review")
              for k, n in (("all_videos", "all videos"), ("shared_videos", "shared videos")) for v in ("weighted", "scaled", "weighted and scaled")],
            ("Second against first viewing called distracted, Experiment 5", "equal shares", WILCOXON, "--", co["repetition"]["p"], "planned control"),
            ("With against without eye-movement correction", "equal accuracy", WILCOXON, "--", pre["eeg_only"]["with_minus_without"]["p"], "in review"),
            ("Quiz relation, two ears, permutation", quiz, "scores permuted within experiments", "10000", ref["dependence"]["rho_p_permutation"], "check of the main test"),
            *[(f"Two-ear ISC against {n}", "equal accuracy", WILCOXON, "--", rv["paired"][k]["p"], "in review") for k, n in
              (("eegnet_tuned", "tuned EEGNet"), ("riemann", "Riemannian decoder"), ("corrca", "CorrCA"), ("eyes", "gaze"), ("eyes_and_ear", "gaze with ear"))],
            ("Margin, CorrCA", "loss at least the margin", "one-sided Wilcoxon", "--", fu["non_inferiority"]["corrca"]["p_one_sided"], "margin set post hoc"),
            *[(f"Attended speaker, 30 min, no beamforming, {n} references", "accuracy at chance", "attended side permuted within study", "5000", om[k]["p_permutation"], "in review")
              for k, n in (("all", "all"), ("other", "other-study"), ("same", "own-study"))],
            ("Scalp excerpt matching", "excerpt not identifiable (1/6)", "excerpts permuted within listeners", "10000", sa["scalp T7-T8"]["p_permutation"], "secondary in plan"),
            ("Around-ear excerpt matching", "excerpt not identifiable (1/6)", "excerpts permuted within listeners", "10000", sa["around-ear"]["p_permutation"], "secondary in plan"),
            ("Mind wandering in lectures", "ISC equal before both answers", WILCOXON, "--", ll["attentive_minus_wandering"]["p"], "in plan, exploratory"),
            ("Shared signal, headband", "ISC equal to time-shifted ISC", WILCOXON, "--", ed["isc_minus_shifted"]["p"], "in plan, exploratory")]
    return [("Main family (Holm, 11 tests)", [(*r[:4], p, r[4]) for r, p in zip(main, family, strict=True)], True), ("Planned external family (Holm, 3 tests)", planned, True),
            ("Follow-up family (Holm, 5 tests)", follow, True), ("Exploratory, no correction across tests", lone, False)]


def write(js, family, pv, tex, md):
    t = ["\\begin{longtable}{@{}>{\\raggedright}p{38mm}>{\\raggedright}p{24mm}>{\\raggedright}p{31mm}rll>{\\raggedright\\arraybackslash}p{20mm}@{}}",
         "\\caption{Every statistical test in the paper and the supplement, except the tests by source study, which are in Table~\\ref{tab:study}. The participant is the unit in all of them. $p^{*}$: Holm-corrected within the family. In the main family, no $p^{*}$ of the two-ear signal is corrected for the choice of this signal after results had been seen, including the ISC difference between viewings ($p^{*} = \\nAttTwoHolm{}$). For the fall of ISC ($p^{*} = \\nRepExcessHolm{}$), the value corrected for the choice among five ear signals and for the 11 main tests is $p = \\nSelJoint{}$ (bold).}\\label{tab:tests}\\\\",
         "\\toprule", "Test & Null hypothesis & Procedure & Resamples & $p$ & $p^{*}$ & Status \\\\", "\\midrule", "\\endfirsthead", "\\toprule",
         "Test & Null hypothesis & Procedure & Resamples & $p$ & $p^{*}$ & Status \\\\", "\\midrule", "\\endhead", "\\bottomrule", "\\endfoot"]
    m = ["# Statistical audit, paper/bbbd\n", "Written by `python experiments/exp42_bbbd_paper.py` from the result files. The participant is the unit in every test. "
         "No analysis was registered in a public registry; the order of events is in `docs/bbbd_upgrade_plan.md`. The tests by source study of ds004015 are in Table S7 of the supplement.\n",
         "The fall of ISC with the counting task against the second attentive viewing appears several times. The final value, corrected for the choice among five ear signals and for the 11 main tests, is the row in bold. It is the only one in the main text and it is exploratory.\n"]
    for name, rows, corrected in tests(js, family):
        adj = multipletests([r[4] for r in rows], method="holm")[1] if corrected else [None] * len(rows)
        t.append(f"\\multicolumn{{7}}{{@{{}}l}}{{\\emph{{{name}}}}} \\\\")
        m += [f"\n## {name}\n", "| Test | Null hypothesis | Procedure | Resamples | p | corrected p | Status |", "|---|---|---|---:|---|---|---|"]
        for (a, h0, how, n, p, st), q in zip(rows, adj):
            t.append(f"{a} & {h0} & {how} & {n} & ${pv(p)}$ & {'--' if q is None else f'${pv(q)}$'} & {st} \\\\")
            m.append(f"| {a.replace(chr(92) + 'textbf{', '**').replace('}', '**')} | {h0} | {how} | {n} | {p:.4g} | {'--' if q is None else f'{q:.4g}'} | {st} |")
        t.append("\\addlinespace")
    tex.write_text("\n".join(t[:-1] + ["\\end{longtable}"]).replace("1/6", "one in six") + "\n", encoding="utf-8")
    m += ["\n## Confidence intervals\n", "- Participant-level bootstrap (5000 resamples of the participants' scores, percentile): all intervals unless listed below. They take references as given.",
          "- Cluster bootstrap (5000): participants drawn within experiment, all references, centring and thresholds rebuilt. Two ears fixed: exp47. Choice of signal repeated: exp63.",
          "- Order-matched and around-ear accuracies: participants resampled within each group.", "- STEW: participants resampled with both recordings (10000)."]
    md.write_text("\n".join(m) + "\n", encoding="utf-8")
