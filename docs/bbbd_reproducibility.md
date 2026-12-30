# Reproducibility report, paper/bbbd

2026-12-30. The public repository is https://github.com/Islam-DS/Cognitive-State-Sensing, and the change log is `paper/bbbd/CHANGELOG.md`. The current manuscript is tagged `bbbd-submission-v12`. Source, PDFs, result files, manifest and change log
of a version are in the same tagged commit; `git checkout bbbd-submission-v12` followed by the checks below verifies them.

| Tag | Commit | Date | Version |
|---|---|---|---|
| `bbbd-submission-v1` | 732cb71780a0ddd8165093956d98b3d580b8490f | 2026-12-05 | first submission |
| `bbbd-submission-v2` | 2b0c59ff7c71f2cd8d37287e48cc8d7bb908e1b6 | 2026-12-28 | new analyses, supplement and figures |
| `bbbd-submission-v3` | efeaa59a1588af7a443b45250361dbc42627fa51 | 2026-12-29 | selection-adjusted test |
| `bbbd-submission-v4` | 834e083cd69ed394299bcfbb39a5840e704e001e | 2026-12-29 | permutation test with the choice of signal |
| `bbbd-submission-v5` | 26b770ca867bc10d953cf473ac4d0bdb05aa8ae5 | 2026-12-29 | cluster bootstrap |
| `bbbd-submission-v6` | e2b426fe41d08922484a69f27bf4d6cde8dd2744 | 2026-12-30 | full audit |
| `bbbd-submission-v7` | 7fab39444acc5160ad37bde500cdf1289d319422 | 2026-12-30 | participant overlap, muscle checks, joint correction |
| `bbbd-submission-v8` | 564d03d83f7016061ba3750229274ccf55ccd30d | 2026-12-30 | weights, scale and penalty of the threshold |
| `bbbd-submission-v9` | 14578f3c0bce1995f2826b28e29d6d45f3003600 | 2026-12-30 | correction over four thresholds, chosen penalties, paired comparison |
| `bbbd-submission-v10` | ae213f1946700314a8df122990f4cdb21815a2ec | 2026-12-30 | EEG-only accuracy in the abstract, scope of corrected p values |
| `bbbd-submission-v11` | withdrawn | 2026-12-30 | replaced by v12 |
| `bbbd-submission-v12` | see below | 2026-12-30 | current; wording only, no analysis was rerun |

A file cannot contain the hash of its own commit. The hash of the current version is in the message of the annotated tag (`git show bbbd-submission-v12`) and is printed by `git rev-parse "bbbd-submission-v12^{commit}"`.

## Environment

Windows 11, Python 3.14.0, no R. Versions are pinned in `requirements.txt`: numpy 2.3.4, scipy 1.16.3, pandas 2.3.3, scikit-learn 1.8.0, MNE-Python 1.13.0,
statsmodels 0.14.6, matplotlib 3.10.7, pyriemann 0.12, torch 2.13.0 (CUDA 12.6), braindecode 1.8.1, joblib 1.5.3, numba 0.65.1.

## Data

| Dataset | Access |
|---|---|
| BBBD, Experiments 2 to 5 | open, CC BY 4.0, https://doi.org/10.15387/fcp_indi.retro.bbbd |
| OpenNeuro ds004015 | open, https://doi.org/10.18112/openneuro.ds004015.v1.0.0 |
| Ear-SAAD | open, CC BY 4.0, https://doi.org/10.5281/zenodo.16536441 |
| Live lectures | open, https://osf.io/ywztx |
| EduGage | open, CC BY 4.0, https://doi.org/10.6084/m9.figshare.32145994 (version 9 used) |
| STEW | after signing in to IEEE DataPort, https://doi.org/10.21227/44r8-ya50 |
| SEED-VIG | on request from its authors, https://bcmi.sjtu.edu.cn/home/seed/; must not be redistributed |

## Order of execution

1. exp05, exp14, exp49 (SEED-VIG, STEW).
2. exp38 (pilot), exp39, exp40, exp41, exp43 (writes the 32 Hz cache used below), exp44 to exp48, exp51, exp53 (`riemann`, `eegnet`), exp54.
3. exp50, exp52, exp55, exp56 (other datasets).
4. exp57, exp58, exp59, exp61, exp62 (`selection`, `omnidirectional`), exp63, exp64 (`signals`, `main`, `nested`, `overlap`), exp65, exp66.
5. exp60, exp42 (numbers, tables, figures, statistical audit).

## Provenance and checks

`results/MANIFEST.json` stores the hash and the script of every result file. `docs/bbbd_results_ledger.md` compares the numbers printed in the paper with the result files, and
`docs/bbbd_statistical_audit.md` lists every test. The checks are `tests/check_numbers_bbbd.py`, `tests/ledger_bbbd.py`, `tests/test_bbbd_references.py` (leakage into references and into the choice of signal) and
`tests/test_citations.py`.

## What was rerun, and what was not

- Recomputed from the raw BBBD files on 2026-12-29 by exp64: preprocessing of the six ear-adjacent channels of all 1158 EEG recordings, ISC of the two-ear signal and the local pairs, the fixed and nested
  accuracies, boosted trees on the two-ear signal, quiz relations and the fall of ISC in Experiment 5. Pipeline A gave the published values.
- exp66 is new. It solves the logistic regression to convergence, while scikit-learn stops a little earlier. Its default variant gives the published accuracy with both experiments and differs by less than .0001 with the own experiment only. exp65 was rerun with it after `drop` of exp47 had been corrected (below); only the accuracy with matched participants removed changed, in the fourth decimal.
- exp66 was run a second time to add the paired comparison of two ears and the 64-channel average; every earlier value was identical.
- exp65 had been run twice before. Accuracies, falls of ISC and p values were identical; bootstrap limits moved in the third decimal, because the second run contained more analyses that draw from the same generator.
- `fold_hits` of exp47 was split into `fold_scores` and the fit of the threshold, and gained three options for exp65 and exp66 (participants dropped from training, strength of the penalty, the video of each prediction). With the defaults it gives the stored accuracies of exp47, and the comparison with the fast code of exp63 still shows no difference.
- `stew_partition_gap_summary.json` was not recomputed. Its field `chance`, the share of the largest class, is now called `majority_class_prevalence`, and `balanced_accuracy_chance` was added (exp05, `name_baselines`).
- The permutation test of exp63 was run twice with identical values.
- Not rerun for this revision: CorrCA, EEGNet, the Riemannian decoder, gaze, the ear-electrode datasets, lectures, headband, SEED-VIG and STEW. Their stored results were checked against the paper and their scripts were read.

## Limits

- Training of EEGNet on a GPU is not bit-reproducible. Mean accuracy moved by .003 between two runs.
- Results on SEED-VIG and STEW can be recomputed only by readers who have obtained these data.
- The release of BBBD does not say whether participants overlap between experiments (`results/bbbd_overlap.json` gives an indirect check; `results/bbbd_robustness.json` repeats the accuracy with training data from one experiment only).
- The README of Experiment 5 describes the second session in two ways. Its summary and its account of the experiment say that participants attended, after seeing the quiz questions and with payment for correct answers.
  A paragraph on sessions, identical to that of the other experiments, mentions counting backwards. We follow the first description, which is specific to this experiment and agrees with the list of sessions at the top of the file.
