# Decisions

This file records each choice made under Rule 3: the question, the options considered,
what was chosen, and the reason. It is written as prose a reviewer could read, and it is
the basis for the eventual methods section. Entries are added as decisions are made, not
retroactively rewritten as understanding improves: a superseded decision gets a new entry
that says so, rather than a silent edit.

## Decision 1: subject grouping in SEED-VIG

SEED-VIG's 23 recordings correspond to 21 distinct subjects; subjects 4 and 5 were each
recorded twice, on different dates. Every split in this project is built from a `groups`
array keyed on the numeric subject id parsed from the filename, never on the filename or
recording index itself, and splits are constructed with `sklearn`'s group-aware splitters
(`LeaveOneGroupOut`, `GroupKFold`) rather than by hand. This makes cross-group leakage
structurally impossible rather than merely checked for: a group-aware splitter cannot place
two rows sharing a group id on opposite sides of a fold. As defense in depth, the shared
evaluation harness additionally asserts, after any split is built, that the train and test
group sets are disjoint: this lives in the harness itself, not in individual experiment
scripts, so no experiment can omit it by accident.

Both sessions from subjects 4 and 5 are kept. The unit of statistical inference is the
subject (per the working agreement in section 7), so a repeated subject's paired score is
one number regardless of whether it is computed from 885 or 1770 held-out epochs; dropping
a session to force equal epoch counts across subjects would discard real data in exchange
for a balance property that does not actually affect per-subject inference. A supplementary
robustness analysis (repeating the headline comparison with one session per repeated
subject dropped, to confirm the reported gap does not depend on this choice) is recorded
as an optional analysis to run once the core pipeline is working, not now.

## Decision 2: PERCLOS thresholding

PERCLOS in this copy of SEED-VIG is continuous over [0.0221, 1.0] with no stored cut
points, and the literature applies at least three different conventions: a single binary
threshold at 0.5, a tertile split at 0.35/0.70 (the original SEED-VIG convention, awake /
tired / drowsy) with the middle band discarded, and outright regression.

Classification is the primary analysis, not regression. The project's central claim is
that published *accuracy* figures are inflated by the evaluation protocol; for that claim
to land, the reported numbers here have to sit on the same axis as the ones being
challenged. A result stated as "the published 83% becomes 70% under an honest split" makes
direct contact with the literature; a result stated only as an R² value does not, however
methodologically cleaner it is. Classification is run at two thresholds (binary at 0.5,
and tertile at 0.35/0.70) with the tertile scheme's middle band **kept as a third class**
rather than discarded. Discarding the middle band removes exactly the epochs a classifier
would find hardest, which inflates accuracy by a mechanism that has nothing to do with
split leakage; reporting this as a two-class awake-vs-drowsy problem with the ambiguous
middle removed would let a second, unrelated form of inflation ride along inside a study
whose purpose is to expose the first one. This observation (that class purification and
split leakage are two independent inflation mechanisms, and that some fraction of any
literature number using the discard convention is attributable to the former) is treated
as a result in its own right and is reported prominently, not filed as a footnote.

Regression on raw PERCLOS is retained as a robustness layer: if the size and direction of
the subject-dependent versus subject-independent gap is consistent whether the label is
binarized, tertiled, or left continuous, that is direct evidence the headline finding is
not an artifact of where the cut point was drawn.

### Refinement: balanced accuracy as the primary classification metric

Experiment 1 (`experiments/exp01_seed_vig_partition_gap.py`) surfaced a concrete reason to
prefer balanced accuracy over raw accuracy as the headline classification metric, rather
than the general imbalance concern that motivated checking in the first place. Per-subject
positive-class fraction at the 0.5 cutoff ranges from 8.1% to 83.6% (aggregate: 34.7%), so
the majority-class chance level varies sharply by subject rather than sitting near 50%.
Subject 2 makes the case directly: under leave-one-subject-out, chance for that subject is
91.9% (their PERCLOS is almost always above 0.5), and the model's raw accuracy is 89.7% (*below* chance) while its balanced accuracy is 0.520, essentially the floor. Read as raw
accuracy alone, subject 2 would appear to be one of the stronger results in the table; it is
in fact one of the weakest, and only balanced accuracy (or an equivalent chance-invariant
metric such as ROC-AUC) makes that visible.

Balanced accuracy is therefore reported as the primary classification metric throughout
this project, with raw accuracy and the properly computed chance level (never assumed to be
50%, per section 7) reported alongside it for comparability with the published literature.
This does not reopen the classification-versus-regression choice above; it settles which
classification metric is trusted when the two disagree, and it is settled by the data this
project actually produced rather than by reasoning in advance.

## Decision 3: features from raw signal versus the precomputed `DE/` arrays

All modeling in this project uses features recomputed from `Raw_Data`, through one shared
feature-extraction function used by every research question. The precomputed `DE/psd_*`
and `de_*` arrays are used only as a correctness check: recomputed band power on the full
17-channel montage is expected to correlate closely with the shipped values, and a failure
to do so would indicate a bug in the recomputation, not a decision to switch feature
sources.

RQ1's validity rests on its two arms being identical in every respect except the data
partition. Had RQ1 used the shipped `DE/` arrays while RQ2 recomputed features from
`Raw_Data` restricted to a channel subset (which RQ2 must do regardless, since the
precomputed arrays carry no channel-subset option) the project's two headline results
would come from two different feature pipelines, one of which (the vendor toolbox that
produced `DE/`) has parameters, and possibly artifact-handling steps, that are not
documented in the file and were not independently verified in the audit. Any discrepancy
between RQ1 and RQ2 would then be inseparable from a difference in pipelines rather than
attributable to the phenomenon under study. Recomputing everything through one function
also means every number in this study, not just RQ2's, comes from code that can be read
and checked, which is worth more than the time saved by reusing the shipped arrays.

## Decision 4: STEW label definition

Two framings of the STEW label exist in practice: `lo` versus `hi` file identity (rest
versus task), and the 1–9 self-report rating, binned into ordinal classes. The
rating-based framing is the primary analysis; `lo`/`hi` is retained as an explicitly
labeled secondary comparison, run under both split protocols specifically because it is
the framing closest to the recent 95%+ figures cited in section 2: the two framings, run
side by side under both protocols, produce a stronger, more attributable statement than
either alone: whether a number looks inflated because of what was being classified, because
of how the split was built, or both.

The rating-based binning is **1–3 as low, 4–6 as moderate, 7–9 as high**. This is not
inferred or attributed secondhand: it is quoted directly from Lim, Sourina & Wang (2018),
section III-C ("One can perceive a rating of 1–3 as low (lo) workload, 4–6 as moderate (mi)
workload and 7–9 as high (hi) workload") and confirmed again in section III-F, where the
same thresholds are used to convert regression output to labels before computing the 69%
accuracy / κ = 0.46 result cited in this project's motivating evidence (docs/project_plan.md section
2). This project's original attribution of this binning to that paper was correct, but had
not been checked against the source at the time it was written; it has now been verified
against the primary text rather than asserted from memory, and is stated here with the
citation for exactly that reason.

Reading the source paper more closely changes how the 69% figure should be framed in this
project's comparison. It is not a subject-dependent, pooled-and-leaked number: the paper's
classification protocol used a single 80/20 split **by subject** (36 subjects for feature
selection and training, 9 held out for testing), with 4-second, 1-second-step sliding
windows (75% overlap) built from PSD features. That is closer in spirit to a single-fold
subject-independent evaluation than to the pooled random splits this project is built to
critique. The comparison this project should draw for STEW is therefore not "the original
paper's number was inflated by subject leakage and ours corrects it": the original paper
did not have that particular flaw. The more accurate statement is that the original,
already reasonably honest 69% sits far below the 95%+ figures reported by later work, and
that gap is better explained by some combination of an easier label framing (`lo`/`hi`
rather than rating-based), aggressive window overlap interacting with whatever split those
later papers used, and possibly pooled-subject leakage in the later work, which is exactly
what running both label framings under both split protocols, per this decision, is designed
to disentangle.

### A consequence that follows from this framing, not from the split protocol

In the rating-based framing, every epoch drawn from a single subject's `lo` recording
carries that subject's one `lo` rating, and likewise for `hi`; the rating is a per-subject,
per-condition constant, not a per-epoch measurement. With 45 subjects carrying a rating (48
have signal; see decision 5) and two conditions each, this yields **90 independent
self-report labels in total**: confirmed directly against `ratings.txt`, which has exactly
45 lines, each with exactly three fields (subject id, `lo` rating, `hi` rating), covering
subjects 1–48 except 5, 24 and 42. This matches the arithmetic given when this decision was
raised, and it is independently corroborated by Lim, Sourina & Wang (2018) itself, section
III-E: "for study 2, we ignore data from S05, S24 and S42 as rating data was not available
for these subjects"; the same three subjects, for the same reason, confirmed from the
primary source rather than only from the file on disk.

Two consequences follow, and both must be visible in the design rather than discovered in
the results section.

First, a subject-independent classifier trained on rating-based labels is, in the limit,
learning to predict a per-subject constant it has never seen for that subject: a
genuinely hard problem, structurally different from within-subject epoch classification.
This is a plausible and legitimate reason the original paper's honest-ish, subject-based
evaluation topped out near 69% while framings closer to `lo`/`hi` file identity report
95%+: not only because of split leakage, but because rest-versus-task is a real, learnable
signal in a way that a stranger's unseen subjective rating is not. This strengthens this
project's argument rather than weakening it, and should be stated as such.

Second, statistical power for any STEW rating-based result must be reasoned about in terms
of 90 labels (or 18, for whichever 9-subject test fold a single-holdout evaluation happens
to draw), not in terms of the tens of thousands of epochs the array shapes suggest. A
worked example: the original paper's own 69%/κ = 0.46 figure, and its confusion matrix, are
computed over roughly 2,600 window-level predictions on the test set, but those windows
are generated by only 9 test subjects × 2 conditions, i.e. 18 independent labels. Reporting
a confidence interval or significance test on that figure as though it reflects 2,600
independent trials would be the same category error this project exists to criticize,
applied to variance rather than to leakage. Any confidence interval, bootstrap or paired
test this project reports for STEW's rating-based framing is computed at the
subject-condition level (n ≤ 90, or n equal to whatever held-out set a given fold uses),
never at the epoch level.

## Decision 5: STEW subjects without ratings

Subjects 5, 24 and 42 are excluded from all STEW analyses, not only the rating-based one.
Applying 48 subjects to the `lo`/`hi` framing and 45 to the rating-based framing would make
every comparison between the two framings ambiguous about whether an observed difference
came from the label definition or from a change in cohort. Methods wording: "Subjects 5, 24
and 42 were excluded from all STEW analyses; their EEG recordings are present but the
released `ratings.txt` contains no self-report for them, and no imputation was attempted.
The working STEW cohort is therefore 45 subjects." This exclusion is independently
consistent with the original dataset paper's own practice, which excludes the same three
subjects from its rating-based study for the same stated reason.

## Decision 6: epoch length and overlap for STEW

SEED-VIG's epoch length is fixed at 8 seconds by its own PERCLOS label resolution and is
not a free choice. STEW's is. Overlap interacts with the leakage question this project
studies through a distinct mechanism from subject-identity leakage: windows generated with
a short step size and then split by pooled random assignment place near-duplicate windows
on both sides of the split, letting a model see near-copies of test data during training;
a form of leakage that has nothing to do with whether subject identity is shared across the
split. Applying different overlap settings to RQ1's two arms would let this effect vary
between arms along with the partitioning scheme, so that the measured gap between arms
would conflate window leakage with subject leakage and could no longer be attributed to
partitioning alone, which is the premise the whole comparison depends on (section 7).

RQ1's core paired comparison therefore uses one fixed, non-overlapping epoching scheme,
applied identically to build a single epoch pool that is then split two different ways:
randomly per epoch for the subject-dependent arm, by subject for the subject-independent
arm. Nothing about overlap differs between the two arms because there is no overlap; the
only variable between them is which epochs land in which split.

A separate, explicitly labeled faithfulness run (decision 7) rebuilds STEW epochs using the
literature's own overlap recipe and reproduces that paper's exact pooled split. Placed next
to the clean, non-overlapping subject-dependent number and the subject-independent number,
the three together separate how much of any inflation comes from window overlap and how
much from subject leakage, which is a stronger result than either number in isolation.

**This assumption was tested in Experiment 5 and only partly held up.** The premise above (that overlap is a serious, separately worth-guarding-against leakage channel) turns out to
be correct in structure but small in magnitude on STEW. Isolated under LOSO, where partition
leakage is structurally absent regardless of overlap, overlap's own contribution was +0.033
balanced accuracy on the rating framing (95% CI [0.000, 0.078], p = 0.083, not significant)
and −0.022 on lo/hi (95% CI [−0.078, 0.033], p = 0.48, no detectable effect). Partitioning
dominates STEW's inflation by a wide margin; overlap, measured on its own, does not. Whether
overlap contributes more once partition leakage is already present could not be tested,
because the pooled arm saturates to 1.000 balanced accuracy with or without overlap and has
no headroom left to show an incremental effect in either direction: that is a structural
blind spot in this design, not a measurement of zero, and is reported as such in
`docs/results.md` rather than folded into the same table cell as the measured effects.

## Decision 7: faithfulness of the subject-dependent arm

The subject-dependent arm's split *mechanics* are reproduced faithfully: modified
TSception's 70/15/15 stratified pooled split with 5-fold stratified cross-validation, and,
in the separate faithfulness run described under decision 6, its 0.5-second-step STEW
epoch overlap. Model architecture and hyperparameters are deliberately not reproduced:
RQ1's causal question is "same model, same hyperparameters, does the split alone change the
result," so copying TSception's architecture would answer a different question (can this
project reproduce that paper's absolute accuracy) than the one RQ1 asks (does an identical
model look artificially strong under their protocol and stop looking strong under an
honest one). The faithfulness run is a check that this project's own pipeline can reproduce
something in the neighborhood of the published inflated number when it copies the
published *evaluation protocol*; it is not an attempt to match that paper's number exactly.

## EOG in SEED-VIG

This was raised as a correction to the RQ2 discussion rather than as one of the seven
numbered decisions above, and is recorded here for the same reason: it changes what data
RQ2 uses.

The initial reasoning for excluding SEED-VIG's EOG channels from RQ2 (that an earbud has
no EOG sensor) was wrong and has been withdrawn. Eye-movement sensing from in-ear and
around-ear electrodes is established in the ear-EEG literature, and the Ghent PADRE project
this work aligns with lists EOG among the signals its in-ear device targets. EOG is not, in
general, incompatible with an earable form factor.

The decision to exclude it from RQ2 stands, but on a different and narrower basis, checked
against the dataset's own documentation rather than assumed. SEED-VIG's EOG is described in
its source paper (Zheng & Lu, "A Multimodal Approach to Estimating Vigilance Using EEG and
Forehead EOG") as a purpose-built **forehead** montage, explicitly presented as an
alternative to a more traditional periocular EOG placement, and used because it shares
electrodes with the EEG cap on the forehead rather than because it is close to the ear. The
`.mat` file itself stores no electrode coordinates, so this placement is asserted on the
dataset's own paper, not verified from the file, and is stated with that qualification. On
that basis, SEED-VIG's specific EOG channels have no correspondence to an ear-worn device
regardless of whether EOG in general does, and including them would mean testing a
different, unasked question: RQ2 is scoped in docs/project_plan.md as a question about EEG channel
count, and folding in a second sensing modality would silently change what RQ2 measures
rather than answer it.

An ear-adjacent or in-ear EOG signal remains a legitimate direction for a later, separate
research question, if a dataset that actually records EOG from that location becomes
available; it is not something this project's current data can test, and is noted as
deferred rather than resolved.

## Decision 8: EEGNet data preparation, hyperparameters and validation design

EEGNet (Experiment 4) is the first model in this project to take raw time series rather
than precomputed features, which opens data-preparation questions Experiments 1 and 3 did
not have to answer.

**Epoch handling.** The same 8-second, 1600-sample windows used throughout, band-pass
filtered 0.5–45 Hz with a zero-phase FIR filter (MNE `filter_data`) applied once to each
continuous recording before epoching, not per epoch, to avoid edge artefacts at every
8-second boundary. The cutoffs are fixed by hand, not fitted from data, so applying them
identically regardless of subject or split introduces no leakage. No separate notch filter:
45 Hz already excludes the 50 Hz mains line.

**Normalisation.** Per-channel z-scoring, statistics computed from the training portion of
each fold only (after the validation carve-out below) and applied unchanged to validation
and test. Per-recording (per-subject) normalisation was considered and rejected: Experiment
2 showed subject identity is carried by a broadband, spatially distributed signature, and
per-subject z-scoring would partially remove exactly that signature. Using it here would
have conflated two different questions (does a better model still show the partition gap,
versus does removing the known leakage channel shrink it) that are better kept separate.
The second question is recorded as a follow-up below.

**Validation split inside each training fold**, asymmetric by design: the LOSO arm carves
out 4 of its 20 training subjects, entirely, for early-stopping monitoring, chosen per fold
with a reproducible seed and never contributing a gradient update; consistent with LOSO's
premise of subject-level boundaries everywhere, not only at the outer split. The pooled arm
carves out a further random slice of training epochs, unconstrained by subject: consistent
with the pooled arm's own premise of not respecting subject boundaries anywhere. Forcing
subject-disjointness into only one internal layer of the pooled arm would have been an
inconsistency, not added rigor. The group-disjointness assertion from decision 1 extends to
this inner split in both arms (`src/eegnet_train.py`), asserted in code rather than assumed
to carry over from the outer split.

**Hyperparameters are fixed at braindecode's published EEGNet defaults and not searched at
all** (F1=8, D=2, F2=16, kernel length 64, dropout 0.25, Adam, lr 1e-3, batch size 64, max
150 epochs, early stopping on validation loss with patience 20). A fully nested search
(inner grouped cross-validation repeated inside every outer fold, for every montage, every
seed) was estimated at roughly 43 days of GPU time and was never a live option on that basis
alone, but the deciding reason is not compute. With only 21 subjects, a hyperparameter
search repeated across folds risks fitting the *hyperparameters* to this specific dataset,
which is a quieter version of the same error this project exists to document. Fixed,
externally validated defaults give a stronger guarantee than a rushed search would: there is
no channel at all through which any fold's data could influence them.

**Seeds and pooled-arm design.** Ten random seeds for Part A (the partition-gap question,
which the project's central claim rests on), five for Part B (the channel-reduction
question, exploratory by comparison). The pooled arm runs as stratified five-fold
cross-validation, with every epoch held out exactly once across the five folds and
out-of-fold predictions aggregated per subject per seed before scoring, not the single
80/20 split Experiment 1 used for the same arm. That single-split design was surfaced as a
real asymmetry once this experiment was being planned: with 21 LOSO folds and one pooled
fold, the pooled arm's precision was far less well characterised than LOSO's, and the
reported gap's confidence interval inherited that imbalance. The five-fold design is
strictly lower-variance than Experiment 1's, since every subject's pooled-arm score now
draws on effectively all of their epochs rather than a fifth of them. Experiment 1 was
subsequently rerun under this same corrected scheme (`src/evaluation.py::run_pooled_cv`)
once the asymmetry was identified, rather than left as a caveat on an uncorrected number:
see docs/results.md for the before/after comparison. The gap did not shrink under the more
rigorous estimate; if anything it widened slightly, which is reported there in full rather
than only the reassuring direction being kept.

**Per-epoch train/validation loss curves are recorded for every one of the 890 individual
training runs and kept**, specifically so that if the honest ceiling did not move relative
to the feature-based baseline, the reason (underfitting, fast overfitting, or a genuine task
ceiling) would be distinguishable after the fact rather than requiring a rerun. See
`docs/results.md`, Experiment 4, for what the curves showed.

## Follow-up, resolved: does removing the identity signature shrink the gap? No.

Experiment 2 found that subject identity is close to fully recoverable (99.3% against an
8.7% chance level) from the same band-power features used for the vigilance task, and that
this signature is broadband and spatially distributed rather than concentrated in one
channel or band. This follow-up (Experiment 6) tested whether that signature is what the
pooled-versus-LOSO gap runs on, by pooling each subject's own recordings (both SEED-VIG
sessions where there are two; both STEW conditions) for a per-subject mean and standard
deviation, z-scoring the raw signal against that subject-level statistic before feature
extraction, and rerunning the identical LOSO-versus-pooled comparison on both datasets.

**It did not close the gap. On every one of the three comparisons run (SEED-VIG; STEW
rating; STEW lo/hi), the gap widened, not shrank, after identity was stripped**: SEED-VIG
0.143 to 0.155; STEW rating 0.389 to 0.511; STEW lo/hi 0.100 to 0.244. The pooled arm was
essentially unaffected (SEED-VIG's pooled score rose slightly; STEW's stayed at exact
1.000 in both framings), while the honest LOSO arm's performance fell in every case, most
strikingly for STEW's rating framing, where honest balanced accuracy dropped from 0.551 to
0.433: below the 0.467 chance level.

This experiment turned out to be confounded rather than decisive, and the record was
corrected once that was pointed out rather than left as-is: per-subject z-scoring removes
the identity signature, as intended, but also removes each subject's absolute spectral
level, which the audit's per-subject PERCLOS-positive fractions (8.1% to 83.6%) show
correlates with genuinely label-relevant information, not just identity. The honest arm's
performance falling after stripping is consistent with either the mechanism claim being
wrong or with the honest arm losing real signal alongside the identity signature, and this
design cannot tell those apart. An initial reading of this result guessed that near-duplicate
or highly autocorrelated epochs, rather than subject identity, were the more likely
explanation: a reasonable guess in the absence of a decisive test, but a guess, and it was
wrong. See Experiment 8 below, which was built specifically to stop guessing.

This does not overturn the leakage finding itself: the gap is real, large, and now measured
on both datasets under two model families, independent of this question. What it left open,
at this point in the project, was the specific mechanistic story, not the finding.

## Experiment 7: resolving the mechanism directly (formerly "the direct test")

Decision: since Experiment 6 could not separate identity from temporal adjacency, build a
design that varies exactly one of them at a time. Whole-block assignment (contiguous chunks
of each recording assigned entirely to train or test, rather than individual epochs) removes
temporal adjacency between train and test while leaving a subject's other epochs (from
other blocks of the same recording) fully available in training. Compared against the
existing random-pooled arm (identity and adjacency both available) and LOSO (neither
available), this isolates which of the two the leaky arm's inflation depends on. Block size
was chosen and stated before running: 120 seconds (15 epochs) for SEED-VIG, 20 seconds (5
epochs) for STEW, long enough relative to short-range EEG signal similarity that only a
small fraction of test epochs sit near enough a boundary to retain any adjacency to a
training epoch, short enough relative to each recording that both sides see a representative
spread of it.

**Result: the gap survived block splitting almost entirely intact on SEED-VIG (89% of the
random-pooled gap remained, confidence intervals overlapping) and completely on STEW (block
and random pooled landed on the identical exact 1.000 ceiling, both framings, no
difference at all).** Removing temporal adjacency while keeping subject identity available
did not meaningfully close the gap on either dataset. The near-duplicate-epoch guess from
the previous section is contradicted directly, not just left unconfirmed: if autocorrelation
between nearby windows were the operative mechanism, breaking it should have moved
performance substantially back toward LOSO, and it did not. Full numbers in
`docs/results.md`, Experiment 7.

Subject-level identity or specialisation (the model learning something specific to each
individual from whatever training data it has from them, not necessarily temporally nearby
or spectrally-level-based data) is the better-supported explanation of the two tested. This
does not rehabilitate the *narrow* mechanism Experiment 6 ruled out (a stable per-channel
broadband level): that specific signature was shown not to be load-bearing, and this
experiment does not revisit that finding. What it establishes is that whatever the pooled
arm exploits, it is tied to the subject rather than to time, which is now supported by a
design built to separate the two rather than inferred from a confounded side effect.

## Decision 9: CL-Drive, resolved for a focused RQ2 extension, not for full RQ5

RQ5 (cross-dataset transfer) stays deferred, and CLARE stays untouched, but CL-Drive was
brought back into scope for a narrower purpose: it is the project's only genuinely
consumer-grade earbud montage (Muse: TP9, AF7, AF8, TP10), and SEED-VIG's own ear-adjacent
result could not settle, at earbud scale, whether location matters, only that a constructed
comparison found no difference at two channels. That question is answered more directly by
real earbud hardware than by a fourth reanalysis of SEED-VIG, so the CL-Drive-specific
subset of the deferred items below was resolved for Experiment 8:

- **Exclusion rule**: 3 of 21 participants with entirely missing complexity levels are
  excluded (matching decision 5's exclude-rather-than-impute precedent); 2 participants with
  localised NaN blocks are kept, with individual affected epochs dropped rather than the
  participants. CLARE's exclusion rule is not addressed and remains deferred.
- **Label definition**: the 1-9 self-reported cognitive-load rating is binned low(1-3)/
  mid(4-6)/high(7-9), matching STEW's convention exactly, for consistency across the
  project rather than deriving a CL-Drive-specific scheme.
- **Baseline correction**: still not resolved. Experiment 8 does not use CL-Drive's
  baseline recordings at all: a stated simplification, not a decision that per-subject
  baseline correction is unnecessary.
- **Channel-mapping for cross-dataset transfer**: not needed for Experiment 8, which uses
  CL-Drive on its own terms rather than transferring a STEW-trained model to it. Still
  deferred, and still blocking RQ5 specifically if that is picked up later.

The following remain deferred in full, unchanged:

- CLARE's exclusion rule (missing participants, missing sessions, NaN contamination up to
  roughly 58% of one file) and label definition.
- A channel-mapping strategy for RQ5 transfer between STEW's 14-channel Emotiv montage and
  CL-Drive/CLARE's 4-channel Muse montage, which share no electrode labels in common.
- Per-subject baseline correction for CL-Drive and CLARE.
