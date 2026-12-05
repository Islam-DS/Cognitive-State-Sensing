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
