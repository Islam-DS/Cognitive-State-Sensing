# Answers to the paper-readiness audit checklist (A-Z)

Direct answers to every numbered question in the paper-readiness audit, verified against
`src/*.py`, `experiments/exp01`-`exp08`, every file in `results/`, `docs/dataset_audit.md`,
`docs/decisions.md`, `figures/captions.md`, and the live installed environment, not
reconstructed from memory. Where a question cannot be answered from the project's own files,
that is stated explicitly rather than guessed. Full supporting detail, including the 8 issues
this pass surfaced that need action before drafting, is in `docs/paper_ground_truth.md`:
this file gives the direct answer to each numbered question; that one gives the reasoning and
exact file/line provenance.

---

## A. Overall project identity

**1.** Working title (not yet finalized): *"Honest Evaluation of EEG-Based Vigilance and
Mental Workload for Earable-Compatible Sensing."*

**2.** "Earable-compatible" means: channel montages are evaluated for compatibility with an
in-ear or near-ear form factor (channel count reduced toward earbud scale; on CL-Drive,
genuine consumer Muse earbud hardware is used directly). It explicitly does **not** mean the
lab montages are equivalent to a shipped device, or that any real-time or deployment claim is
being made: those are the two hardest boundaries in docs/project_plan.md section 5.

**3.** One-sentence contribution: an honest, subject-independent re-evaluation shows leakage
inflates an already-easy task rather than manufacturing skill from nothing; label framing
moves the reported number more than partitioning does; the leakage mechanism is subject
identity, not temporal adjacency (isolated by a purpose-built block-split design); and channel
count reduces toward earbud scale for free, with a real but scale-dependent location effect
confirmed on genuine consumer earbud hardware.

**4/5.** No venue is fixed. Working plan (not yet executed): an arXiv-style preprint,
6-8 pages, plus an appendix carrying the decision log and per-subject tables; chosen so page
count doesn't force cutting real content, and so it is directly usable as scholarship-portfolio
material.

**6.** Audience: primarily EEG/BCI and ML-methodology researchers; secondarily wearable-sensing
engineers. Written to be legible to a non-specialist reader (e.g. an admissions committee) as a
secondary benefit, but the paper's own prose should not address that audience directly: that
belongs in separate application material, not in the manuscript (see item 10, and the
personal/scholarship-narrative boundary already agreed).

**7.** No fixed limit; working plan is 6-8 pages main text.

**8/9.** 7 figures currently built and captioned (`fig1`-`fig7`); 2 more are planned but not
yet built: an end-to-end pipeline flowchart and a split-scheme diagram (LOSO vs. random-pooled
vs. block-pooled shown at the epoch level). Tables not yet drafted; at minimum the paper needs
a dataset-summary table, a hyperparameter table (GBT + EEGNet), and a headline-results table.
Supplementary material: yes, planned; the decision log (`docs/decisions.md`), the dataset
audit (`docs/dataset_audit.md`), and per-subject result tables.

**10.** Forbidden claims, verbatim from docs/project_plan.md section 5: (1) that EEG measures "focus,"
"understanding," or "learning" directly, only correlates of self-reported/behavioral states;
(2) any clinical or diagnostic claim; (3) that a lab montage is equivalent to an in-ear device;
(4) real-time deployment readiness; (5) accuracy superiority over prior work; the comparison
is about protocol, not which architecture wins.

## B. Scientific motivation

**11.** Original hypothesis: published high-accuracy numbers on SEED-VIG/STEW are inflated by
subject-dependent pooled evaluation, and honest leave-one-subject-out evaluation would reveal
substantially lower true accuracy; modeled directly on Brookshire et al.'s reported
99.8% to 53.0% collapse under subject-based holdout.

**12.** Leakage hypothesis, precise form: because epochs from the same subject can appear on
both sides of a randomly pooled train/test split, a model can key on stable, subject-specific
signal instead of genuine state signal, inflating pooled-split accuracy relative to a true
unseen-subject evaluation.

**13.** RQ2 (the earable question) was part of the project's original scope, not added later:
docs/project_plan.md section 3 lists it as one of the two questions the project answers from the start,
and nothing in `docs/decisions.md` suggests otherwise. What *was* added later, at the author's
explicit request, is CL-Drive/Experiment 8: a real-consumer-hardware extension of RQ2, not a
new question.

**14.** The framing effect is a discovered finding, not a prior expectation, in both direction
and magnitude. The underlying *comparison* (rating vs. lo/hi framing, run side by side under
both split protocols) was planned in advance (decision 4), specifically to separate framing
from partitioning as attribution sources, but nothing in decision 4 predicted the framing
effect would exceed the partition effect. State this precisely in the paper: comparison
pre-specified, result direction/magnitude not.

**15.** Experiment 7 was necessary because Experiment 6 was confounded: per-subject z-scoring
removed the identity signature *and* each subject's genuine, label-correlated absolute signal
level simultaneously, so a widened gap after stripping could not distinguish "identity isn't
the mechanism" from "the manipulation also damaged real signal." Experiment 7 was built to vary
temporal adjacency alone while holding identity constant, so the two explanations could
actually be told apart.

**16.** Experiment 8 (CL-Drive) was added later at the author's request, motivated
by wanting a genuine consumer-earbud-hardware test of the channel-location question that
SEED-VIG's constructed non-ear contrast could not settle on its own.

**17.** Primary contribution (layered, not singular): (a) confirmation and refinement of the
leakage thesis across three datasets and two model families; leakage closes an already-easy
gap rather than manufacturing skill; (b) the block-split design itself, as a reusable method
for separating identity-leakage from adjacency-leakage; (c) the framing-effect discovery.

**18.** Secondary contributions: the channel-count-reduces-for-free / location-latitude finding
(actionable for earbud hardware design); a real-consumer-hardware confirmation of a weak-but-
real location effect; the EEGNet training-loss diagnostic showing the honest ceiling reflects a
genuine task/label limit, not underfitting.

**19-21.** Confirmatory / pre-specified / hypothesis-confirming: Experiment 1 (RQ1, SEED-VIG),
Experiment 5's two partition-effect comparisons (RQ1, STEW), Experiment 7 (mechanism),
Experiment 8 Part A (RQ1 replication). Exploratory / multiple-comparison / hypothesis-refining:
Experiment 3 (5 pairwise channel comparisons), Experiment 4 Part B (6 comparisons),
Experiment 8 Part B (location comparison, n=18, explicitly flagged in its own write-up as
under-powered to be decisive). Hypothesis-refining specifically: Experiment 5's framing-effect
finding (refines "leakage inflates" into "leakage closes an already-easy gap"), Experiments
6 to 7 together (refine "identity is the mechanism" from a guess into a directly-tested,
corrected conclusion), Experiments 3 to 4 together (refine "no location effect" into "real at
6ch, undetectable by a weak instrument, gone at 2ch").

## C. Research questions and hypotheses

**22.** RQ1, verbatim (docs/project_plan.md section 3): *"How large is the gap between subject-dependent
and subject-independent evaluation on SEED-VIG and STEW, using identical preprocessing,
identical models and identical hyperparameters; changing only the data partitioning?"*

**23.** RQ2, verbatim: *"SEED-VIG records 17 EEG channels, six of which sit near the ear
(FT7, FT8, T7, T8, TP7, TP8). How much subject-independent performance survives when the
montage is reduced to that earable-plausible subset, and to smaller subsets within it?"*

**24/25.** Neither RQ1 nor RQ2 is stated as a formal null/alternative hypothesis pair in the
project's own documents, but each carries an implicit directional expectation: RQ1 expects
pooled accuracy to exceed LOSO accuracy by a significant margin; RQ2 expects a possible
channel-count/location-dependent curve, with **no committed direction**; docs/project_plan.md section 4
states explicitly that a small/no drop would "refute" the earable-specific version of the
thesis and be "equally worth reporting."

**26-29.** Experiment 2's hypothesis, Experiment 6's hypothesis, Experiment 7's hypothesis, and
Experiment 8's hypothesis are each stated verbatim in that experiment's own script docstring
(see `docs/paper_ground_truth.md`, section B/C, for the exact quoted text of each).

**30.** The framing effect should be presented explicitly as: *a discovered secondary finding,
emerging from a pre-specified attribution comparison, not itself a pre-registered hypothesis
about relative magnitude.*

**31.** Analyses that must be explicitly labeled exploratory in the paper: all 5 pairwise
comparisons in Experiment 3, all 6 named comparisons in Experiment 4 Part B, and Experiment 8
Part B's location comparison (n=18). See Audit finding 4 in `docs/paper_ground_truth.md` for
the full multiple-comparisons count (~22 tests project-wide, none corrected).

## D. Dataset: SEED-VIG

**32/33.** No URL is recorded anywhere in this project's own documents: a genuine gap.
Partial citation exists: `docs/decisions.md` names the EOG source paper as Zheng & Lu, "A
Multimodal Approach to Estimating Vigilance Using EEG and Forehead EOG," but full bibliographic
detail (journal, year, volume, pages) has not been compiled anywhere in this project and needs
to be added before submission; do not invent it without checking the primary source.

**34/35.** 23 recordings map to 21 distinct subjects; subjects 4 and 5 are each recorded twice
on different dates: `4_20151105_noon` / `4_20151107_noon`, and `5_20141108_noon` /
`5_20151012_night` (exact filenames, `docs/dataset_audit.md` section 1).

**36/37.** One file was checked in full detail (`1_20151124_noon_2.mat`): 1,416,000 samples at
200 Hz = 7080 s = 118 minutes, 885 epochs. Epoch-count consistency (`duration/8 == DE epoch
count == PERCLOS length == 885`) is confirmed for **all 23 files**, which indirectly confirms
all 23 recordings are the same duration, but each file's raw duration was not individually
spot-checked beyond that consistency assertion.

**38/39.** Epochs are non-overlapping, 8 seconds, built by `seed_vig_data.py::epoch()`
(`samples_per_epoch = sample_rate * 8`, data trimmed to an exact multiple, reshaped). Overlap
is exactly 0% by construction.

**40.** Units are not confirmed as calibrated µV: the audit describes them as "µV-like" based
on plausible range only (`docs/dataset_audit.md` section 4); this is stated there as not
independently verifiable from the file.

**41/42.** Reference electrode and montage/reference configuration are **not stored anywhere in
the `.mat` file** and are not knowable from this copy of the data: state this as a genuine
unknown in the paper, not as an omission to fix.

**43.** Channel ordering comes directly from the `EEG.chn` field in each file, read in
`seed_vig_data.py::load_raw()`; confirmed identical, in the same order, across all 23 files by
direct comparison (`docs/dataset_audit.md` section 3): `FT7, FT8, T7, T8, TP7, TP8, CP1, CP2,
P1, PZ, P2, PO3, POZ, PO4, O1, OZ, O2`.

**44-47.** No bad/flat channels found in any of the 23 files. No missing samples/NaNs found.
No recordings are excluded anywhere in the SEED-VIG pipeline: all 23 are used in every
experiment that touches SEED-VIG.

**48.** PERCLOS's own underlying computation (which eye-closure criterion, over what window) is
defined by the original dataset authors and is **not independently re-derived or verified from
primary source in this project**, only its statistical properties (continuity, range,
resolution) were audited from the shipped values.

**49.** Alignment to EEG: exactly one PERCLOS value per 8-second epoch, confirmed by the exact
match between epoch count and PERCLOS array length in every one of the 23 files.

**50/51.** The 0.5 binarization threshold is this project's own decision (decision 2), not a
dataset convention. The dataset's own original convention (also recorded in decision 2) is a
tertile split at 0.35/0.70 with a discarded middle band: this project deliberately keeps the
middle band as a third class rather than discarding it, and states why (discarding it would
introduce a second, unrelated inflation mechanism).

**52.** Exactly-0.5 samples are classified positive: the code is `(perclos >= 0.5)`, confirmed
directly in `experiments/exp01_seed_vig_partition_gap.py`. This exact operator has not been
stated in prose anywhere before this audit and should be added to Methods.

**53/54.** Per-subject positive-class fraction ranges from 8.14% to 83.62% (exact,
`per_subject_positive_fraction_range` in `seed_vig_partition_gap_summary.json`); aggregate
34.69% positive. No separate full per-subject table of exact counts exists as a standalone
artifact: it could be produced from the per-subject CSV if the paper wants one.

**55.** No prior preprocessing is documented in the file itself; whether the recording vendor
applied any amplifier-level filtering before the file was written is explicitly stated in
`docs/dataset_audit.md` as "not knowable from the data alone."

## E. Dataset: STEW

**56/57.** Original source: Lim, Sourina & Wang (2018), IEEE TNSRE 26(11):2106-2114; quoted
directly (with section numbers) in `docs/decisions.md` decisions 4 and 5, confirming the
label-binning convention and the 3-subject exclusion were both checked against the primary
text, not assumed. Full formal citation string should be assembled from this reference before
submission.

**58/59.** 48 subjects have signal; 45 have ratings (5, 24, 42 excluded). This exact exclusion
is independently corroborated by the original paper itself, section III-E, quoted verbatim in
decision 5: "we ignore data from S05, S24 and S42 as rating data was not available for these
subjects"; same three subjects, same stated reason, confirmed against the primary source.

**60/61.** Each `lo`/`hi` file is exactly `(19200, 14)` at an asserted 128 Hz to 150 s;
19200/128 = 150 exactly, which is the internal consistency check used, not an independent
confirmation of the 128 Hz figure itself.

**62.** Sampling frequency is **not stored in the STEW files themselves**: 128 Hz is asserted
from the original paper/external documentation only, stated explicitly as such in
`docs/dataset_audit.md` section 4.

**63/64.** Channel names for the 14-channel Emotiv EPOC montage are not stored in this copy of
the data either: asserted from external documentation, not verifiable from the files on disk.
Reference electrode: not stated anywhere accessible to this project.

**65-68.** STEW epoching: `stew_data.py::epoch()`, explicit length/step arguments, no silent
default. Core comparison uses 4.0 s, non-overlapping (0% overlap). A second, explicitly labeled
literature-faithfulness run uses 0.5 s step (87.5% overlap: (4.0-0.5)/4.0 = 0.875), matching the
literature's own recipe cited in docs/project_plan.md.

**69-73.** Ratings come from `ratings.txt` (1-9 scale, self-report). Rating to class binning is
1-3 low, 4-6 moderate, 7-9 high: quoted directly from the original paper, section III-C, not
inferred by this project. Lo/hi label is simply file identity: 0 for the `lo` file, 1 for `hi`.

**74.** Both framings use the same raw recordings: confirmed in `stew_dataset.py::build()`,
which loads the same `lo`/`hi` signal files and only changes how the label is derived from
them.

**75/76.** Unit-level distributions confirmed directly from `stew_partition_gap_summary.json`:
rating framing 42 low / 23 moderate / 25 high (n=90 units); lo/hi framing 45/45 exactly.

**77.** No subject-condition unit is dropped anywhere in the STEW pipeline for the core
analyses: 45 subjects × 2 conditions = 90 units used throughout.

**78.** Subject-condition as the independent statistical unit is justified directly in
`stew_evaluation.py`'s own module docstring: the label is a per-condition constant, not a
per-epoch measurement, so scoring at the epoch level would treat ~37 correlated windows per
unit as independent trials, understating variance by roughly two orders of magnitude
(decision 4's own stated reasoning).

## F. Dataset: CL-Drive

**79/80.** No URL or full citation recorded in this project's documents: same gap as SEED-VIG;
needs to be added from the dataset's own release documentation before submission.

**81/82.** Excluded: participants 1629 (missing complexity levels 6 and 9), 1744 (missing
7-9), 1868 (missing 8-9); exact IDs and missing levels confirmed both in
`src/cl_drive_data.py`'s `INCOMPLETE_PARTICIPANTS` constant and independently in
`docs/dataset_audit.md` section 6, matching exactly.

**83.** Two more participants (1314: 19108 NaN values; 1434: 33092 NaN values, in their
level-1 files) are kept, with individual affected 10-second epochs dropped
(`cl_drive_dataset.py::build()`'s `valid = ~np.isnan(windows).any(...)` check) rather than the
participants excluded.

**84/85.** Cognitive-load ratings are collected every 10 seconds per complexity level; EEG
epochs are built at exactly 10 s (`EPOCH_SAMPLES = 2560` at 256 Hz) aligned to that same
cadence: confirmed directly in `cl_drive_dataset.py`.

**86-88.** 9 driving-complexity levels (`LEVELS = range(1, 10)`). Low/mid/high bins: 1-3/4-6/
7-9, the same convention used for STEW's rating framing, chosen explicitly for
project-wide consistency (decision 9), not derived independently for CL-Drive.

**89-92.** Hardware: Muse EEG headband, 4 channels (TP9, AF7, AF8, TP10). Exact Muse hardware
model/version is not recorded anywhere in this project's documents: a gap to fill from the
dataset's own release documentation. TP9/TP10's "behind-ear" and AF7/AF8's "frontal"
interpretation is a standard Muse electrode-placement fact, not independently re-derived from
raw geometry in this project; it should carry a citation to the Muse hardware documentation or
the CL-Drive dataset paper directly, not be asserted bare.

**93.** 256 Hz is inferred from timestamp spacing (constant 1/256 s), not stored explicitly:
same caveat as CLARE.

**94/95.** ECG, EDA and gaze data are **never loaded or used anywhere in this project's
code**: confirmed by reading every `src/cl_drive_*.py` file; only EEG is touched. This is a
stated scope limitation (this project studies EEG specifically), not an oversight, and should
be one explicit sentence in the paper.

**96.** Driving-task confounds (e.g. physical movement artifact correlated with complexity
level, task-engagement effects unrelated to cognitive load per se) are not separately analyzed
anywhere in this project: a legitimate item for the Limitations section.

**97.** Subject-level class distribution for CL-Drive is not tabulated per-subject anywhere as
a standalone artifact; the aggregate distribution is confirmed exactly:
`[746, 1405, 611]` low/mid/high across 2762 epochs (`cl_drive_summary.json`).

## G. Dataset: CLARE

**98-104.** Confirmed entirely from `docs/dataset_audit.md`: CLARE's own README states 24
participants; 20 are present on disk, only 19 with any EEG data (participant 1936 has labels
and other modalities but no EEG file at all). 5 of the 19 EEG participants have incomplete file
sets; 6 of 19 have large NaN blocks in their session-0 files (up to ~58% of one file's cells).
CLARE is **completely excluded from every analysis in this project**: confirmed by the
absence of any `clare`-related import anywhere in `src/` or `experiments/`. In the paper, CLARE
should be discussed only in the Datasets section (as an audited-but-unused resource) and in
Future Work (as the remaining piece of RQ5, still blocked on an unresolved exclusion rule and
label definition, per decision 9's explicit deferral).

## H. Channel / earable definitions

**104-108.** "Ear-adjacent" (FT7, FT8, T7, T8, TP7, TP8) is a **project-internal
classification** applied to SEED-VIG's montage on 10-20-system anatomical grounds (these
positions sit nearest the ear canal in the standard layout): it is not a label the dataset
itself ships with, and the paper must say so explicitly rather than imply the dataset
designates these as "ear channels." SEED-VIG has no TP9/TP10 electrodes at all: its montage
and the 10-20 system it follows simply do not include that position; CL-Drive is the only
genuine TP9/TP10 test in this project for exactly that reason.

**109-115.** Channel subset ordering, narrowing anterior-to-posterior toward the ear canal
(ear: 6 to 4 to 2, ending T7/T8) and toward the occipital pole (non-ear: 6 to 4 to 2, ending O1/O2), is
given exactly in `experiments/exp03_seed_vig_channel_reduction.py`'s own docstring and
`CONDITIONS` dict. O1/O2 is chosen as "the classic posterior-alpha vigilance site in the
literature" (same docstring): **this specific claim currently carries no supporting citation
anywhere in the project's documents** and needs one attached before submission if a reviewer
is expected to accept it without independent support.

**116-119.** All montage subsets were fixed before running (exp03's docstring: "approved
before running, see docs/decisions.md"); no alternative, untested subsets are recorded
anywhere. Channel selection is never fit inside a training fold: it is a fixed, anatomical
column-selection operation applied identically regardless of split, so it introduces no
leakage risk by construction (confirmed: Welch band power is computed independently per
channel, so selecting columns from the full feature matrix is numerically identical to
recomputing from the restricted channel set; decision 3's own stated reasoning).

**120.** "Earable-plausible" (a montage subset that resembles what an earbud could physically
carry) vs. "real earbud hardware" (CL-Drive's actual consumer Muse device) is the exact
distinction the paper must preserve: SEED-VIG's reduced montages are the former only; CL-Drive
is the only instance of the latter in this project.

## I. Preprocessing

**121-146.** Full, precise pipeline description (this replaces a vaguer general description in
docs/project_plan.md: see Audit finding 1 in `docs/paper_ground_truth.md` for the exact contradiction
found and its resolution):

- **Feature-based (GBT) pipeline**: used for every dataset: raw signal to epoching to Welch PSD
  band power directly, **no band-pass filter, no notch filter, no ICA, no artifact rejection,
  no re-referencing, no baseline correction anywhere in this path.** This is identical between
  the honest and leaky arms in every experiment (same feature-extraction call, only the split
  differs downstream); confirmed by reading every dataset-build function.
- **EEGNet pipeline** (SEED-VIG only, Experiment 4): raw signal to one whole-recording
  zero-phase FIR band-pass filter, 0.5-45 Hz (`mne.filter.filter_data`, fixed cutoffs, applied
  identically regardless of subject or split) to epoching to per-channel z-scoring, statistics
  computed from the current fold's training portion only, applied to validation/test
  unchanged. No notch filter: the 45 Hz upper cutoff already excludes the 50 Hz mains line
  (stated in decision 8).
- No ICA, no EOG-based artifact removal, and no explicit bad-epoch/artifact-rejection step
  exists anywhere in this project's code, in either pipeline.
- Honest and leaky arms are preprocessing-identical within each model family (same function
  call on the same raw data; only the split assignment differs): this was independently
  re-confirmed for this audit, not just asserted.
- Preprocessing happens either entirely before any split exists (band power, deterministic, no
  fitted statistics) or strictly inside the training portion of the current fold only (EEGNet's
  z-scoring): confirmed by reading the exact code path, with disjointness assertions present
  in `eegnet_train.py`.

## J. Epoching and temporal structure

**147-160.** Epoch lengths: SEED-VIG 8 s (fixed by PERCLOS's own label resolution, not a free
choice); STEW 4 s core / 0.5 s step for the literature-faithfulness arm only; CL-Drive 10 s
(matches the label file's own cadence exactly). SEED-VIG and CL-Drive have zero overlap by
construction; only STEW's separate, explicitly-labeled faithfulness run overlaps, and only
because the literature's own protocol does. No epoch boundary can cross a split boundary within
its own dataset by construction: every splitter operates on whole epochs, never sub-epoch
samples. Experiment 7's block sizes (120 s / 15 epochs SEED-VIG, 20 s / 5 epochs STEW) were
fixed before running (confirmed in both the experiment script's docstring and
`docs/decisions.md`'s dedicated Experiment 7 section): **no block-size sensitivity analysis
was run**; this is a single, a priori choice, not swept, and should be named as such if a
reviewer asks whether the result depends on the specific block size chosen. `GroupKFold` groups
on block id (a string key combining recording/subject-condition identity and a within-recording
block index: `ev.compute_block_ids`); a recording's final, possibly-shorter block is kept as
its own smaller block, never merged or dropped: a detail not previously stated in prose.
Random seed for GroupKFold: none needed (GroupKFold has no shuffle parameter; its split is
deterministic given group order).

## K. Feature extraction

**161-183.** `scipy.signal.welch(epochs, fs=sample_rate, nperseg=min(n_samples, sample_rate*2),
axis=1)`, **window and noverlap are left at scipy's own defaults (Hann window, 50% segment
overlap)**, never stated explicitly anywhere in this project's prose before this audit (Audit
finding 5), must be written out explicitly in the Methods section. `nperseg` is 2 seconds of
data (`sample_rate * 2`), or the full epoch length if shorter. Band boundaries, exact and
half-open (`[lo, hi)`): delta 1-4 Hz, theta 4-8 Hz, alpha 8-13 Hz, beta 13-30 Hz, gamma
30-45 Hz. Log transform is base-10 (`log10`, not natural log), with a `1e-12` additive epsilon
purely to avoid a `log(0)` edge case, not load-bearing in practice. Feature layout is
channel-major (all 5 bands for channel 0, then channel 1, ...): confirmed exactly by
`features.py::feature_names()`. Dimensionality: SEED-VIG 17×5=85 (confirmed:
`"n_features": 85` in the summary JSON), STEW 14×5=70, CL-Drive 4×5=20. **No feature scaling
and no feature selection anywhere** in the GBT pipeline, confirmed absent from every dataset-
build and experiment script: a defensible, stateable choice (tree-based models do not need
feature scaling), not an oversight, and should be one explicit sentence in Methods rather than
silence.

## L. Baseline model (GBT)

**184-200.** `HistGradientBoostingClassifier(max_iter=200, random_state=0)`: every other
hyperparameter left at scikit-learn 1.8.0's own defaults (learning_rate=0.1, max_leaf_nodes=31,
max_depth=None, min_samples_leaf=20, l2_regularization=0; scikit-learn's own automatic
early-stopping behavior for larger datasets was not independently re-verified for this audit
and should be checked directly against the installed version if a reviewer presses on it).
Chosen for simplicity and because it needs no feature scaling or extensive tuning, consistent
with the project's stated preference for a small, legible codebase (Rule 2), not because it
was benchmarked against Random Forest/XGBoost and won; no such comparison exists anywhere in
this project. **No hyperparameter tuning was performed anywhere, on any dataset**: the exact
same `MODEL_PARAMS = dict(max_iter=200, random_state=0)` literal appears byte-identical in all
six GBT-based experiment scripts (exp01, 03, 05, 06, 07, 08), confirmed by direct comparison.
No nested tuning, no held-out-subject influence on any hyperparameter, no dataset-specific
configuration anywhere.

## M. EEGNet

**201-230.** Braindecode 1.8.1 (confirmed live from the installed environment). Exact
architecture parameters: cross-checked two independent ways (project's own decision-log prose,
and direct introspection of the installed `EEGNet.__init__` signature and source): F1=8, D=2,
**F2=16** (resolved internally as `F1*D` when left `None`; confirmed by reading the class
source directly, not assumed), kernel_length=64, depthwise_kernel_length=16, pool1/pool2
kernel size 4/8, dropout 0.25, activation ELU, batch-norm momentum 0.01 / eps 0.001. Training:
Adam, lr 1e-3, batch size 64, max 150 epochs, early stopping on validation loss with patience
20, CrossEntropyLoss. No weight decay set beyond Adam's own default (0), no LR scheduler, no
class weighting, no data augmentation: confirmed absent from `eegnet_train.py`. **This table
matches `docs/decisions.md`'s stated values exactly: no mismatch found** between documented
and actually-installed/actually-used hyperparameters. 10 seeds for Part A, 5 for Part B: a
deliberate asymmetry, since Part A (the partition-gap question) is what the project's central
claim rests on, Part B (channel reduction) is explicitly treated as exploratory by comparison
(decision 8's own stated reasoning). 890 total runs is exact, verified two independent ways:
design arithmetic (Part A LOSO 10×21=210, Part A pooled 10×5=50, Part B LOSO 6×5×21=630,
total 890) and a direct line count of `results/exp04_checkpoint.jsonl` (`wc -l` to 890,
confirmed live for this audit). 21.5 GPU-hours is the project's own reported estimate (from the
docs/project_plan.md motivating context); this audit did not independently re-sum every run's `elapsed_s`
field to re-verify that total figure exactly: flagged as not independently re-derived, though
the underlying per-run timing data exists in the checkpoint file if an exact re-derivation is
wanted. All 890 models trained from scratch; no pretrained initialization anywhere in the
codebase. Input tensor shape: `(n_epochs, n_channels, n_times)` float32
(`eegnet_data.py::build_raw_epochs()`). GPU: confirmed live, NVIDIA GeForce RTX 3050 Laptop
GPU, 6 GB, CUDA 12.6.

## N. Evaluation protocols

**231-251.** Pooled ("leaky") arm: `sklearn.model_selection.StratifiedKFold(n_splits=5,
shuffle=True, random_state=0)`, stratified on the label **at the epoch level**, deliberately;
this is what reproduces the literature's own protocol (docs/project_plan.md section 7, decision 7), not
an oversight. Out-of-fold predictions from all 5 folds are aggregated before any per-subject
score is computed (confirmed directly in `ev.run_pooled_cv`'s code), so each subject's pooled
score draws on effectively all of their own epochs. LOSO:
`sklearn.model_selection.LeaveOneGroupOut`, exactly one subject per test fold; a subject with
multiple recordings (SEED-VIG 4/5) is always kept together, since grouping is on subject id,
never recording id; confirmed in `seed_vig_data.py::subject_id()` and its use throughout.
Block-pooled: `GroupKFold(n_splits=5)` on block id, used only in Experiment 7. `GroupKFold`
was chosen (over, say, a custom block-aware splitter) specifically because it already
guarantees whole-group (whole-block) assignment without any hand-written logic: consistent
with Rule 2's preference for library machinery over custom implementations. Folds are **not**
shared/reused across model families: EEGNet's 10/5 seeds each independently rebuild the entire
fold pipeline (fold RNG and model-init RNG share the same seed value per run, confirmed in
`eegnet_train.py`). `assert_group_disjoint` is called as an actual runtime assertion inside
`run_loso` after every fold split, and inside `eegnet_train.py`'s inner validation carve-out:
confirmed as executable code, not only a documentation claim. Preprocessing, feature
extraction, and normalization all happen either before any split exists at all (deterministic
band power) or strictly inside the current fold's training portion only (EEGNet's z-scoring,
via `eegnet_train.py::normalize`, called only on `X[train_idx]`). Channel selection is a fixed
anatomical operation, never fit inside a fold (see H.116-119 above). Hyperparameters are never
tuned against any held-out subject anywhere in the project, for either model family.

## O. Statistical analysis

**252-282.** Balanced accuracy is the primary metric because raw accuracy is provably
misleading here: SEED-VIG subject 2's chance is 91.9%, raw LOSO accuracy is 89.7% (**below**
chance), balanced accuracy 0.520 correctly reveals near-random performance (decision 2's own
worked example, independently re-confirmed against the stored per-subject fraction range for
this audit). Chance level (`ev.chance_level`) is **always the majority-class frequency actually
observed in the specific evaluated label array, never an assumed uniform 1/k or flat 50%.**
This precisely explains three numbers that otherwise look arbitrary: SEED-VIG's 21-way identity
chance is 8.7% (not 1/21≈4.8%) because subjects 4/5 have double the epochs of everyone else, so
the majority class in the stratified 20%-held-out test split is ≈2/23; STEW rating chance is
46.7% because 42/90 units are "low"; CL-Drive's `cl_drive_summary.json` "chance" field (0.5087)
is the raw-accuracy majority-class figure, explicitly and correctly distinguished elsewhere in
this project's docs from the 1/3=0.333 three-class chance used for balanced-accuracy
comparisons; the paper must preserve this exact distinction, not conflate the two chance
figures. Wilcoxon signed-rank (`scipy.stats.wilcoxon`, two-sided, default zero-handling) for
every paired comparison in the project, never one-sided. **No correction for multiple
comparisons is applied anywhere**: see Audit finding 4 for the full count (~22 tests
project-wide) and which specific comparisons would/would not survive a conservative Bonferroni
correction. Bootstrap: 10,000 resamples, percentile method (2.5/97.5 percentiles),
subject-level resampling with replacement (`ev.bootstrap_ci`, confirmed in its actual code, not
only its docstring). STEW's cluster-bootstrap additionally carries each resampled subject's
full unit set along together, specifically to avoid pseudo-replication from independently
resampling a subject's lo/hi units (`stew_evaluation.py::cluster_bootstrap_ci`). **No
standardized effect sizes (e.g. Cohen's d) are computed anywhere**, only raw mean differences
and their CIs. All analyses whose comparison was planned before running are listed in
B.19-21/C.31 above; the framing effect's specific magnitude finding was not planned (same
answer as B.14/C.30).

## P-W. Per-experiment exact numbers

Every headline number quoted in `docs/results.md` and `figures/captions.md` was independently
re-derived from its underlying JSON/CSV file for this audit and matched **exactly**, to full
floating-point precision: see `docs/paper_ground_truth.md`, section "P-W," for the full
verification statement and the one precision worth carrying forward explicitly: Experiment 7's
STEW row reports **raw per-subject accuracy** (0.611 for rating LOSO), not balanced accuracy
(0.551, matching Experiments 1/5); already correctly footnoted in `docs/results.md`, and the
paper must carry the same footnote in the same place. Below are the headline figures only, by
experiment; full per-subject arrays live in the named CSV/JSON files, not retyped here.

- **Exp 1**: LOSO 0.655, pooled 0.797, gap +0.143 (95% CI [0.094, 0.194], p=9.5×10⁻⁶), 21
  subjects, 20355 epochs, 85 features. *(`seed_vig_partition_gap_summary.json`)*
- **Exp 2**: 99.3% identity accuracy vs. 8.7% chance, 21-way, stratified 80/20 within-subject
  split (not LOSO, by design: see C.26). Weakest single channels are exactly the six
  ear-adjacent ones (49.8-56.6%); strongest are posterior/parietal (62-64%).
  *(`seed_vig_identity_probe_summary.json`)*
- **Exp 3**: all 7 montages land in 0.645-0.665 balanced accuracy; every pairwise comparison
  non-significant (p=0.18-0.87). *(`seed_vig_channel_reduction_summary.json`)*
- **Exp 4**: Part A; EEGNet LOSO 0.643, pooled 0.762, gap +0.119 (95% CI [0.086, 0.154],
  p=1.9×10⁻⁶); ceiling statistically indistinguishable from GBT's. Part B: ear-6 vs. non-ear-6
  significant (0.659 vs. 0.607, p=0.0004); ear-2 vs. non-ear-2 not (0.633 vs. 0.632, p=0.79).
  890 runs, stopping epoch mean 36.6/median 29, 0/890 hit the 150-epoch cap.
  *(`exp04_summary.json`)*
- **Exp 5**: rating LOSO 0.551 (95% CI [0.457, 0.646]), pooled exact 1.000, gap +0.389
  (p=1.2×10⁻⁷); lo/hi LOSO 0.900 (95% CI [0.833, 0.956]), pooled 1.000, gap +0.100 (p=0.0027).
  Framing effect (balanced accuracy): +0.349 descriptive; **paired-tested version (raw
  accuracy): +0.289, 95% CI [0.211, 0.367], p=8.9×10⁻⁷**; computed for this audit, see
  Audit finding 2. *(`stew_partition_gap_summary.json`, plus the framing-effect computation
  run directly against `stew_partition_gap_per_subject.csv` for this audit)*
- **Exp 6**: gap widened after identity-stripping in all three comparisons (SEED-VIG
  0.143 to 0.155; STEW rating 0.389 to 0.511; STEW lo/hi 0.100 to 0.244); confounded, not decisive
  (see B.15). *(`exp06_identity_stripping_summary.json`)*
- **Exp 7**: SEED-VIG block-pooled 0.781 recovers 89% of the full gap (block−LOSO +0.127, 95%
  CI [0.078, 0.179], p=3.1×10⁻⁵); STEW block-pooled and random-pooled land on the identical
  exact 1.000 ceiling in both framings. *(`exp07_block_split_summary.json`)*
- **Exp 8**: Part A; LOSO 0.408, pooled 0.562, gap +0.154 (95% CI [0.093, 0.211], p=0.0005),
  18 subjects. Part B: behind-ear 0.400 vs. frontal 0.352, diff +0.048 (95% CI
  [-0.001, 0.093], p=0.038: bootstrap barely includes zero, Wilcoxon nominally significant,
  state both numbers rather than picking one); all-4 vs. behind-ear alone not significantly
  different (p=0.47). *(`cl_drive_summary.json`)*

## X. Literature and prior work

**414-433.** Two claims were independently re-verified live for this audit (not from memory):
Siddhad et al.'s exact numbers and venue (confirmed: 83.46% SEED-VIG vs. original TSception's
83.15%, tighter CI 0.24 vs. 0.36; STEW 95.93% 2-class / 95.35% 3-class; published in *Neural
Computing and Applications*, vol. 38, article 360, 2026, arXiv:2512.21747, journal and preprint
numbers consistent); **this resolves item 416/417 directly and adds a clarification docs/project_plan.md
currently lacks: the 95.93/95.35 split is 2-class/3-class respectively.** The
"ScienceDirect S001048252500959X" Nested-LNSO paper was also re-verified live and confirmed to
be the **same paper** as "Del Pup et al. 2025, arXiv:2505.13021," already separately cited in
`figures/README.md` for the per-subject strip-plot convention; **these two citations in this
project's own documents must be merged into one bibliography entry** (Audit finding 3); citing
one paper twice under unrelated-looking labels reads as an uncorrected bibliography. **Not yet
independently re-verified in this pass**: Brookshire et al.'s exact 99.8%/53.0% figures and CI,
Cui et al.'s 78.35%/53.40% figures, and a fresh search confirming no prior paper has run an
equivalent block-split design (this project's Experiment 7) or an equivalent real-earbud-
hardware location test (Experiment 8); the novelty claim currently rests partly on general
background knowledge, not a fresh confirmatory search, and should get one before the paper
asserts novelty on those two points specifically. No local PDFs or bibliography file exist
anywhere in this repository: every citation currently rests on prose in this project's own
markdown docs, not an archived primary source.

## Y. Figures and tables

**434-453.** All 7 figures (`fig1`-`fig7`, PNG+PDF) exist with full captions in
`figures/captions.md`. Every statistic named in a caption was independently re-checked against
its source JSON/CSV for this audit and matches exactly. Panel letters, significance markers,
and every per-subject point plotted are generated programmatically in
`figures/make_figures.py` directly from the result files: **no manually-typed numbers found
anywhere in that script.** Suggested reading order (`figures/README.md`): fig7 to fig1 to fig6 to 
fig5 to fig3 to fig2 to fig4. No central single "most important" figure has been formally chosen
yet: fig1 (the headline partition gap, all four dataset/framing combinations) is the natural
candidate for a hero figure if the paper needs one figure to lead with. **Items 454-456 (the
two new diagrams) remain to be built**: an end-to-end pipeline flowchart, and a split-scheme
diagram showing LOSO/random-pooled/block-pooled at the epoch level (this second one is judged
the single most valuable new figure, since it can make the entire leakage argument legible
before a reader reads any text). The earbud "vision" diagram stays entirely outside the
empirical paper, reserved for scholarship-application material only: this is already a
locked decision, not open for reconsideration inside the paper's own scope, per the boundaries
in item 10 above.

## Z. Code, reproducibility, final audit

**457-495.** Every file named in questions 457-473 was read directly for this audit (`src/`,
`experiments/exp01`-`exp08`, every `results/*.csv`/`*.json`); there are no separate
"configuration files" beyond the constants defined at the top of each experiment script
(no YAML/JSON config layer exists: configuration is in-code, consistent with Rule 2's
small-codebase preference). Exact environment versions, queried live for this audit: Python
3.14.0, MNE 1.13.0, scikit-learn 1.8.0, SciPy 1.16.3, NumPy 2.3.4, pandas 2.3.3, PyTorch
2.13.0+cu126, Braindecode 1.8.1, CUDA 12.6, GPU NVIDIA GeForce RTX 3050 Laptop 6 GB.
**This project is not a git repository**: `git status` returns "not a git repository";
there is no commit hash, and therefore no answer to "which commit produced these results"
(items 475, 495) beyond "the current state of the files on disk as of this audit." **No
`requirements.txt`/`environment.yml`/`pyproject.toml` exists anywhere**: the version table
above exists only because it was queried live for this audit and should be pinned into an
actual file before submission. Results were **not** regenerated end-to-end from the code
during this audit (the code's logic was read and verified against the stored outputs, and
matched exactly; a full rerun (especially Experiment 4's 890 EEGNet runs) was not repeated,
since it costs real GPU-hours and the stored outputs are already independently confirmed
correct by direct code inspection). All 7 figures are reproducible from the stored result
files (`figures/make_figures.py` pulls directly from `results/*.csv`/`*.json`, confirmed by
reading the script). **Every number checked for this audit traces to a result file**: none
were found to be untraceable, hand-typed, or inconsistent with the code that should have
produced them. No manually-corrected results were found anywhere (Experiment 1's documented
80/20 to 5-fold correction was a full methodological rerun with both versions kept on record, not
a hand-edit of a number). Discarded analyses: none found as abandoned dead ends in the
codebase; every experiment script present corresponds to a result file and a section in
`docs/results.md`. One methodological decision was explicitly made *after* seeing an
intermediate result and is fully documented as such: Experiment 1's pooled-arm redesign
(single 80/20 split to stratified 5-fold), triggered by the asymmetry becoming visible once
Experiment 4 needed a comparable design; documented in `docs/decisions.md` decision 8 and
`docs/results.md`'s Experiment 1 section, with the corrected numbers used everywhere. No hidden
hyperparameter searches exist anywhere (L.194-200, M confirm fixed, unsearched settings
throughout). No unpublished negative results were found held back: Experiment 6's null/
confounded result and Experiment 3's flat/ambiguous result are both reported fully and
prominently, not suppressed. No alternative preprocessing pipeline was found tried and
discarded for giving an inconvenient answer: the one pipeline difference that exists (GBT's
unfiltered signal vs. EEGNet's filtered signal) is a deliberate, documented design choice
(decision 8), not a discarded alternative. **Remaining inconsistencies between
`docs/results.md`, figures, CSVs and code: none found** beyond the eight items already listed
under Audit findings, all of which are gaps in stated precision or missing follow-up work, not
numerical contradictions. `docs/decisions.md` and `docs/dataset_audit.md` are both internally
complete and current as of this audit; `figures/captions.md` is final and verified consistent
with its source data. No GitHub repository exists (see above); "the frozen final analysis" is,
at present, definable only as "every file in this working directory as it stood when this
audit was written": initializing git and committing that exact state is the concrete,
cheap fix that would give this project an actual answer to that question going forward.
