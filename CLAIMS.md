# Claims register

Every statement the paper may make, the evidence for it, and its limits. A sentence in the
manuscript that is not backed by an entry here, at the strength stated here, does not go in.

## How to read the entries

**Status.**

| Status | Meaning |
|---|---|
| Confirmatory | Preregistered test on data whose labels were unseen when PREREG.md was committed. |
| Exploratory-confirmatory | Preregistered analysis on data the authors had already analysed. |
| Descriptive | Estimate without a test. |
| Exploratory | Post hoc analysis, not preregistered. |

**Pipeline version.**

| Label | What it covers |
|---|---|
| frozen | Tag `pipeline-frozen-v1`. Deviation 1 changed only how the manifest labels files, not any number. |
| Dev 2 | The pBCI 2021 adapter added after the freeze (DEVIATIONS.md 2). |
| Dev 3 | `experiments/exp15_secondary.py`: Holm adjustment and the S3 fraction CI (DEVIATIONS.md 3). Its Cao values equal the frozen summary to 1e-12. |
| post hoc | `experiments/exp16_posthoc_alignment.py`, committed at 689692d. |
| Dev 4 | The COG-BCI adapter and replication script, added before any COG-BCI file was opened (DEVIATIONS.md 4). |
| Dev 6 | The COG-BCI ECG channel, named "ECG1", is dropped; fixed in the preflight before any label was read (DEVIATIONS.md 6). |
| Dev 8 | `experiments/exp22_review_checks.py`: post hoc checks from review round 1 (DEVIATIONS.md 8). |
| Dev 9 | `experiments/exp23_review_checks_round2.py`: post hoc checks from review round 2, with one logged amendment (DEVIATIONS.md 9). |
| Dev 10 | `experiments/exp24_causal_filter_cao.py`: causal-filter check from review round 3 (DEVIATIONS.md 10). |
| Dev 11 | `experiments/exp25_robust_reference.py`: reference-robustness checks from review round 5 (DEVIATIONS.md 11). |
| Dev 12 | `experiments/exp26_reference_composition.py`: reference-composition checks from review round 6 (DEVIATIONS.md 12). |

**Common scope** for every Cao and pBCI claim unless stated otherwise:

- one model family (gradient-boosted trees on log band power);
- subject-level inference;
- alignment fitted per recording on unlabeled data, including the test subject's (PREREG
  section 5, declared exception);
- Cao: 17 of 27 subjects, selected by the preregistered inclusion rule (selection effect,
  `docs/paper_notes.md`); reaction-time labels per Cui et al. (2023; early access 2022);
- the block rung is "reduced adjacency", not adjacency-free.

**Mechanism.** No claim below states why alignment behaves as it does. No mechanism has been
tested.

## Confirmatory claims

### C1. Euclidean alignment widens the pooled-versus-subject-disjoint gap on Cao (primary)

- **Test.** θ_EA, Section 2 decision rule, n = 17.
- **Result.** θ = −0.090, 95% bootstrap CI [−0.116, −0.066]; permutation p = .0001;
  mixed model −0.090 [−0.141, −0.040]. **Row D (reversed)**, opposite to the preregistered
  prediction. The primary test is not part of the Holm family.
- **What it means.** The pooled-minus-LOSO gap widens under EA, and no sign reversal between
  protocols is claimed. The claim is for EA on raw signal without artefact rejection. With an
  outlier-robust reference the widening persists but is smaller (X8). LOSO BA falls (.765 to
  .690; paired change −0.076 [−0.105, −0.049], post hoc). Pooled BA moves from .855 to
  .870, but its paired change, +0.014 [−0.007, +0.035] (post hoc, X5), includes zero. So the
  widening comes from the LOSO arm. A pooled-only evaluation would have shown little change,
  not an established improvement. (Wording corrected 2026-10-13 on review: the earlier text
  said a pooled study "would report an improvement", which no test supported.) The widening
  also appears on COG-BCI (R1), by a different route.
- **Scope.** Common scope. One vigilance dataset; one alignment fitting regime (all scored
  epochs of the recording).
- **Pipeline.** frozen. Files: `results/ladder_cao_summary.json` and
  `results/ladder_cao_per_subject.csv`, written at 6455147.

### C2. Alignment to an unscored baseline segment also widens the gap on Cao (S7)

- **Result.** θ(EA-rest) = −0.062, 95% CI [−0.105, −0.024]; permutation p = .0067;
  **Holm p = .027, rejected**. Mixed model −0.062 [−0.121, −0.002].
- **What it means.** Fitting the reference on the scored epochs, and so on their class mix, is
  not necessary for the widening. This does not show that the class-mix route contributes
  nothing: EA and EA-rest differ, and the early-task segment still carries the recording's
  overall vigilance. (Aligned with the paper's wording at review round 4.) (Wording changed 2026-10-13 from
  "label-blind", on review: the reference is not driven by the scored epochs' class mix, but
  on Cao it is early task, whose state may differ from the scored epochs'.)
- **Scope.** Common scope. On Cao the reference is the first 5 minutes of driving, which is
  task, not rest.
- **Pipeline.** Estimate: frozen. Holm: Dev 3. Files: `results/secondary_family.json` and
  RESULTS_LOG.md (recorded at 21c6f70, before pBCI was opened).

### C3. EA increases the reduced-adjacency minus LOSO difference on Cao (S3)

- **Result.** Reduction of (block − LOSO) by EA = −0.071, 95% CI [−0.096, −0.048];
  **Holm p = .0007, rejected**. Fraction of the identity rung removed: −0.95, 95% CI
  [−1.48, −0.62], wholly below the 0.25 bound.
- **What it means.** The difference grows under EA. By the preregistered reading, the
  subject-specific component on this task does not live mainly in each recording's mean
  covariance. The test shares its LOSO arm with C1, and most of the change comes from the
  same LOSO fall, so it is not independent evidence. Block − LOSO is an upper bound on the
  identity-plus-session component, and a larger upper bound does not by itself show a larger
  component. The comparison with the Jeong (2026) audit's figure (about 70% removed by
  subject-mean removal) is loose, because the operation, feature space and inflation measure
  all differ. (Reworded 2026-10-13 on review. The estimate and the decision are unchanged.)
- **Scope.** Common scope. Because the block rung only reduces adjacency, block − LOSO is an
  upper bound on the identity-plus-session component.
- **Pipeline.** Estimate: frozen. Fraction CI and Holm: Dev 3.

### C4. A subject-specific component survives a week between sessions on pBCI 2021 (S4)

- **Result.** Session-disjoint − LOSO = +0.036, 95% CI [+0.014, +0.062]; **Holm
  p = .025, rejected**. The CI is not inside ±0.04.
- **What it means.** Training on the same person's data from another week helps, beyond
  training on other people. PREREG predicted it would be smaller than Cao's within-recording
  identity rung (.075). The two differ in task, class count and protocol, so that comparison
  is descriptive and was not tested. (Reworded 2026-10-13 on review.)
- **Scope.**
  - n = 15 subjects.
  - MATB workload, three classes; LOSO BA .492 against chance .333.
  - The data were released preprocessed with ICA artefact rejection.
  - The 15 participants are a subset of COG-BCI.
  - Two labelled sessions per subject.
  - Not a vigilance result.
- **Pipeline.** Dev 2 (data), Dev 3 (statistics).

### C5. EA's effect on the cross-session subject component: mixed evidence

Reported per dataset. The rows are never pooled.

| Data | Estimate | 95% CI | Reading |
|---|---|---|---|
| pBCI 2021 (S5, confirmatory) | −0.0001 | [−0.023, +0.024] | Holm p = .998, not rejected; the interval lies inside ±0.04, a descriptive reading (no equivalence decision was preregistered for secondary tests) |
| COG-BCI set (a), n = 29 (replication) | +0.025 | [+0.008, +0.044] | Bootstrap row A; mixed model row E |
| COG-BCI set (b), n = 14 (replication) | +0.026 | [−0.005, +0.059] | Row E |

- **What may be claimed.** The evidence on whether EA changes the cross-session subject
  component is mixed. The pBCI 2021 reading (interval inside ±0.04, descriptive) did not replicate on COG-BCI, where
  set (a) suggests a small reduction and set (b) is inconclusive.
- **What may not be claimed.** That EA leaves the component unchanged.
- **Confound.** pBCI 2021 is the ICA-cleaned release, and COG-BCI was processed from raw
  signal. The rows therefore differ in preprocessing as well as in sample, and the
  non-replication may reflect either. (Added 2026-10-13 on review.)
- **Scope.** As C4 for the pBCI row. For the COG-BCI rows, see R1.
- **Pipeline.** pBCI: Dev 2 and Dev 3. COG-BCI: Dev 4 and Dev 6.

### C6. Under LOSO on Cao, the EEG decoder exceeds a time-on-task model (S6)

- **Result.** EEG LOSO BA minus time-on-task LOSO BA = +0.246, 95% CI [+0.206, +0.284];
  **Holm p = .0007, rejected**. Time on task alone scores .519 under LOSO.
- **Scope.** Common scope. Method none only. Two separate models are compared; this is not a
  test of EEG's incremental value over time. (Title reworded 2026-10-13 on review.)
- **Pipeline.** Estimate: frozen. Holm: Dev 3.

### C7. Per-session feature z-scoring changes the gap on Cao by less than the ±0.04 bound (S2)

- **Result.** θ(z) = +0.011, 95% CI [−0.006, +0.030]; Holm p = .630, not rejected. The CI
  lies inside ±0.04. That is a descriptive reading, not a preregistered decision: PREREG
  section 8 defines two-sided Holm tests for the secondary family and defines equivalence
  (row C) for the primary estimand only. (Corrected 2026-10-15 at review round 5; the earlier
  wording called it "the preregistered equivalence reading".)
- **What it means.** z's gap-closing on SEED-VIG (+0.062, exploratory-confirmatory) does
  not replicate on the confirmatory dataset.
- **Scope.** Common scope.
- **Pipeline.** Estimate: frozen. Holm: Dev 3.

## Replication outside the family of 7 (PREREG Addendum B)

### R1. COG-BCI replication of C1, C2, C4 and C5

- **Labelling.** Unadjusted p-values, outside the family of 7, and never pooled with Cao or
  pBCI 2021.
- **Data.** MATB workload, three classes (chance .333), raw signal without ICA. Pooled BA
  for method none is .78, below the .95 ceiling threshold of Addendum B.
- **Pipeline.** Dev 4 (adapter) and Dev 6 (ECG1 channel). Code at 241f1c0; outputs written
  at cea5519, whose code is identical. Files: `results/cogbci_replication_summary.json` and
  `results/ladder_cogbci_per_subject.csv`.
- **Mixed model.** Some mixed-model fits lie on the boundary of the parameter space
  (random-intercept variance near zero, statsmodels warning). Where the bootstrap and mixed
  model disagree, the bootstrap row stands (PREREG section 2).

**Set (a): all 29 subjects.** A replication on participants partly shared with pBCI 2021
(the same people and sessions, reprocessed from raw).

| Claim | Estimate | 95% CI | Row | Mixed model |
|---|---|---|---|---|
| C1, θ EA | −0.086 | [−0.117, −0.055] | D | D |
| C2, θ EA-rest | −0.148 | [−0.178, −0.116] | D | D |
| C4 | +0.051 | [+0.035, +0.068] | n/a | n/a |
| C5 | +0.025 | [+0.008, +0.044] | A | E |

**Set (b): subjects 16–29, n = 14.** Independent of pBCI 2021 only under the unverified
assumption that the 2021 competition used COG-BCI participants 1–15. The resting-state
matching rule could not identify the overlap, and the documentation does not state it
(RESULTS_LOG.md). This caveat accompanies every set (b) number.

| Claim | Estimate | 95% CI | Row | Mixed model |
|---|---|---|---|---|
| C1 | −0.074 | [−0.118, −0.029] | D | E |
| C2 | −0.127 | [−0.170, −0.078] | D | D |
| C4 | +0.063 | [+0.037, +0.092] | n/a | n/a |
| C5 | +0.026 | [−0.005, +0.059] | E | E |

**What may be claimed.**

- The widening of the pooled-minus-LOSO gap under EA and EA-rest also appears on a workload
  dataset.
- The way the gap widens differs between datasets. On Cao, LOSO BA falls under EA
  (.765 to .690). On COG-BCI set (a), EA raises both protocols: pooled .783 to .898
  (+0.115 [+0.098, +0.133]) and LOSO .531 to .560 (+0.029 [+0.002, +0.056]), both post hoc
  (X5). The protocols agree on the sign there and differ in size. No mechanism is claimed for
  either.
- Each MATB level is a separate run, so in the pooled split run identity and label coincide.
  Part of the pooled rise may be run-specific signal (Limitations). (Added 2026-10-13 on
  review.)
- The cross-session subject component (C4) replicates in both sets.
- The set (a) C5 row A is fragile. The mixed model reads row E, and on the 18 participants
  whose MATB order never repeats (X6) the reduction is +0.019 [−0.001, +0.042]. The paper
  reports both next to the row. (Added 2026-10-13 at review round 3.)

## Not claimed

### N1. Riemannian re-centering widens the gap on Cao (S1)

- **Result.** θ(RA) = −0.029, 95% CI [−0.060, −0.002]; permutation p = .066; Holm
  p = .198, not rejected.
- **The two statistics disagree.** The bootstrap CI excludes 0 and the permutation test
  does not. The paper reports both and states no effect.
- **Pipeline.** Estimate: frozen. Holm: Dev 3.

### N2. Mechanism of the widening

No analysis tested a mechanism. The candidates are listed in `docs/paper_notes.md` as
untested.

### N3. Generality beyond what was tested

Nothing here establishes the following:

- results for deep models or for other alignment variants;
- any finding for in-ear hardware;
- clinical or deployment readiness.

## Exploratory-confirmatory (SEED-VIG; labelled as such wherever used)

| ID | Estimate | Status | Pipeline |
|---|---|---|---|
| E1 | The new pipeline reproduces the legacy results: method none, LOSO .6548 against .6547, per-subject r = .988; pooled .7965 against .7972, r = .995 | Reproduction check | frozen |
| E2 | θ(EA) = +0.008, 95% CI [−0.024, +0.041], row E. The interval excludes a widening larger than 0.024 and does not overlap Cao's C1 interval; no heterogeneity test was made, and the datasets differ in labels and epoching. EA's LOSO effect +0.029 [−0.005, +0.061] (post hoc, X5) | Exploratory-confirmatory; the overlap statement and the LOSO effect are post hoc readings | frozen; Dev 8 |
| E3 | θ(z) = +0.062 [+0.027, +0.098], row A. Did not replicate on Cao (C7); carries the transductive caveat in paper_notes | Exploratory-confirmatory | frozen |
| E4 | Time on task under LOSO .497; EEG − time on task +0.158 [+0.107, +0.211] | Exploratory-confirmatory | frozen |
| E5 | EA removes 11% of the block − LOSO component; the change is +0.014 [−0.019, +0.048]. The rung separates little on SEED-VIG | Exploratory-confirmatory | frozen |

PREREG section 10, run on 2026-10-13 (RESULTS_LOG.md; `results/section10_summary.json`,
`results/rq2_seed_vig.json`). Exploratory-confirmatory, Holm within each dataset. Reported in
the paper in Section 4 ("Other preregistered analyses") since review round 8. Before that,
they had been planned for a supplement that the manuscript did not contain. (The earlier
"still to run" note here was out of date.)

| ID | Estimate | Status | Pipeline |
|---|---|---|---|
| E6 | CL-Drive (n = 18): θ EA −0.017 [−0.060, +0.025], row E; θ z +0.072 [+0.028, +0.119], row A, Holm p = .017 | Exploratory-confirmatory | Dev 5 |
| E7 | STEW (n = 45 per framing): EA LOSO effect −0.052 [−0.102, −0.001] (lo/hi) and −0.076 [−0.154, +0.003] (rating), Holm p = .254 over Deviation 5's family of 6 (.105 over the preregistered family of 2), not rejected. RA +0.042 and z +0.045 on lo/hi, not rejected; RA and z were added by Deviation 5 | Exploratory-confirmatory | Dev 5 |
| E9 | SEED-VIG θ EA-rest +0.002 [−0.030, +0.036], row C, read for comparison only (upper bound corrected from a hand-rounded +0.037 at review round 12) | Exploratory-confirmatory | Dev 5 |
| E10 | STEW θ EA, descriptive post hoc (the preregistered exact-ceiling premise does not hold; pooled none .935 and .918): lo/hi −0.082 [−0.130, −0.032], rating −0.127 [−0.200, −0.052]; block-design data, framings not independent | Post hoc, descriptive | Dev 5 |
| E11 | CL-Drive: LOSO BA none .393 against a class-prior baseline of .370; the decoder is near its floor, so θ EA there is uninformative about the widening | Exploratory-confirmatory | Dev 5 |
| E8 | RQ2, SEED-VIG ear-adjacent 6 minus full 17 under LOSO: +0.012 [−0.016, +0.034], row E at δ = 0.03 | Exploratory-confirmatory | Dev 5 |

## Descriptive

### D1. Cao ladder, method none

- **All 17 subjects:** pooled .855, block .840, LOSO .765.
- **The 14 multi-day subjects, matched:** pooled .859, block .843, day-disjoint .755,
  LOSO .759.
- **Allowed statement (aligned with the paper at review round 8):** on these 14 subjects there is no
  evidence of a cross-day subject component: held-out day minus LOSO = −0.004 [−0.059, +0.035], a
  wide interval. The earlier wording follows, kept for the record: holding out a whole day removed essentially
  all of the within-recording advantage. Untested; comparisons must use the same 14 subjects.
- **Pipeline:** frozen.

### D2. Class base rates alone give .713 group-level BA on Cao under the pooled split

- **Comparison:** the EEG model scores .902 by the same measure. Per subject, the prior
  baseline stays at or below .5. It predicts nearly one class per subject, so this is a
  property of the metric, not a finding.
- **Pipeline:** frozen.

### D3. The block rung reduces, but does not remove, adjacency on Cao

- **Result:** 37.5% of scored block-rung test epochs lie within 90 s of training data.
  Scoring only the far epochs gives .835 against .840.
- **Comparison:** on SEED-VIG the same proportion is 87%, with .745 against .775.
- **Pipeline:** frozen.

## Exploratory (post hoc, `experiments/exp16_posthoc_alignment.py`)

### X1. The Cao widening is broad

θ_i < 0 in 16 of 17 subjects. LOSO BA falls under EA in 15 of 17, and pooled BA rises in
13 of 17.

### X2. EA on Cao is not a uniform threshold shift

- The mean predicted-minus-true drowsy fraction is close to 0 under both methods.
- Per subject, the absolute prior error grows from .138 to .194, in both directions.
- Recall falls for both classes.

### X3. No subject-level correlate

Every Spearman correlation with the LOSO change has a 95% CI that includes 0 (n = 17).

### X5. Checks requested by the internal review (Deviation 8, `results/review_checks.json`)

All post hoc, with no multiplicity control.

- **EA's separate protocol effects (paired, method minus none).**
  - Cao: pooled +0.014 [−0.007, +0.035]; LOSO −0.076 [−0.105, −0.049].
  - SEED-VIG: pooled +0.020 [+0.013, +0.028]; LOSO +0.029 [−0.005, +0.061].
  - pBCI 2021: pooled +0.088 [+0.065, +0.110]; LOSO +0.006 [−0.036, +0.048].
  - COG-BCI (a): pooled +0.115 [+0.098, +0.133]; LOSO +0.029 [+0.002, +0.056].
  - COG-BCI (b): pooled +0.106 [+0.083, +0.132]; LOSO +0.033 [+0.001, +0.067].
  - The EA-rest rows are in `paper/v2/tables/protocol_effects.tex`.
- **S3 on far-from-training block epochs (Cao).** −0.064 [−0.094, −0.038], against −0.071 on
  all block epochs.
- **Eye and muscle sensitivity of θ_EA on Cao.** Features are dropped after alignment.
  - All features: −0.090 [−0.116, −0.066], which reproduces C1 exactly.
  - No delta or gamma: −0.092 [−0.146, −0.047].
  - No frontopolar, lateral-frontal or temporal channels: −0.123 [−0.196, −0.064].
- **pBCI 2021 covariance rank.** 61 of 61 in every subject-session unit.
- **What may be said.** The Cao widening is a LOSO fall, not an established pooled rise. It is
  not carried by the post-alignment delta and gamma features or by the post-alignment frontopolar and
  temporal channels (alignment still mixes those channels into the others), and
  S3's block-minus-LOSO change does not arise from block epochs adjacent to training data
  (this check concerns S3, not θ).

### X6. Checks requested by the second review round (Deviation 9, `results/review_checks_round2.json`)

All post hoc, with no multiplicity control.

- **Steering movement in the Cao window.** The window overlaps a steering movement for 4.4% of
  scored alert epochs and 5.9% of scored drowsy epochs; 483 epochs in all. With them removed
  from training and scoring:
  - θ_EA = −0.069 [−0.098, −0.044], which would read row D;
  - S6 = +0.266 [+0.219, +0.310].
- **COG-BCI MATB run order.** 11 of 87 session pairs repeat a participant's order, against
  1 in 6 by chance. On the 18 participants whose order never repeats:
  - held-out session − LOSO = +0.044 [+0.027, +0.063];
  - EA's change of it = +0.019 [−0.001, +0.042].
- **What may be said.**
  - The Cao widening persists without movement-overlapping epochs, although it is smaller.
  - The cross-session component is not produced by a repeated run order.

### X7. Causal-filter check on Cao (Deviation 10, `results/review_checks_causal_filter.json`)

Post hoc, with no multiplicity control. The frozen zero-phase band-pass can leak activity from
after deviation onset back into the pre-onset window. With the same band-pass applied as a
minimum-phase (causal) filter:

- θ_EA = −0.087 [−0.128, −0.049], which would read row D;
- S6 = +0.250 [+0.205, +0.291].

**What may be said.** Backward filter leakage does not produce the widening or the S6
result.

### X8. Reference robustness (Deviation 11, `results/review_checks_robust_reference.json`)

All post hoc, with no multiplicity control.

- **Cao reference concentration.** The 5% of epochs with the most variance supply a median 30%
  of a recording's reference trace (range 12% to 86%).
- **Cao with an outlier-robust reference.** The reference was refitted without epochs whose log
  total variance exceeds the recording's median by more than 3 scaled MADs; 226 epochs in
  all, excluded from the reference only. θ_EA = −0.054 [−0.080, −0.029], which would read
  row D, against −0.090 for the primary. The paired difference was tested afterwards (Deviation 12,
  X9): +0.037 [+0.010, +0.071], p = .017, unadjusted.
- **pBCI 2021 references.** Ledoit-Wolf shrinkage at most 0.0004. Condition numbers range from
  9,359 to 344,910.
- **What may be said.**
  - The Cao widening persists with an outlier-robust reference but is smaller: robust minus
    primary θ = +0.037 [+0.010, +0.071] (Deviation 12, X9). The excluded epochs were chosen by
    variance and are not shown to be artefacts.
  - The primary claim is scoped to raw signal without artefact rejection.
  - The pBCI EA features may carry amplified noise from weak directions, which bears on S5.

### X9. Reference composition (Deviation 12, `results/review_checks_reference_composition.json`)

All post hoc, with no multiplicity control.

- **Cao excluded epochs.** 226 epochs: 49% drowsy, against 43% of all analysed epochs. Per
  recording (34 with exclusions), excluded minus all drowsy fraction = −0.08 [−0.18, +0.03].
- **Cao paired difference.** θ with the robust reference minus primary θ, refitted in the same
  run, = +0.037 [+0.010, +0.071], permutation p = .017.
- **COG-BCI by participant group.** EA's LOSO effect is +0.039 [−0.014, +0.093] for participants
  1–9 (no Cz) and +0.024 [−0.005, +0.055] for participants 10–29.
- **What may be said.**
  - The robust reference reduces the widening. There is no clear evidence that it did so by
    shifting the reference's class mix, but the per-recording interval does not exclude a
    moderate shift, and the counts are not weighted by each epoch's share of the reference.
  - Whether the excluded epochs are artefacts is not established.
  - There is no evidence that COG-BCI's EA LOSO effect is confined to one reference group.

### X10. Class-balanced reference (Deviation 13, `results/review_checks_balanced_reference.json`)

Post hoc, with no multiplicity control; the reading rule was fixed in DEVIATIONS.md 13 before
the run. Balancing uses every recording's labels, so this is a diagnostic probe, not a method.

- **Cao, 46 recordings, 5 with one class** (these keep the primary reference in both arms);
  five draws per recording.
- θ for EA with a class-balanced reference = −0.069 [−0.092, −0.047], row D if read as primary;
  with a size-matched random reference = −0.088 [−0.110, −0.067]. The primary θ refitted in the
  same run is −0.090, as published.
- Balanced minus size-matched = +0.019 [−0.0001, +0.036], permutation p = .065. Size-matched
  minus primary = +0.002 [−0.019, +0.025].
- **What may be said.**
  - By the pre-fixed rule, the class mix of the reference is not supported as the main
    contributor to the widening: most of it remains with a balanced reference.
  - A contribution of moderate size is not excluded: the interval for the difference reaches
    +0.036 against a widening of about 0.09. Do not call class mix a minor contributor.
  - The probe balances only the labels; it cannot test class information carried by other
    features of the reference, such as state proxies in the early segment.
  - The smaller reference by itself does not change θ.

### X4. On pBCI 2021, alignment raises pooled BA but barely moves LOSO

- **Pooled:** none .811; EA .899, RA .911, EA-rest .931.
- **LOSO:** none .492; EA .497, RA .504, EA-rest .455.
- **Correction (2026-10-13).** RA pooled and EA LOSO were hand-rounded as .912 and .498.
  `results/paper_master_summary.csv` gives .911 and .497.
- **Status:** a θ for pBCI was not preregistered. Post hoc, θ_EA = −0.082 [−0.125, −0.038], also through a
  pooled rise; it is not independent of COG-BCI set (a). θ_z = +0.215 [+0.190, +0.240] and θ_RA = −0.088,
  descriptive. LOSO under z rises from .492 to .600 here, and from .531 to .623 (set a) and .567 to .653
  (set b) on COG-BCI, all observations only, with the class-balanced-session caveat. (Updated at review
  round 10.)
- **Pipeline:** Dev 2.

### X11. Operating characteristics of the inference (Deviation 15, `results/simulation_operating_characteristics.json`)

- **Status:** exploratory, descriptive; no EEG data. Plasmode generator built from the Cao
  four-cell vectors, plus normal, t3 and lognormal generators; n = 14, 15, 17, 29; 2,000
  replications per condition.
- Plasmode, true θ = 0: percentile bootstrap coverage 91.7 to 93.5% across n; paired t 95.0% at
  n = 17; sign-flip rejection 5.0% at n = 17; random-intercept interval coverage at least 99.9%.
- Decision rule, plasmode, n = 17: θ = 0 gives row D 2.9%, row A 2.9%, row C 75.5%; θ equal to
  the observed −0.090 gives row D in 100% of replications at every n.
- Lognormal: bootstrap coverage 83.7 to 88.2%, sign-flip rejection 11.5 to 14.7%.
- **What may be said.**
  - The percentile bootstrap undercovers slightly at these sample sizes; the paired t interval
    for the primary θ, [−0.118, −0.062], gives the same row.
  - The random-intercept interval over-covers as Corollary 1 predicts (r̂ = 1.96 for EA,
    limiting coverage .9999); it is less powerful, not safer.
  - The decision rule's false-widening rate under the plasmode null is about 3% at n = 17.
  - Not: that the inference is valid for strongly skewed contrasts.

### X12. Corollary 1 on the primary dataset (Mathematics version)

- **Status:** a theorem with a plug-in check. r̂ = 1.96 for EA and between 1.41 and 2.20 for EA,
  EA-rest, RA and z; s_a² + s_b² > 2 s_θ² for all four. The identity of Proposition 1 holds to
  1e-6 for all four (`tests/test_mixed_model_identity.py`).
- **What may be said.** On this dataset the random-intercept interval is conservative for all four
  methods. Not: that evaluation-protocol contrasts are conservative in general.

### X13. Further decoders and reference variants (Deviation 16, `results/decoders_mechanisms_cao.json`)

- **Status:** exploratory, with reading rules fixed before the run.
- Logistic regression on band power: θ_EA = −0.057 [−0.093, −0.022], replicates the widening;
  LOSO effect −0.102 [−0.161, −0.046], pooled effect −0.045 [−0.084, −0.008].
- Tangent-space logistic regression: θ_EA = +0.026 [−0.031, +0.076], does not replicate; LOSO
  effect +0.029 [−0.035, +0.087], pooled +0.003.
- EEGNet, default architecture, untuned (Deviation 18, `results/eegnet_cao.json`): informative
  (LOSO without EA .717, +0.217 [+0.172, +0.264] above chance); θ_EA = −0.021 [−0.073, +0.038],
  does not replicate; LOSO effect −0.024 [−0.075, +0.034], pooled −0.002. Its interval excludes
  the primary −0.090.
- One EA reference per band: θ = −0.087; minus primary +0.003 [−0.022, +0.031]; reading: broadband
  whitening not supported as a main contributor.
- Eigenvalues floored at 10% of their mean: θ = −0.047 [−0.070, −0.026]; minus primary +0.043
  [+0.018, +0.070], 48% of the widening; reading: inconclusive (a partial contribution).
- **What may be said.**
  - The widening is not specific to tree ensembles; on these data it is a property of EA combined
    with band power, not of EA alone.
  - Weak spatial directions of the reference contribute; the mechanism is not established.
  - Not: that EA harms covariance-based decoders or convolutional networks (one untuned EEGNet
    configuration was tested), or that the floor is a remedy (it was not
    evaluated as a method, and a widening remains).

### X14. Exact coverage of the random-intercept interval and its plug-in across datasets (Deviation 17, `results/coverage_theory.json`)

- **Status:** Theorem 1 (exact coverage under normality) and Corollary 1 (limit, size, local power)
  are proved in the Mathematics version; the formula agrees with Monte Carlo
  (`tests/test_coverage_formula.py`) in a conservative (rho = 5.25) and an anti-conservative
  (rho = 0.02) case. The plug-in is descriptive.
- Plug-in over 25 dataset-method pairs from 7 datasets (EA-rest left out where it repeats EA):
  rho between 1.20 and 6.78, all above 1; exact coverage at each dataset's n between .955 and
  .9999. Primary EA: rho = 5.25, exact coverage .9994 at n = 17; the nominal 5% random-intercept
  test behaves asymptotically like a paired test at level 1.2e-4.
- **What may be said.**
  - The exact expression and the condition rho > 1 are stated "to our knowledge" new for this
    design; the underlying technique (pooled error terms under non-sphericity, quadratic forms in
    normal variables) is classical and is cited as such.
  - In the evaluation-protocol data analysed here, every pair is on the conservative side.
  - Not: that all evaluation-protocol data are; the pairs share subjects within a dataset and
    come from one family of decoders, and the plug-in has sampling error.
