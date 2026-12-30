# Change log of the manuscript

## 2026-12-30, closing revision (tag bbbd-submission-v12)

- Participants of BBBD are called experiment-specific participant records in the abstract, the data section, Table 2, the results, the conclusion and the supplement; the data section defines the term. Two sentences that called the groups different people now say that we treat them as such.
- Caption of Figure 2: confidence intervals, counting task, Experiment 5 as no control for repetition alone, meaning of the symbols, colours and lines. The figure did not change.
- Version v11 was withdrawn on the day it was made, because its AI statement was wrong. The AI statement is that of v10.
- `tests/check_numbers_bbbd.py` ignores the LaTeX float settings, as it already ignored figure widths.
- No analysis was run and no result changed.

## 2026-12-30, sixteenth review round (tag bbbd-submission-v10)

- Abstract: the accuracy of .72 used eye electrodes; with EEG only it is .69.
- Results, Table 2 and Table S3 say that the corrected p of the ISC difference covers the 11 main tests, not the choice of signal.
- The four order-matched p values corrected over eight tests are in Table S10 and, one by one, in the results ledger (162 values).
- No result changed.

## 2026-12-30, fifteenth review round (tag bbbd-submission-v9)

- Corrected: the lowest of the four order-matched p values had been given as .069 after correction, without accounting for the choice among four thresholds. Holm over all eight tests gives .138 to .164. The three variants are called exploratory; the original test and its corrected value (.126) did not change.
- Two ears minus 64-channel average, paired over participants: .028 (-.009 to .068) with the original threshold, -.001 (-.040 to .039) with scaled scores. The text no longer says that the two are equally accurate.
- The results ledger now holds 160 values.
- New Table S12 with the values of C chosen inside the training data, and a description of the five folds. The Ear-SAAD table is now Table S13.

## 2026-12-30, fourteenth review round (tag bbbd-submission-v8)

- New analyses (exp66, plan Section 13): equal weight of participants and conditions in the threshold, scaled scores, six penalties, C chosen in the training data; each also with the own experiment only, with the choice of signal and with order matching. New Tables S10 and S11; the Ear-SAAD table is now Table S12.
- The penalty (L2, C = 1), the missing scaling and the equal weight of recordings are stated in the methods. The main analysis did not change.
- With scaled scores, ISC averaged over 64 channels is as accurate as two ears (.73). The text says so.
- Plausible matches between experiments are now also removed from the references of other training participants. The accuracy stays .72.
- The joint value p = .025 has its own row in Table S3, in the statistical audit and in the results ledger.
- Muscle and movement: more cautious wording. Tserendondog et al. 2026: contribution described more exactly.
- The results ledger now holds 152 values.
- Manuscript README lists exp65 and exp66. The reproducibility report gives full commit hashes.

## 2026-12-30, thirteenth review round (tag bbbd-submission-v7)

- The larger fall of ISC under the counting task is reported as an exploratory description. Its p value covers the choice among all five ear signals and the main family together (.025); the values .019 and .020 are only in the supplement.
- New analyses (exp65, plan Section 12): participants who might be in two experiments, muscle activity and noisy recordings, frequency bands, influence of single participants and videos. New Tables S8 and S9; the Ear-SAAD table is now Table S10.
- Training on the own experiment only gives .69; the loss comes from the penalty of the threshold (.73 without it). Both are reported.
- Related work: detailed comparison with Rathnayake et al. 2026; Tserendondog et al. 2026 and Wilroth et al. 2026 added.
- Methods separate the test blocks of ds004015 from the reference recordings heard with beamforming.
- Subtitle and keywords say "ear-adjacent". Caption of Figure 2 completed. The error rate of 29% is stated to refer to whole videos.
- The results ledger now holds 144 values.
- STEW result file: `chance` renamed `majority_class_prevalence`, `balanced_accuracy_chance` added.

## 2026-12-29, twelfth review round (full audit)

Corrected errors
- STEW: chance for balanced accuracy of three classes is .33, not .47. The result is above chance.
- The videos of Experiment 5 had also been shown in Experiments 2 and 3; the text had said that the videos differed.
- The second viewing of Experiment 5 followed known quiz questions and a promise of payment; it is no longer called repetition only.
- One flat recording of Experiment 4 is no longer counted (1130 recordings instead of 1131). It had never entered a result.
- "28% of recordings" was a balanced error rate. The ordinary error is 29%.
- The interference line at 16 and 32 Hz is absent from the two-ear signal; the supplement had not said so.

New analyses (exp64, plan Section 11)
- Four choices of notch filter; EEG only with the 27 recordings without an EOG file; five candidate signals; shared videos; ordinary accuracy; flow of recordings; possible overlap of participants.
- On the three shared videos the order-matched accuracy is .49. The falls of ISC do not differ significantly over participants; with equal weight per video the interval of the difference excludes zero.
- Accuracy without eye-movement correction is now averaged over 100 draws, like the accuracy it is compared with. It is still .69.

Documents
- Supplement: flow table, chronology, table of all tests, notch table, spectra, shared videos. New: docs/bbbd_statistical_audit.md, docs/bbbd_reproducibility.md.
- References: Jaeger et al. 2020 and the EduGage article. Permanent links for all datasets. AI statement extended.
- "One ear" became "local pairs at each ear" in text, tables and Figure 2.
- Code: `fold_hits` was split off `fold_ba` in exp47 without any change of results. New leakage test for the choice of signal.
- The results ledger now holds 133 values.
- The table of the around-ear result by source study is now Table S7 (it was Table S2).

## 2026-12-29, eleventh review round

- New: a cluster bootstrap of the nested accuracy that repeats the choice of signal and rebuilds every reference (exp63), interval .64 to .78. The interval of .67 to .77 is kept and
  described as resampling participants with the references taken as given. The statistics section, the caption of Table 2 and Supplement S1 now say this for all such intervals.
- The abstract separates the fixed two-ear analysis from the nested one.
- The permutation test of exp63 was rerun with the final script and gave identical values.
- The results ledger now holds 113 values.

## 2026-12-29, tenth review round

- New: a permutation test of the accuracy that repeats the choice of the ear signal in every permutation (exp63), p = .0001. It is reported with the nested accuracy in the results,
  Table 2 and Supplement S2. The earlier p-value, computed with the two-ear signal fixed, is labelled as such.
- The value of .020 is called an exploratory result.
- The results ledger now holds 109 values.

## 2026-12-28, ninth review round

- The two p-values for distraction against repetition are kept apart: .019 is Holm-corrected across the 11 main tests, .020 is corrected for choosing among three
  signals only. Each has its own row in Table 2. Text and supplement state that both assume exchangeable groups, that the groups are different experiments without random
  assignment, and that the values do not establish a causal effect of attention.
- The first contribution in the introduction names the two viewing conditions instead of attention.
- The lower around-ear accuracy with references from the listener's own study is in the results and is a separate limitation.
- No analysis was added and no number changed.

## 2026-12-28, eighth review round

- New: the ear signal is chosen inside the cross-validation (exp62). The two-ear signal was chosen for all 57 test participants, accuracy .72. All
  two-ear attention results are now marked exploratory in the methods, Table 2 and the limitations, and the abstract states that the signal was chosen after seeing results.
- New: distraction against repetition, corrected for choosing among three signals, p = .020. The ratio of 1.9 is described as a difference between experiments.
- New: thirty minutes of around-ear EEG without beamforming recordings in the references, .78 (exp62).
- The planned one-ear quiz result is reported first, the two-ear result as secondary.
- The abstract calls the ten-minute around-ear result not significant after correction and says that the thirty-minute result comes from the same listeners.
- Figure 3 and the text state that the 30-s windows move in 5-s steps and overlap. The caption of Table S2 explains why its intervals differ slightly from the main text.
- The conclusion ends with the narrower claim proposed by the reviewer.
- The results ledger now holds 106 values.

## 2026-12-28, seventh review round

Analyses
- New: around-ear result by source study, with references from the other study only and from the own study only (exp61). Exploratory.
- New: paired differences between two-ear ISC and seven comparators in one table (exp61). Two of them were already main tests.
- No earlier result, family of tests or correction was changed.

Claims
- The accuracy of .72 is described as separating a first, attentive from a second, distracted viewing. The text says that it contains attention and viewing order.
- The order-matched accuracy is in the abstract, results, limitations and conclusion with its corrected p-value, as not significant.
- Non-inferiority to 64-channel methods is no longer claimed. The tests moved to the supplement as post hoc; the main text gives paired differences.
- "Unseen videos" became "videos left out of threshold fitting", with a reference from other viewers of the same video.
- Results with ear electrodes are called preliminary evidence from speech. The thirty-minute result is labelled as a follow-up on the same listeners.
- The two-ear signal was chosen over the planned one-ear signals after results had been seen. The plain-language rewrite had dropped this statement; it is back in the methods, limitations and supplement.
- Corrected and uncorrected p-values are labelled wherever both occur.

Text
- Subtitle added. Related work separates attention to video from attention to speech.
- Table 2 gives the type of every test (main, planned, follow-up, exploratory). It no longer groups results as clear or weak.
- The discussion separates what the data show, what they do not show, and an untested explanation.
- Around-ear matching in Ear-SAAD moved from the supplement into the main text and Figure 4, next to scalp and in-ear.
- Statement on the use of artificial intelligence added.

Supplement
- Full settings for the Riemannian decoder, tuned EEGNet, eye tracking and its combination with the ear signal, ds004015 and Ear-SAAD.
- Tables S1 (paired differences), S2 (source study) and S3 (Ear-SAAD by electrode).
- History of the test families and of the choice of signal.

Reproducibility
- `tests/ledger_bbbd.py` compares 98 values with their result files; `tests/test_bbbd_references.py` tests the references for leakage.
- `paper/bbbd/README.md` maps each part of the paper to its scripts and results.
