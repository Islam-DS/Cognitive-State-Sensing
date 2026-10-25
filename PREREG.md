# Preregistration: what the leakage gap is made of, and whether subject alignment removes it

Version 2, 2026-10-12. Version 1 was committed at e74cd28 and reviewed by the project owner,
who approved it with changes. Version 2 makes those changes and records the decisions taken
at review (Section 15). It is not yet signed off. No Cao et al. 2019 model may be fitted
before sign-off.

Rules from sign-off on:

- Any change is recorded under Deviations with its date and reason.
- Affected results are reported both ways where possible.
- No revision may follow the opening of any label in a new dataset.

## 0. What has and has not been seen

- **SEED-VIG, STEW, CL-Drive.** All data and labels have been analysed
  (`docs/results.md`, Experiments 1–12). Analyses on them below are
  **exploratory-confirmatory**: the protocol is fixed here before the re-runs, but the
  earlier results are known, and these analyses cannot confirm anything on their own.
- **Cao et al. 2019.** All 62 raw recordings were downloaded and checksum-verified. No file
  has been parsed. The only process that read their bytes was the downloader computing MD5
  checksums; see Addendum A for the verification and its limits. The dataset paper, the
  figshare listing and Cui et al. (2022) have been read.
- **COG-BCI.** Only `COG-BCI_info.pdf` has been read; no data downloaded (storage pending).
- **pBCI 2021.** Downloading. Only the documentation PDF has been read.
  `estimation_results_session3.csv`, which may hold session-3 labels, has not been opened.
- Analyses on Cao, COG-BCI and pBCI 2021 are **confirmatory**.

No alignment method has been applied to any dataset in this project, so no N3 result
informed this document.

## 1. Questions

- **N3 (primary).** Does a standard subject-alignment method change the gap between pooled
  and subject-disjoint evaluation? Equivalently, is the method's benefit the same under the
  pooled protocol most published work uses as under honest evaluation?
- **N1 (narrowed, secondary).** On data recorded on several days, how much of the
  pooled-versus-LOSO gap belongs to the subject, to the recording session and to temporal
  adjacency? This extends the split ladders of the Jeong (2026) and Pandilova (under
  revision) audits; see `NOVELTY.md`.
- **RQ2 (secondary).** Is subject-independent performance on SEED-VIG's six ear-adjacent
  channels equivalent to the full 17-channel montage, within a stated margin?
- **N2 (conditional).** Section 11; runs only if budget allows.

## 2. Primary estimand

> θ = the mean over subjects of the change in the pooled-minus-LOSO balanced-accuracy gap
> produced by Euclidean alignment (EA), on Cao et al. 2019.

For subject *i*, with BA the per-subject balanced accuracy:

θ_i = [BA_pooled,i(none) − BA_LOSO,i(none)] − [BA_pooled,i(EA) − BA_LOSO,i(EA)]
    = [BA_LOSO,i(EA) − BA_LOSO,i(none)] − [BA_pooled,i(EA) − BA_pooled,i(none)]

The two lines are algebraically equal, so θ answers both forms of the N3 question:

- how much of the leakage gap EA closes;
- how much EA's measured benefit differs between honest and pooled evaluation.

BA_pooled is averaged over the five fold-assignment seeds (Section 6) before differencing.
θ is the mean of the θ_i over all subjects who pass Section 4's inclusion rule.

### Decision rule

The decision is made on the **95% subject-level bootstrap CI** of θ: percentile method,
10,000 resamples of subjects with replacement, seed 0. The equivalence margin is
δ = 0.04 BA. Each row is checked in order, and the first that applies is the reading.

| Row | 95% CI [L, U] | Reading |
|---|---|---|
| A | L > 0 and U ≥ δ | EA closes part of the gap. Pooled evaluation understates what alignment does, and part of the leakage gap is subject-level covariance structure that alignment removes. |
| B | L > 0 and U < δ | EA closes a real but small part of the gap: detectable, and below the margin. Reported as practically small. |
| C | −δ < L ≤ 0 ≤ U < δ | Equivalence: EA's effect does not depend on the protocol, within ±δ. The gap is not carried by what EA removes, and pooled comparisons of EA against no alignment are unbiased as differences, though both levels are inflated. |
| D | U < 0 | Reversed: EA's benefit is larger under pooled evaluation (if also L > −δ, reversed but practically small). Not predicted; reported as found. |
| E | anything else, i.e. the CI contains 0 and reaches at least one of ±δ | **Inconclusive.** The data cannot distinguish a gap change of at least δ from no change. Reported as inconclusive, never as support for a reading. |

Row C uses the 95% CI, which is stricter than the 90% CI of a conventional TOST: it is a
TOST at α = .025 per side. The project owner chose this so that every reading rests on the
same interval.

- **Also reported, not decisive.** The two-sided sign-flip permutation p-value (10,000
  resamples). If the permutation test and the CI disagree about excluding 0, both are
  reported and the CI row stands.
- **Mixed-model version.** A linear mixed model on per-subject BA:
  BA ~ protocol × method + (1 | subject), with protocol ∈ {pooled, LOSO} and
  method ∈ {none, EA}, four cells per subject (`statsmodels` MixedLM, REML). θ_MM is minus
  the protocol × method interaction coefficient. The same table A–E is applied to its 95%
  Wald CI. With balanced cells, θ_MM equals θ; only the interval differs. If the two
  intervals give different rows, both are reported and the bootstrap row stands.

### Prediction

θ > 0 (row A or B). Basis: the Jeong audit reports that removing each subject's mean cut
the subject-overlap inflation of a tangent-space pipeline by about 70% on motor imagery, and
EA removes each session's mean covariance by design.

### Why δ = 0.04

The margin was set from three facts about this problem, before power was computed:

1. **Gap size.** δ is under a third of the pooled-versus-LOSO gap on both existing datasets
   where θ is computed (SEED-VIG .143, CL-Drive .154). A θ inside ±δ means EA moves the gap
   by less than about a third of its size there, which is small for a manipulation designed
   to remove the subject component.
2. **Scale of identity inflation elsewhere.** δ is below the largest subject-overlap
   inflation in the Jeong audit (0.068, tangent space) and above its deep-network values
   (0.022–0.024). A change the size of a whole deep-network inflation therefore does not
   count as negligible, and one the size of the largest does not count as equivalent.
3. **Resolution.** Per-subject BA is estimated from finite epochs. On SEED-VIG, the BA
   difference between two near-identical montages (ear-6 minus full-17) has a per-subject
   SD of 0.061, so effects much below 0.04 are below what this design can resolve at the
   planned n.

### Power under the planning SD

The planning SD is 0.061, the only paired per-subject BA spread available that is not an
outcome of this study. Figures are from simulation (200,000 draws).

| n subjects | P(row A or B) if θ = 0.04 | P(row C) if θ = 0 |
|---|---|---|
| 12 | 0.53 | 0.07 |
| 15 | 0.66 | 0.31 |
| 20 | 0.80 | 0.60 |
| 27 | 0.91 | 0.82 |

### If n is near 12

From file metadata, n is at most 27 (Addendum A). The actual n is known only after the
inclusion rule is applied to the labels. **If fewer than 15 subjects pass, the primary
analysis is run and reported in full, but rows B and C are not available:** any CI that
contains 0 is read as row E (inconclusive). Rows A and D still apply, because a CI that
excludes 0 is valid at any n, though its width is reported as a limitation. No second
confirmatory dataset is added for θ, for two reasons:

- COG-BCI's pooled arm is expected to sit near ceiling, because label equals run within a
  session, so θ there would not be interpretable.
- Choosing a replacement after seeing n would be a data-dependent switch of the primary
  analysis.

## 3. Datasets and status

| Dataset | Status | Construct | Used for | Rungs |
|---|---|---|---|---|
| Cao et al. 2019 | Confirmatory, **primary** | Vigilance (reaction time) | θ; N1; N3 secondary | Pooled, block, day-disjoint, LOSO |
| COG-BCI, MATB | Confirmatory, secondary | Workload, 3 levels | N1 subject versus session; N3 | Pooled, session-disjoint, LOSO |
| pBCI 2021 | Fallback for COG-BCI only | Workload, 3 levels | As COG-BCI | As COG-BCI |
| SEED-VIG | Exploratory-confirmatory | Vigilance (PERCLOS) | θ replication; RQ2 | Pooled, block, LOSO |
| STEW | Exploratory-confirmatory, protocol-only | Workload | LOSO effect of EA only | Pooled, LOSO |
| CL-Drive | Exploratory-confirmatory | Workload (rating) | θ replication | Pooled, LOSO |

- **pBCI 2021.** Its 15 participants are among COG-BCI's 29 (Zenodo record description), so
  the two are never analysed together. pBCI 2021 is used only if COG-BCI cannot be stored. It
  is preprocessed with ICA artefact rejection that the other datasets do not get, and it is
  reported as such.
- **STEW.** Its pooled arm sits at exact ceiling under every framing, so θ there would only
  restate the LOSO change. STEW contributes the LOSO effect of EA and nothing about the gap.

## 4. Data handling, fixed per dataset

All loaders return µV. STEW is converted at 0.51 µV per count; the other datasets are taken
as stored, with the assumption stated in each loader.

### Cao et al. 2019

- **Channels.** The 30 EEG channels listed in the dataset paper. A1 and A2 are references
  and are dropped, as is any other non-EEG channel in the files. Native 500 Hz.
- **Epoch.** The 3 s before each deviation onset (events 251, left, and 252, right).
- **Labels.** Fixed by Cui, J., Lan, Z., Sourina, O. & Müller-Wittig, W. (2022).
  EEG-based cross-subject driver drowsiness recognition with an interpretable convolutional
  neural network. *IEEE Transactions on Neural Networks and Learning Systems*. DOI
  10.1109/TNNLS.2022.3147208; preprint arXiv:2107.09507, Section II-A, p. 3, which states it
  follows the method of its reference [19]. Values transcribed from that page:
  - local RT: time from deviation onset to response onset (event 253);
  - global RT: "the average of RTs within a 90-second window before the car drift event";
  - alert-RT: the 5th percentile of the local RTs of the session;
  - **alert**: local RT < 1.5 × alert-RT **and** global RT < 1.5 × alert-RT;
  - **drowsy**: local RT > 2.5 × alert-RT **and** global RT > 2.5 × alert-RT;
  - every other trial is excluded.
- **Interpretation choices** the paper leaves open, fixed here:
  - the 90-s window covers trials whose deviation onset lies in [t − 90 s, t), excluding
    the current trial;
  - a trial with no earlier trial in the window, or with no response onset, is excluded;
  - the 5th percentile uses all local RTs of the session, with numpy's default linear
    interpolation.
- **Deviations from Cui et al., declared.**
  - Raw 500 Hz recordings, not their preprocessed 128-Hz version.
  - All sessions are kept. They retained one session per subject with ≥ 50 samples per
    class, which discards the multi-day structure this study needs.
- **Days.** Recordings on the same date (subjects 01, 12, 14) form one day.
- **Inclusion.**
  - A subject enters every analysis if they have ≥ 10 epochs of each class across all
    their days.
  - A subject enters the day-disjoint rung if they have ≥ 2 days, each with ≥ 1 epoch of
    each class.

### COG-BCI, MATB

- **Runs.** `MATBeasy`, `MATBmed`, `MATBdiff` per session.
- **Channels.** The EEG channels common to all participants. Cz is dropped for everyone
  (participants 1–9 lack it), and so is the ECG channel. Native 500 Hz.
- **Epochs and labels.** 2-s non-overlapping epochs, matching the 2021 competition. Label
  0/1/2 for easy/medium/difficult; chance 1/3.
- **Inclusion.** All three MATB runs in all three sessions.
- **Resting-baseline reference.** The eyes-open resting state at the start of each session.

### SEED-VIG, STEW, CL-Drive

As in the current Methods:

- SEED-VIG: PERCLOS ≥ 0.5, 8-s epochs.
- STEW: rating and lo/hi framings, 4-s epochs, 45 subjects.
- CL-Drive: binned rating, 10-s epochs, 18 participants.

## 5. Pipeline, identical across every protocol and method within a dataset

1. Load in µV; keep the EEG channels above.
2. Zero-phase FIR band-pass, 1–45 Hz (`mne.filter.filter_data`, default design), on each
   continuous recording before epoching. The 45-Hz edge removes line noise, so there is no
   notch. No re-referencing: an average reference makes channel covariance rank-deficient
   and EA undefined.
3. Epoch as in Section 4. No artefact rejection or ICA in any arm. This keeps every arm on
   the same epochs and avoids data-dependent cleaning; it is a limitation, and ocular and EMG
   contamination is examined separately (AUDIT.md P17).
4. Alignment, the N3 factor:
   - **none.**
   - **EA**, primary: per recording session, R is the Ledoit–Wolf covariance
     (`sklearn.covariance.LedoitWolf`) of all the session's epochs concatenated, without
     labels. Each epoch X becomes R^(−1/2) X (He & Wu 2020).
   - **EA-rest**, secondary: as EA, but R comes from a label-blind baseline outside the scored
     epochs.
     - COG-BCI: the eyes-open resting state recorded at session start, a true rest.
     - Cao and SEED-VIG have no resting recording, so the baseline is the first 5 minutes of
       each session. That is task at its start, not rest, and is reported as such. On these
       two datasets those 5 minutes are excluded from scoring in every arm and every method,
       so all arms keep identical test epochs.

     This variant uses no test epoch to fit R. It is the deployment-realistic version, and it
     does not remove label-related signal along with the session mean, the confound that
     compromised Experiment 6.
   - **RA**, secondary only: as EA with R the affine-invariant Riemannian mean of Ledoit–Wolf
     epoch covariances (`pyriemann` 0.12, pinned in `requirements.txt`; Zanini et al. 2018).
   - **z**, secondary: after step 5, each feature is standardised by the mean and SD of that
     session's epochs. This is the subject-mean removal of the Jeong audit.
5. Features: log10 band power, delta to gamma, every channel (`src/features.py`).
6. Model: `src/evaluation.gbt` (HistGradientBoosting, 200 iterations, early stopping off,
   defaults otherwise). No hyperparameter is selected from data anywhere, so no inner loop
   is needed and no choice can see a test subject.

### Declared exception to the project's fitting rule

docs/project_plan.md requires scalers to be fitted on training data only. EA, RA and z are fitted per
session on that session's own unlabeled epochs, including the test subject's under LOSO.

- This is how these methods are defined and used (He & Wu 2020), and it assumes a deployed
  system has unlabeled data from the new user.
- No statistic pools information across subjects, and no label is used.
- EA-rest is the variant that needs only a separate label-blind baseline.

## 6. Protocol ladder

| Rung | Train and test may share | Construction | Seeds |
|---|---|---|---|
| Pooled | subject, session, adjacency | Stratified 5-fold over all epochs pooled | 0–4 |
| Block | subject, session | Contiguous blocks assigned whole to 5 folds (StratifiedGroupKFold, shuffled) | 0–4 |
| Session-disjoint | subject | For each subject and day: train on everything except that subject's day, test on it | none needed |
| LOSO | nothing | Leave one subject out | none needed |

**Block length.** 120 s on SEED-VIG, as in Experiment 7. 300 s on Cao, more than three
times the 90-s window over which Cao's labels are smoothed. There is no block rung on
COG-BCI, where each label is one run per session, or on STEW, where it is one recording.

### What the seeds are

- The GBT's output does not depend on `random_state` (DELTA_LOG.md, Step 5).
- The five seeds therefore vary only which epochs or blocks are assigned to which fold, in
  the two rungs that have a random assignment. They are **not independent runs**: every seed
  uses the same data, the same features and the same model.
- Per-subject BA is averaged over the five seeds to remove the arbitrariness of one fold
  assignment.
- The seed-to-seed SD is reported as a description of that arbitrariness. It is not a
  sampling error and is never used as one. All inference uses subjects as the unit.

### Scoring and pairing

- Every rung scores each subject on the same epochs, so rungs are paired within subject.
- The day-disjoint versus LOSO comparison on Cao is restricted to subjects eligible for the
  day-disjoint rung.

### Gap components

On Cao, and analogously wherever the rungs exist:

- adjacency = pooled − block;
- session = block − session-disjoint;
- subject beyond session = session-disjoint − LOSO.

### Residual leakage in the block rung

The block rung reduces temporal adjacency; it does not remove it.

- **Boundaries.** Blocks are not separated by a buffer, so an epoch at a block edge can sit
  next to a training epoch.
- **Slow drift.** Electrode drift, impedance change and slow vigilance trends make every
  block of a session more like its neighbours than like other sessions.
- **Label smoothing on Cao.** Each label averages reaction times over the preceding 90 s,
  so labels carry temporal autocorrelation by construction.
- **Session-level alignment.** EA's reference uses the whole session, test blocks included.
  That uses no label, but it does carry the session's drift state into every block.

All four make block-pooled performance an upper bound on what is achievable without
temporal adjacency. As a result, the adjacency component (pooled − block) is a lower bound,
and the session component is an upper bound. To show how far this matters, the following
are reported on Cao and SEED-VIG:

- the fraction of block-rung test epochs that lie within 90 s of a training block;
- a sensitivity analysis that drops those epochs from scoring (descriptive, not tested).

## 7. Baselines that use no EEG

**Per-subject prior.**

- *What it does:* predicts each test epoch as the majority class of the same subject's
  training epochs, or of the whole training set when the subject is unseen (LOSO).
- *Group level:* reported for every rung with all test epochs pooled, the way published
  accuracies are computed. This shows how much of a published-style pooled number class base
  rates alone can supply.
- *Per subject:* its BA is 0.5 by construction, and that is reported too. It shows the
  per-subject gap cannot come from base rates.

**Time on task** (vigilance datasets only).

- *What it does:* the same GBT given only the epoch's time since session start.
- *Where:* evaluated on every rung.
- *What it decides:* EEG-based vigilance detection is claimed under LOSO only if the EEG
  model beats this baseline (S6).

## 8. Hypotheses

**Primary.** θ on Cao, Section 2.

### Secondary family

Each test is a two-sided sign-flip permutation test with a 95% bootstrap CI, Holm-corrected
at α = .05.

| | Estimand | Prediction | If supported | If not |
|---|---|---|---|---|
| S1 | θ for RA, Cao | > 0 | The re-centering effect does not depend on the arithmetic mean | EA and RA differ; reported per method |
| S2 | θ for z, Cao | > 0 | Feature-level subject-mean removal acts like signal alignment | The gap effect needs covariance-level alignment |
| S3 | Reduction of the identity rung by EA, Cao: (block − LOSO)_none − (block − LOSO)_EA, also as a fraction of (block − LOSO)_none | Fraction ≥ 0.5 (Jeong: about 0.7) | The subject-specific component lives mainly in each session's mean covariance, as on motor imagery | Fraction CI wholly below 0.25: it does not; Jeong's result does not carry over |
| S4 | Subject beyond session, COG-BCI: session-disjoint − LOSO, method none | > 0, smaller than Cao's block − LOSO | A subject component survives a week between sessions | 95% CI inside ±0.04: what single-session data show as "subject-specific" is session-specific, and N1's wording changes from subject to session |
| S5 | Reduction of S4's component by EA, COG-BCI | > 0 | Alignment removes cross-session subject structure | It does not; the surviving component is not mean covariance |
| S6 | LOSO BA of the EEG model minus the time-on-task baseline, Cao, method none | > 0 | EEG adds information about vigilance beyond elapsed time | The LOSO vigilance result on this dataset is not evidence of EEG-based detection; reported plainly |
| S7 | θ for EA-rest, Cao | > 0 | Alignment to a label-blind baseline also closes the gap, so the effect is not an artefact of fitting on test epochs | Only full-session EA closes it; the EA result then rests partly on transductive fitting and is reported with that qualification |

Fractions in S3 have bootstrap CIs. When the denominator's CI includes 0, the fraction is
reported as undefined, not estimated.

### Composition of the family, fixed now

| Situation | Family | Size |
|---|---|---|
| COG-BCI is stored | S1–S7 | 7 |
| COG-BCI is not stored, pBCI 2021 has labels for at least two sessions | S1–S7, with S4 and S5 on pBCI 2021, reported as such | 7 |
| Neither | S1, S2, S3, S6, S7; S4 and S5 reported as not run, with the reason | 5 |

Which row applies is recorded in Addendum A before any secondary test is computed. Holm
uses the size of that row.

### Descriptive, not tested

The adjacency component on Cao (pooled − block) gets an estimate and a CI. It has no
directional prediction, because Cao's label smoothing could make adjacency large for reasons
unrelated to SEED-VIG; Section 6 explains why it is a lower bound.

### RQ2, SEED-VIG, exploratory-confirmatory

- **Comparison.** LOSO BA, ear-adjacent 6 channels minus full 17, method none.
- **Decision.** Read with the same five-row rule as Section 2, on the 95% subject-level
  bootstrap CI with δ = 0.03.
- **Why δ = 0.03.**
  - Two real-hardware studies compare in-ear or around-ear EEG with scalp EEG on the same
    people. Crétot-Richert et al. (2023) found 1 point (N-back, 96% cap versus 95% ear) and
    3 points (arithmetic, 81% versus 84%). Jeong & Jeong (2020) found 1.3 points (82.44%
    scalp versus 81.16% in-ear).
  - δ is the largest of these. If reducing SEED-VIG to its ear-adjacent channels costs less
    than real ear hardware costs relative to scalp, the scalp subset is no worse than that
    literature.
  - Version 1 also cited Kaveh et al. (2024), wrongly: its 93.3% versus 93.2% compares
    unseen with familiar users, not ear with scalp.
  - Those studies report accuracy on within-subject classification, so the margin is
    borrowed across metric and protocol, a limitation stated with the result.
- **Power.** P(row C | true difference 0) = 0.14, from the SD of 0.061 in Experiment 3.
  Row E (inconclusive) is the expected result and will be reported as such.
- **Also reported.** The smallest margin the data would support, max |95% CI bound|.

## 9. Statistics

- **Unit of inference.** The subject.
- **Primary.** Section 2: decision on the 95% bootstrap CI; permutation p and the mixed-model
  CI reported alongside.
- **Secondary.** Permutation p-values, Holm at α = .05 with the family size from Section 8;
  each also gets a 95% bootstrap CI.
- **Exploratory-confirmatory.** Same methods, Holm within each dataset, labelled in every
  table and figure.
- **Sensitivity, not inferential.**
  - Group-level BA alongside per-subject BA for every rung.
  - The block-rung boundary analysis of Section 6.
- **Never done:**
  - choosing among methods, rungs or margins after seeing results;
  - dropping a subject for any reason not in Section 4;
  - reporting only the better of two analyses.

## 10. Exploratory-confirmatory re-runs on the existing datasets

- **Regeneration.** Every SEED-VIG, STEW and CL-Drive number in the manuscript is regenerated
  under Section 5's pipeline. The band-pass and early stopping off are both new relative to
  the legacy runs.
- **Grid.** The full ladder × method grid is applied wherever the rungs exist.
- **Logging.** The shift from legacy to regenerated numbers is logged in DELTA_LOG.md.
- **Estimates.** θ, S3 and the baselines are computed on SEED-VIG, and θ on CL-Drive, all
  labelled exploratory-confirmatory.
- **SEED-VIG subjects 4 and 5.** Each was recorded twice; they get a day-disjoint result per
  subject, with no test.

## 11. N2, calibration budget (conditional)

N2 runs only if the analyses above are complete and budget remains. The decision to run it
is recorded here, with its date, before any N2 number is computed.

- **Data.** Multi-day subjects on Cao and COG-BCI. The target subject's calibration epochs
  come from a different day than the test day, so calibration cannot match a recording
  fingerprint.
- **Budget.** k ∈ {0, 1, 5, 10, 30} labelled epochs per class, drawn with five draw seeds.
  As in Section 6, these seeds are not independent runs. The GBT is refitted on the training
  subjects plus the k epochs.
- **Reading.** The curve is read between the LOSO floor (k = 0) and the session-disjoint
  ceiling.
- **SEED-VIG.** Calibration epochs come from the first part of the recording, separated from
  test epochs by at least 120 s. Subjects without both classes in that part are excluded and
  counted.
- **Inference.** Descriptive curves with CIs; no test.

## 12. Not preregistered

The following are outside this preregistration:

- EEGNet or any second model family;
- COG-BCI's N-back, PVT and Flanker tasks;
- DROZY;
- any feature set other than band power.

Anything here that is run is labelled exploratory and cannot support a claim in the
abstract.

## 13. Order of operations and blinding

1. This file is committed and signed off (sign-off line below).
2. Loaders and label code for Cao and COG-BCI are written and committed. They are tested on
   SEED-VIG and on synthetic data only.
3. Label construction runs and writes only per-subject class counts. Section 4's inclusion
   rule is applied, and the resulting n is recorded in Addendum A before any model is
   fitted.
4. The family size of Section 8 is recorded in Addendum A.
5. Analyses run from a committed state. Every output is recorded in `results/MANIFEST.json`
   with its commit.

## 14. Deviations

None yet.

## 15. Decisions taken at review (2026-10-12)

The project owner approved version 1 with these decisions:

1. Cao et al. 2019 is the primary dataset.
2. Session-level alignment (EA on all session epochs) is primary. A resting-baseline variant
   is added as secondary (EA-rest, S7), together with a written note on drift and leakage in
   the block rung (Section 6).
3. Cui et al. (2022) thresholds are adopted, with the exact values and citation in this file
   (Section 4).
4. The time-on-task baseline is kept (Section 7, S6).
5. pyriemann is installed (0.12, pinned). Riemannian re-centering is secondary only (S1).

Edits requested at review, made in this version:

- Decision rules are defined on the 95% subject-level bootstrap CI, with "inconclusive"
  stated numerically and a mixed-model version given (Section 2).
- The rule for n near 12 is fixed (Section 2).
- The seeds are described as fold assignments, not independent runs (Section 6).
- Both margins are justified in writing (Sections 2 and 8).
- The Holm family is fixed for the case where S4/S5 cannot run (Section 8).
- No Cao file was opened before the version 1 commit (verified), and n is counted from file
  metadata (Addendum A).

## Addendum A: verification and metadata counts, 2026-10-12, before any modelling

### No Cao label was opened before the version 1 commit (e74cd28)

1. **Datasets never tracked.** `Datasets/` is ignored by git, and
   `git log --all -- Datasets` lists no commit, so no Cao file has ever been tracked.
2. **No code reads Cao files.** Up to and including e74cd28, the only committed code that
   refers to Cao data is `src/fetch_public_data.py` (`git grep "Cao2019\|cao2019" e74cd28`).
   That code downloads each file and computes its MD5 over the raw bytes. It never parses an
   EEGLAB structure, so it never reads an event or a reaction time.
3. **Only commit mentioning the path.** `git log -S"Cao2019"` up to e74cd28 lists one
   commit, d1a8c7c, which added that downloader.
4. **Access times.**
   - Each of the 62 files' modification time is its download time (2026-10-11 22:15 to
     2026-10-12 00:04).
   - All 62 also carry one identical last-access time, 2026-10-12 02:04, after the downloads
     finished. NTFS last-access updating is enabled on this machine
     (`fsutil behavior query disablelastaccess` = 2).
   - No command in this project's session touched the files at that time.
   - A simultaneous read of all 19 GB is consistent with an operating-system scan
     (antivirus or indexing), which does not interpret EEGLAB events, but the reader cannot
     be identified from the timestamp.
   - Last-access times record that a file was read, not what was read from it.

Git can show what code existed and was committed. It cannot prove that a file was never
opened outside committed code. The statement this evidence supports is: no project code
capable of reading Cao events or reaction times existed before e74cd28, and none has been
run since.

### Counts from file metadata only

These counts come from file names and sizes in `Datasets/Cao2019/MANIFEST.json`, without
opening any file.

| Quantity | Count |
|---|---|
| Subjects | 27 |
| Recordings | 62 (163–467 MB each) |
| Recording days (same-date recordings merged) | 59 |
| Subjects with 1 / 2 / 3 / 4 / 5 days | 10 / 8 / 4 / 4 / 1 |
| Subjects with ≥ 2 days (eligible for the day-disjoint rung at most) | 17 |

These are upper bounds: at most 27 subjects for θ and at most 17 for the day-disjoint rung.
Section 4's inclusion rule needs label counts, which will be added here as Addendum A.2
before any model is fitted. If the n recorded there is below 15, Section 2's small-n rule
applies.

## Addendum A.2: inclusion count from the reaction-time labels, 2026-10-12, before any modelling

### Procedure

Section 4's inclusion rule was applied to the Cao et al. (2022) reaction-time labels, and
to nothing else.

- **Code before data.** The label code (`src/cao_data.py`, commit 59b5f14) and its synthetic
  test (`tests/test_cao_labels.py`) were committed before either ran on a Cao file. The
  counting script, `experiments/exp13_cao_inclusion.py`, was committed at aea38ec.
- **Two mechanical fixes on the first runs.** Both were made before any label value was
  produced:
  - 36ad57e: annotation codes are parsed as plain strings.
  - 9bfcb85: events are read with scipy, keeping only `EEG.event`, because MNE's reader ran
    out of memory copying the embedded signal.

  The labelling rule did not change. The synthetic test passed after each fix, and the
  counted run used commit 9bfcb85.
- **What the counts used.**
  - The signal samples are embedded in each `.set` file. They were loaded with the struct,
    discarded unused, and no EEG-derived quantity was computed.
  - Per-class counts were computed in memory only to apply the rule. They were neither
    printed nor stored, so no class balance was seen.
  - No model or performance quantity exists yet.
- **Which epochs count.** Following Section 5, epochs with deviation onset in a session's
  first 5 minutes are never scored on Cao, so they are not counted. Epochs in which the 3-s
  window would start before the recording are also not counted.

### Result

From `results/cao_inclusion.json`, recorded in the manifest:

| | n | Subjects |
|---|---|---|
| Subjects in the data | 27 | |
| Pass the primary inclusion rule (≥ 10 epochs of each class across days) | **17** | 1, 5, 11, 22, 31, 35, 40, 41, 42, 43, 44, 45, 48, 49, 50, 52, 53 |
| Also eligible for the day-disjoint rung (≥ 2 days with both classes) | **14** | 1, 5, 22, 31, 35, 40, 41, 42, 43, 44, 45, 49, 50, 53 |

n = 17 is at least 15, so Section 2's small-n rule does not apply, and all five rows of the
decision table are available. Power at this n, with the same planning SD and simulation as
Section 2:

| Rung | n | P(row A or B) if θ = 0.04 | P(row C) if θ = 0 |
|---|---|---|---|
| θ (primary) | 17 | 0.72 | 0.44 |
| Day-disjoint comparisons | 14 | 0.62 | 0.24 |

An equivalence (row C) reading for θ is therefore less likely than not even if θ is truly
0. Row E, inconclusive, is a realistic outcome, and it will be reported as such.

### Holm family size for Section 8

Recorded 2026-10-12, before any secondary test was computed and before the first Cao fit,
by decision of the project owner.

**Situation.** COG-BCI is not stored. pBCI 2021 is downloaded (15 subjects, all files
checksum-verified, none opened). Its documentation states that sessions 1 and 2 were
released with labels.

**Family = 7, per Section 8's second row.** S1–S7, with S4 and S5 run on pBCI 2021 and
reported as such.

**Power is low for S4 and S5.** With n = 15 and the planning SD of Section 2:
- P(95% CI excludes 0 | effect 0.04) = 0.66;
- P(95% CI inside ±0.04 | effect 0) = 0.31;
- before the Holm correction, which lowers both.

pBCI 2021 is also preprocessed with ICA artefact rejection that the other datasets do not
get.

**Fallback.** If pBCI 2021's labels turn out not to support S4/S5, the family falls back to
5 (S1, S2, S3, S6, S7) and the change is logged in DEVIATIONS.md. "Not support" means fewer
than two labelled sessions per subject, or a missing condition. Holm then uses 5.

**Blinding.** pBCI 2021 labels are not opened before the Cao run completes.

## Sign-off

Signed off by: Md. Mahbubul Islam  Date: 2026-10-12  Commit: 5bf8c6b

## Addendum B: COG-BCI replication, 2026-10-13

Written and committed after the sign-off above and before any COG-BCI label was opened. At
this commit no COG-BCI data file has been opened or parsed; the download (Zenodo 6923638,
version 3) is in progress. Only `COG-BCI_info.pdf` has been read. Like Addendum A, this is a
clarification made before modelling. It adds a replication; it changes no preregistered
analysis, claim or decision.

### B1. Role

COG-BCI is an additional replication outside the Holm family of 7.

- It can support or fail to support claims C1–C5 (CLAIMS.md). It does not change their
  confirmatory status.
- It is reported in its own rows and is never pooled into one estimate with Cao or pBCI 2021.
- No Holm adjustment is applied to it. Every p-value is labelled "unadjusted, replication,
  outside the preregistered family".

### B2. Claims tested

- **C4 (subject beyond session).** Session-disjoint minus LOSO, method none.
- **C5.** The reduction of that component by EA: θ with the session-disjoint rung in place
  of pooled.
- **C1 and C2 (the Cao-style reversal: θ for EA and for EA-rest, pooled against LOSO).**
  Estimated only if the structural condition holds: every included session contains all
  three MATB conditions, so that labels vary within session. This is known from the
  dataset's documentation, but it is checked from the file listing before any label is
  read.
- **Ceiling note.** Each condition is one contiguous run per session, so the pooled arm can
  learn run identity. If mean pooled BA for method none is at or above .95, θ is still
  computed and read with the same table, but the report states that the pooled arm is near
  ceiling and that θ is bounded by it. The .95 threshold is fixed here.

### B3. Decision rules

Unchanged from Section 2:

- δ = 0.04 for θ-type estimates;
- the five-row table on the 95% subject-level bootstrap CI (percentile, 10,000 resamples,
  seed 0);
- the mixed-model counterpart;
- permutation p reported alongside.

C4-type estimates are read as S4 was: a CI wholly above 0 means a subject component
survives between sessions, and a CI inside ±0.04 means the component is session-specific.

### B4. Data handling

Taken from the frozen pipeline (PREREG sections 4–6) without modification.

| Item | Rule |
|---|---|
| Runs | MATB easy, medium and difficult in each of the three sessions; labels 0/1/2 from the run |
| Inclusion | All three MATB runs present in all three sessions |
| Channels | EEG channels common to all participants; Cz dropped for everyone (absent for participants 1–9); ECG dropped |
| Preprocessing | The raw recordings: 1–45 Hz band-pass of each continuous run, 2-s non-overlapping epochs, no re-referencing, no artefact rejection |
| Alignment | Per session; EA-rest uses the eyes-open resting state recorded at the start of the session |
| Rungs | Pooled (seeds 0–4), session-disjoint (each subject-session held out in turn) and LOSO. No block rung, because label equals run within a session |
| Baselines | No baseline mask and no time-on-task baseline (workload task); per-subject prior reported |

**Difference from pBCI 2021, stated here.** COG-BCI is analysed from raw signal without
ICA. pBCI 2021 was released ICA-cleaned.

### B5. Overlap with pBCI 2021, and the two reporting sets

The Zenodo description of pBCI 2021 states that its 15 participants are half of this
database. Overlapping subjects are identified before any label is read, from resting-state
data only:

1. **Session 1 match.** The per-channel log-variance vector of each pBCI 2021 raw
   resting-state file (`RSraw`, session 1) is compared with each COG-BCI session-1
   eyes-open start-of-session resting-state file, over the channels common to both. Pairs
   are formed by mutual nearest neighbour in Euclidean distance.
2. **Confirmation.** A pair is confirmed if the session-2 files give the same pairing.
3. **If all 15 pBCI participants are confirmed,** the overlap set is the 15 matched COG-BCI
   subjects.
4. **If any is not confirmed,** the independent set (b) below is restricted to COG-BCI
   subjects 16–29 that are not confirmed matches, on the assumption that the competition
   used the first participants. This is conservative.

Results are reported for:

- **(a) all included COG-BCI subjects (at most 29).**
- **(b) the non-overlapping subjects only (at most 14).** This is the independent replication.

**Power.** Computed with the planning SD of Section 2 (0.061):

| Set | n | P(row A or B) if the effect is 0.04 | P(row C) if it is 0 |
|---|---|---|---|
| (a) | 29 | 0.93 | 0.86 |
| (b) | 14 | 0.62 | 0.24 |
| (b) | 12 | 0.53 | 0.07 |

The independent replication (b) is underpowered, and an inconclusive (row E) result there
is the expected outcome even with no true effect. Overlapping subjects in (a) are the same
people as in pBCI 2021, recorded in the same sessions and here reprocessed from raw signal,
so (a) is not independent of C4 and C5.

### B6. Order of operations

1. This addendum and the adapter, logged as Deviation 4, are committed.
2. The download completes and every file passes its checksum.
3. Only the needed members are extracted.
4. The structural check of B2 and the overlap identification of B5 run and are recorded.
5. The adapter runs unchanged.
6. Results are entered in RESULTS_LOG.md before any further analysis.
