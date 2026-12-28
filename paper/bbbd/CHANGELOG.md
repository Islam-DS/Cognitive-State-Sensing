# Change log of the manuscript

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
