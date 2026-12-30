# Response to Reviewer 2

We thank the reviewer for a careful second reading. The central concern, the reference group,
was correct, and addressing it changed our headline number. Every analysis below was run on the
existing data, and every number in the manuscript is generated from the result files by script.

## Major comments

**1. Condition-specific ISC reference.** We agree. The previous analysis compared each recording
with co-viewers in the same condition, which uses the label being predicted. All attention
analyses now compare every recording, attentive or distracted, with one reference: the mean of
the other participants' first, attentive viewing of the same video, excluding all of the
participant's own recordings (Methods, "Reference group"). This is what a deployed platform
stores. Two-ear accuracy for new viewers is now .72 (95% CI .68–.77), down from .79. We also
report an unlabelled reference, all other recordings in either condition (.69, .64–.74). The
condition-specific figure (.79) is reported only as a comparison that requires the label. The
learning analysis is unaffected: every viewing that preceded a quiz was attentive, so its
reference carries no label information.

**2. EOG dependency.** We repeated every two-ear analysis without EOG regression (Results,
"Robustness"). Accuracy was .70 (.65–.75) against .72 with regression, the quiz association
ρ = .22 against .23, and the distraction-to-repetition ratio 2.2 against 1.9. The result does
not depend on eye-movement channels, and EOG regression did not remove attention-related signal.

**3. Statistical dependence.** We agree that Holm's correction does not address dependence, and
the manuscript now says so. We added two dependence-aware analyses. A cluster bootstrap (1000
resamples) draws participants with replacement within each experiment and rebuilds every
reference before recomputing each statistic, including the leave-one-participant-out classifier.
Permutation tests rebuild references under relabelling: condition labels are swapped within
participants (1000 permutations), and quiz scores are permuted among participants within
experiment (10 000). Intervals are wider, as expected, but all exclude no effect: attention
difference .039–.073, accuracy .65–.78, quiz association .05–.38, repetition ratio 1.2–3.4.
Permutation p = .001 (the minimum attainable) for attention and .008 for the quiz association.

**4. CorrCA pipeline.** The Methods now state that covariances are estimated from the training
participants only, that all preprocessing has fixed parameters, that the shrinkage factor and the
number of components were fixed before analysis, and that the test participant's CorrCA ISC uses
the same attentive reference as the ear-level ISC. With that reference, CorrCA reaches .78
(.73–.82). The two-ear derivation retains 81% of its above-chance accuracy, which the abstract now
describes in those terms. We present this as a relative performance comparison only.

**5. EEGNet documentation.** The Methods now give the implementation, optimiser and learning rate,
batch size, loss and class weighting, maximum epochs, early-stopping criterion and patience,
normalisation, seeds, and how validation participants or recordings were chosen in each arm. The
Discussion states that the result describes this configuration and is not a limit on deep
learning for ear-level EEG.

**6. Temporal windows.** The text now says that the windows overlap and that the 86% figure is a
description, not a count of independent confirmations. It is an average over videos with each
video weighted equally, and the per-video range (32% to 100%) is reported. No inferential test is
made on windows. The claim about locating disengagement is now framed as a question for
prospective studies.

**7. Participants.** The title, abstract and text now say "participants" or "viewers". The Methods
report ages (18 to 57) and that 61% described their occupation as student. The accounting is
explained: one Experiment 2 participant with EEG has no quiz record, giving 27 there and 146 in
total.

**8. Deployment claims.** Statements about five co-viewers and one minute were replaced by
quantified results with confidence intervals. Five reference viewers give .69 (.66–.73), ten give
.71, and one minute of viewing gives .65 (.62–.68). Uses are now described as applications for
prospective testing, and the Conclusion speaks of a target for prospective validation.

## Minor comments

1. Terminology changed (see 7).
2. "Retains 81% of the above-chance accuracy" is now defined in the Results as the share of the margin above chance: (.72 − .5) / (.78 − .5).
3. Related work now states that prior ISC work used full montages, spatial filters and
   condition-specific references.
4. Reference construction is a separate Methods paragraph.
5. Filtering is specified: zero-phase FIR, Hamming window, MNE-Python defaults.
6. The 32 Hz rate is justified: it low-passes at 16 Hz, where stimulus-locked synchrony lies.
7. EEGNet configuration is given in full (see 5).
8. The nine tests in the Holm family are listed.
9. The participant discrepancy is explained (see 7).
10. The repetition ratio now carries a cluster-bootstrap interval, 1.2–3.4.
11. Reference-size and window results carry bootstrap intervals, in the text and in Figure 3.
12. CorrCA uses exactly the same reference and evaluation as the ear-level ISC (see 4).
13. The 88% window figure is now 86% under the new reference and is interpreted as descriptive
    (see 6).
14. The privacy paragraph now covers on-device processing, data retention, opt-in consent and
    withdrawal without consequence.
15. All code is in a public repository, https://github.com/Islam-DS/Cognitive-State-Sensing, which the Data and code availability statement now gives.

# Response to Reviewer 2, third round

We thank the reviewer again. The first comment identified a real gap in our implementation,
which we have now corrected; the correction did not change the result.

## Major comments

**1. Reference construction inside cross-validation.** The reviewer was right. In the previous
version each recording's ISC was computed once, against all other participants, and the values
were then split into folds, so a training participant's reference did contain the held-out
participant's attentive viewing. We have reimplemented the evaluation as the reviewer proposes
(Methods, "Attention for new viewers"). With participant A held out, each training recording is
compared with the attentive viewing of the other training participants, so no recording of A
enters any training feature. A's recordings are compared with the attentive viewing of the
training participants with one of them, drawn at random, left out, so that test and training
references have the same size. Centring and the logistic threshold are fitted on the training
rows only. Every balanced accuracy in the paper now uses this procedure: both references, all
derivations, CorrCA, reference sizes and windows. Two-ear accuracy is .73 (.68–.78), against .72
from the earlier implementation, which the Results now report for transparency. The other
accuracies changed by at most .02. The code is `experiments/exp47_bbbd_foldwise.py`. Analyses
without a training step (the attention difference, the repetition ratio and the quiz
association) were not affected.

**2. "Earlier attentive viewers".** The Methods now state that the reference participants were
not recorded before the participant being classified. The analysis simulates a previously
recorded reference cohort, and no chronological order is implied. "Attentive" denotes the
instructed condition, not independently verified engagement. Results statements now speak of
"other viewers' attentive viewing". The Discussion describes how a deployed system could select
reference viewers: those who completed a video and scored well on its quiz, or a small cohort
recorded under supervision. It also notes that an unscreened, unlabelled reference still gives
.68. The Limitations repeat both distinctions.

**3. Permutation details.** The attention permutation test now reruns the complete pipeline for
each of 10 000 permutations. Each run covers reference construction inside every fold, centring
on the training video means, fitting of the logistic threshold, leave-one-participant-out
prediction and balanced accuracy, as well as the attention difference. No permutation reached
the observed accuracy or difference (p = 1 × 10⁻⁴, the minimum attainable). The null accuracy was
centred on .50 with a 95th percentile of .56. The cluster bootstrap now uses 5000 resamples. Both
procedures compute every ISC exactly from Gram matrices, which is what made this feasible; the
Methods say so.

**4. Primary result and comparison with decoders.** The value .73 is the only accuracy used for
claims. The condition-specific .79 appears only as a comparison that requires the label. The
Conclusion and the contributions now say that ISC was "more accurate than the two trained
decoders tested", with the figures (.73 against .58 and .53), instead of "far better than
trained decoders".

**5. One-minute performance and usefulness.** The Results now say that one minute gives .65,
well below whole-video accuracy, and that even at whole-video accuracy about 27% of recordings are
misclassified. They also say that above-chance accuracy is not educational usefulness, and that
the level a given use requires is not established here. The figures support aggregate feedback,
over a whole video or many viewers, more readily than decisions about one learner from one minute.

## Minor comments

- Table 1 and Table 2 now say "Participants".
- The retention figure is computed from unrounded accuracies. With the fold-wise values it is
  (.727 − .5) / (.768 − .5) = 85%. Rounded values give the same.
- Bootstrap resamples were increased to 5000 for the cluster bootstrap.
- Heterogeneity in Table 2 is discussed. The two-ear ρ ranges from .02 to .41, with the same
  order in every column. Cochran's Q = 3.3 (p = .34) is not significant, but the test has little
  power. Design differences that could explain the variation are named as untested possibilities,
  and the pooled ρ is described as an average over designs.
- The repetition ratio is described as an approximate between-experiment comparison, not a
  controlled within-participant contrast.
- One minute is no longer described as near-equivalent to whole videos (see 5).
- The physiological account of T7−T8 is now stated as a hypothesis that was not tested.
- The abstract sentence was replaced with the reviewer's wording, extended to say that the
  references were rebuilt and the complete classifier rerun.
- Code: all scripts, including reference construction, fold-wise evaluation, CorrCA, bootstrap
  and permutation, are in a public, versioned repository, https://github.com/Islam-DS/Cognitive-State-Sensing. The README lists the scripts in the order they are run, with the result file each writes, and the manuscript states the link.

# Response to Reviewer 2, fourth round

We thank the reviewer for checking the implementation as well as the text. The sensitivity
analysis requested in comment 1 led us to change how the main accuracy is reported, as explained
below.

## Major comments

**1. Random omission in the test reference.** The left-out participant was drawn separately for
each recording, that is, for each video, from a generator seeded per draw. The training features,
centring and threshold of a fold do not depend on this draw; only the held-out participant's ISC
does. We varied the draw in three ways (new script `experiments/exp48_bbbd_omission.py`).

- *100 seeds.* The mean accuracy had a standard deviation of .005 (range .71–.74).
- *Every possible omission.* Each training participant of the same experiment was left out in
  turn, the same one in every video of the fold, giving a mean of .72. For 35% of participants no
  omission changed their accuracy. Averaged over participants, the least and most favourable
  omissions gave .68 and .76.
- *No omission.* With a test reference one participant larger, accuracy was .72.

The analysis also showed that the single draw reported before (seed 0, .73) lay near the top of
the range. So that no single draw is chosen, the two-ear and CorrCA accuracies are now each
participant's accuracy averaged over 100 draws (seeds 0–99): .72 (.67–.77) and .77 (.72–.82). The
two-ear derivation retains 82% of CorrCA's above-chance accuracy. The other configurations keep
the single seed-0 draw, as the Methods state. All of this is in the Methods and in Results,
"Robustness".

**2. "Training-free".** We agree that three claims were conflated. The abstract, introduction,
table and figure captions, discussion and conclusion now distinguish them:

- the ISC is computed without training;
- one population-level threshold is fitted on other participants;
- there is no model training or calibration on the new viewer.

The title keeps "training-free" as a description of the synchrony signal itself.

**3. Participant count.** The abstract now reads "147 adult participants (146 with quiz records)".
The attention analysis uses the 57 participants of Experiments 2 and 3, as the Methods state.

**4. Repository.** The URL is correct. When the reviewer looked, the landing page still showed only
the repository's first paper. The README now begins by naming both papers, with this manuscript
first. A section for it lists every script in the order it is run, with the result file each
writes, and gives the data source and instructions. The scripts for reference construction,
fold-wise cross-validation, CorrCA, cluster bootstrap and permutation testing are
`exp43`–`exp48`, and `exp42` generates every number, table and figure. The version corresponding
to this submission is tagged `bbbd-submission-v1`.

**5. Supporting datasets.** The Methods now give the following for SEED-VIG and STEW:

- *Features and classifier:* log band power in five bands from Welch spectra, and a histogram
  gradient-boosted tree with 200 iterations and no class weighting. No step is fitted on test
  data, and no scaling is needed.
- *SEED-VIG preprocessing and labels:* 1–45 Hz band-pass, 8-s epochs, drowsy at PERCLOS ≥ 0.5,
  and the first 300 s unscored.
- *SEED-VIG scoring:* balanced accuracy per subject, averaged over subjects. The pooled arm is
  stratified five-fold cross-validation averaged over five fold assignments.
- *SEED-VIG ear-channel comparison:* this comes from an earlier version of the pipeline without
  band-pass filtering, whose 17-channel accuracy matches the main one.
- *STEW labels:* unfiltered, non-overlapping 4-s epochs. Rest is set against task, and the
  self-ratings are grouped as 1–3, 4–6 and 7–9 for the 45 participants with ratings.
- *STEW scoring:* epoch probabilities are averaged per recording, and balanced accuracy is
  computed over recordings. The majority-class rate of the rating labels is .47.

The pooled 1.00 on STEW is explained. Each class is one continuous recording per participant, so
a pooled split places epochs of the same recording on both sides, and the decoder recognises the
recording. Table 4 reports point estimates; it has no confidence intervals.

## Final consistency check

Every number in the manuscript is a macro generated from the result files. Before compilation, a
script regenerates all macros and tables, compares them with those in the manuscript, and fails
if any number is typed by hand. A second script checks every citation against its verified
source. Both pass on the submitted version.

# Response to Reviewer 2, fifth round

**SEED-VIG channel comparison.** We followed the reviewer's first option. The ear-adjacent subsets
were recomputed from the features of the main SEED-VIG pipeline: 1–45 Hz band-pass, 8-s epochs,
PERCLOS ≥ 0.5, the first 300 s unscored, and leave-one-subject-out evaluation. Each subset uses
its own channels' features, so all conditions are processed identically (new script
`experiments/exp49_seed_vig_ear_ladder.py`). Its 17-channel result reproduces the main pipeline
exactly.

The six ear-adjacent channels gave .67 against .65 for all 17, a paired difference of .012 (95%
CI −.016 to .034). T7 and T8 alone gave .64. The Methods no longer refer to an earlier pipeline,
and the Results now give the paired difference.

**Repository.** The README changes described in the previous response were made locally but had
not yet been pushed when the reviewer checked. They are now public. The repository landing page
names this manuscript first, and the README lists every script with its output. The submitted
version is tagged `bbbd-submission-v1`.

**Conclusion wording.** The Conclusion keeps the qualification that earbud-based attention
feedback is "a realistic target for prospective validation", and the Limitations state that no
in-ear hardware was tested.

**Proofreading.** The manuscript was proofread. Every number is regenerated from the result files
by script, and the check that no number is typed by hand passes. Every citation is traced to a
verified source, and bibliography compilation reports no warnings.

# Response to Reviewer 2, sixth round

**Paired comparison with the trained decoders.** The decoders' per-participant accuracies are now
saved, and ISC is compared with each within the same 57 participants. ISC exceeded the boosted
trees by .14 (95% CI .09 to .20; higher for 68% of participants; Wilcoxon p = 4 × 10⁻⁵) and EEGNet
by .20 (.14 to .26; 75%; p = 4 × 10⁻⁷). Both tests are included in the Holm family, now eleven
tests; the largest corrected p is still .019. Obtaining EEGNet's per-participant accuracies
required rerunning it; GPU training is not bit-reproducible, and its mean moved from .528 to .525,
which is unchanged at the two decimals reported.

**Bootstrap and averaging over draws.** The Statistics paragraph now states the order: each
participant's balanced accuracy is first averaged over the 100 draws of the omitted reference
participant, and the participant bootstrap then resamples these averages. In the cluster
bootstrap, each replicate resamples participants, rebuilds the references from the resampled set
and then recomputes ISC, threshold and accuracy.

**SEED-VIG.** The text now says the ear-adjacent subsets performed comparably to the full montage
and that the comparison is not a formal test of equivalence.

**STEW.** The pooled accuracy of 1.00 is now presented as an illustration of recording-level
leakage, not as a benchmark.

**Abstract.** The abstract now describes "a two-ear derivation that could be implemented with
ear-level electrodes".

**Repository.** The 404 errors had a single cause: the repository's visibility was still set to
private when the reviewer checked, although its content had been pushed. It is now public, and
the script links in the README and the tag `bbbd-submission-v1` resolve. We regret the
misstatement in the previous response, which described the repository as public before its
visibility had been changed.

# Response to Reviewer 2, seventh round

The reviewer's main points were right, and several claims are now weaker. Every number below is
taken from the result files; `docs/bbbd_results_ledger.md` lists 98 of them against the text.

**1. Viewing order.** *Why it matters:* distraction always came second, so .72 cannot be read as the
accuracy of detecting attention. *Change:* the abstract, contributions, results, discussion, limitations and
conclusion now describe the contrast as first attentive against second distracted viewing. The order-matched
accuracy (.58, 95% CI .51 to .65, uncorrected p = .042, corrected p = .126) is in the abstract and has its own
place in Table 2. We say that it is not significant, and also that it does not show that attention has no effect. *Remaining:* the
data cannot isolate attention. We recommend a counterbalanced study. A subtitle now names the setting.

**2. Non-inferiority.** *Why it matters:* the margin was set after the interval for the Riemannian decoder had been
seen. *Change:* the claim is removed from the abstract, results, table and discussion. The main text gives the paired
differences (Riemannian .01, -.04 to .06; CorrCA -.05, -.09 to -.01). The two margin tests are in Supplement S2, labelled post hoc, with
a statement that they establish nothing confirmatory. *Remaining:* a confirmatory test needs an independent margin and new participants.

**3. ds004015.** *Why it matters:* the dataset pools two studies. *New analysis:* 15 listeners come from Jaeger et al.
2020 (7 attended left, 8 right) and 21 from Holtze et al. 2021 (12 left, 9 right). With references from the other study only, accuracy was .70 (ten
minutes) and .81 (thirty minutes), so the result carries over between studies. With references from the own study only it was .60 and .71. All values, by
study, are in Table S2. Every block scored presented the two speakers equally loud; some reference recordings in blocks after the first
had heard beamforming, and the supplement says so. The listener is excluded from both groups, the groups are rebuilt for every
listener and have equal size. The thirty-minute result is labelled a follow-up on the same listeners; it belongs to the family of five follow-up tests. *Remaining:* samples per study are small.

**4. Ear-SAAD.** The numbers were not in conflict: .23 and .51 are the around-ear electrodes, .26 and .43 the
in-ear electrodes, .32 the scalp pair. All three are now together in the main text, Figure 4b and Table S3. Only the in-ear test was planned, and it
does not survive correction (p = .017, corrected .052). The section is called preliminary evidence from speech.

**5. Unseen video.** We now write "videos left out of threshold fitting" and state in the methods, results and limitations that each
video needs earlier viewers recorded with EEG.

**6. Eye tracking.** Supplement S1 gives the gaze features, treatment of missing data, alignment, standardisation, the formula of the combined classifier and the
tests. We added no blink correction to the released, filtered gaze files, and say so. Gaze was more accurate than the ear signal by .11 (.07 to .16).

**7. Live lectures and headband.** The results stay in the supplement and are now named in the main limitations.

**8. Statistics.** We checked the code against the text. The participant is the unit of inference; references are rebuilt in each fold; the permutation test
reruns the full pipeline. A new automated test confirms that no reference contains the held-out participant. Table S1 reports the
paired difference from seven comparators, five of them exploratory.

**9. Tuned models.** Supplement S1 lists the search spaces (ten Riemannian and four EEGNet configurations), inner validation, selection
metric and seeds. The tuned ear-level classifier is reported as no improvement.

**10. Families of tests.** The three families are unchanged. The supplement now also says that the main family grew from nine to eleven tests during review.

**A point the reviewer did not raise.** In our plan the single-ear pairs were the primary signal. The two-ear signal became the main one for attention after
we had seen that only it separated distraction from repetition. An earlier version said this, and the shortened version had lost it. It is again in
the methods, the limitations and the supplement.

**Repository.** Scripts, results, checks and a guide (`paper/bbbd/README.md`) are complete in the working copy. The public
repository has to be updated and made visible before submission. SEED-VIG and STEW cannot be redistributed.

# Response to Reviewer 2, eighth round

**1. Selection of the two-ear signal.** The reviewer is right that disclosure does not remove selection bias. We did both things proposed. *Nested
selection:* for each test participant, the signal was chosen among the three derivations that had been compared originally, using the other participants only. The
two-ear signal was chosen for all 57 participants, by inner accuracy and also by the rule we had used in fact (largest fall under distraction compared with
repetition). Accuracy was .72 (.67 to .77). *Labelling:* all two-ear attention results are now called exploratory in the methods, marked in
Table 2, and listed as a selection bias in the limitations. *Remaining:* the candidates come from one dataset, so new data are needed.

**2. The .019 comparison and the ratio of 1.9.** The ratio is now described as a difference between experiments with other people, other videos and an incentive in the second viewing
of Experiment 5. We added a permutation test that takes the largest of the three signals each time and so corrects for the choice: p = .020. The text says that neither
value isolates an effect of attention. With the planned one-ear signals, ISC fell by .019 both under distraction and under repetition, and the limitations say so.

**3. Beamforming in the references.** We removed every beamforming recording from the references. Accuracy from thirty minutes was .78 (.65 to .90) against .79 before, .77 with
references from the other study, and .62 (p = .101) with references from the own study, where few recordings remain. The first figure is in the main text and Table 2, all three are in Supplement S2.

**4. Ear-SAAD.** Unchanged, as the reviewer advised.

**5. Unseen video.** Unchanged.

**6. Quiz.** The planned one-ear result now comes first (rho = .22, corrected p = .019), in the abstract, Table 2 and the results. The two-ear result (rho = .23, corrected
p = .019) is called secondary in the plan.

**Minor comments.** The ten-minute result is called not significant after correction in the abstract. The 30-s windows move in 5-s steps and overlap; this is in the caption of Figure 3
and in the text, with the remark that they are not independent. Table S2 explains its slightly different intervals. The uncorrected p-values of the source-study analysis stay labelled as such.

**Repository.** The scripts for ds004015, Ear-SAAD, eye tracking, the Riemannian decoder, tuned EEGNet, order matching, live lectures, the headband, the source studies and
the nested selection are exp50 to exp62. They were missing from the linked repository because it still held the version of 5 December. The current version, with an updated README, is to be published
under the tag `bbbd-submission-v2` before resubmission.

# Response to Reviewer 2, ninth round

**1. Exchangeability of the selection-adjusted test.** We agree. The permutation corrects for choosing among three signals, but the groups are different experiments and were not
randomly assigned. The results section and Supplement S2 now say this and state that the p-value does not establish a causal effect of attention. The same assumption underlies the
Mann-Whitney test behind the Holm-corrected value, so the statement covers both.

**2. The two corrected p-values.** The text and Supplement S2 now say what each one corrects for: p = .019 across the 11 main tests (Holm), p = .020 for the choice among three signals only. In Table 2 the
second value has its own row, marked exploratory, with a note in the caption.

**3. First contribution in the introduction.** It now reads "distinguishes a first, attentive from a second, distracted viewing in new viewers".

**4. Around-ear references.** The lower accuracy with references from the listener's own study (.60 and .71, against .70 and .81 with the other study) is now in the main results and
is a limitation of its own. We say that small reference groups may explain it and that this was not tested.

**5. Exploratory label.** All tests of attention with the two-ear signal keep the dagger in Table 2, and the methods and limitations call them exploratory.

**6. Quiz.** Unchanged: the one-ear result is primary and the two-ear result is secondary.

No analysis was added in this round and no reported number changed.

# Response to Reviewer 2, tenth round

**1. Permutation p-value and nested selection.** The reviewer is right: the reported p-value came from a test with T7-T8 fixed. We followed Option A. In each of 10000 permutations the two conditions were
swapped within random participants, and the complete procedure was repeated: references, centring, threshold, choice of the signal from the training participants in an inner loop, and prediction of the
held-out participant. The nested accuracy of .72 gave p = .0001, the smallest value possible with 10000 permutations. The 95th percentile of permuted accuracy was .56 and the largest value .64. The
plan was written before the test was run (Section 9 of docs/bbbd_upgrade_plan.md), and the script, exp63_nested_permutation.py, first checks that it gives the same accuracies as exp47.

The new p-value is given with the nested accuracy in the results, Table 2 and Supplement S2. The old value is kept and labelled as the test with the signal fixed, which does not account for the choice. We
also say that the new test does not separate attention from viewing order.

**2. Nested selection is not independent validation.** We agree. The results, limitations and Supplement S2 say that new data are needed.

**3. The value of .020.** It is now called an exploratory p-value in the text and in Supplement S2.

**4. Viewing order and around-ear references.** Unchanged, as the reviewer advised.

# Response to Reviewer 2, eleventh round

**1. Confidence interval of the nested accuracy.** The reviewer is right that .67 to .77 came from resampling the 57 accuracies. We did both things proposed. *New analysis:* a cluster bootstrap
drew participants with replacement within each experiment, 5000 times, and repeated the complete nested procedure on each sample, including references, threshold and choice of signal. The
interval is .64 to .78. The two-ear signal was chosen for 97% of the test participants across resamples, and for all of them in 87% of the resamples. *Description:* the
participant-level interval is kept and described as conditional on the references. The statistics section, the caption of Table 2 and Supplement S1 now say this for all intervals of this kind. The cluster interval for
the fixed two-ear signal (.65 to .78) is given separately in Supplement S2.

**2. Reproducibility of exp63.** We reran the script in full. All values of the permutation test were identical to those of the first run. Before each run the script checks that it gives the same
accuracies as exp47, now also on resampled data. The script, its output and its log are part of the files for the submission release.

**3. Abstract.** It now separates the fixed two-ear analysis from the analysis with nested selection.

**4. Qualifications.** The statements on viewing order, on the exploratory p of .020 and on causal claims are unchanged.

# Response to Reviewer 2, twelfth round (full audit)

Table and section numbers in the earlier rounds refer to the versions of those rounds. The table of the around-ear result by source study, formerly Table S2, is now Table S7.

We checked the whole paper against the code, the result files and the documentation of the datasets. This found one wrong baseline, one wrong statement about the videos, one missing fact about
Experiment 5 and one unusable recording that had been counted. All are corrected. New analyses are in exp64, with a plan written before the run (Section 11 of docs/bbbd_upgrade_plan.md). The most important new result
weakens the paper: on the three videos that both groups had watched, distracted and attentive second viewings could not be told apart. It is in the abstract, the results, Table 2, Figure 2, the discussion and the conclusion.

| Issue | Why it mattered | What was changed | New analysis | Where | What remains |
|---|---|---|---|---|---|
| 1. Notch filters | Filters at 16 and 32 Hz were applied to experiments without a known line | Spectra and four pipelines (A to D) reported. The line is absent from the two-ear signal in all experiments; in Experiments 4 and 5 it occurs in single channels of about one recording in ten. Accuracy was .720 to .721 in all four, two ears were chosen for all 57 participants, and the quiz relation, the fall of ISC and the boosted trees hardly changed. The paper keeps pipeline A | exp64 | Methods; Supplement S2, Fig. S1, Table S4 | none |
| 2. STEW baseline | .467 is the share of the largest class, not chance for balanced accuracy | Chance is now .33. The result (.55, interval .46 to .65) is called modest but above chance. Class share (.47) and ordinary accuracy (.61) are given separately. Predictions are unchanged | no | Results, Table 5, Supplement S1 | none |
| 3. Experiment 5 | The second viewing followed known quiz questions and a promise of payment, so it is no plain repetition | Protocol checked in the documentation of the release. "Repetition only" and "repetition effect" removed. The ratio is descriptive and its p values are said not to show an effect of attention. We had also written that the groups saw different videos; in fact all three videos of Experiment 5 were shown in Experiment 2 or 3 | Same three videos: fall of ISC .043 against .032 (p = .44); order-matched accuracy .49 (.40 to .57). With equal weight per video the falls differ by .024 (.006 to .042) | Abstract, Data, Method, Results, Table 2, Fig. 2, Discussion, Supplement S2 | the effect of attention cannot be separated in these data |
| 4. Recordings without EOG | The analysis without EOG regression had still left these out | Three configurations: with regression .72; without, same 596 recordings, .69 (difference .027, p = .008); without, all 623 recordings of 59 participants, .69 (.65 to .74) | exp64 | Results, Table 2, Fig. 2, Supplement S2 | none |
| 5. Flow of recordings | Counts could not be traced to the release | Flow table from the raw files. One recording of Experiment 4 is flat, so 1130 recordings are analysed, not 1131. The release gives no reason for the one missing quiz record and does not say whether participants overlap; this is now an assumption | exp64 | Data, Table 1, Supplement S1 | overlap cannot be ruled out |
| 6. Sampling rate | 30 to 45 Hz power cannot come from a 32 Hz signal | Confirmed in the code: band power was computed at 128 Hz, before resampling, in training and test data alike. Now stated. It is the filtered and regressed signal at 128 Hz, not the unprocessed one | no | Method, Supplement S1 | none |
| 7. Nested validation | Must not leak and must not be called external validation | Code read against all eight points; no error found. A new test replaces the EEG and labels of a test participant and confirms that the signal chosen for them does not change. The two intervals keep their separate descriptions | test only | Results; tests/test_bbbd_references.py | new data needed |
| 8. Different p values | They test different hypotheses | One table lists every test with null hypothesis, procedure, resamples, family, p and status | no | Supplement, Table S3; docs/bbbd_statistical_audit.md | none |
| 9. Search history | More signals had been computed than the three candidates | True: the pilot and first analysis also used T7 and T8 and six channels against the reference of the release. With these two added as candidates, the two-ear signal was again chosen for all 57 participants (accuracy .72, permutation p = .0005, the smallest value possible with 2000 permutations). | exp64 | Results, Supplement S2 | none |
| 10. Labels | Counting is a dual task, not measured inattention | Stated in Data and Limitations; abstract and conclusion name the counting task | no | throughout | compliance was not recorded |
| 11. ds004015 | Verification asked | Scripts read: the listener is in no reference, references are rebuilt per listener, selected blocks are without beamforming, sides are 17 and 19 and scored by balanced accuracy, 30 minutes is called a follow-up. No change | no | - | none |
| 12. Ear-SAAD | Verification asked | .32, .23 and .26 agree with the result file; described as excerpt matching. No change | no | - | none |
| 13. Gaze | Verification asked | Script agrees with the description (both directions, gaps, length, scaling and weights from training data). No change | no | - | none |
| 14. Reference size | "Ten are enough" claims equivalence | Now a plateau at about five to ten, no minimum established | no | Results, Discussion | none |
| 15. Error rate | 28% was a balanced error rate | Ordinary error is 29% of 596 recordings: 23% of attentive and 34% of distracted ones | exp64 | Results | none |
| 16. Chronology | Planned and later analyses must be distinguishable | New table with the order of all analyses and what was known at each step. Nothing is called preregistered | no | Supplement, Table S2 | none |
| 17 to 20. Scope | Scalp electrodes, one dataset, reference needed, offline filters | BBBD is called scalp EEG near the ears; testing is called subject-independent within BBBD; the need for a reference is kept; the zero-phase filters and the offline analysis are stated | no | Method, Limitations | needs new data |
| 21 to 23. References and data | Missing or incomplete | Jaeger et al. 2020 added; EduGage article cited with all six authors (Crossref gives pages 1 to 42 and no article number); permanent links for every dataset, with access conditions | no | References, Declarations | none |
| 24. AI statement | Must be complete | Extended: planning of analyses, code, literature search, figures, interpretation, drafting and editing | no | Declarations | wording to be matched to the journal |
| 25. Terms | Consistency | "One ear" is now "local pairs at each ear"; the other terms follow the table of the reviewer. The title is kept | no | throughout | none |

**Issue 3 in more detail.** The p value of .019 for the larger fall under the counting task stays in the main family, because it was tested there, but it no longer supports a statement about attention. The excess was in the expected direction for two of
the shared videos and in the opposite direction for the third. Averaged over participants it was not significant; with equal weight per video its interval excluded zero. We report both.

**Not rerun.** Following Part 8 of the report, CorrCA, EEGNet, the Riemannian decoder, gaze and the external datasets were not recomputed. docs/bbbd_reproducibility.md lists what was and was not rerun.

# Response to Reviewer 2, thirteenth round

We thank the reviewer for the careful reading. All comments are addressed. The new analyses are in exp65 and follow a plan written before the run (Section 12 of docs/bbbd_upgrade_plan.md). One check was added after a result had been seen and is marked as such.

**1. The p values .019 and .020.** We agree that neither covered both sources of selection.
- *Why three signals.* These were the bipolar signals compared when the choice was made. The other two ear signals (T7 and T8 averaged, six channels averaged) had been computed for the quiz relation and for accuracy, not for this comparison, but their results were known. We therefore now correct for all five. This gives p = .025, and .030 with the 64-channel average as a sixth signal.
- *Joint correction.* With the value for five signals in the place of the raw one, Holm's correction over the main family gives p = .025. This is the only value left in the main text. The values .019 and .020 are in the supplement, each with what it covers and what it does not.
- *Status.* The comparison is now called exploratory in the methods, in Table 2 and in Table S3. The results section presents .061 against .032 as a description of a difference between experiments, "not as evidence of an effect of attention", and says that no correction can repair the design. The test stays in the family of 11, because removing it now would make the correction of the other tests milder.

**2. Participants in two experiments.** Table S8 lists the ten most similar pairs, with missing answers (none). The highest number of identical answers is 11 of 18. We then made the result independent of the question.
- With threshold and centring from the test participant's own experiment only, accuracy is .69 (.65 to .74), against .72. With the signal also chosen there, it is .69, and two ears are chosen for 56 of 57 participants.
- With all plausible matches of the test participant removed from the training data (up to 12 people), it is .72.
- The lower value made us look at the threshold (added after the result). The default penalty of the logistic regression weighs more with less data. Without it, accuracy is .73 with the own experiment and .73 with both.

The text now says that the test assumes separate cohorts, that the numbers count participant numbers and not verified individuals, and that the comparisons between experiments and the quiz relation still rest on this assumption.

**3. Muscle and movement.** All four suggested checks were made (Table S9 and Supplement S2).
- *Amplitude.* T7 and T8 alone did not differ between viewings. The amplitude of T7-T8 was 6% lower in the second viewing (p = .002) and gives an accuracy of .55 by itself. Power from 30 to 45 Hz did not differ and gives .49.
- *Noisy recordings.* Two rules that ignore the condition removed 14 and 82 recordings. Accuracy was .76 both times. The main analysis keeps all recordings.
- *Bands.* 1 to 4 Hz gives .69. 4 to 8 Hz (.52) and 8 to 13 Hz (.47) are not above chance.
- *Influence.* Leaving out one participant or one video moves the average between .71 and .74. Accuracy differs between videos, from .47 to .86.

A new limitation says that muscle activity and head movement were not recorded separately and cannot be excluded. The result rests on frequencies below 4 Hz, where slow movements would also appear; the paper says so.

**4. Loudness in ds004015.** The methods now separate the blocks of the test listeners (equal levels) from the reference recordings, some of which were heard with beamforming, and announce the analysis without them.

**5. Literature.** A new paragraph compares our work with Rathnayake et al. (2026): same dataset, 30 participants and one video, trained band-power features, windows of 4 s. It says that the accuracies must not be compared directly and that both studies share the confounded design. We call our work an extension from trained spectral decoding to a reference-based signal next to the ears. Tserendondog et al. (2026) and
Wilroth et al. (2026) are discussed as related but different questions. For Rathnayake et al. and Tserendondog et al. we had access to the abstracts only.

**6. Editorial points.**

| Point | Change |
|---|---|
| Caption of Figure 2 | "The shaded band shows the 95% confidence interval of the proposed method" |
| Error of 29% | Now "Even with whole videos, 29% of the 596 recordings are classified wrongly" |
| "Ear-level", "ear-EEG" | Subtitle "Ear-adjacent neural synchrony during educational video viewing"; keywords "ear-adjacent EEG" and "around-ear EEG" |
| STEW result file | `majority_class_prevalence` (.467) and `balanced_accuracy_chance` (.333) |
| Tags | README and reproducibility report both name `bbbd-submission-v7`; the report lists all earlier tags with commit and date. `bbbd-submission-v1` is the version of 5 December |
| AI statement | It names the system that was used for the analyses, the code, the literature search, the figures and the text. The author checks it for completeness before submission |

**7. Reproducibility.** Source, PDFs, result files, manifest and change log are in one tagged commit. The report states what was rerun for this round.

# Response to Reviewer 2, fourteenth round

We thank the reviewer. Both required checks were made, with settings fixed before the run (exp66, Section 13 of docs/bbbd_upgrade_plan.md). The original threshold remains the main analysis.

**1. Equal weight of participants and conditions.** Each training recording was weighted by one over the number of recordings of that participant in that condition (1 to 6 recordings).

| Threshold | Both experiments | Own experiment only | Signal chosen in the folds |
|---|---|---|---|
| As in the paper | .72 (.67 to .77) | .69 (.65 to .74) | .72, two ears in 57 of 57 |
| Equal weights | .73 (.68 to .77) | .72 (.68 to .77) | .73, two ears in 57 of 57 |
| Scaled scores | .73 (.68 to .77) | .73 (.68 to .77) | .73, two ears in 57 of 57 |
| Both | .73 (.68 to .77) | .72 (.68 to .77) | .73, two ears in 57 of 57 |

Equal weights changed the accuracy by .005 (-.005 to .015) and 3 to 4% of the predictions. The accuracy of 11 participants moved by more than five points.

**2. Scale and penalty.** The methods now state the penalty (L2, C = 1), that the score is centred per video but not scaled, and that recordings have equal weight.
- With scaling, accuracy is .72 to .73 for every C from 0.01 to 1000, with both experiments and with the own experiment.
- Without scaling, this holds from C = 10 upwards. With C = 0.01 accuracy is at chance, because the slope is close to zero. The default lies near the edge of the stable range, which explains the .69 with the own experiment only.
- With C chosen inside the training data, accuracy is .73 with both experiments and .72 with the own experiment.

The conclusion for the own experiment is therefore consistent. The check also showed two things that we now report. ISC averaged over 64 channels rises from .69 to .73 with scaling and is then as accurate as two ears, so we do not interpret their difference in Table 3. The order-matched accuracy stays between .58 and .59; its lowest p is .023, or .069 after correction.

**3. Plausible matches in the references.** The reviewer is right. The matches belong to the other experiment, so they never entered the reference of the test participant, but they stayed in the references of other training participants. They are now removed there too. The accuracy is still .72 (it changed by less than .001). We also keep the analysis with the own experiment only as the main check against overlap.

**4. Joint p value.** Table S3 has a row in bold and a sentence in the caption with the value corrected for five signals and 11 tests (p = .025). The statistical audit and the results ledger give the same value, computed by separate code.

**5. Muscle and movement.** We use the wording that the reviewer suggests, in the main text and the supplement. The supplement adds that the limits for noisy recordings were computed from this dataset and are descriptive, and that a higher accuracy does not show the absence of muscle activity.

**6. Tserendondog et al. (2026).** The sentence now says that the study compared synchrony and attentional salience over time between men and women and did not distinguish instructed from distracted viewers.

**7. Documentation.** The README of the manuscript folder lists exp65 and exp66. The reproducibility report gives the full commit hash of every earlier version. A file cannot contain the hash of its own commit, so the hash of the current version is in the message of the annotated tag `bbbd-submission-v8`, and the report gives the command that prints it.

**8. AI statement.** The author checks it against the policy of the journal before submission.

# Response to Reviewer 2, fifteenth round

We thank the reviewer. The three corrections were made. No new branch of analysis was added; exp66 was rerun with one more output, the paired comparison, and all earlier values stayed the same.

**1. Order-matched tests with other thresholds.** The reviewer is right: .069 did not account for taking the smallest of four p values. It has been removed. The supplement now does both things that the reviewer suggests.
- The three analyses with other thresholds are called exploratory. The original test (p = .042, corrected .126) remains the one in the follow-up family.
- Holm correction over all four thresholds and the other four follow-up tests, eight tests in total, gives p values between .138 and .164 for the four. None is significant, and the conclusion does not change.

**2. Selected values of C.** The new Table S12 gives them for the 57 left-out participants.

| Scores | Training data | 0.01 | 0.1 | 1 | 10 | 100 | 1000 |
|---|---|---|---|---|---|---|---|
| Not scaled | both experiments | 0 | 0 | 1 | 19 | 27 | 10 |
| Not scaled | own experiment | 0 | 0 | 0 | 19 | 27 | 11 |
| Scaled | both experiments | 1 | 33 | 21 | 2 | 0 | 0 |
| Scaled | own experiment | 1 | 32 | 22 | 2 | 0 | 0 |

The training participants were sorted by experiment and number and dealt in turn to five folds, so all recordings of a person were in one fold. The folds were not drawn at random and not formally stratified by experiment, but the sorting spreads each experiment almost evenly over them. The supplement says so. The C with the highest balanced accuracy averaged over participants was taken, and the smallest one on ties.

**3. Two ears against the 64-channel average.** Paired difference in accuracy over the same 57 participants, two ears minus 64 channels, with 95% intervals:
- original threshold: .028 (-.009 to .068)
- scaled scores: -.001 (-.040 to .039)

Both intervals include zero.

The main text and the supplement now give both. They say that the mean accuracies are similar with scaled scores, that this does not establish equivalence, and that the difference with the original threshold is not evidence that the two-ear signal is better in itself. The earlier wording "as accurate as two ears" was removed.

# Response to Reviewer 2, sixteenth round

We thank the reviewer. No new analysis was made in this round.

**1. Eye electrodes in the abstract.** The abstract now says that the accuracy of .72 used eye electrodes to remove eye movements, and that accuracy was .69 with EEG only, a figure that includes the recordings without eye electrodes (59 participants, 623 recordings).

**2. Correction for the family and for the choice of signal.** The value 7 x 10^-9 for the ISC difference is corrected for the 11 main tests, but not for the choice of the two-ear signal. The results, the caption of Table 2 and the caption of Table S3 now say this, and the results add that it is not confirmatory evidence. We note one detail of the report: the value .019 belongs to the comparison between the counting task and the second attentive viewing, for which the value corrected for the choice of signal is .025. The ISC difference between the two viewings has the value 7 x 10^-9.

**3. Interpretation.** Unchanged.

**4. Four corrected p values.** They now have their own column in Table S10 and their own rows in the results ledger: original threshold .164, equal weights .138, scaled scores .164, both .138. The ledger recomputes them with separate code. The corrected value of the original test within its own family of five remains .126.

**5. Access to the repository.** The author sets the access to the repository before submission.

**6. AI statement.** The author checks it against all tools used and the policy of the journal before submission.

# Response to Reviewer 2, closing revision

We thank the reviewer. Only wording changed; no analysis was run and no result changed.

**1. Number of participants.** The abstract now says "In 57 experiment-specific participant records left out of training". The data section defines the term: the dataset numbers participants separately in each experiment, so all BBBD counts mean these records and not verified individuals. The same term is used for the 59 records of the EEG-only analysis and the 146 records of the quiz analysis, in Table 2, in the conclusion and in the supplement. Two sentences had called the groups of Experiments 2 and 3 and of Experiment 5 "different people". The dataset does not state this, so they now say that we treat them as different people.

**2. AI statement.** The declaration is unchanged. It names Claude (Anthropic) and its tasks. The author checks the wording against the policy of the journal when the journal is chosen.

**3. Caption of Figure 2.** The caption now says that the bars are 95% confidence intervals, that the second viewing on the left came with the counting task, and that Experiment 5 is not a control for repetition alone. It explains the filled and open symbols, the colour, the numbers and the lines. The figure did not change.

**4. Terminology.** Checked in the main text, supplement, tables, captions and declarations. The video results are described as scalp electrodes near the ears, the other datasets as around-ear or in-ear electrodes, and the evaluation as subject-independent within BBBD.
