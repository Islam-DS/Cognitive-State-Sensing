# Reproducibility report, paper/bbbd

2026-12-30. The public repository is https://github.com/Islam-DS/Cognitive-State-Sensing, and the change log is `paper/bbbd/CHANGELOG.md`. The current manuscript is tagged `bbbd-submission-v7`. Source, PDFs, result files, manifest and change log
of a version are in the same tagged commit; `git checkout bbbd-submission-v7` followed by the checks below verifies them.

| Tag | Commit | Date | Version |
|---|---|---|---|
| `bbbd-submission-v1` | 732cb71 | 2026-12-05 | first submission |
| `bbbd-submission-v2` | 2b0c59f | 2026-12-28 | new analyses, supplement and figures |
| `bbbd-submission-v3` | efeaa59 | 2026-12-29 | selection-adjusted test |
| `bbbd-submission-v4` | 834e083 | 2026-12-29 | permutation test with the choice of signal |
| `bbbd-submission-v5` | 26b770c | 2026-12-29 | cluster bootstrap |
| `bbbd-submission-v6` | e2b426f | 2026-12-30 | full audit |
| `bbbd-submission-v7` | the commit that contains this file | 2026-12-30 | current |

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
4. exp57, exp58, exp59, exp61, exp62 (`selection`, `omnidirectional`), exp63, exp64 (`signals`, `main`, `nested`, `overlap`), exp65.
5. exp60, exp42 (numbers, tables, figures, statistical audit).

## Provenance and checks

`results/MANIFEST.json` stores the hash and the script of every result file. `docs/bbbd_results_ledger.md` compares the numbers printed in the paper with the result files, and
`docs/bbbd_statistical_audit.md` lists every test. The checks are `tests/check_numbers_bbbd.py`, `tests/ledger_bbbd.py`, `tests/test_bbbd_references.py` (leakage into references and into the choice of signal) and
`tests/test_citations.py`.

## What was rerun, and what was not

- Recomputed from the raw BBBD files on 2026-12-29 by exp64: preprocessing of the six ear-adjacent channels of all 1158 EEG recordings, ISC of the two-ear signal and the local pairs, the fixed and nested
  accuracies, boosted trees on the two-ear signal, quiz relations and the fall of ISC in Experiment 5. Pipeline A gave the published values.
- exp65 was run twice. Accuracies, falls of ISC and p values were identical; bootstrap limits moved in the third decimal, because the second run contained more analyses that draw from the same generator.
- `fold_hits` of exp47 gained three options for exp65 (participants dropped from training, strength of the penalty, the video of each prediction). With the defaults it gives the stored accuracies of exp47, and the comparison with the fast code of exp63 still shows no difference.
- `stew_partition_gap_summary.json` was not recomputed. Its field `chance`, the share of the largest class, is now called `majority_class_prevalence`, and `balanced_accuracy_chance` was added (exp05, `name_baselines`).
- The permutation test of exp63 was run twice with identical values.
- Not rerun for this revision: CorrCA, EEGNet, the Riemannian decoder, gaze, the ear-electrode datasets, lectures, headband, SEED-VIG and STEW. Their stored results were checked against the paper and their scripts were read.

## Limits

- Training of EEGNet on a GPU is not bit-reproducible. Mean accuracy moved by .003 between two runs.
- Results on SEED-VIG and STEW can be recomputed only by readers who have obtained these data.
- The release of BBBD does not say whether participants overlap between experiments (`results/bbbd_overlap.json` gives an indirect check; `results/bbbd_robustness.json` repeats the accuracy with training data from one experiment only).
- The README of Experiment 5 describes the second session in two ways. Its summary and its account of the experiment say that participants attended, after seeing the quiz questions and with payment for correct answers.
  A paragraph on sessions, identical to that of the other experiments, mentions counting backwards. We follow the first description, which is specific to this experiment and agrees with the list of sessions at the top of the file.
