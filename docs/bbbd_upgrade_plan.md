# Analysis plan: external validation and controls for the BBBD paper

2026-12-28. Approved to run, Section 5 included.
When this was written, no inter-subject correlation, accuracy or signal comparison
has been computed on any dataset named here except BBBD, whose main results are known. The
published results of the external datasets (Holtze et al. 2022; Geirnaert et al. 2025; Dhindsa et
al. 2019) have been read.

## Reporting rule

Every analysis approved and run under this plan is reported, whatever its result: the primary
ones in the paper, the secondary ones in the paper or its supplement with a sentence in the main
text. An analysis can be removed from the plan only before it is run. Changes are logged in
`DEVIATIONS.md` with date and reason.

Common to all: signals band-passed and resampled as in the paper (1-45 Hz, 32 Hz) unless the
release is already filtered more narrowly; ISC as in the paper, the correlation with the mean of
the other participants in the reference; bootstrap over participants (5000), two-sided tests,
Holm correction over the primary tests of Sections 1 to 3.

## 1. In-ear EEG while listening to lectures (Ear-SAAD, n = 15) - primary

Question: is the two-ear signal of the paper present in electrodes that sit in the ear?

All 15 participants attended to the same six 10-minute lecture excerpts, with scalp, around-ear
and in-ear EEG recorded together. There is no distracted condition, so this cannot test
attention detection. The authors' preprocessed release (1-9 Hz, 20 Hz) is used.

- Derivations: scalp T7 minus T8; in-ear, mean of the left-ear electrodes minus mean of the
  right-ear electrodes; around-ear, the same.
- Primary test: matching accuracy for the in-ear derivation. Each participant's recording of an
  excerpt is compared with the average of the other 14 participants' recordings of each of the
  six excerpts (first 9 minutes); it is correct if its own excerpt gives the highest correlation.
  Chance is 1/6. Test: permutation of excerpt labels within participant.
- Secondary: the same for around-ear and T7-T8; ISC per derivation against a circular-shift
  null; the within-participant correlation over time of T7-T8 with each ear derivation.

## 2. Attention with around-ear electrodes (OpenNeuro ds004015, n = 36) - primary

Question: does the method of the paper, one derivation and a stored reference without a spatial
filter, read attention from electrodes around the ear?

Participants attended to one of two simultaneous audiobooks. This is selective attention, not
distraction. Holtze et al. already showed that it can be read from these data with 16 channels
and fitted filters; the question here is what one derivation without filters retains.

- Derivation: mean of the left electrodes minus mean of the right electrodes, bad channels
  dropped by a fixed amplitude rule set on the signal alone.
- Blocks: the first 10-minute block, which all participants heard under the same presentation.
- Classification: the held-out listener is assigned to the group, left or right, whose average
  recording it correlates with more, with equal group sizes. Balanced accuracy, chance .5,
  leave-one-participant-out. Test: permutation of the attended side across participants.
- Known limitation: the attended side may leave a lateralised signature of its own, which a
  left-minus-right derivation could carry. Control: the match must use the time course, so the
  analysis is repeated with the reference circularly shifted and must fall to chance.

## 3. Eyes, order and sound in BBBD - primary for the eye comparison

Question: does the ear signal add anything to eye movements, and could order alone explain it?

- Eyes: ISC of gaze position, the mean over horizontal and vertical, from the release's corrected gaze
  files, classified exactly as the ear signal is. The first draft named EOG; that was changed before any
  eye result was computed, because the EOG electrodes are numbered differently between participants and
  cannot be averaged across them. Compared on the recordings that have both signals: eyes alone, ear
  alone, both (two-feature logistic regression). Primary test: both minus eyes alone, paired across
  participants.
- Order: the distracted viewing was always second. In Experiment 5 the second viewing was also
  attentive. The classifier fitted on Experiments 2 and 3 is applied unchanged to Experiment 5; the
  share of second viewings called distracted, minus the share of first viewings, measures how much
  repetition alone triggers it.
- Sound: whether T7-T8 ISC survives removing the linear response to the sound envelope. This
  needs the soundtracks of the videos and is run only if they can be obtained lawfully.

## 4. New videos - secondary

Leave-one-participant-and-one-video-out: the threshold is fitted without the test video. The
reference must still come from other viewers of the test video, since the method requires it.
A tuned decoder is added as a stronger comparator: Riemannian tangent-space logistic regression on
64 channels, and EEGNet on 30-s windows, tuned inside the training folds only.

## 5. Optional datasets - exploratory

- **Spontaneous mind wandering in live lectures** (Dhindsa et al., n = 15, 16 channels). About 15
  probes per person, shared between two classes. An effect the size seen under counting backwards
  might be detectable; a realistic, smaller one probably would not. A null result here would say
  little, and so would not be worth much to a reader.
- **Consumer headband with video lectures** (EduGage, n = 16, eight videos, about eight viewers
  each). Timing comes from Bluetooth packets, and the videos were paused for probes, so alignment
  between viewers may fail for technical reasons.

The recommendation was to leave both out for low power and uncertain timing, known before looking.
They are run at the owner's request, as exploratory analyses, with the measures fixed here:

- Lectures: ISC of T7 minus T8 in the 30 s before each probe, against the mean of the other
  listeners present; mean ISC before "not mind wandering" minus before "mind wandering" within
  participant, participants with at least two probes of each; Wilcoxon test.
- Headband: ISC of TP9 minus TP10 in the 44 s before each probe, against the other viewers of the
  same video, aligned on video time; Spearman correlation with the attention rating within
  participant, averaged; Wilcoxon test. Alignment is checked first; if it fails, that is reported.

## What each result would mean

| Analysis | If positive | If not |
|---|---|---|
| 1. In-ear | the signal reaches the ear canal | the claim stays at ear-adjacent scalp sites; title changes |
| 2. Around-ear | the filter-free method works on worn electrodes | reported as the limit of a single derivation |
| 3. Eyes | the ear adds to eye tracking | the ear signal is an alternative where no camera is available |
| 3. Order | repetition is not enough to trigger the classifier | the attention effect is stated net of repetition |

## 6. Second round, written 2026-12-28 after the results of Sections 1 to 5 were known

These five analyses were chosen because of weaknesses the first round showed, so the paper calls them
follow-up analyses. The first-round results stay in the paper whatever happens here. Each analysis is
run once with the settings below; all are reported. Holm correction over their five primary tests.

1. **Order-matched attention.** Only second viewings are compared: distracted (Experiments 2 and 3)
   against attentive (Experiment 5). Feature: two-ear ISC with the attentive first viewings of the other
   participants, minus the mean ISC of those first viewings of the same video. One-feature logistic
   threshold with balanced class weights, leave one participant out. Primary test: balanced accuracy
   against permutation of the group label across participants. Limit: the groups differ in participants
   and videos.
2. **Around-ear, three blocks.** ds004015 as in Section 2, scored on the three blocks the authors
   selected for each listener (all omnidirectional). The reference for a block is every other listener's
   recording of that block. Correlations with each group are averaged over the three blocks. Primary
   test: permutation of the attended side.
3. **Non-inferiority to the 64-channel decoder.** Margin: half of the lower confidence limit of the
   comparator's accuracy above chance, the usual rule for preserving half of an effect. For the
   Riemannian decoder that is (.665 - .5) / 2 = .083. The interval of the difference had already been
   seen when the margin was set. Primary test: one-sided Wilcoxon on the paired difference plus the
   margin. The same rule is applied to CorrCA as a secondary comparison.
4. **EduGage with estimated delays.** One constant delay per viewer, within 1 s, estimated on the
   other videos and applied to the held-out video, over whole videos. Primary test: held-out ISC minus
   its circularly shifted value, Wilcoxon across viewers. Secondary: correlation with the rating.
5. **Tuned ear-level ISC.** Nested selection, inside the training participants, of the feature set (two-ear
   ISC; by band; five ear-adjacent derivations; both; with 30-s window statistics) and of the classifier
   (logistic regression or RBF support vector machine, and penalty). One outer estimate is reported.
   Primary test: paired difference from the one-feature two-ear classifier on the same draws.

## 7. Third round, written 2026-12-28 after all results of Sections 1 to 6 were known

Prompted by review. Everything here is exploratory, is reported whatever it shows, and joins no
earlier family of tests.

1. **ds004015 by source study.** The dataset pools 15 listeners of one study and 21 of another. The
   accuracy of the analyses of exp52 (ten minutes) and exp57 (thirty minutes) is reported per source study.
   The classification is then repeated with references taken only from the other study and only from the
   listener's own study. Group sizes stay equal in every reference. Each accuracy is tested by
   permuting the attended side within source study, 5000 times, and so is the pooled accuracy. No
   correction is applied; the smallest per-study samples (7 against 8) cannot settle anything alone.
2. **Paired differences for every comparator.** Two-ear ISC minus each other method, by participant, with a
   bootstrap interval and a two-sided Wilcoxon test. The comparisons with boosted trees and EEGNet
   keep their place in the main family; the others are descriptive. The non-inferiority tests of Section 6 lose
   their inferential role, because their margin was set after the interval had been seen.

## 8. Fourth round, written 2026-12-28 after all results of Sections 1 to 7 were known

Prompted by review: the two-ear signal was chosen on the data it is evaluated on, and some references of the
thirty-minute analysis had heard beamforming. All exploratory; reported whatever they show; settings fixed here.

1. **Nested choice of signal.** Candidates are the three derivations computed in exp40, the only ones compared when the
   choice was made: T7-TP7 with T8-TP8, FT7-TP7 with FT8-TP8, and T7-T8. For each test participant the derivation is chosen from the other
   participants only, then applied to the test participant. Two rules: (a) highest balanced accuracy in an inner
   leave-one-participant-out loop with references rebuilt without the test participant; (b) the rule that was used in fact,
   the largest standardised excess of the ISC drop in Experiments 2 and 3 over the drop in Experiment 5. Reported: accuracy with
   95% interval for both rules, and how often each derivation was chosen. Rule (a) is the main one. Outer accuracies average 100 draws of the omitted
   reference participant, as in exp48.
2. **Selection-adjusted test of distraction against repetition.** Statistic: the largest standardised Mann-Whitney excess over the
   three derivations. Null: group (Experiments 2 and 3 against 5) permuted across participants, 10000 times, with the maximum taken again each time.
3. **Thirty minutes without beamforming.** As exp61, with every beamforming block removed from the references. References from all listeners, the
   other study and the own study; 5000 permutations within study.

## 9. Fifth round, written 2026-12-29 after all results of Sections 1 to 8 were known

Prompted by review: the permutation p-value of the accuracy was computed with T7-T8 fixed, so it does not test the procedure that
also chooses the signal. Reported whatever it shows.

1. **Selection-aware permutation test of the accuracy.** Statistic: balanced accuracy of the complete nested procedure of Section 8, rule (a). Null: the two
   conditions swapped within randomly chosen participants (all videos of a participant together), 10000 times. Each time everything is repeated: references, centring,
   threshold, choice of signal in the inner loop, prediction of the outer participant. One-sided p with the observed value counted.
2. The test participant's reference leaves out one more listener so that reference sizes match. In place of random draws, accuracy is averaged over every possible
   omission, in both loops, for the observed and the permuted data alike. This makes the statistic free of random draws.
3. A fast implementation is used. Before the test it must give the same per-participant accuracies as `fold_ba` of exp47 when both leave out the same viewer.
   (Added before the test was run: with scikit-learn's default tolerance the two differed, by one recording in the true labels of one signal and by more in
   swapped labels. With the solver run to convergence they are identical in every comparison, so the check uses that setting.)

## 10. Sixth round, written 2026-12-29 after all results of Sections 1 to 9 were known

Prompted by review: the interval of the nested accuracy resamples the 57 accuracies and treats references and choice of signal as given.

1. **Cluster bootstrap of the nested accuracy.** Participants are drawn with replacement within each experiment, 5000 times, and the whole procedure of Section 9 is repeated on
   each sample: references, centring, threshold, choice of signal, prediction. Copies of a participant keep one identity, so they never serve as reference for each other or cross a fold,
   as in exp47. Percentile interval, reported next to the participant-level interval whatever it shows.
2. Copies are handled as weights. Before the run the weighted code must again equal `fold_ba` of exp47 on resampled data.
3. The permutation test of Section 9 is rerun with the final script and must give the same values.

## 11. Seventh round, written 2026-12-29 after all results of Sections 1 to 10 were known

Prompted by a full audit of the paper. All exploratory. Settings are fixed here, every result is reported, and the main pipeline (A) stays
the main pipeline whatever the others give.

1. **Notch filters.** The line at 16 and 32 Hz was seen in Experiments 4 and 5, but the notches were applied to all four. Four pipelines: A, both notches in every
   experiment (as in the paper); B, no notch anywhere; C, 32 Hz only; D, both notches in Experiments 4 and 5 only. Reported for each: ISC in both viewings and its fall, accuracy with
   two ears fixed (100 draws), nested accuracy with the choices made and its permutation p (10000), accuracy without EOG regression, quiz relation, boosted trees, fall of ISC in
   Experiment 5. Power spectra of the raw two-ear signal show in which experiments the line exists: power at 16 and 32 Hz against the neighbouring 1 to 2 Hz on either side.
2. **EEG only.** The accuracy without EOG regression used only recordings that have an EOG file. Three configurations: with EOG regression; without it on the same recordings (paired
   difference by participant, Wilcoxon); without it on every EEG recording of Experiments 2 and 3, including the 27 without an EOG file. No recording is excluded for quality; amplitude and length of the 27
   are reported next to those of the others.
3. **Wider set of candidate signals.** The pilot and the first full analysis (exp38, exp39) also computed ISC averaged over T7 and T8 and over six channels near the ears, against the reference of the
   release. The nested choice and its permutation test are repeated with these two added to the three candidates.
4. **Same videos.** All three videos of Experiment 5 were also shown in Experiment 2 or 3. The fall of ISC and the order-matched accuracy are repeated on these three videos only, with the
   method of Section 6 (1000 permutations).
5. **Raw error.** Ordinary accuracy and the confusion matrix of the two-ear classifier, averaged over the 100 draws.

Changed on the same day, before any permutation result of this section had been seen: the permutation tests of items 1 and 3 use 2000 instead of 10000 permutations, because of
computing time. The smallest possible p is then 1/2001. For item 4 the interval of the difference with equal weight per video resamples participants with all their videos.
Added: accuracy with EEG only is also tested with the nested choice of signal.

## 12. Eighth round, written 2026-12-30 after all results of Sections 1 to 11 were known

Prompted by review (exp65). All exploratory. Settings are fixed here before any of these results was computed, and every result is reported.

1. **Fall of ISC, complete choice of signals.** The test of the larger fall under the counting task was corrected for three derivations. It is repeated with the largest standardised Mann-Whitney
   statistic over the five ear signals ever computed (the three pairs, T7 and T8 averaged, six channels averaged) and over six (with the 64-channel average), all against the
   attentive reference, 10000 permutations of the group. The adjusted p over five then replaces the raw p of this test in the main family of 11, and Holm is applied again, so that one value covers both the choice of signal and the
   family. None of this makes the groups comparable.
2. **Participants in two experiments.** (a) The pairs of Experiments 2 and 3 with the same sex and an age within one year are ranked by the number of identical answers in the questionnaire; the strongest ten are listed, with missing
   answers. (b) The accuracy is repeated with everything taken from the test participant's own experiment (threshold and centring; references already are). Someone in both experiments could then not reach the training data.
   The nested choice of signal is repeated in the same way. (c) The accuracy is repeated with all training participants of the other experiment removed who have the test participant's sex and an age within one year.
3. **Muscle and movement.** From the raw two-ear signal: robust standard deviation (1.4826 times the median absolute deviation, 1 to 45 Hz) and power from 30 to 45 Hz, which is a proxy for muscle activity. (a) Both are compared between viewings
   (log ratio by participant, Wilcoxon). (b) Each is used alone as the score of the classifier, centred per video, leave-one-participant-out. (c) Spearman correlation across participants between the
   change of each measure and the change of ISC. (d) Recordings are excluded without looking at the condition, and references are rebuilt: rule 1, either measure more than 3 robust standard deviations above the median of its experiment, on the
   log scale; rule 2, the highest tenth of either measure in its experiment.
4. **Frequency bands.** Accuracy with the two-ear signal filtered to 1 to 4, 4 to 8 and 8 to 13 Hz.
5. **Influence.** Range of the accuracy when one participant or one video is left out of the average; accuracy after removing the five participants with the highest values; share of participants above one half.

The robust standard deviation is also described for T7 and T8 alone. Accuracies average 100 draws of the omitted reference viewer, as in the paper. A participant who loses all recordings of one condition under 3(d) is left out of that accuracy.

Added after the results of items 1 to 5 had been seen: training on the own experiment only gave .69 instead of .72, and the bands above 4 Hz gave exactly .50. The threshold is a logistic regression with
scikit-learn's default L2 penalty on scores that are not standardised, so the penalty weighs more with fewer recordings and with smaller values of ISC. The accuracies of items 2 and 4 and the main accuracy are therefore repeated without
a penalty (C = 10^6). The main pipeline keeps the default setting whatever this shows.

## 13. Ninth round, written 2026-12-30 after all results of Sections 1 to 12 were known

Prompted by review (exp66). Exploratory. Settings are fixed here before any of these results was computed, and every result is reported. The main analysis keeps scikit-learn's default threshold (L2 penalty, C = 1, ISC centred per video but not
scaled, recordings weighted equally) whatever these results show.

1. **Weights.** Participants have different numbers of recordings. Threshold fitted with weight 1/n for each recording, n being the number of recordings of that participant in that condition, scaled to a mean of one so that the penalty keeps its strength.
2. **Scale.** Scores divided by the standard deviation of the training scores. Weights and scale are also combined.
3. **Penalty.** C of 0.01, 0.1, 1, 10, 100 and 1000, with and without scaling. C is also chosen inside the training data (five folds of whole participants, highest mean balanced accuracy per participant, smallest C on ties).
4. Items 1 to 3 are done with both experiments and with the own experiment only. For the four variants of items 1 and 2: paired change by participant with interval, share of recordings whose prediction changes, and participants whose accuracy changes.
5. **Choice of signal.** The signals differ in the size of their ISC, so the penalty can favour one of them. Accuracy of every ear signal, of the 64-channel average and of CorrCA with scaling; nested choice among three and among five signals (rule (a) of Section 8) in the four variants.
6. **Order matching.** The order-matched accuracy, for all videos and for the three shared ones, in the four variants with permutation p (1000). Weights are 1/n per participant, with balanced classes as before.
7. **Matched participants.** Until now `drop` kept possible matches out of the threshold and the centring, but they stayed in the references of the other training participants of their experiment. They are now removed from these references as well, and exp65 is rerun.

Added after the results of items 1 to 7 had been seen, on request of the review: the paired difference by participant between the two-ear signal and the 64-channel average, with the default threshold and with scaled scores (95% interval).
