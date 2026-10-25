# Notes for the manuscript rewrite

Wording and caveats the project owner has fixed for the paper. Each one says what to write,
why, and where the supporting numbers live.

## The block rung is "reduced adjacency"

Call the block-pooled rung **reduced adjacency**. Do not call it adjacency-free, temporally
independent, or "no adjacency".

- **SEED-VIG.** 87% of the scored block-rung test epochs lie within 90 s of a training epoch
  of the same recording. Scoring only the remaining epochs lowers block BA from .775 to .745,
  still well above LOSO's .655 (`results/ladder_seed_vig_summary.json`, `block_boundary`).
- **Four sources of residual adjacency** (PREREG.md section 6):
  - block boundaries without a buffer;
  - slow drift within a recording;
  - Cao's 90-s label smoothing;
  - session-level alignment fitted on the whole recording.
- **Consequence.** Pooled minus block is a lower bound on the adjacency component, and block
  minus LOSO is an upper bound on the identity-plus-session component. State both bounds
  wherever the decomposition is reported.

## Feature z-scoring caveat

Per-session z-scoring standardises each feature with the test session's own mean and SD.
That mean depends on the session's class mix, so under LOSO the method can draw on the
proportion of drowsy epochs in the very session it is scoring, without seeing any label.

- **SEED-VIG.** z raises LOSO BA from .655 to .701 and closes part of the gap
  (θ = +.062, 95% CI [+.027, +.098], row A).
- **The label-blind comparison shows nothing.** EA-rest, whose reference comes from the first
  5 minutes and not from the scored epochs, gives θ = +.002 [−.030, +.037].
- **How to report z.** Do not present its gain as subject invariance. Say it may partly
  reflect transductive use of the test session's class mix. Report it next to S7, the
  preregistered Cao test of whether alignment to a label-blind baseline also closes the gap.
- **Wording.** Use "may partly", not "does": nothing so far separates the two explanations.

## Selection effect from the Cao inclusion rule

The preregistered rule (at least 10 scored epochs of each class across a subject's days)
was declared in PREREG v1 (e74cd28) before any label code existed.

- **Who was excluded.** 10 of 27 subjects: 2, 4, 6, 9, 12, 13, 14, 23, 54, 55. Three of the
  17 multi-day subjects are not in the day-disjoint rung (2, 9, 13), and all three also fail
  the main rule.
- **Why it matters.** Exclusion means too few trials of one class, so the analysed sample
  leans toward drivers whose state changed during the drive. θ and the ladder estimates
  generalise to that population, not to all drivers.
- **What to say in Methods and Limitations.**
  - The rule was pre-declared.
  - Which class was short is not reported per subject. It was never inspected before
    modelling, and stating it now would serve no inferential purpose.
  - Cui et al. (2023), using a stricter rule, kept 11 of the same 27 subjects.

## Post hoc and exploratory items (not preregistered)

Everything below arose after results were seen. None of it may appear in the paper as a
confirmatory finding. Each item states what would turn it into evidence.

### Day-disjoint versus LOSO on Cao

The preregistered family has no test of the subject-beyond-session component on Cao; S4
tests it on pBCI 2021. On Cao the day-disjoint rung exists only for 14 subjects, so any
statement must compare the same 14.

- **Matched means, method none** (descriptive; computed from
  `results/ladder_cao_per_subject.csv`): day-disjoint .755, LOSO .759, block .843,
  pooled .859.
- **Allowed wording:** "on the 14 multi-day subjects, holding out a whole day removed
  essentially all of the within-recording advantage, descriptively."
- **Not allowed:** comparing the 17-subject LOSO mean with the 14-subject day-disjoint
  mean.
- **Not done:** any test of this comparison. Running one would be a new, exploratory
  analysis and would be labelled as such.

### Why alignment widens the gap on Cao

- **The first post hoc explanation.** EA's reference absorbs each session's class mix and
  removes label-related signal. That was offered when the primary result came in.
- **S7 weakens it.** A label-blind reference (the first 5 minutes) also widens the gap,
  θ = −0.062 [−0.105, −0.024].
- **Untested alternatives.**
  - Subjects differ in their average vigilance level, and part of what discriminates alert
    from drowsy across subjects is that between-subject covariance difference. Alignment
    removes it by design.
  - The datasets differ in recording reference: Cao's files declare "common", and
    SEED-VIG's reference is not stored. They may therefore differ in how much shared,
    non-neural covariance alignment removes. Speculative: the SEED-VIG reference is
    unknown.
- **What it would take to test them.** A new, separately labelled exploratory analysis, for
  example alignment within subject rather than within recording, or alignment on
  channel-normalised covariance. None has been run.

### Per-subject shape of the EA reversal on Cao (exploratory, exp16, 2026-10-13)

Source: `results/posthoc_alignment_cao.json` and `results/posthoc_alignment_cao_per_subject.csv`.
The LOSO predictions were regenerated from the cached features and reproduce the frozen
per-subject BA exactly. n = 17.

- **The reversal is broad, not driven by a few subjects.**
  - θ_i is negative in 16 of 17 subjects. The median is −0.068 and the range is −0.209 to
    +0.008.
  - LOSO BA falls under EA in 15 of 17 subjects, and pooled BA rises in 13 of 17.
- **It is not a uniform threshold shift.**
  - Averaged over subjects, the mean predicted P(drowsy) minus the true drowsy fraction moves
    from −0.027 (none) to +0.002 (EA), so there is no average bias toward either class.
  - Per subject, the predicted drowsy fraction moves further from the true one: mean absolute
    error .138 for none, .194 for EA. The shifts go both ways. Subject 11 has 10% drowsy
    epochs and is predicted 70% drowsy under EA; subject 1 has 78% and is predicted 34%.
  - Recall falls for both classes: drowsy .688 to .624, alert .842 to .756.
- **No subject-level property tracks the LOSO change.** Spearman correlations with bootstrap
  95% CIs, all of which include 0:
  - true drowsy fraction 0.25 [−0.25, 0.70];
  - number of scored epochs 0.41 [−0.08, 0.76];
  - number of days 0.41 [−0.10, 0.74];
  - LOSO BA without alignment −0.31 [−0.77, 0.32];
  - EA's prior error 0.04 [−0.52, 0.63].
- **Wording.** With n = 17 these are descriptions, not findings. In the paper they appear
  only as an exploratory characterisation of where the reversal shows up, and they explain
  nothing.

### z-scoring on pBCI 2021 (observation only, 2026-10-13)

Per-session feature z-scoring raised LOSO BA on pBCI 2021 from .492 to .600
(`results/paper_master_summary.csv`). It is in no preregistered family, and it stays out of
the abstract and of CLAIMS.md. The paper lists it under future work.

The test that would settle it is the LOSO effect of z on the COG-BCI subjects that are not in
pBCI 2021. That test needs its own addendum, committed before any COG-BCI label is read.
Addendum B does not include it.

## Internal adversarial review, round 1 (2026-10-13)

Three reviewers, each given only `paper/v2` and `CLAIMS.md`: methods and statistics; EEG domain;
novelty and literature. Each point is listed with what was done. New analyses are under
Deviation 8; everything else is wording and is recorded here.

**Framing**
- *The title "Two Verdicts" overstates the result.* Raised by all three reviewers.
  Substantiated: EA raises both protocols on the workload data, and on Cao the pooled rise has
  an interval that includes zero (Deviation 8). The paper is retitled and the abstract,
  results, discussion and conclusion are reworded around the widening of the gap. The phrase
  "would report an improvement" is withdrawn.
- *"Both workload datasets" suggests two independent replications.* Substantiated. The
  sentence is reworded, and the overlap is stated wherever the two appear.
- *The abstract omits the inconclusive SEED-VIG result.* Substantiated. It is now stated in the
  abstract, the introduction and the conclusion.
- *The recommendation to report both protocols goes beyond the evidence.* Accepted. The
  conclusion now asks for subject-disjoint evaluation as primary, and for the change in the
  gap wherever a pooled score is shown.

**S3**
- *S3 restates C1 and is an upper bound.* Substantiated.
  - The section is retitled to the block-minus-LOSO difference.
  - The shared LOSO arm and the upper-bound reading are stated.
  - The far-epoch check under EA was run (Deviation 8).
  - Contribution 3 no longer calls it a decomposition.

**Statistics**
- *The decision table overlaps and has no precedence.* Substantiated. The rows are now defined
  by their bounds, in the order the code checks them (`src/ladder.py`, `decision_row`).
- *The mixed model is unspecified.* Substantiated. The formula, REML and Wald intervals are
  now stated.
- *Aggregation of per-subject BA.* Substantiated. Concatenation of out-of-fold predictions and
  averaging over seeds are now stated.
- *The rung covers different subjects.* Substantiated. "All rungs score the same epochs" is
  removed, and the coverage of the held-out-day rung is stated.
- *The per-subject prior is .5 by construction.* Substantiated. The text now says so; the
  baseline is used at group level only, and the LOSO fallback is stated.
- *Equivalence readings have no multiplicity control.* Substantiated. Stated in Methods and
  next to S2 and S5.
- *p-values at the Monte Carlo floor are inconsistent.* Partly substantiated. ".0001" and
  "<.0001" are different results: one flip versus none. The resolution is now stated. The
  p-value computation is unchanged, because it is frozen.
- *The class-mix explanation is applied to z-scoring only.* Substantiated. It is now extended
  to EA and RA, and "rules this out as sufficient" is corrected to "not necessary".
- *Rung naming.* Substantiated. The rung is now "held-out session" on MATB and "held-out day"
  on Cao and SEED-VIG, in the text and the tables.
- *CIs computed from n = 2.* Substantiated. The master table gives no CI below five subjects.

**Methods**
- *The alignment unit is undefined.* Substantiated. A per-dataset table now gives it. On MATB
  the unit is the whole session, so every unit holds all three classes.
- *Run identity on MATB.* Substantiated, and a design limit. It is now stated in Labels, in
  the COG-BCI results and in Limitations, citing Li et al. 2020. No held-out-run rung is
  possible.
- *Eye and muscle sources.* Substantiated. A limitation was added and the sensitivity checks
  were run (Deviation 8). EOG regression was not done, and the paper says so.
- *pBCI rank.* Checked: full rank (Deviation 8). Ledoit–Wolf shrinkage is stated.
- *C5 confounds preprocessing with sample.* Substantiated. Stated in CLAIMS C5, Results and
  Limitations.
- *Methods detail.* Band edges, Welch segments, epoch lengths, sampling rates and the
  EA-rest windows are now in the Methods and the dataset table.
- *Re-referencing.* Substantiated. The open question is rephrased in terms of rank and
  rotation.
- *"Label-blind".* Substantiated. Softened throughout, including CLAIMS C2.
- *PERCLOS threshold.* Partly substantiated.
  - The reviewer attributed thresholds of 0.35 and 0.7 to the dataset authors. The
    literature log records them only as a convention of later papers, so that attribution is
    not made.
  - The paper now states that the label is released continuous and that 0.5 is the
    preregistration's threshold.
- *Cao label smoothing inflates the pooled arm too.* Substantiated. A sentence was added.
- *The steering correction in the 3-s window.* Added to Limitations.

**Literature**
- *The Pandilova DREAMER claim rests on legacy material.* Substantiated, from the README at
  commit 99612ed. The claim is deleted.
- *The Pandilova revision is close prior work.* Substantiated. The novelty statement is
  narrowed, and the e3 contrast, which has the same form as theta, is described (literature
  log entry, 2026-10-13).
- *A [VERIFY] placeholder and a manuscript number in the bibliography.* Substantiated. Both
  are removed, and the citation test now fails on [VERIFY] in refs.bib.
- *The Jeong 70% contrast is not like for like.* Substantiated. It is now a loose comparison,
  and the paradigm question is qualified.
- *The motivation is uncited.* Substantiated. It now cites Kamrud et al. 2021, and the claim
  about alignment being evaluated under one protocol is softened.
- *Missing literature.* Added after verification against Crossref or arXiv: Kamrud 2021,
  Junqueira 2024, Apicella 2023, Li 2020 and Chevallier 2024.
  - MOABB is cited only for defining several evaluations while reporting within-session
    ones. That is what its text says; the reviewer's description went further.
- *The Yin et al. description.* Not substantiated. The literature log records that Tables 2
  and 3 were read in full and support the sentence. Unchanged.
- *The SEED-VIG cross-study inference ignores 87% adjacency.* Substantiated. The 87% figure is
  now reported, and SEED-VIG's ladder is excluded from that comparison.

**Taste**
- *The opening sentence of Results cites CLAIMS.md.* Kept, shortened. It is the reader's route
  from a number to its file.

## Internal adversarial review, round 2 (2026-10-13)

The three reviewers were fresh, and again each saw only `paper/v2` and `CLAIMS.md`. None found
a Critical issue. New analyses are under Deviation 9.

**Framing**
- *The conclusion revived a sign reversal ("on one dataset its sign did").* Raised by two
  reviewers. Substantiated: the Cao pooled effect includes zero. The conclusion and abstract
  now say that subject-disjoint evaluation revealed a loss the pooled protocol did not show.
  C1 states that no reversal is claimed.
- *SEED-VIG is described as "inconclusive".* Substantiated. Its interval excludes a widening
  larger than 0.024, and EA's LOSO effect there is positive. The abstract, results,
  limitations, introduction and conclusion now say that the primary result did not generalise
  to the second vigilance dataset. Row E is kept.
- *The premise is uncited; no study judges alignment under pooled splits.* Substantiated. The
  introduction now says that no such study is known. It frames the question as what alignment
  does for unseen people, and whether alignment changes the gap that leakage audits measure.
  The subject-disjoint effect is presented as the primary fact.
- *The title and "as applied in practice" overreach.* Substantiated. The title now names EA
  before a band-power decoder, and the phrase is removed. Wu 2025 is cited after
  verification. The reviewer said that review describes EA as a step placed before spatial
  filtering; the abstract does not say this, so the paper does not repeat it.
- *Wei et al. 2018 is missing.* Substantiated and verified. It is cited as the closest
  precedent for the EA-rest baseline.
- *The abstract omits the direction against the prediction.* Substantiated. Added there and
  in contribution 1.
- *The recommendation outruns the evidence.* Substantiated. It is now conditional and
  consistent across the abstract, discussion and conclusion.
- *Post hoc results appear in the abstract unflagged.* Substantiated. Flagged.

**Statistics**
- *The S3 sentence overreaches.* Substantiated. It is replaced by what the data show:
  reduced-adjacency BA barely moved under EA.
- *Percentile bootstrap intervals are narrow at small n.* Substantiated. Stated in the
  methods, with the rows it affects. Decisions are kept as preregistered.
- *Permutation p can be zero.* Substantiated as a convention. The frozen computation is kept
  and described, and the (b+1)/(m+1) bound is stated.
- *The prior baseline is not exactly .5.* Substantiated. Reworded.
- *Decision rows are applied unevenly to the secondary tests.* Substantiated. The methods and
  the replication caption now say that Holm decides the secondary tests.
- *Far-epoch scoring set.* Substantiated. The LOSO arm is unchanged, and the text says why.
- *Cao's held-out-day criterion is stated two ways.* Substantiated. One criterion is now used:
  recorded on two or more days.
- *CLAIMS X4 values and the C4 "as predicted" comparison.* Substantiated. Corrected (see
  RESULTS_LOG).
- *C6 title.* Substantiated. Reworded.

**EEG**
- *The ocular and muscle check drops features after alignment.* Substantiated. The claim is
  narrowed to post-alignment features. The pre-alignment test and EOG regression are listed
  as not done.
- *MATB run order.* Checked (Deviation 9). Order repeats at about chance rate, and the
  cross-session component holds on participants whose order never repeats.
- *Steering response in the Cao window.* Checked (Deviation 9, amended). The movement overlaps
  the window for about 5% of epochs. The widening persists without them, but is smaller.
- *COG-BCI reference and channel count.* Substantiated. The two montage variants and the
  58-channel intersection are now stated. The online reference is not documented, which is
  now a limitation; no re-referencing was attempted.
- *pBCI full rank is implausible.* The tolerance and the smallest singular-value ratio are now
  stated. Why the release is full rank is not settled by its documentation, and the paper
  says so.
- *The EA reference is under-specified, and the Cao reference set is label-selected.*
  Substantiated. Now specified: one Ledoit-Wolf covariance over concatenated, centred samples,
  fitted on trials kept by the labelling rule, including the unscored first 300 s. Added as a
  limitation.
- *Filter details and mains.* Substantiated. MNE's default design is now stated, checked
  against MNE: 50 Hz is only partly attenuated, and no notch filter was applied.
- *The pBCI gamma band and the single-segment Welch estimate.* Substantiated. Both are stated.
- *SEED-VIG inclusion.* Substantiated. No rule was applied, and all 21 participants have both
  classes.
- *The early-task reference still carries recording-level vigilance.* Substantiated. Stated
  in the discussion.
- *Taste: Cao is "event-locked pre-deviation" rather than "raw".* Not changed. The table row
  describes the signal, and the epoch row already says "3 s before each deviation".

**Not substantiated**
- *Kamrud et al.'s dataset count and survey claim.* Both are in the Crossref abstract ("five
  publicly available datasets"; "the majority of EEG-based cross-participant models have not
  adopted such guidelines"). Unchanged.
- *Li et al. 2020 volume and pages.* Crossref has only the early-access record. Unchanged.

## Internal adversarial review, round 3 (2026-10-13)

The three reviewers were fresh, and again each saw only `paper/v2` and `CLAIMS.md`. None found
a Critical issue. One new analysis is under Deviation 10.

**Statistics**
- *A post hoc finding credited to the preregistered test.* Substantiated. Contribution 1, the
  introduction and the conclusion now credit the widening to the preregistered test, and the
  fall in LOSO accuracy to a post hoc decomposition.
- *SEED-VIG "opposite sign"; status inconsistent.* Substantiated.
  - The text now says: point estimate positive; interval includes zero but excludes Cao's loss.
  - The abstract labels the dataset as previously analysed.
  - The conclusion says the widening was not observed on a dataset that also differs in
    labelling and epoching. No heterogeneity test is claimed.
- *The run-order subset weakens the set (a) C5 row A but was left out of the paper.*
  Substantiated; selective reporting. The subset reduction, +0.019 [−0.001, +0.042], is now
  reported next to the row, and CLAIMS R1 notes that the row is fragile.
- *The far-epoch check is attributed to theta.* Substantiated. It is now attributed to S3.
- *Sign convention for component changes.* Substantiated. It is defined once in Methods (none
  minus method; positive means a reduction) and used consistently, including in the figure
  caption.
- *"Smaller" without a test.* Substantiated. It now reads "point estimates smaller;
  differences not tested".
- *The S6 caveat is missing from the paper.* Substantiated. Added to Results.
- *The abstract's COG-BCI sentence lacks its qualifiers.* Substantiated. It now says
  "unadjusted replication" and names the block design.
- *"Class base rates alone".* Substantiated. It now reads "per-subject class base rates".
- *Taste: random-intercept-only mixed model; "reversal" in CLAIMS.* The model is unchanged,
  because it is preregistered. "Reversal" is replaced by "widening" in CLAIMS C2, N2 and X1.

**EEG**
- *Zero-phase filter leakage into the pre-onset window.* Substantiated as a possibility, and
  tested (Deviation 10): with a causal filter, theta and S6 hold. Reported in Results and
  Limitations.
- *pBCI rank.* The text now says the rank was computed on the unshrunk sample data, and the
  release is described "by its authors" as average-referenced.
- *Reproduction details.* Added:
  - Cao event codes and the handling of missing responses;
  - Welch window and overlap;
  - classifier defaults and the absence of class weighting;
  - the epochs EA, RA and z are fitted on;
  - RA's per-epoch estimator.
  - pBCI is used as released, already stated.
- *S3 and C5 sign convention.* As above.
- *Ocular and muscle activity on MATB.* No check was run. The limitation now says the caveat
  applies with particular force to the COG-BCI pooled rise.
- *SEED-VIG labels are ocular.* Added to Limitations.
- *Taste: EA-rest differs between the vigilance and MATB data.* Stated in Methods.

**Literature**
- *The label-shift literature predicts the pattern.* Substantiated. SPDIM (arXiv:2411.07249)
  and Kobler et al. (arXiv:2206.01323) were verified on arXiv and added.
  - The paper states that the Cao-versus-MATB pattern is consistent with the prediction but
    does not test it. No mechanism is claimed.
  - The balanced-subsampling test is listed as the first open question.
  - The related-work sentence was present on disk after an interrupted edit, and is kept.
- *The abstract lacks the block-design caveat.* Substantiated. Added there and in the
  conclusion, and contribution 1 now says "consistent with".
- *The significance argument.* Substantiated. The introduction and conclusion now locate the
  gap's relevance in leakage audits and benchmarks that report pooled and subject-disjoint
  scores together.
- *Bibliography.*
  - Del Pup DOI added (Crossref).
  - Jeong's full name added; the literature log records it from the licence.
  - The Pandilova note now says "companion code to a manuscript under revision". The
    manuscript number stays out of the citation.
  - Li et al. TPAMI volume and pages: not confirmed by Crossref, so unchanged.
- *The opening claim is cited only to non-vigilance sources.* Substantiated. Softened to "EEG
  decoders, including those for vigilance and workload".
- *Taste: shorter title.* Not changed. The current title states the scope that round 2
  asked for.
- *Kamrud survey claim.* Again not substantiated: the Crossref abstract contains it.

## Internal adversarial review, round 4 (2026-10-15)

The three reviewers were fresh, and again each saw only `paper/v2` and `CLAIMS.md`. None found a
Critical issue. No new analysis was run; every change is wording, a reference, or a table
format.

**Statistics**
- *The label-shift pattern is cherry-picked.* Substantiated. The discussion now also gives the
  two observations that cut against it (SEED-VIG; EA-rest on Cao) and calls the evidence
  mixed.
- *"Exaggerating a small gain on COG-BCI".* Substantiated. The text now says the LOSO change's
  unadjusted interval barely excludes zero, and that the pooled rise may partly reflect the
  block design.
- *Deviation bookkeeping.* Substantiated. Methods, Results and the CLAIMS pipeline table now
  list Deviations 8 to 10 and three review rounds.
- *SEED-VIG "incompatible".* Substantiated. It now reads "does not overlap Cao's interval".
  CLAIMS E2 carries the post hoc readings and their status.
- *CLAIMS C2 says more than the paper.* Substantiated. It is aligned to "not necessary".
- *The S2 equivalence caveat is missing in the discussion.* Substantiated. Restated.
- *S4 conflates subject-specificity with training-set size.* Substantiated. Added to
  Limitations; no size-matched analysis was run.
- *Possible macro mis-wiring (.835, .840).* Checked; not an error. `CaoBlockAll` and
  `CaoBlockNone` are the same quantity. `CaoBlockFar` (0.83476) and `CaoBlockEA` (0.83502)
  coincide at three decimals.
- *S5 precision differs between table and text.* Substantiated. The table now prints an
  estimate that rounds to zero to four decimals.

**EEG**
- *LOSO and held-out-day folds read as leaky.* The analysis does not leak: the unscored epochs
  are held out with their subject or day, predicted and not scored. The wording is fixed. The
  sentence on code assertions states only what the code asserts: LOSO disjointness is
  asserted, and held-out-day disjointness holds by construction.
- *MATB LOSO gains rest on a class-balanced test unit.* Substantiated. Stated in Results,
  Discussion and Limitations, with the EA-rest contrast (−0.012 [−0.039, +0.015] on COG-BCI
  (a)).
- *Cao labels are relative to each session.* Substantiated. A sentence was added in Labels.
- *EA reference details.* Substantiated. Added:
  - centring on the unit mean;
  - per-unit Ledoit-Wolf intensity;
  - whitening before Welch;
  - pyRiemann's default mean for RA;
  - band-power aggregation and edge inclusion;
  - the rest segments;
  - SEED-VIG's whole-epoch rule.
- *pBCI noise amplification.* Partly addressed. The text now says the ratio is of data
  singular values, so the eigenvalue ratio is near its square, and that the shrinkage
  intensity was not recorded.
- *The rank check undercuts the preprocessing confound.* Substantiated. Limitations now says
  the release's preprocessing could not be verified, so the preprocessing explanation for C5
  is itself uncertain.
- *Cao's mains frequency and reference.* Substantiated. Stated as not given in the files.
  Neither is asserted.
- *Taste: "the file we read".* Accepted. The commit and file are named.

**Literature**
- *"Standard" alignment; broadband EA.* Substantiated in part.
  - "Standard" is removed, and the paper says EA is applied to the broadband signal.
  - Band-specific EA is added as an open question.
  - The reviewer quoted Wu 2025's placement guidance, but it was not verified from a source
    we read, so it is not cited. The EA here is applied after band-pass filtering in any case.
  - The reviewer's claim that none of Wu's 13 paradigms is vigilance or workload was also
    unverified, and is not stated.
- *The relevance of theta is asserted.* Substantiated. The sentence and the recommendations
  are narrowed to split-ladder audits, citing the two audits.
- *COG-BCI called a replication.* Substantiated. It is now "a widening by a different route,
  not a replication of the subject-disjoint loss".
- *"Misstated what alignment does for unseen people" is circular.* Substantiated. It now
  reads "a pooled-only evaluation would have given a different verdict".
- *Pandilova e4, and one of four e3 files.* Substantiated. Both are now stated in the
  discussion.
- *Li et al. TPAMI volume.* Volume 43, pages 316-333 added from Semantic Scholar. Crossref
  still lists only the early-access record.
- *Missing references.*
  - He and Wu 2020 (label alignment): added after verification (Crossref; Europe PMC
    abstract), as the class-aware comparison in the open question.
  - Mellot et al. 2023: added after verification (Crossref).
  - Zhao et al. 2021: not added. The reviewer took its author list from a search snippet, and
    its role duplicates label alignment.
  - Kapoor and Narayanan 2023: not added. It is a general leakage taxonomy, and the
    transductive exception is already declared and discussed.

## Internal adversarial review, round 5 (2026-10-15)

The three reviewers were fresh, and again each saw only `paper/v2` and `CLAIMS.md`. None found
a Critical issue. One new analysis is under Deviation 11.

**Statistics.** No Major issue; every headline number was rechecked.
- *Equivalence readings conflict with "Holm decides".* Substantiated, and found to be a
  mislabel. PREREG section 8 defines two-sided Holm tests for the secondary family and defines
  equivalence (row C) for the primary only. S2 and S5 are now called descriptive readings, and
  CLAIMS C7 is corrected.
- *"Absent".* It now reads "not detected", with its interval.
- *The abstract's COG-BCI clause lacks "post hoc" and the overlap.* Both added.
- *A descriptive Cao cross-day result is omitted.* Added: held-out day .755 against LOSO .759
  on the 14 multi-day subjects.
- *Test sidedness.* Stated as two-sided, as preregistered.
- *The far-epoch wording.* Changed to "does not depend on", noting that the change comes
  mainly from the LOSO arm.
- *The Fig. 3c caption claims a literature practice.* Reworded descriptively.
- *Taste: θ against the gap.* The discussion now distinguishes what the gap, θ and the
  per-protocol effects each say. The abstract recommends reporting both per-protocol effects.

**EEG**
- *Major: the EA reference is outlier-sensitive.* Substantiated and tested (Deviation 11).
  - The widening persists with a robust reference but is about two-fifths smaller.
  - The claim is now scoped to raw, unrejected signal in CLAIMS C1, the conclusion and the
    limitations.
  - The EA-RA difference is discussed in this light.
- *EA-rest's reference differs in content.* Substantiated. Stated, and its observation is
  called non-discriminating for the label-shift account.
- *Block design explains the level, not the change under EA.* Substantiated. Stated, with an
  untested alternative reading.
- *pBCI near-singular references.* Quantified (Deviation 11): shrinkage at most 0.0004,
  condition numbers up to about 345,000. Added as a limitation bearing on S5. No eigenvalue
  floor was tried.
- *Reproduction details.* Added: the alert RT is per recording and includes the first 300 s;
  the full Cao channel list; pBCI is not filtered again. RA's per-epoch Ledoit-Wolf estimator
  was already stated.
- *Taste: Cao mains.* Stated from the dataset paper: recorded in Taiwan, with mastoid
  references.

**Literature**
- *Major: retitle around the LOSO loss.* Partly accepted.
  - The title keeps the preregistered estimand, because the LOSO loss comes from a post hoc
    decomposition.
  - The abstract's recommendation now asks for both per-protocol effects, matching the
    conclusion.
- *Major: the preregistration cannot be verified externally.* Substantiated. The statements
  now say that it was not deposited with a third-party registry and that commit dates are not
  independently time-stamped. Depositing it, for example on OSF, is the author's decision and
  was not done here.
- *Pandilova characterised from one of four files.* Substantiated. All four were read: 2 of
  28 intervals exclude zero, both on DEAP arousal, where the removal narrows the gap. The text
  is corrected.
- *Chu et al. 2026.* Verified on arXiv and added.
- *SPDIM is published at ICLR 2025.* Verified on the proceedings page and updated.
- *Kobler et al. venue.* Not verified (rate-limited), so it stays as arXiv.
- *Li et al. year.* Kept as 2020, the early-access date, with volume 43, pages 316-333.
- *Pandilova manuscript.* None public; the bibliography note now says so.

## Internal adversarial review, round 6 (2026-10-15)

The three reviewers were fresh, and again each saw only `paper/v2` and `CLAIMS.md`. None found
a Critical issue. One new analysis is under Deviation 12.

**Statistics and EEG (raised by both reviewers)**
- *Major: the "artefactual" wording outruns the robust-reference check.* Substantiated. The
  excluded epochs were chosen by variance and might have been drowsy.
  - Checked (Deviation 12). They were not disproportionately drowsy, and the paired difference
    robust minus primary is +0.037 [+0.010, +0.071].
  - The text now says "high-variance", reports the paired difference, and states that the
    epochs are not shown to be artefacts.
  - The abstract now carries the scope (raw, artefact-unrejected signal) and the robust
    estimate.

**Statistics, minor**
- *The Methods shrinkage sentence contradicted Results.* Fixed.
- *"Attributes the widening".* Changed to "mainly".
- *pBCI theta not mentioned.* Now stated once as post hoc: −0.082 [−0.125, −0.038], not
  independent of set (a).
- *An absence claim from a point estimate.* Now "no evidence of", with the paired interval
  −0.004 [−0.059, +0.035].
- *EA against RA attributed without a test.* Now marked not tested.
- *S5 row "C" in the replication table.* Secondary rows are now shown in parentheses, and the
  caption notes that no equivalence decision was preregistered.
- *CLAIMS D3 title.* Changed to "reduces, but does not remove".
- *Taste: "exploratory-confirmatory" in the abstract.* "Previously analysed" is kept, for
  length.

**EEG, minor**
- *COG-BCI reference may differ for participants 1–9.* Checked (Deviation 12). EA's LOSO effect
  is similar in both groups. Reported.
- *Ledoit-Wolf on autocorrelated samples.* Stated in Methods as a likely cause of
  under-shrinkage.
- *Content below 1 Hz in the reference.* The −6 dB point (0.5 Hz) and centring on the unit mean
  are now stated, as routes by which vigilance state can enter the reference.
- *Reproduction details.* Added: Welch detrending; how COG-BCI epochs are cut; rest segments
  used at their recorded length; the Cao mastoid reference, recorded as channels, with linking
  not stated.
- *Taste: re-referencing invariance.* Now qualified "for the unshrunk covariance".

**Literature**
- *Major: the Jeong audit runs transductive Riemannian re-centering.* Substantiated that the
  analysis exists; not substantiated that it is a theta-style contrast. Its results file
  reports the subject-overlap component within each variant (+0.017 to +0.033 under
  re-centering), not a change relative to the unaligned decoder. Related work and the
  discussion now describe it accurately, and the "different operation" sentence is revised.
- *Major: the abstract lacks the scope and the robust estimate.* Substantiated. Added.
- *Kapoor and Narayanan 2023.* Verified (Crossref, Europe PMC) and added. It is cited only for
  leakage in general, because its abstract does not itself name preprocessing fitted on test
  data.
- *Kobler et al. venue.* Confirmed as NeurIPS 35 via Crossref and updated.
- *Li et al. year.* "Early access 2020" added to the entry.
- *Wu 2025 paradigm count.* The published abstract says 13.
- *Taste: title length.* Not changed.

## Internal adversarial review, round 7 (2026-10-17)

There were three fresh reviewers. The novelty and literature reviewer stopped early on a usage
limit and returned no report, so its brief is carried into round 8. Neither returning reviewer
found a Critical issue. No new analysis was run; one descriptive interval was added from
existing files.

**Statistics**
- *Major: a null composition check is used to rule out the class-mix route.* Substantiated.
  The text now says there is no clear evidence of a class-mix shift. The per-recording interval
  does not exclude a moderate shift, and the counts are not weighted by each epoch's share of
  the reference, so a class-mix contribution is not ruled out. CLAIMS X9 says the same. The
  trace-weighted fraction was not computed.
- *A causal reading of one uncorrected post hoc test.* Substantiated. It now reads "consistent
  with sensitivity", gives the number of epochs (226) instead of "a few", and calls the
  difference an uncorrected post hoc difference.
- *"Not tested" contradicted a tested difference.* Fixed: the robust-reference check is
  separated from the untested ones.
- *The block-rung inference had no interval.* Substantiated. The paired block effect of EA is
  added as post hoc: −0.005 [−0.028, +0.020].
- *Deviation numbering.* Updated to 8–12 in Methods and Results.
- *"Equivalence bound" in the pBCI figure caption.* Now "marks ±0.04 for reference".
- *When the Holm family was fixed relative to reading the Cao labels.* Stated from the commit
  history:
  - the inclusion count read the labels (5bf8c6b, 2026-10-12 02:23);
  - Addendum A fixed the family later that day (395b97d, 18:20);
  - both came before sign-off (6455147, 19:25) and before any Cao model fit.
- *A garbled Cao reference sentence.* Rewritten (see EEG 1).
- *The protocol for the prior-bias numbers.* Named as LOSO (`exp16_posthoc_alignment.py`
  uses LOSO predictions).
- *"Bounds what the EEG decoder adds".* Now "compares the EEG decoder with".
- *The Labels sentence on class mix states an untested claim backwards.* Now a hedged
  hypothesis about how whitening could remove label information.
- *"−0.000" in the replication table.* The four-decimal rule now applies there too.

**EEG**
- *The Cao reference.* Checked in the raw file s01_051017m: the A1 and A2 channels are flat
  (SD 0), and the file's reference field is "common". The text now says the dataset paper
  places the reference electrodes on both mastoids and that A1/A2 are flat in the files,
  consistent with data stored against that reference.
- *The class-mix sentence in Labels.* As above.
- *The 50 Hz asymmetry.* Computed from MNE's design: the amplitude gain is 0.60 at 50 Hz and
  0.0008 at 60 Hz. Now stated in Methods and Limitations as a cross-dataset difference. No
  notch re-run was made.
- *The pBCI conditioning figures.* Now says the singular-value ratio is before shrinkage and
  the condition numbers after, from different units.
- *Deviation 12 missing from the list.* Fixed.
- *pBCI epochs and the resting-state file.* Checked:
  - the released task epochs are consecutive and non-overlapping (event latencies 500 samples
    apart at 250 Hz);
  - the resting-state file has thirty 2-s epochs of 61 channels at 250 Hz from the same
    release, and its preprocessing is not documented separately.
  - Stated.
- *COG-BCI per-run filtering.* Stated: each run is filtered on its own with MNE's default edge
  padding, and epochs near run edges are kept.
- *"Raw" next to the partly ICA-cleaned cross-session result in the abstract.* The workload
  sentence now says "partly ICA-cleaned".
- *Taste: RA's robustness given as fact.* Left, since the sentence is marked not tested.

## Internal adversarial review, round 8 (2026-10-17)

The three reviewers were fresh, and again each saw only `paper/v2` and `CLAIMS.md`. None found
a Critical issue. The EEG and the novelty reviewers found no Major issue either. No new
analysis was run; the section 10 results already existed.

**Statistics**
- *Major: preregistered analyses were left out without saying so.* Substantiated.
  - The PREREG section 10 analyses (SEED-VIG Holm family, CL-Drive, STEW, RQ2) had been run on
    2026-10-13, but the outline put them in a supplement that the manuscript did not contain.
  - They are now in the paper: a Results subsection and a generated table
    (`tables/section10.tex`, checked by `tests/check_numbers.py`). The preregistration
    subsection states that every preregistered analysis is reported.
  - CLAIMS' "still to run" note was out of date and is replaced by E6–E8.
  - The STEW EA LOSO effects are losses in point estimate, as on Cao, but neither is
    established. CL-Drive θ_EA is inconclusive.
- *Major: the z-scoring future-work test was impossible as written, and its data were already in
  the paper.* Substantiated.
  - The paragraph now reports the COG-BCI z LOSO rises from the master table as observations,
    with their non-independence from pBCI 2021.
  - It also reports z's row-A results on SEED-VIG and CL-Drive.
  - A confirmatory test is said to need a dataset not yet analysed.
  - No z test was added.
- *Addendum A's dataset choice was informed by data.* Substantiated. It is now stated that pBCI
  2021 was chosen for S4 and S5 knowing that only 14 Cao participants had two or more days.
- *The conclusion overstated the robust-reference result.* Reworded to "smaller when
  high-variance epochs were excluded (an uncorrected difference)".
- *The §4.2 heading claimed too much.* It is now "The gap also widens with a reference from
  unscored epochs".
- *Robustness checks were treated unevenly.* The discussion now says why only the
  robust-reference comparison was tested: it alone keeps the scored epochs and the filter fixed.
- *CLAIMS D1 was stronger than the paper.* Aligned.
- *The thin-margin rows.* The general bootstrap caveat in Methods already names COG-BCI C5 set
  (a); SEED-VIG's U = 0.041 is discussed in its section. Unchanged.
- *Taste: the heading "What the results rule out".* Renamed "Checks of candidate routes".

**EEG (no Major)**
- *S7 wording.* Aligned with C2. The early segment may still carry a proxy of the class mix.
- *EA and RA also differ in centring.* Stated: per-epoch covariances are centred on their own
  epoch mean, while the EA reference is centred on the unit mean.
- *Mains wording and a duplicate sentence.* Fixed: about 0.6 amplitude, roughly −4 dB.
- *Package versions.* Stated in Methods; they match `requirements.txt` and the environment.
- *The pBCI EA-rest reference may be processed differently from the task data.* Added to
  Limitations.
- *COG-BCI run-edge epochs.* The first and last epoch of each run, 2 of about 150; stated.
- *Taste: "raw".* Now "band-passed signal without artefact rejection" in the abstract and
  conclusion.

**Novelty (no Major)**
- *Peer-reviewed sources for reporting both arms.* Added: Kamrud et al. 2021 and Del Pup et al.
  2025, alongside the audits.
- *The abstract's "subject component" sentence omits the training-size confound.* Now reads
  "training on the person's other session, a week apart, improved accuracy".
- *Wu 2025 cited selectively.* Checked against arXiv v2:
  - Wu recommends EA after temporal filtering, because filtering suppresses large values that
    "may be outliers". This bears on X8.
  - The EA-EEGNet table is confirmed.
  - The reviewer's claim that Wu names driver drowsiness as untested is not supported: Wu lists
    it only as an example of a BCI regression problem.
  - The outlier point is noted here, and the paper's text is unchanged.
- *Pandilova: the whitening, the random-direction control and the removal ranks.* Now stated in
  Related Work.
- *Pandilova manuscript title.* Not added. The bibliography note says the code accompanies a
  manuscript under revision; the title can be added on publication.
- *Li et al. year.* Kept as 2020 with "Early access 2020".
- *Optional references (T-TIME; Albuquerque et al.).* Not added. Neither was fully verified by
  the reviewer, and neither changes a claim.
- *Taste: contribution 4.* Kept.

## Internal adversarial review, round 9 (2026-10-17)

The three reviewers were fresh, and again each saw only `paper/v2` and `CLAIMS.md`. None found
a Critical issue. The EEG reviewer found no Major issue. No new analysis was run.

**Statistics**
- *Major: the secondary predictions are never stated.* Substantiated. A Methods table now lists
  S1 to S7 with their PREREG section 8 predictions and outcomes:
  - S7 is opposite to its prediction;
  - S3's predicted fraction is not supported;
  - S4 is smaller than Cao's component in point estimate, which was not tested.
- *SEED-VIG's S3 analogue is missing.* Added: +0.014 [−0.019, +0.048], 11% of the difference,
  with the caveat that the rung separates little there. The far-epoch pair is .745 against
  .775.
- *Where the STEW rule came from; rows applied to LOSO effects.* The ceiling rule is
  preregistered (PREREG section 10). STEW rows now show no decision letter. The caption and the
  text say that the preregistration names EA only and that RA and z were added with the Holm
  families (Deviation 5).
- *STEW text gives EA only.* The positive RA and z point estimates on lo/hi are now
  mentioned.
- *CLAIMS X8 contradicts X9.* Fixed.
- *Commit order.* Methods now says that the Cao results were produced after sign-off, with the
  code at 6455147.
- *The tested difference lacks its p.* Added: p = .017, unadjusted.
- *Taste: duplicate z paragraphs.* Left; the two paragraphs say different things.

**EEG (no Major)**
- *The MATB z gains lack the class-balance caveat.* Substantiated. Added in the discussion and in
  Limitations, which now covers EA, RA and z.
- *The EA reference reads as non-standard.* Now said to equal He and Wu's reference up to the
  unit-mean term, a constant scale and shrinkage, since the epochs have equal length.
- *The held-out-session rung differs between pBCI (one other session) and COG-BCI (two).*
  Stated. "Replicates" is limited to the sign.
- *The COG-BCI rest is under-specified.* Measured on three participant-sessions: about 60 s,
  giving 29 or 30 two-second epochs, band-passed like the task runs (`exp14_ladder.py`). Stated.
- *Delta leakage on 2-s epochs.* Stated.
- *CLAIMS X8.* Fixed.

**Novelty**
- *Major: the summary sections leave out CL-Drive and STEW.* Substantiated; selective at the
  level readers take away.
  - The abstract, the discussion opening and the conclusion now say that the widening was not
    observed on two previously analysed datasets (SEED-VIG; CL-Drive, whose interval also
    excludes a primary-sized widening).
  - They also say that STEW's subject-disjoint point estimates were losses that were not
    established.
- *Major: Schroeder et al. 2025 is missing.* Verified via Crossref and added. Its abstract shows
  that respecting block structure in cross-validation changes classifier rankings on three
  n-back datasets. The reviewer said one of them is COG-BCI; the abstract does not say so, and it
  is not cited. The paper now states its difference: subject overlap and alignment.
- *The Jeong 0.08 gain.* Verified in the README and added.
- *The jeong2026 bibliography note.* Now names the revision files and commit.
- *The introduction does not flag the audits as unpublished.* Fixed.
- *Li et al. year.* Kept as early access 2020. Neither Crossref nor Semantic Scholar gives 2021.
- *STEW row letters.* Removed, as above.

## Internal adversarial review, round 10 (2026-10-17)

The three reviewers were fresh, and again each saw only `paper/v2` and `CLAIMS.md`. None found
a Critical issue. The novelty reviewer found no Major issue. No new analysis was run; post hoc
θ for z and RA on the MATB data was computed from existing per-subject files and is labelled
descriptive.

**Major (statistics and EEG): CL-Drive, STEW and RQ2 had results but no methods.**
Substantiated. Methods now has a paragraph for each, taken from `exp17_section10.py` and the
data modules:
- **STEW.**
  - 14-channel Emotiv at 128 Hz; 45 participants with ratings.
  - Non-overlapping 4-s epochs, under two framings: lo/hi, and the rating grouped 1–3, 4–6
    and 7–9.
  - The alignment unit is the participant, covering both recordings, so lo/hi units hold both
    classes. The reviewer's concern that the STEW losses follow from the design does not apply.
  - There is no EA-rest. The ceiling rule is preregistered.
- **CL-Drive.**
  - Muse TP9, AF7, AF8 and TP10 at 256 Hz; 18 participants on disk; 9 levels.
  - 10-s rating windows, at most 18 per level, with the same three-way grouping. Windows with
    gaps are dropped.
  - The unit is the participant. On four channels EA is a 4×4 whitening, which is stated.
- **RQ2.** No alignment; δ = 0.03, as preregistered.

Citations (Lim 2018; Angkan 2024), a related-work mention and data-availability entries were
added. The abstract and conclusion now say "four-channel workload".

**Statistics, minor**
- *z and RA per protocol on MATB.* Added in the discussion as post hoc and descriptive:
  - θ_z = +0.215 [+0.190, +0.240] on pBCI and +0.191 on COG-BCI (a);
  - θ_RA = −0.088 and −0.096.
- *The list of bootstrap disagreements is incomplete.* Completed: COG-BCI (b) θ_EA against the
  mixed model, and the STEW lo/hi EA and RA effects.
- *Deviation 5 enlarged the STEW family.* Stated: over the preregistered family of the two EA
  tests, Holm p would be .105 for both, and no decision changes.
- *CLAIMS does not match the paper.* Aligned:
  - X4 now has the pBCI θ and the z LOSO rises;
  - E5 has its interval;
  - E7 has RA, z and the Holm note;
  - E9 records the SEED-VIG EA-rest row C as comparison only;
  - X5 says "post-alignment".
- *"Partly ICA-cleaned" is ambiguous.* Now "on ICA-cleaned and raw workload data".
- *Taste: the Pandilova author rendering.* Kept; no full name is public.

**EEG, minor**
- *EA and EA-rest references differ in length.* Added to the discussion as an untested
  alternative: a noisier, shorter reference applies a fixed random distortion per unit, which
  the pooled split can learn.
- *The CL-Drive interval excludes only Cao's point estimate.* Corrected in the abstract ("the
  primary estimate") and in the discussion.
- *How the section 10 rows were assigned.* The table caption now says θ rows are read with the
  primary decision table, for comparison only, and that Holm decides.
- *Taste: A1/A2 linked.* Left as stated; linking is not documented.

**Novelty, minor**
- *Jang et al. 2025 and Wimpff et al. 2023.* Not added. Both exist on arXiv, but their abstracts
  do not confirm what the reviewer attributed to them: Jang's use of the Cao data and its F1
  values, and Wimpff's method being EA with batch-norm updating.
- *The recommendation restates existing practice.* The conclusion now says that subject-disjoint
  evaluation is already usual, and puts the weight on reporting the gap change and the
  per-protocol effects.
- *Pandilova commit.* Added in related work.
- *The duplicate z paragraphs.* Merged.
- *STEW's unadjusted interval.* Noted.
- *yin2025.* DOI and pages added from Crossref (5686–5700; the reviewer's 5675–5689 did not
  match Crossref). Li et al. is kept as early access 2020.

**A hand-typed value caught before commit.** While aligning CLAIMS X4, I first typed the
pBCI θ_z interval from memory as [+0.155, +0.275]. The generated value is [+0.190, +0.240]. It
was corrected before any commit. Nothing in the manuscript was affected, because the paper
takes the value from `numbers.tex`.

## Internal adversarial review, round 11 (2026-10-17)

The three reviewers were fresh, and again each saw only `paper/v2` and `CLAIMS.md`. None found
a Critical issue. The novelty reviewer found no Major issue. No new analysis was run.

**Statistics**
- *Borderline Major: the STEW and CL-Drive absolute accuracies are not reported.* Substantiated.
  The master table now has rows for STEW lo/hi, STEW rating and CL-Drive (pooled and LOSO).
  The table generator imports `exp17_section10` for their configuration.
- *Per-subject BA for subjects with fewer classes.* Stated in Methods. BA averages recall over the
  classes present, and a single-class subject has no BA. Counted from the cached data:
  - every STEW participant has two classes in both framings;
  - CL-Drive has 14 participants with three classes and 4 with two.
- *The wrong end of Cao's interval.* Fixed: CL-Drive nearly reaches "the end of Cao's interval
  nearest zero".
- *"One more session".* Now "one (pBCI) or two (COG-BCI)".
- *The abstract's cross-dataset reading is not labelled.* Now reads "primary point estimate (post
  hoc reading)".
- *Section 10 row convention.* Rows are now parenthesised.
- *"Different verdict" on COG-BCI.* Now "a much larger benefit than subject-disjoint evaluation
  did".
- *CLAIMS C5 "equivalence result".* Reworded.
- *Taste: the S7 sentence placement.* Moved before the post hoc sentence in the abstract.

**EEG**
- *Major: the STEW rating chance level was misstated as .333.* Substantiated; it was my caption
  error, introduced earlier this round. Per-subject chance is 1/k for k classes present: .5 on
  STEW. The caption is corrected, and the Results now say that unaligned LOSO on the rating
  framing (.568) is only just above chance and that EA (.492) is at chance.
- *EA-rest rows shown for STEW and CL-Drive.* Removed. The pipeline had passed the task epochs as
  the rest reference, so those rows equalled EA and are not defined. `exp17_section10` now lists
  `NOT_APPLICABLE_DATASETS`.
- *The block design also applies to STEW and CL-Drive.* Stated.
- *The class-mix summaries disagree in sign.* Stated; the direction is undetermined.
- *RQ2's reference.* Stated: long scalp derivations, not ear-local.
- *CL-Drive window-to-rating pairing.* Stated from the code: the k-th 10-s window of a level is
  paired with the k-th rating.
- *Taste: 50 Hz gain.* The computed value is 0.596, from MNE's design. The reviewer's guess of
  about 0.55 is not adopted.

**Novelty**
- *Wimpff et al. 2023 (online test-time adaptation).* The deployable online-reference form is now
  named in Limitations as untested. No citation was added, because the abstract does not show that
  the method is EA with a running mean.
- *Jang et al. 2025.* Not added again (see round 10).
- *Pandilova manuscript title.* Added to the bibliography note, without the manuscript number.
- *COG-BCI "replication" label.* Kept; the text says it replicates only the sign of the widening.
- *lim2018stew DOI.* Verified via Crossref and added.
- *Li et al. year.* Kept as early access 2020.
- *Taste: a broader recommendation.* Not adopted; the recommendation stays narrow.

## Internal adversarial review, round 12 (2026-10-17)

The three reviewers were fresh, and again each saw only `paper/v2` and `CLAIMS.md`. None found
a Critical issue. The novelty reviewer found no Major issue. No new model was fitted. The
descriptive θ values were computed from existing per-subject files.

**Major, raised by both the statistics and the EEG reviewer: STEW's θ.** Substantiated.
- PREREG section 10 fixed unconditionally that STEW contributes only EA's LOSO effect. Its
  premise was that the pooled arm "sits at exact ceiling under every framing". Under this
  pipeline, pooled BA without alignment is .935 and .918, so the premise does not hold.
- The preregistered LOSO effects stay as they were. θ for EA is now also reported as a
  descriptive post hoc reading: −0.082 [−0.130, −0.032] for lo/hi and −0.127 [−0.200, −0.052]
  for rating. Both are widenings of the primary size, made of pooled rises and LOSO falls, on
  block-design data, and the framings are not independent.
- **This changes the cross-dataset summary.** The abstract, discussion and conclusion now read
  "mixed": no widening on SEED-VIG, an uninformative CL-Drive, and a post hoc widening on STEW.
  Before, they said the widening was "not observed on two previously analysed datasets".

**Major (EEG): CL-Drive is limited by the decoder's floor.** Substantiated.
- LOSO BA without alignment is .393, against a class-prior baseline of .370.
- CL-Drive is now called uninformative about the widening. Its interval also includes the
  outlier-robust Cao estimate, as the novelty reviewer noted.

**Statistics, minor**
- *S3 is decided by two rules.* Table 5 now annotates the S3 and S7 rejections that contradict
  their predictions.
- *The section heading.* Now "mainly".
- *pBCI EA-rest θ.* Reported: −0.158 [−0.209, −0.111], with a LOSO loss in point estimate.
- *CLAIMS E9.* It carried a hand-rounded +0.037; the source rounds to +0.036. Corrected, with an
  entry in RESULTS_LOG, where the same value had been hand-typed.
- *RQ2.* The descriptive lower bound is added: the interval excludes a loss larger than 0.016.
- *Power.* Now stated as simulation of the bootstrap rule (200,000 draws), with the observed SD
  of θ_i (0.054).
- *Taste: the rating framing is a relabelling within each subject.* Stated, as also raised by the
  EEG reviewer.

**EEG, minor**
- *The .5 chance on rating assumes the absent class is rarely predicted.* Stated.
- *RQ2 and artefact pickup.* A caveat now sits next to the result.
- *Two reproduction details.* The 300 s is counted from the start of the file. Whether a
  CL-Drive window contains the response to its rating prompt was not checked; this is stated.
- *The subject-prior .467 on rating.* It falls below .5 because the fold majority varies; the
  baseline's behaviour is described in Results.

**Novelty, minor**
- *The abstract credits the COG-BCI rise to block design.* Now "a pooled rise on block-design
  data, whose cause was not tested" (conclusion); the abstract says "on block-design data".
- *CL-Drive is compatible with the robust Cao estimate.* Now inconclusive, as above.
- *The counterfactual sentence has no target.* Now framed for split-ladder audits.
- *Brookshire misdescribed.* Now "only about a quarter ... unambiguously avoided segment-level
  leakage", consistent with the literature log (about 27%).
- *Wu 2025 placement guidance.* Cited in the discussion of the robust reference; the wording was
  verified from arXiv v2 in round 8. The reviewer's 8–30 Hz claim was not verified and is not
  used.
- *Albuquerque et al. 2022.* Verified via Crossref and cited for its general finding. The
  narrower z-scoring claim is not in its abstract and is not cited.
- *Taste: a dense abstract.* Partly addressed by the rewrite.

**Hand-typed values caught by `check_numbers.py` this round.** I first typed STEW's pooled .935
and .918 into Methods. The check failed, and they now come from macros.

## Internal adversarial review, round 13 (2026-10-22)

The three reviewers were fresh, and again each saw only `paper/v2` and `CLAIMS.md`. None of them
found a Critical or a Major issue. This is the first round in which no reviewer raised a Major
point. The minor points were addressed as follows. No new analysis was run.

**Statistics**
- *STEW left out of the label-shift counter-observations.* Added: on STEW each unit holds both
  classes equally, and EA's LOSO point estimates were still losses.
- *The mixed model is misdiagnosed as a check.* Methods now says that the random-intercept-only
  model leaves subject-by-protocol variation in its residual, so its interval for the interaction
  is wide. Disagreements with the bootstrap therefore mainly reflect that specification. On Cao, a
  paired interval from SD(θ_i) = 0.054 is about as wide as the bootstrap one.
- *Inconsistent comparator for the earlier datasets.* Both datasets are now compared against the
  primary and the outlier-robust Cao estimates. No heterogeneity test was made.
- *The STEW rationale contradicts itself.* The Results and the table caption now say: "the
  preregistration specified only LOSO effects, on a premise of an exact pooled ceiling that does
  not hold here".
- *The provenance of the section 10 Holm families.* Stated: within-dataset Holm is preregistered
  (PREREG, line 404), and the family membership was fixed in Deviation 5. RQ2 has its own
  preregistered reading and sits outside the families.
- *Taste: contribution 1.* Left as it is; the abstract and conclusion carry the cross-dataset
  summary.

**EEG**
- *An alternative mechanism for the pooled rise.* Whitening amplifying weak, run-specific
  directions is added as an open question, with a test.
- *STEW rationale.* As above.
- *A STEW artefact confound.* Added to Limitations.
- *STEW and CL-Drive reference, filters and mains.* Not added. The reviewer's facts (Emotiv
  CMS/DRL, a Muse Fpz reference, 50 and 60 Hz mains) could not be verified from the files or the
  sources read here.
- *Reduced-adjacency fold assignment.* Stated: `StratifiedGroupKFold`, shuffled with the fold
  seed.
- *The start of the EA-rest segment.* Stated as the start of the file. Whether that coincides with
  task onset was not checked.
- *Taste: title.* Not changed.

**Novelty**
- *Apicella overstated in the introduction.* Now uses the accurate related-work wording.
- *Wu's 13 paradigms.* Already confirmed in the published JNE abstract via Crossref (round 6).
- *"A split-ladder audit that reported only the pooled arm".* Now "An evaluation that reported only
  the pooled arm".
- *SEED-VIG "excludes Cao's whole interval".* Reworded, with "no heterogeneity test was made".
- *Notaro et al. (NeurIPS 2026 workshop).* Not added. It is an unverified-content workshop poster,
  and it is optional.
