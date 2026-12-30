# Statistical audit, paper/bbbd

Written by `python experiments/exp42_bbbd_paper.py` from the result files. The participant is the unit in every test. No analysis was registered in a public registry; the order of events is in `docs/bbbd_upgrade_plan.md`. The tests by source study of ds004015 are in Table S7 of the supplement.

The fall of ISC with the counting task against the second attentive viewing appears several times. The final value, corrected for the choice among five ear signals and for the 11 main tests, is the row in bold. It is the only one in the main text and it is exploratory.


## Main family (Holm, 11 tests)

| Test | Null hypothesis | Procedure | Resamples | p | corrected p | Status |
|---|---|---|---:|---|---|---|
| Quiz relation, local pairs | no relation between ISC and quiz score | Spearman | -- | 0.0068 | 0.01891 | primary in plan |
| Quiz relation, two ears | no relation between ISC and quiz score | Spearman | -- | 0.006303 | 0.01891 | secondary in plan |
| Quiz relation, 64-channel average | no relation between ISC and quiz score | Spearman | -- | 0.00119 | 0.00476 | secondary in plan |
| Quiz relation, CorrCA | no relation between ISC and quiz score | Spearman | -- | 0.0002188 | 0.001094 | benchmark, added |
| ISC difference, local pairs | ISC equal in both viewings | Wilcoxon signed-rank, participants | -- | 3.754e-08 | 3.003e-07 | secondary in plan |
| ISC difference, two ears | ISC equal in both viewings | Wilcoxon signed-rank, participants | -- | 6.517e-10 | 6.517e-09 | signal chosen after results |
| ISC difference, 64-channel average | ISC equal in both viewings | Wilcoxon signed-rank, participants | -- | 9.253e-10 | 8.328e-09 | secondary in plan |
| ISC difference, CorrCA | ISC equal in both viewings | Wilcoxon signed-rank, participants | -- | 3.733e-10 | 4.106e-09 | benchmark, added |
| Fall of ISC, counting task against second attentive viewing | same fall in both groups | Mann-Whitney, participants | -- | 0.008986 | 0.01891 | exploratory; signal chosen after results |
| Two-ear ISC against boosted trees | equal accuracy | Wilcoxon signed-rank, participants | -- | 4.372e-05 | 0.0002623 | added in review |
| Two-ear ISC against EEGNet | equal accuracy | Wilcoxon signed-rank, participants | -- | 3.809e-07 | 2.666e-06 | added in review |

## Planned external family (Holm, 3 tests)

| Test | Null hypothesis | Procedure | Resamples | p | corrected p | Status |
|---|---|---|---:|---|---|---|
| In-ear excerpt matching | excerpt not identifiable (1/6) | excerpts permuted within listeners | 10000 | 0.0172 | 0.05159 | planned |
| Attended speaker, 10 min | accuracy at chance | attended side permuted across listeners | 5000 | 0.0232 | 0.05159 | planned |
| Gain of ear over gaze | equal accuracy | Wilcoxon signed-rank, participants | -- | 0.9176 | 0.9176 | planned |

## Follow-up family (Holm, 5 tests)

| Test | Null hypothesis | Procedure | Resamples | p | corrected p | Status |
|---|---|---|---:|---|---|---|
| Order-matched accuracy | accuracy at chance | group permuted across participants | 1000 | 0.04196 | 0.1259 | after first external results |
| Attended speaker, 30 min | accuracy at chance | attended side permuted across listeners | 5000 | 0.0007998 | 0.003999 | same listeners as 10 min |
| Margin, Riemannian decoder | loss at least the margin | one-sided Wilcoxon | -- | 0.001706 | 0.006824 | margin set post hoc |
| Headband signal after delay estimation | ISC equal to time-shifted ISC | Wilcoxon signed-rank, participants | -- | 0.8209 | 0.8209 | after first external results |
| Tuned classifier near the ears | no gain | Wilcoxon signed-rank, participants | -- | 0.2137 | 0.4274 | after first external results |

## Exploratory, no correction across tests

| Test | Null hypothesis | Procedure | Resamples | p | corrected p | Status |
|---|---|---|---:|---|---|---|
| Accuracy, two-ear signal fixed | conditions exchangeable | conditions swapped within participants; references, centring, threshold repeated | 10000 | 9.999e-05 | -- | ignores choice of signal |
| Accuracy, signal chosen in the folds | conditions exchangeable | as above, choice of signal repeated | 10000 | 9.999e-05 | -- | in review |
| Same, five candidate signals | conditions exchangeable | as above | 2000 | 0.0004998 | -- | in review |
| Same, no notch filter | conditions exchangeable | as above | 2000 | 0.0004998 | -- | in review |
| Same, EEG only, all recordings | conditions exchangeable | as above | 2000 | 0.0004998 | -- | in review |
| Fall of ISC, counting task against second attentive viewing, corrected for three signals | groups exchangeable | largest Mann-Whitney statistic, group permuted | 10000 | 0.0197 | -- | groups not randomised |
| Same, corrected for five signals | groups exchangeable | as above | 10000 | 0.0248 | -- | groups not randomised |
| Same, corrected for six signals | groups exchangeable | as above | 10000 | 0.0303 | -- | groups not randomised |
| **Same, corrected for five signals and for the main family of 11 tests: the value in the main text** | groups exchangeable | value for five signals in place of the raw one, then Holm | 10000 | 0.0248 | -- | final value; exploratory |
| Amplitude T7-T8, second against first viewing | equal in both viewings | Wilcoxon signed-rank, participants | -- | 0.001918 | -- | in review |
| Power 30 to 45 Hz, second against first viewing | equal in both viewings | Wilcoxon signed-rank, participants | -- | 0.502 | -- | in review |
| Same fall, three shared videos | same fall in both groups | Mann-Whitney, participants | -- | 0.4352 | -- | in review |
| Order-matched accuracy, three shared videos | accuracy at chance | group permuted across participants | 1000 | 0.7443 | -- | in review |
| Order-matched accuracy, all videos, weighted | accuracy at chance | group permuted across participants | 1000 | 0.02298 | -- | in review |
| Order-matched accuracy, all videos, scaled | accuracy at chance | group permuted across participants | 1000 | 0.04096 | -- | in review |
| Order-matched accuracy, all videos, weighted and scaled | accuracy at chance | group permuted across participants | 1000 | 0.02298 | -- | in review |
| Order-matched accuracy, shared videos, weighted | accuracy at chance | group permuted across participants | 1000 | 0.7093 | -- | in review |
| Order-matched accuracy, shared videos, scaled | accuracy at chance | group permuted across participants | 1000 | 0.6873 | -- | in review |
| Order-matched accuracy, shared videos, weighted and scaled | accuracy at chance | group permuted across participants | 1000 | 0.7093 | -- | in review |
| Second against first viewing called distracted, Experiment 5 | equal shares | Wilcoxon signed-rank, participants | -- | 0.000563 | -- | planned control |
| With against without eye-movement correction | equal accuracy | Wilcoxon signed-rank, participants | -- | 0.007745 | -- | in review |
| Quiz relation, two ears, permutation | no relation between ISC and quiz score | scores permuted within experiments | 10000 | 0.007899 | -- | check of the main test |
| Two-ear ISC against tuned EEGNet | equal accuracy | Wilcoxon signed-rank, participants | -- | 3.255e-08 | -- | in review |
| Two-ear ISC against Riemannian decoder | equal accuracy | Wilcoxon signed-rank, participants | -- | 0.8768 | -- | in review |
| Two-ear ISC against CorrCA | equal accuracy | Wilcoxon signed-rank, participants | -- | 0.03743 | -- | in review |
| Two-ear ISC against gaze | equal accuracy | Wilcoxon signed-rank, participants | -- | 7.717e-05 | -- | in review |
| Two-ear ISC against gaze with ear | equal accuracy | Wilcoxon signed-rank, participants | -- | 5.805e-05 | -- | in review |
| Margin, CorrCA | loss at least the margin | one-sided Wilcoxon | -- | 0.001316 | -- | margin set post hoc |
| Attended speaker, 30 min, no beamforming, all references | accuracy at chance | attended side permuted within study | 5000 | 0.0014 | -- | in review |
| Attended speaker, 30 min, no beamforming, other-study references | accuracy at chance | attended side permuted within study | 5000 | 0.0012 | -- | in review |
| Attended speaker, 30 min, no beamforming, own-study references | accuracy at chance | attended side permuted within study | 5000 | 0.1008 | -- | in review |
| Scalp excerpt matching | excerpt not identifiable (1/6) | excerpts permuted within listeners | 10000 | 0.0003 | -- | secondary in plan |
| Around-ear excerpt matching | excerpt not identifiable (1/6) | excerpts permuted within listeners | 10000 | 0.05359 | -- | secondary in plan |
| Mind wandering in lectures | ISC equal before both answers | Wilcoxon signed-rank, participants | -- | 0.2769 | -- | in plan, exploratory |
| Shared signal, headband | ISC equal to time-shifted ISC | Wilcoxon signed-rank, participants | -- | 0.1754 | -- | in plan, exploratory |

## Confidence intervals

- Participant-level bootstrap (5000 resamples of the participants' scores, percentile): all intervals unless listed below. They take references as given.
- Cluster bootstrap (5000): participants drawn within experiment, all references, centring and thresholds rebuilt. Two ears fixed: exp47. Choice of signal repeated: exp63.
- Order-matched and around-ear accuracies: participants resampled within each group.
- STEW: participants resampled with both recordings (10000).
