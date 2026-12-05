# Paper ground truth sheet

Compiled by reading `src/*.py`, `experiments/exp01`-`exp08`, every file in `results/`,
`docs/dataset_audit.md`, `docs/decisions.md`, `figures/captions.md`, and by running the
installed environment directly (package versions, EEGNet's actual default hyperparameters,
checkpoint record counts) rather than trusting prose descriptions of any of these. Two of the
motivating-literature claims were independently re-checked against live sources. This file is
the trace layer between narrative claims and their underlying code/data/citation: every
number below was read from a file or computed by a command shown, not retyped from memory.

Organized to mirror the A-Z audit checklist. Each section states what is verified, gives the
exact values, and flags anything that needs a decision, a correction, or further work before
it can go in the manuscript. Read "Audit findings" first: it collects the handful of things
that actually need action; everything after it is reference material.

---

## AUDIT FINDINGS: read first

Eight things surfaced that are not yet paper-safe. None of them threaten the core results;
all of them are exactly the kind of small methodological detail a reviewer would catch.

**1. The GBT/band-power pipeline applies NO filtering at all: this contradicts docs/project_plan.md
section 7's stated method.** `src/seed_vig_dataset.py`, `src/stew_dataset.py`, and
`src/cl_drive_dataset.py` all feed raw signal straight into `features.band_power()`
(Welch PSD) with no band-pass filter, no notch filter, no artifact rejection, no
re-referencing anywhere in the chain. docs/project_plan.md section 7 says "Band-pass filter, notch if
needed, epoching, artefact handling" as the general method: that description is only true
of the EEGNet path (`src/eegnet_data.py`, 0.5–45 Hz zero-phase FIR via `mne.filter.filter_data`,
applied once per continuous recording). This is not a leakage problem (identical for both
LOSO and pooled arms within each model family), but the Methods section must say explicitly:
*the feature-based baseline uses unfiltered raw signal for Welch PSD estimation; only the
EEGNet path applies band-pass filtering.* Stating this precisely also answers checklist I.121-146
without evasion; there is no hidden inconsistency, but there is a real difference between the
two model pipelines that the current docs describe as if one method applied everywhere.

**2. The "framing effect" (+0.349) had no formal statistical test of its own, now computed,
and it needs a precise two-number statement, not one.** It was a hand-computed difference
between two independently-reported LOSO *balanced-accuracy* means (lo/hi 0.900 minus rating
0.551), confirmed by reading `stew_partition_gap_summary.json`, whose own
`framing_effect_pooled_core` field only computes the (uninformative, ceiling-to-ceiling)
*pooled* framing difference, not the honest one. Since the same 45 subjects went through both
framings, a real per-subject paired test is directly computable from
`stew_partition_gap_per_subject.csv` using the project's own `ev.bootstrap_ci` /
`ev.paired_wilcoxon`: this was run for this audit:

```
lohi LOSO mean (raw accuracy):   0.9000
rating LOSO mean (raw accuracy): 0.6111
paired framing effect: +0.2889, 95% CI [0.2111, 0.3667], Wilcoxon p = 8.9×10⁻⁷
```

**This confirms the framing effect is real and highly significant, but its tested magnitude
(+0.289) is smaller than the descriptive headline figure (+0.349), and the difference is not
noise, it's a metric mismatch that must be stated explicitly.** The +0.349 figure compares
*balanced* accuracy in both framings (0.900 vs. 0.551); the paired test above necessarily uses
*raw* per-subject accuracy (0.900 vs. 0.611), because balanced accuracy is a group-level
statistic computed across all 90 units at once: a single subject contributes only one
data point per framing, so there is no way to decompose "that subject's balanced accuracy" the
way `per_subject_accuracy` decomposes raw accuracy. The rating framing's raw and balanced
accuracy differ (0.611 vs. 0.551) specifically because its unit distribution is skewed
(42/23/25); lo/hi's are identical (0.900 both ways) because it is perfectly balanced by
construction (45/45). The paper should report **both** numbers explicitly rather than picking
one silently: *"the framing effect is statistically robust under a directly paired per-subject
test (+0.289 raw accuracy, 95% CI [0.211, 0.367], p = 8.9×10⁻⁷); the balanced-accuracy version
used elsewhere in this paper for comparability with the partition-effect figures is descriptively
larger (+0.349) because the rating framing's class imbalance depresses its raw accuracy relative
to its balanced accuracy, not because the two metrics disagree about direction or
significance."* This is a stronger, more precise claim than either number alone, and it
preempts the exact reviewer objection the checklist's T.348-352 was anticipating.

**3. Two citations in this project's own documents are the same paper under two different
labels.** docs/project_plan.md section 2 cites "a 2025 analysis of over 100,000 trained models
(ScienceDirect S001048252500959X)" for the Nested-Leave-N-Subjects-Out claim.
`figures/README.md` separately cites "Del Pup et al. 2025 (arXiv:2505.13021)" for the
per-subject strip-plot convention. Live search confirms these are the same paper: "The role
of data partitioning on the performance of EEG-based deep learning models in supervised
cross-subject analysis: a preliminary study," Del Pup et al., arXiv:2505.13021, published in
the ScienceDirect venue indexed as S001048252500959X. The manuscript's bibliography must merge
these into one entry; citing it twice under unrelated-looking labels reads as an uncorrected
bibliography, not as two pieces of evidence.

**4. No multiple-comparison correction anywhere, and it has never been counted how many
comparisons that is.** Direct count from the experiment scripts: Experiment 1 (1 headline
comparison, reported in two metrics), Experiment 3 (5 named pairwise comparisons), Experiment 4
(6 named comparisons), Experiment 5 (4 core comparisons: partition effect × 2 framings, overlap
effect under LOSO × 2 framings), Experiment 7 (3 block-vs-LOSO comparisons), Experiment 8
(3 comparisons); **roughly 22 paired hypothesis tests across the project, none corrected.**
The three comparisons this project's own thesis actually rests on (Experiment 1's partition
gap, Experiment 5's partition/framing effects, Experiment 7's block-split result) are each
single, pre-specified, and significant at p < 0.005 or smaller; they would survive even a
conservative Bonferroni correction across all ~22 tests (threshold ≈ 0.0023). The
channel-reduction comparisons in Experiments 3-4 are the ones that would NOT all survive such
a correction and should be explicitly labeled exploratory in the paper, not confirmatory,
independent of their own already-stated flat-curve/instrument-sensitivity caveats.

**5. Welch PSD's window and overlap were never stated anywhere: they are scipy defaults,
silently.** `src/features.py::band_power` calls `scipy.signal.welch(epochs, fs=sample_rate,
nperseg=nperseg, axis=1)` with no `window` or `noverlap` argument. Scipy's defaults apply:
Hann window, 50% segment overlap (`noverlap = nperseg // 2`). `nperseg = min(n_samples,
sample_rate * 2)`: i.e., 2-second sub-windows within each epoch. None of `docs/decisions.md`,
`docs/results.md`, or docs/project_plan.md states the window type or the 50% internal overlap explicitly.
This is a direct, formal-methods-section fact (checklist K.161-166) that must be written out
by hand rather than left implicit in a library default, since a reader trying to reproduce the
pipeline from the paper alone would not otherwise know it.

**6. No git repository exists for this project.** `git status` returns "not a git repository."
There is no commit hash, no version history, and no way to point to "the exact commit that
produced these results" (checklist Z.475, 494, 495) because there has never been a commit.
Every file on disk right now is the only copy of its own history. Before calling this project
"reproducible" in the paper, either initialize git and commit the current frozen state, or be
explicit in the paper that reproducibility rests on the released code+data bundle as a whole,
not on a version-controlled commit.

**7. No environment/dependency file exists.** No `requirements.txt`, `environment.yml`, or
`pyproject.toml` anywhere in the repository. Exact installed versions, read directly from the
live environment used to produce these results:

| Package | Version |
|---|---|
| Python | 3.14.0 |
| MNE | 1.13.0 |
| scikit-learn | 1.8.0 |
| SciPy | 1.16.3 |
| NumPy | 2.3.4 |
| pandas | 2.3.3 |
| PyTorch | 2.13.0+cu126 |
| Braindecode | 1.8.1 |
| CUDA | 12.6 |
| GPU | NVIDIA GeForce RTX 3050 Laptop GPU, 6 GB |

These should be pinned into an actual `requirements.txt` before submission: right now this
table only exists because it was queried live for this audit, and would need to be re-derived
by hand again otherwise.

**8. GBT-based experiments rest on a single random seed; only EEGNet was seed-robustness
checked.** Every `HistGradientBoostingClassifier` instantiation across all 6 GBT-based
experiments uses `random_state=0`, and every pooled-CV fold split, bootstrap resample, and the
model fit itself trace back to that one fixed seed: there is no multi-seed check for the
feature-based baseline the way Experiment 4 ran 10 (Part A) / 5 (Part B) seeds for EEGNet. This
is a legitimate limitation to state plainly rather than leave implicit: the GBT-based numbers
(which carry the SEED-VIG, STEW, and CL-Drive headline findings) have not themselves been
checked for seed sensitivity, only for subject-level statistical significance at one seed.

---

## A. Overall project identity

Working title stands as given in `docs/project_plan.md`: *"Honest Evaluation of EEG-Based Vigilance and
Mental Workload for Earable-Compatible Sensing."* "Earable-compatible" is defined precisely
in the project's own boundary rules (docs/project_plan.md section 5): a reduced channel subset is
*earable-plausible*, never claimed equivalent to an actual in-ear device; this distinction is
load-bearing and must survive into the paper's own wording verbatim, not get smoothed into
"earbud-ready." No page/word limit, venue, or submission target has been fixed yet: the
previously-agreed plan is a hybrid arXiv-style main paper (6-8 pages) plus appendix; this is a
choice still open to revisit, not yet locked by any external constraint. Forbidden claims are
the five listed in docs/project_plan.md section 5 (no clinical/diagnostic claim, no lab-montage-equals-device
claim, no real-time-readiness claim, no "measures focus/learning" claim, no
accuracy-superiority claim): these are the actual guardrails the manuscript's every sentence
should be checked against, not a generic disclaimer.

## B/C. Motivation, research questions, hypotheses

Verified against `docs/decisions.md` and the experiment scripts' own docstrings, which record
intent stated *before* running, not reconstructed afterward:

- Exp 3's seven channel montages were "approved before running" (its own docstring cites
  `docs/decisions.md`).
- Exp 7's block sizes (120s/15 epochs SEED-VIG, 20s/5 epochs STEW) were "stated before
  running, not tuned to the result" (its own docstring, and `docs/decisions.md`'s Experiment 7
  section repeats this explicitly).
- Exp 4's EEGNet hyperparameters were fixed at braindecode defaults *before* any fold was run,
  specifically to avoid a hyperparameter search silently overfitting to 21 subjects
  (`docs/decisions.md`, decision 8).
- The **framing effect (Exp 5) was not a formal a priori hypothesis**: decision 4 planned the
  side-by-side rating-vs-lohi comparison for an attribution purpose (separating framing from
  partitioning), but nothing in decision 4 predicted the framing effect would *exceed* the
  partition effect. This should be labeled in the paper exactly as: *the comparison was
  pre-specified; the direction and relative magnitude of the result was not*; a precise,
  defensible middle position between "fully confirmatory" and "fully exploratory," and the
  one that survives a hostile read.
- Exp 6's original hypothesis (identity-stripping should shrink the gap if identity is the
  mechanism) is stated directly in its own docstring. It was falsified in the narrow sense
  (removing the specific broadband signature did not shrink the gap) but the experiment is
  explicitly, repeatedly documented as confounded rather than decisive: this must not be
  flattened into "identity is not the mechanism" in the paper; the correct statement is Exp 7's,
  not Exp 6's.
- Exp 8 was added, at the author's request mid-project, specifically to get a real
  (not constructed) hardware test of the location question: this is stated in Exp 8's own
  docstring ("the question SEED-VIG's constructed ear/non-ear comparison could not settle
  cleanly").

## D/E/F/G. Datasets

All figures below are read from `docs/dataset_audit.md` (dated 2026-09-08) and cross-checked
against the loader code: every number in this subsection is independently confirmed twice.

**SEED-VIG**: 23 files under each of `Raw_Data/`, `DE/`, `perclos_labels/`; 21 distinct
subject numbers (subjects 4 and 5 recorded twice, on different dates; `4_20151105_noon`/
`4_20151107_noon`, `5_20141108_noon`/`5_20151012_night`). One verified file
(`1_20151124_noon_2.mat`): `EEG.data` shape `(1416000, 17)` float64, `EEG.sample_rate = 200`
(stored explicitly, dtype uint8), 1,416,000/200 = 7080 s = 118 minutes. Channel order,
identical across all 23 files (verified by direct comparison): `FT7, FT8, T7, T8, TP7, TP8,
CP1, CP2, P1, PZ, P2, PO3, POZ, PO4, O1, OZ, O2`. EOG is 7 channels resampled from 1000 Hz to
125 Hz (`eog_config`: `node_number=7, source_sample_rate=1000, current_sample_rate=125,
resample_rate=8`), not a single forehead channel. No stored reference-electrode field anywhere
in the `.mat` structure: reference scheme is not knowable from this copy of the data (a real
"not determinable from the files" answer to checklist D.41-42, stated as such rather than
guessed). PERCLOS: continuous, 657-885 unique values per subject out of 885, range
[0.0221, 1.0000] across all 23 files, no stored threshold. The 0.5 cutoff is this project's own
decision (decision 2), not a dataset convention: the tertile 0.35/0.70 scheme is the original
SEED-VIG paper's own convention per decision 2, and this project retains 0.5 as primary and
tertile-with-third-class as a stated alternative (regression on continuous PERCLOS is also
named as a robustness layer in decision 2 but has not actually been run in any experiment
script read for this audit: flagged as a stated-but-unexecuted robustness check). No NaNs, no
flat channels, all 23 files internally consistent (`duration/8 == DE epoch count == PERCLOS
length == 885` exactly, every file).

**STEW**: 48 subjects have signal (96 files, `sub##_lo.txt`/`sub##_hi.txt`), all exactly
`(19200, 14)` float64, whitespace-delimited, no header, no channel names stored in the files
themselves (14-channel Emotiv EPOC is asserted from external documentation, not verifiable
from this copy). 128 Hz is likewise asserted, not stored: 19200/128 = 150 s is the
consistency check used, not direct verification. 45 of 48 have a rating in `ratings.txt`
(subjects 5, 24, 42 excluded): independently confirmed against the original paper itself
(Lim, Sourina & Wang 2018, section III-E: "we ignore data from S05, S24 and S42 as rating data
was not available for these subjects"; same three subjects, same stated reason, quoted
directly in `docs/decisions.md` decision 5). Rating bins (1-3 low, 4-6 moderate, 7-9 high) are
quoted directly from the same paper, section III-C, not inferred. Unit-level distribution:
rating framing 42/23/25 (low/moderate/high), lo/hi framing 45/45; both confirmed directly in
`stew_partition_gap_summary.json`'s `unit_label_distribution` field. No NaNs, no flat channels,
96/96 files present.

**CL-Drive**: 21 participant folders under `EEG/`, `ECG/`, `EDA/`, `Gaze/`; `Labels/` one CSV
per participant. Verified file (`1030/eeg_data_level_1.csv`): columns `Timestamp, TP9, AF7,
AF8, TP10`, 46594 rows, constant 1/256 s spacing (256 Hz inferred from timestamps, not stored).
`INCOMPLETE_PARTICIPANTS = {1629, 1744, 1868}` (code constant, `src/cl_drive_data.py`):
matches audit exactly: 1629 missing levels 6/9, 1744 missing 7-9, 1868 missing 8-9. Two more
(1314: 19108 NaN values; 1434: 33092 NaN values, out of ~186-190k cells in their level-1 file)
are kept with per-epoch NaN exclusion, not participant exclusion; confirmed directly in
`cl_drive_dataset.py::build()`'s `valid = ~np.isnan(windows).any(...)` line. Final usable
cohort for Experiment 8: 18 participants (21 − 3), confirmed by `cl_drive_summary.json`'s
`"n_subjects": 18`. ECG/EDA/Gaze are never loaded or used anywhere in the codebase: confirmed
by grep-equivalent read of every `src/cl_drive_*.py` file; only EEG is ever touched. This
should be stated as a stated scope limitation, not silently: CL-Drive ships multimodal data
this project does not use.

**CLARE**: confirmed untouched by any experiment script (no `cl_are` or `clare` import
anywhere in `src/` or `experiments/`). 20 of 24 participants present, 19 with EEG (participant
1936 has labels/ECG/EDA/Gaze but no EEG at all). Deferred per decision 9, unresolved: exclusion
rule and label definition both still open.

## H. Channel/earable definitions

FT7, FT8, T7, T8, TP7, TP8 are named "ear-adjacent" on anatomical/10-20-system grounds
(temporal/fronto-temporal/temporo-parietal positions closest to the ear canal in the standard
10-20 layout): this is a project-internal classification applied to SEED-VIG's montage, not a
label that ships with the dataset itself, and the paper should say so explicitly rather than
imply the dataset itself designates these as "ear channels." The non-ear contrast set
(CP1/CP2/PO3/PO4/O1/O2, narrowing to O1/O2) is explicitly chosen in `exp03`'s docstring as "the
classic posterior-alpha vigilance site in the literature, not an arbitrary comparison": this
needs one supporting citation for "posterior alpha as a vigilance correlate" if a reviewer
presses on it; none is currently attached anywhere in the project's documents. All montage
subsets (6/4/2-channel, both regions) were fixed before running (see B/C above): channel
selection was never fit inside a training fold because it is a fixed anatomical/positional
choice, not a data-driven one, so it carries no leakage risk by construction. SEED-VIG has no
TP9/TP10 electrodes at all (10-20 vs. 10-10/Muse-style nomenclature difference): this is why
CL-Drive, not a SEED-VIG subset, is the only genuine TP9/TP10 test in the project.

## I/J. Preprocessing, epoching

Covered in Audit finding 1 (no filtering in the GBT path) and finding 5 (Welch window/overlap
defaults) above: both need to be stated explicitly and precisely in the Methods section
rather than left as docs/project_plan.md's generic description. Epoch lengths, confirmed directly from
each dataset's build function: SEED-VIG 8 s (`EPOCH_SECONDS = 8`, fixed by PERCLOS's own label
resolution, not a free choice; `seed_vig_data.py`); STEW 4 s non-overlapping for the core
comparison, 0.5 s step (87.5% overlap) for the literature-faithfulness run
(`exp05_stew_partition_gap.py`, `EPOCH_SECONDS = 4.0`, `OVERLAP_STEP_SECONDS = 0.5`); CL-Drive
10 s, aligned to the label file's own cadence (`cl_drive_dataset.py`, `EPOCH_SAMPLES = 2560`).
None of SEED-VIG's or CL-Drive's epochs overlap; only STEW's literature-faithfulness arm does,
by explicit, separate design (decision 6). Experiment 7's block construction
(`ev.compute_block_ids`) groups by `pandas.groupby(recording_key).cumcount() //
block_size_epochs`: confirmed a block never crosses a recording boundary, since the grouping
key is the recording (or subject-condition) identity itself; the last, short block in a
recording (if its length isn't an exact multiple of the block size) is kept as its own
(smaller) block, not merged or dropped: this detail is not stated anywhere in prose and
should be, since a reviewer could otherwise assume block sizes are exactly uniform.

## K. Feature extraction

Confirmed exactly from `src/features.py`, verbatim:

- `scipy.signal.welch(epochs, fs=sample_rate, nperseg=min(n_samples, sample_rate*2), axis=1)`,
window and noverlap left at scipy defaults (Hann, 50% overlap), see Audit finding 5.
- Bands (Hz, half-open `[lo, hi)`): delta 1-4, theta 4-8, alpha 8-13, beta 13-30, gamma 30-45.
- Transform: `log10(band-summed PSD + 1e-12)`; base-10 log, not natural log; the `1e-12`
  epsilon handles exact-zero power without ever being triggered in practice for real EEG
  (not separately verified how often it's active, but its presence is a defensive, not a
  load-bearing, choice).
- Feature layout: channel-major (all 5 bands for channel 0, then channel 1, ...);
`feature_names()` confirms this ordering exactly.
- Dimensionality: SEED-VIG 17×5=85 (confirmed: `"n_features": 85` in
  `seed_vig_partition_gap_summary.json`), STEW 14×5=70, CL-Drive 4×5=20.
- No feature scaling, no feature selection anywhere in the GBT pipeline: confirmed absent
  from every dataset-build and experiment script read. This is a defensible, stateable choice
  (tree-based models do not require feature scaling) but should be one explicit sentence in
  Methods, not silence.

## L. Baseline model (GBT)

`HistGradientBoostingClassifier(max_iter=200, random_state=0)`: every other hyperparameter
left at scikit-learn 1.8.0's own defaults (learning_rate=0.1, max_leaf_nodes=31, max_depth=None,
min_samples_leaf=20, l2_regularization=0, no early stopping unless `n_samples > 10000` triggers
scikit-learn's automatic default, which for these dataset sizes is worth checking directly if a
reviewer asks for exact early-stopping behavior, not separately confirmed in this audit).
Identical `MODEL_PARAMS = dict(max_iter=200, random_state=0)` literal, copy-pasted into every
one of exp01, exp03, exp05, exp06, exp07, exp08: confirmed byte-identical across all six
files. No hyperparameter tuning anywhere, no dataset-specific configuration, chosen once and
never revisited: this is a Rule 2/Rule 3-consistent simplicity choice, not an oversight, and
should be stated as a deliberate one in the paper (a fixed, simple, off-the-shelf baseline,
identical everywhere, is itself part of the argument that the leakage effect is not a
model-specific artifact).

## M. EEGNet

Exact hyperparameters, cross-checked two ways: read from `docs/decisions.md`'s prose
description AND independently re-derived by introspecting the installed
`braindecode.models.EEGNet.__init__` signature directly:

| Parameter | Value | Source |
|---|---|---|
| F1 (temporal filters) | 8 | braindecode 1.8.1 default |
| D (depth multiplier) | 2 | braindecode 1.8.1 default |
| F2 (separable filters) | 16 | resolved internally as `F1 * D` when left `None`: confirmed by reading `EEGNet`'s source directly |
| kernel_length | 64 | default |
| depthwise_kernel_length | 16 | default |
| pool1 / pool2 kernel size | 4 / 8 | default |
| dropout (drop_prob) | 0.25 | default |
| activation | ELU | default |
| batch norm momentum / eps | 0.01 / 0.001 | default |
| optimizer | Adam, lr 1e-3 | `src/eegnet_train.py` |
| batch size | 64 | `src/eegnet_train.py` |
| max epochs / patience | 150 / 20 | `src/eegnet_train.py` |
| loss | CrossEntropyLoss | `src/eegnet_train.py` |
| weight decay | none set (Adam default 0) | not explicit in code |
| LR scheduler | none | not present in code |
| class weighting | none | not present in code |
| data augmentation | none | not present in code |

This table matches `docs/decisions.md`'s stated values exactly: **no mismatch found** between
the documented and the actually-installed/actually-used hyperparameters. Validation design:
LOSO carves out 4 training subjects per fold for early-stopping monitoring (`N_VAL_SUBJECTS =
4`, chosen with a per-seed reproducible `default_rng(seed)`, disjointness asserted in code);
pooled arm carves out 20% of each fold's training epochs, epoch-level not subject-level
(`POOLED_VAL_FRACTION = 0.2`), consistent with the pooled arm's own premise. Input tensor shape:
`(n_epochs, n_channels, n_times)` float32, confirmed from `eegnet_data.py`'s
`build_raw_epochs()`. 890 total runs, exactly accounted for by design arithmetic: Part A LOSO
(10 seeds × 21 subjects = 210) + Part A pooled (10 seeds × 5 folds = 50) + Part B LOSO (6
montages × 5 seeds × 21 subjects = 630) = **890**, confirmed both by this arithmetic and by
`wc -l results/exp04_checkpoint.jsonl` returning exactly 890. GPU: confirmed live, NVIDIA
RTX 3050 Laptop GPU, 6 GB (matches `eegnet_train.py`'s own comment about "a 6GB GPU"). All 890
models trained from scratch: no pretrained initialization anywhere in the codebase.

## N. Evaluation protocols

`src/evaluation.py` (SEED-VIG/CL-Drive) and `src/stew_evaluation.py` (STEW, unit-aggregated)
implement three splitters, all confirmed group-aware and disjointness-asserted in code, not
only in prose:

- **LOSO**: `sklearn.model_selection.LeaveOneGroupOut`, one subject per fold, exactly. Multiple
  recordings from one subject (SEED-VIG subjects 4/5) are always kept together, since the
  splitter groups on subject id, never recording id (confirmed: `groups` array is built from
  `svd.subject_id(name)`, never from the recording name itself).
- **Pooled ("leaky")**: `StratifiedKFold(n_splits=5, shuffle=True, random_state=0)`,
  stratified on the label at the epoch level (not the subject level); this is deliberate, not
  an oversight: it is what reproduces the literature's own protocol (docs/project_plan.md section 7,
  decision 7). Out-of-fold predictions are aggregated across all 5 folds before any per-subject
  score is computed, so every subject's pooled score draws on effectively all of their own
  epochs, not one fold's fifth.
- **Block-pooled**: `GroupKFold(n_splits=5)` on block id (from `compute_block_ids`), used only
  in Experiment 7.

`assert_group_disjoint` is called explicitly inside `run_loso` after every single fold split:
confirmed as an actual runtime assertion in the harness itself, not a claim made only in
documentation. The same assertions are present in `eegnet_train.py`'s inner validation
carve-out. Feature extraction, normalization and channel selection are all confirmed to happen
either (a) before any split at all, from raw signal that is identical regardless of which
split it later enters (band power: deterministic, no fitted statistics), or (b) inside the
training portion of a fold only (EEGNet's per-channel z-scoring, confirmed in
`eegnet_train.py::normalize`, called only on `X[train_idx]` to derive mean/std, then applied to
val/test with those same statistics, never refit). Hyperparameters are never tuned against any
held-out subject anywhere in the project (GBT: fixed constant; EEGNet: fixed braindecode
defaults, decision 8's explicit reasoning for why a search was rejected). Random seeds:
identical `random_state=0` used for the pooled-CV fold assignment in every GBT experiment;
EEGNet's 10/5 seeds are independent per-seed reruns of the *entire* fold pipeline, not shared
folds re-scored; confirmed by `SEEDS_A`/`SEEDS_B` controlling both the fold RNG and the model
init RNG together in `eegnet_train.py`.

## O. Statistics

Balanced accuracy is the primary metric project-wide, justified concretely (not just in
principle) by SEED-VIG subject 2: chance 91.9%, raw accuracy 89.7% (below chance), balanced
accuracy 0.520; confirmed by re-deriving from `decisions.md`'s own worked example, itself
consistent with the stored per-subject positive-fraction range `[0.0813..., 0.8362...]` in
`seed_vig_partition_gap_summary.json`. Chance level (`ev.chance_level`) is the **majority-class
frequency actually observed in the evaluated label array**, never an assumed uniform 1/k:
this is why SEED-VIG's 21-way identity chance is reported as 8.7%, not 1/21≈4.8%: subjects 4
and 5 have double the epochs of everyone else (two recordings each), so the majority class in
the stratified 20%-held-out test split (`test_size=0.2`, `stratify=subject_id`) is one of those
two subjects at roughly 2/23 ≈ 8.7%; confirmed exactly by
`"chance_level_21way": 0.08695652173913043` in `seed_vig_identity_probe_summary.json`. STEW
rating chance = 46.7% is the actual 42/90 majority-class fraction (42 low out of 90 units):
confirmed exactly, `"chance": 0.4666666666666667` (=42/90) in `stew_partition_gap_summary.json`.
CL-Drive's reported "chance" field in `cl_drive_summary.json` (0.5087) is the **majority-class**
figure for raw accuracy reference, explicitly and correctly distinguished in the project's own
docs from the 1/3 = 0.333 three-class chance used for balanced-accuracy comparison: this
distinction is already stated in `docs/results.md` and must survive into the paper exactly as
worded there, since conflating the two is precisely the kind of error the checklist (O.255-258)
is worried about. Wilcoxon signed-rank (`scipy.stats.wilcoxon`, default settings: two-sided,
no explicit zero-handling override, meaning scipy's own default `zero_method='wilcox'` applies)
is used for every paired comparison in the project; not one-sided anywhere. Bootstrap: 10,000
resamples, percentile method (2.5/97.5), subject-level resampling with replacement; confirmed
directly in `ev.bootstrap_ci`'s code, not just its docstring. STEW's cluster-bootstrap
(`stew_evaluation.py::cluster_bootstrap_ci`) resamples subjects and carries each resampled
subject's full unit set along, explicitly to avoid pseudo-replication from a subject's lo/hi
units being resampled independently: this is a real, correct methodological detail worth
stating explicitly in the paper's statistics paragraph. No standardized effect sizes (Cohen's d
or similar) are computed anywhere, only raw mean differences and their CIs. No multiple-
comparison correction anywhere (Audit finding 4).

## P-W. Per-experiment numbers

Every number quoted in `docs/results.md` and `figures/captions.md` was independently
re-derived from the underlying JSON/CSV result files during this audit and **matched exactly**,
to full floating-point precision, with zero discrepancies found, across: `seed_vig_partition_gap
_summary.json`, `seed_vig_identity_probe_summary.json`, `seed_vig_channel_reduction_summary.json`,
`exp04_summary.json`, `stew_partition_gap_summary.json`, `exp06_identity_stripping_summary.json`,
`exp07_block_split_summary.json`, `cl_drive_summary.json`. This is the central reassurance this
audit was built to provide: **every headline number in the current documents traces cleanly to
a result file, and every result file's arithmetic is internally consistent** (e.g. Experiment
4's 890-run count independently verified by both design arithmetic and a raw line count).

One precision worth carrying into the paper explicitly: **Experiment 7's STEW row mixes two
different metrics across datasets, and this is already correctly caveated, not a bug.**
SEED-VIG's block-split comparison (`seed_vig_three_way()`) uses balanced accuracy throughout.
STEW's block-split comparison (`stew_three_way()`) reports `sev.per_subject_accuracy`, which is
**raw per-subject accuracy**, not balanced accuracy (confirmed: `exp07_block_split_summary.json`
shows `stew_rating.loso.mean = 0.6111...`, i.e. raw accuracy, while the separately-reported
`unit_metrics.loso.balanced_accuracy = 0.5514...` matches Experiments 1/5's number exactly).
`docs/results.md` already flags this with an explicit footnote asterisk. The paper must carry
the same footnote, in the same place, or a reader comparing Experiment 5's and Experiment 7's
STEW numbers side by side will think they disagree.

Siddhad et al.'s exact reported numbers were re-verified live (not from memory): 83.46% SEED-VIG
(vs. original TSception's 83.15%, tighter CI 0.24 vs. 0.36), STEW 95.93% (2-class) / 95.35%
(3-class): published in *Neural Computing and Applications*, vol. 38, article 360 (2026),
arXiv:2512.21747, journal and preprint numbers consistent. This resolves one open checklist item
(X.416-417) directly: the 95.93/95.35 split is confirmed to be 2-class/3-class respectively,
which docs/project_plan.md's current wording does not specify; worth adding that clarification when the
paper cites this number.

## X. Literature: status

Two claims independently re-verified live for this audit (see above): Siddhad et al.'s exact
numbers and venue, and the ScienceDirect/Del Pup Nested-LNSO paper's actual finding (confirmed:
N-LNSO is described as "the sole method capable of preventing data leakage" in that paper,
matching docs/project_plan.md's wording). **Not yet independently re-verified in this pass**: Brookshire et
al.'s exact 99.8% to 53.0% figures and CI, the original Cui et al. 78.35%/53.40% numbers, and
whether any other paper has run an experiment equivalent to this project's block-split design
(Experiment 7) or its real-earbud-hardware location test (Experiment 8): the novelty claims in
the earlier context-dump document rest partly on an absence-of-prior-work claim that has not
been freshly searched, only carried forward from earlier general knowledge. This is flagged as
remaining work, not asserted as done. No local PDFs or bibliography file exist anywhere in the
repository (confirmed by file search): every citation currently rests on prose in
`docs/decisions.md`/`docs/project_plan.md`, not on an archived source. Before submission, the four
remaining sources (Brookshire, Cui et al., the original STEW paper already partly quoted, and a
fresh novelty search) should get the same live-verification pass the two above just received.

## Y. Figures

All 7 figures (`fig1`-`fig7`, PNG+PDF) and their captions (`figures/captions.md`) were
re-checked for internal consistency during this audit: every statistic named in a caption
(p-values, CIs, sample sizes) matches its source JSON/CSV exactly; same files just verified
in sections P-W above. Panel letters, significance markers and per-subject strip-plot data are
all generated programmatically from the same result files in `figures/make_figures.py`: no
manually-typed numbers found anywhere in that script. Reading order and figure-to-experiment
mapping in `figures/README.md` is internally consistent with the actual figure contents.

## Z. Code, reproducibility

Covered fully in Audit findings 6, 7, 8. Summary: the *numbers* are reproducible from the
result files as they sit on disk right now (verified directly, not assumed), but the *pipeline*
that produced them is not yet reproducible by an outside reader, because there is no pinned
dependency list and no version-controlled commit to point to. These are the two concrete,
fixable gaps standing between "the numbers are right" (true, verified) and "this is a
reproducible study" (not yet true): worth closing before submission, and cheap to close: one
`requirements.txt` (or `pip freeze`) and one `git init && git add -A && git commit`.

---

## What this audit did NOT do (explicitly, so it isn't mistaken for done)

- Did not re-run any experiment script end-to-end to confirm the result files regenerate
  identically bit-for-bit (the code was read and its logic verified; execution was not
  repeated, since the recorded JSON/CSV outputs already match the code's own logic exactly and
  a full rerun of Experiment 4 alone costs real GPU-hours).
- Did not verify Brookshire et al.'s or Cui et al.'s exact figures live (see section X).
- Did not run a fresh novelty search confirming no prior paper has done an equivalent
  block-split or real-earbud-hardware experiment.
- The framing-effect significance test (Audit finding 2) *was* computed during this audit and
  is now recorded above with its exact numbers: this is the one piece of new analysis this
  audit produced beyond verification; everything else in this document is a trace back to
  code and results that already existed.
