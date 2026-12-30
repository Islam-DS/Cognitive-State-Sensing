# Results ledger, paper/bbbd

Written by `python tests/ledger_bbbd.py`. Each value is read from its result file and compared with what the manuscript and the supplement print. "Not quoted" means that the document does not give the value in its text; it may appear in a generated table or a figure.

| Section | Result | Main paper | Supplement | Result file | Verified |
|---|---|---|---|---|---|
| BBBD, viewing conditions | Two-ear accuracy | .72 | .72 | 0.721164 (`bbbd_omission.json: two_ear_averaged/isc_loso_ba`) | .72 |
| BBBD, viewing conditions | lower limit | .67 | not quoted | 0.674779 (`bbbd_omission.json: two_ear_averaged/ba_ci95/0`) | .67 |
| BBBD, viewing conditions | upper limit | .77 | not quoted | 0.769148 (`bbbd_omission.json: two_ear_averaged/ba_ci95/1`) | .77 |
| BBBD, viewing conditions | ISC difference | .061 | .061 | 0.0607334 (`bbbd_reference.json: eog/attention_diff`) | .061 |
| BBBD, viewing conditions | Accuracy, permutation p | 1 \times 10^{-4} | not quoted | 9.999e-05 (`bbbd_foldwise.json: dependence/ba_p_permutation`) | 1 \times 10^{-4} |
| BBBD, viewing conditions | Video left out of threshold | .72 | not quoted | 0.71981 (`bbbd_controls.json: new_participant_and_video/ba`) | .72 |
| BBBD, viewing conditions | No eye-movement correction, same recordings | .69 | .69 | 0.694037 (`bbbd_preprocessing.json: eeg_only/same_recordings/ba`) | .69 |
| BBBD, viewing conditions | EEG only, all recordings | .69 | .69 | 0.6929 (`bbbd_preprocessing.json: eeg_only/all_recordings/ba`) | .69 |
| BBBD, viewing conditions | EEG only, participants | 59 | 59 | 59 (`bbbd_preprocessing.json: eeg_only/all_recordings/n`) | 59 |
| BBBD, viewing conditions | EEG only, recordings | 623 | 623 | 623 (`bbbd_preprocessing.json: eeg_only/all_recordings/recordings`) | 623 |
| BBBD, viewing conditions | Gain from eye-movement correction | .027 | .027 | 0.0271272 (`bbbd_preprocessing.json: eeg_only/with_minus_without/mean`) | .027 |
| BBBD, viewing conditions | its p | .008 | .008 | 0.00774477 (`bbbd_preprocessing.json: eeg_only/with_minus_without/p`) | .008 |
| BBBD, viewing conditions | Recordings classified | 596 | 596 | 596 (`bbbd_preprocessing.json: raw_error/n_recordings`) | 596 |
| BBBD, viewing conditions | Mixed reference | .68 | not quoted | 0.684795 (`bbbd_foldwise.json: unlabelled_reference/isc_loso_ba`) | .68 |
| BBBD, viewing conditions | One ear | .62 | .62 | 0.616228 (`bbbd_foldwise.json: one_ear/isc_loso_ba`) | .62 |
| BBBD, viewing conditions | Own experiment only, accuracy | .69 | .69 | 0.691899 (`bbbd_robustness.json: two_experiments/own_experiment_only/ba`) | .69 |
| BBBD, viewing conditions | Own experiment only, lower limit | .65 | .65 | 0.645527 (`bbbd_robustness.json: two_experiments/own_experiment_only/ci95/0`) | .65 |
| BBBD, viewing conditions | Own experiment only, upper limit | .74 | .74 | 0.7412 (`bbbd_robustness.json: two_experiments/own_experiment_only/ci95/1`) | .74 |
| BBBD, viewing conditions | Own experiment only, no penalty | not quoted | .73 | 0.725222 (`bbbd_robustness.json: two_experiments/without_penalty/own_experiment_only/ba`) | .73 |
| BBBD, viewing conditions | Matched participants removed | not quoted | .72 | 0.723322 (`bbbd_robustness.json: two_experiments/matched_participants_removed/ba`) | .72 |
| BBBD, viewing conditions | Threshold with equal weights | .73 | not quoted | 0.72576 (`bbbd_threshold.json: both_experiments/weighted/ba`) | .73 |
| BBBD, viewing conditions | Threshold with scaled scores | .73 | not quoted | 0.725877 (`bbbd_threshold.json: both_experiments/scaled/ba`) | .73 |
| BBBD, viewing conditions | the same, own experiment, equal weights | .72 | .72 | 0.724988 (`bbbd_threshold.json: own_experiment/weighted/ba`) | .72 |
| BBBD, viewing conditions | the same, own experiment, scaled | .73 | .73 | 0.725558 (`bbbd_threshold.json: own_experiment/scaled/ba`) | .73 |
| BBBD, viewing conditions | Equal weights, signal chosen in the folds | not quoted | not quoted | 0.72576 (`bbbd_threshold.json: nested/three/weighted/ba`) | .73 |
| BBBD, viewing conditions | Predictions changed by equal weights, % | 3 | 3 | 0.0347651 (`bbbd_threshold.json: both_experiments/weighted/recordings_changed`) | 3 |
| BBBD, viewing conditions | Two ears minus 64-channel average, default threshold: difference | .028 | .028 | 0.027886 (`bbbd_threshold.json: two_ears_minus_64_channels/default/mean`) | .028 |
| BBBD, viewing conditions | Two ears minus 64-channel average, default threshold: lower limit | -.009 | -.009 | -0.00937496 (`bbbd_threshold.json: two_ears_minus_64_channels/default/ci95/0`) | -.009 |
| BBBD, viewing conditions | Two ears minus 64-channel average, default threshold: upper limit | .068 | .068 | 0.067676 (`bbbd_threshold.json: two_ears_minus_64_channels/default/ci95/1`) | .068 |
| BBBD, viewing conditions | Two ears minus 64-channel average, scaled threshold: difference | -.001 | -.001 | -0.00139474 (`bbbd_threshold.json: two_ears_minus_64_channels/scaled/mean`) | -.001 |
| BBBD, viewing conditions | Two ears minus 64-channel average, scaled threshold: lower limit | -.040 | -.040 | -0.0404355 (`bbbd_threshold.json: two_ears_minus_64_channels/scaled/ci95/0`) | -.040 |
| BBBD, viewing conditions | Two ears minus 64-channel average, scaled threshold: upper limit | .039 | .039 | 0.0394715 (`bbbd_threshold.json: two_ears_minus_64_channels/scaled/ci95/1`) | .039 |
| BBBD, viewing conditions | 64-channel average, scaled scores | .73 | .73 | 0.727272 (`bbbd_threshold.json: signals/64 channels averaged/scaled/ba`) | .73 |
| BBBD, viewing conditions | Amplitude alone | .55 | .55 | 0.55117 (`bbbd_robustness.json: muscle/measures/amplitude/accuracy_alone/ba`) | .55 |
| BBBD, viewing conditions | 30 to 45 Hz power alone | .49 | .49 | 0.488158 (`bbbd_robustness.json: muscle/measures/high/accuracy_alone/ba`) | .49 |
| BBBD, viewing conditions | Noisy recordings excluded, rule 1 | .76 | .76 | 0.755272 (`bbbd_robustness.json: muscle/excluded/three_robust_sd/accuracy/ba`) | .76 |
| BBBD, viewing conditions | Noisy recordings excluded, rule 2 | .76 | .76 | 0.758819 (`bbbd_robustness.json: muscle/excluded/highest_tenth/accuracy/ba`) | .76 |
| BBBD, viewing conditions | Fall of ISC, five signals, p | not quoted | .025 | 0.0247975 (`bbbd_robustness.json: selection/p_adjusted_five`) | .025 |
| BBBD, viewing conditions | Fall of ISC, six signals, p | not quoted | .030 | 0.030297 (`bbbd_robustness.json: selection/p_adjusted_six`) | .030 |
| BBBD, viewing order | Order-matched accuracy | .58 | not quoted | 0.578758 (`bbbd_followup.json: order_matched/ba`) | .58 |
| BBBD, viewing order | lower limit | .51 | not quoted | 0.508056 (`bbbd_followup.json: order_matched/ci95/0`) | .51 |
| BBBD, viewing order | upper limit | .65 | not quoted | 0.649715 (`bbbd_followup.json: order_matched/ci95/1`) | .65 |
| BBBD, viewing order | uncorrected p | .042 | not quoted | 0.041958 (`bbbd_followup.json: order_matched/p_permutation`) | .042 |
| BBBD, viewing order | ISC drop, repetition | .032 | .032 | 0.032346 (`bbbd_reference.json: eog/repeat_drop`) | .032 |
| BBBD, viewing order | First viewings called distracted, % | 31 | not quoted | 0.314539 (`bbbd_controls.json: repetition/called_distracted_first`) | 31 |
| BBBD, viewing order | Second viewings called distracted, % | 52 | not quoted | 0.519078 (`bbbd_controls.json: repetition/called_distracted_second`) | 52 |
| BBBD, viewing order | Shared videos, fall with counting task | .043 | .043 | 0.0430709 (`bbbd_preprocessing.json: shared_videos/drop_distraction`) | .043 |
| BBBD, viewing order | Shared videos, fall in second attentive viewing | .032 | .032 | 0.032346 (`bbbd_preprocessing.json: shared_videos/drop_repeat`) | .032 |
| BBBD, viewing order | Shared videos, p | .435 | .435 | 0.435151 (`bbbd_preprocessing.json: shared_videos/p`) | .435 |
| BBBD, viewing order | Shared videos, difference, equal video weight | .024 | .024 | 0.0238134 (`bbbd_preprocessing.json: shared_videos/excess_equal_video_weight/mean`) | .024 |
| BBBD, viewing order | Shared videos, order-matched accuracy | .49 | .49 | 0.486308 (`bbbd_preprocessing.json: shared_videos/order_matched/ba`) | .49 |
| BBBD, viewing order | Shared videos, order-matched, lower limit | .40 | .40 | 0.404551 (`bbbd_preprocessing.json: shared_videos/order_matched/ci95/0`) | .40 |
| BBBD, viewing order | Shared videos, order-matched, upper limit | .57 | .57 | 0.565906 (`bbbd_preprocessing.json: shared_videos/order_matched/ci95/1`) | .57 |
| BBBD, viewing order | Shared videos, order-matched, p | not quoted | .744 | 0.744256 (`bbbd_preprocessing.json: shared_videos/order_matched/p_permutation`) | .744 |
| BBBD, viewing order | Distraction against repetition, one ear, p | not quoted | .378 | 0.377914 (`bbbd_practical.json: primary_T7TP7_T8TP8/repeat_viewing/excess_p_mannwhitney`) | .378 |
| BBBD, choice of signal | Accuracy, chosen by inner accuracy | .72 | .72 | 0.721164 (`bbbd_selection.json: inner_accuracy/ba`) | .72 |
| BBBD, choice of signal | Folds that chose two ears | 57 | 57 | 57 (`bbbd_selection.json: inner_accuracy/chosen/two ears, T7-T8`) | 57 |
| BBBD, choice of signal | Accuracy, chosen by excess over repetition | not quoted | .72 | 0.721164 (`bbbd_selection.json: excess_over_repetition/ba`) | .72 |
| BBBD, choice of signal | Distraction over repetition, selection-adjusted p | not quoted | .020 | 0.019698 (`bbbd_selection.json: distraction_over_repetition/p_adjusted_for_selection`) | .020 |
| BBBD, choice of signal | Accuracy, permutation p with the choice repeated | 1 \times 10^{-4} | 1 \times 10^{-4} | 9.999e-05 (`bbbd_nested_permutation.json: nested/p_permutation`) | 1 \times 10^{-4} |
| BBBD, choice of signal | Nested accuracy, cluster interval, low | .64 | .64 | 0.644877 (`bbbd_nested_permutation.json: cluster_bootstrap/nested_ci95/0`) | .64 |
| BBBD, choice of signal | Nested accuracy, cluster interval, high | .78 | .78 | 0.777238 (`bbbd_nested_permutation.json: cluster_bootstrap/nested_ci95/1`) | .78 |
| BBBD, choice of signal | Two ears chosen across resamples, % | not quoted | 97 | 0.972509 (`bbbd_nested_permutation.json: cluster_bootstrap/two_ears_chosen_share`) | 97 |
| BBBD, choice of signal | Resamples that chose two ears for all, % | not quoted | 87 | 0.868 (`bbbd_nested_permutation.json: cluster_bootstrap/two_ears_chosen_for_all`) | 87 |
| BBBD, choice of signal | Accuracy, five candidates | .72 | .72 | 0.721735 (`bbbd_preprocessing_nested.json: five candidates/ba`) | .72 |
| BBBD, choice of signal | Folds that chose two ears, five candidates | 57 | 57 | 57 (`bbbd_preprocessing_nested.json: five candidates/chosen/two ears, T7-T8`) | 57 |
| BBBD, choice of signal | Five candidates, permutation p | 5 \times 10^{-4} | 5 \times 10^{-4} | 0.00049975 (`bbbd_preprocessing_nested.json: five candidates/p_permutation`) | 5 \times 10^{-4} |
| BBBD, choice of signal | EEG only, all recordings, nested accuracy | not quoted | .69 | 0.691184 (`bbbd_preprocessing_nested.json: EEG only, all recordings/ba`) | .69 |
| BBBD, choice of signal | Permuted accuracy, 95th percentile | not quoted | .56 | 0.562445 (`bbbd_nested_permutation.json: nested/null_95`) | .56 |
| BBBD, choice of signal | Permuted accuracy, largest | not quoted | .64 | 0.638811 (`bbbd_nested_permutation.json: nested/null_max`) | .64 |
| BBBD, quiz | Two-ear rho | .23 | not quoted | 0.225093 (`bbbd_bipolar.json: memory/crosshead_T7T8/rho_subject`) | .23 |
| BBBD, quiz | uncorrected p | not quoted | not quoted | 0.00630317 (`bbbd_bipolar.json: memory/crosshead_T7T8/p_subject`) | .006 |
| BBBD, quiz | One-ear rho | .22 | not quoted | 0.223078 (`bbbd_bipolar.json: memory/unilateral_T7TP7_T8TP8/rho_subject`) | .22 |
| BBBD, quiz | CorrCA rho | .30 | not quoted | 0.301349 (`bbbd_corrca.json: memory/rho_subject`) | .30 |
| BBBD, requirements | 1 reference viewers | .62 | not quoted | 0.619868 (`bbbd_foldwise.json: reference_size/1/mean_ba`) | .62 |
| BBBD, requirements | 5 reference viewers | .70 | not quoted | 0.696316 (`bbbd_foldwise.json: reference_size/5/mean_ba`) | .70 |
| BBBD, requirements | 10 reference viewers | .70 | not quoted | 0.700731 (`bbbd_foldwise.json: reference_size/10/mean_ba`) | .70 |
| BBBD, requirements | 60-s window | .65 | not quoted | 0.647016 (`bbbd_foldwise.json: window/60/mean_ba`) | .65 |
| BBBD, other methods | CorrCA | .77 | not quoted | 0.770035 (`bbbd_omission.json: corrca_averaged/isc_loso_ba`) | .77 |
| BBBD, other methods | Riemannian, tuned | .71 | not quoted | 0.710673 (`bbbd_tuned_riemann.json: ba`) | .71 |
| BBBD, other methods | Boosted trees, two ears | .58 | not quoted | 0.581725 (`bbbd_practical.json: crosshead_T7T8/decoder_attention/loso/mean_ba`) | .58 |
| BBBD, other methods | Boosted trees, 64 channels | .60 | not quoted | 0.598246 (`bbbd_full.json: attention_decoding/full64/loso/mean_ba`) | .60 |
| BBBD, other methods | Boosted trees, 64 channels, pooled | .83 | not quoted | 0.833187 (`bbbd_full.json: attention_decoding/full64/pooled/mean_ba`) | .83 |
| BBBD, other methods | EEGNet | .53 | not quoted | 0.525146 (`bbbd_eegnet.json: loso/mean_ba`) | .53 |
| BBBD, other methods | EEGNet, tuned | .51 | not quoted | 0.514035 (`bbbd_tuned_eegnet.json: ba`) | .51 |
| BBBD, other methods | Two-ear ISC minus trees | not quoted | .14 | 0.139439 (`bbbd_revision.json: paired/trees/mean`) | .14 |
| BBBD, other methods | Two-ear ISC minus eegnet | not quoted | .20 | 0.196018 (`bbbd_revision.json: paired/eegnet/mean`) | .20 |
| BBBD, other methods | Two-ear ISC minus eegnet_tuned | not quoted | .21 | 0.207129 (`bbbd_revision.json: paired/eegnet_tuned/mean`) | .21 |
| BBBD, other methods | Two-ear ISC minus riemann | .01 | .01 | 0.0104912 (`bbbd_revision.json: paired/riemann/mean`) | .01 |
| BBBD, other methods | Two-ear ISC minus corrca | -.05 | -.05 | -0.0465263 (`bbbd_revision.json: paired/corrca/mean`) | -.05 |
| BBBD, other methods | Two-ear ISC minus eyes | -.11 | -.11 | -0.113424 (`bbbd_revision.json: paired/eyes/mean`) | -.11 |
| BBBD, other methods | Two-ear ISC minus eyes_and_ear | not quoted | -.11 | -0.114711 (`bbbd_revision.json: paired/eyes_and_ear/mean`) | -.11 |
| BBBD, comparison against a margin, post hoc | riemann: difference | not quoted | .01 | 0.0104912 (`bbbd_followup.json: non_inferiority/riemann/difference`) | .01 |
| BBBD, comparison against a margin, post hoc | riemann: lower limit | not quoted | -.04 | -0.0419471 (`bbbd_followup.json: non_inferiority/riemann/ci95/0`) | -.04 |
| BBBD, comparison against a margin, post hoc | riemann: upper limit | not quoted | .06 | 0.0645265 (`bbbd_followup.json: non_inferiority/riemann/ci95/1`) | .06 |
| BBBD, comparison against a margin, post hoc | riemann: margin | not quoted | .08 | 0.0827467 (`bbbd_followup.json: non_inferiority/riemann/margin`) | .08 |
| BBBD, comparison against a margin, post hoc | riemann: one-sided p | not quoted | not quoted | 0.00170597 (`bbbd_followup.json: non_inferiority/riemann/p_one_sided`) | .002 |
| BBBD, comparison against a margin, post hoc | corrca: difference | not quoted | -.05 | -0.0465263 (`bbbd_followup.json: non_inferiority/corrca/difference`) | -.05 |
| BBBD, comparison against a margin, post hoc | corrca: lower limit | not quoted | -.09 | -0.0873629 (`bbbd_followup.json: non_inferiority/corrca/ci95/0`) | -.09 |
| BBBD, comparison against a margin, post hoc | corrca: upper limit | not quoted | -.01 | -0.00626221 (`bbbd_followup.json: non_inferiority/corrca/ci95/1`) | -.01 |
| BBBD, comparison against a margin, post hoc | corrca: margin | not quoted | .11 | 0.111819 (`bbbd_followup.json: non_inferiority/corrca/margin`) | .11 |
| BBBD, comparison against a margin, post hoc | corrca: one-sided p | not quoted | .001 | 0.00131601 (`bbbd_followup.json: non_inferiority/corrca/p_one_sided`) | .001 |
| Eye tracking | Gaze ISC | .84 | not quoted | 0.836386 (`bbbd_eyes.json: eyes/ba`) | .84 |
| Eye tracking | Gaze and ear | not quoted | not quoted | 0.837673 (`bbbd_eyes.json: both/ba`) | .84 |
| Eye tracking | Two ears, same recordings | not quoted | .72 | 0.722962 (`bbbd_eyes.json: ear/ba`) | .72 |
| Eye tracking | Gain over gaze | .001 | not quoted | 0.00128655 (`bbbd_eyes.json: both_minus_eyes/mean`) | .001 |
| Eye tracking | p of the gain | .918 | not quoted | 0.917632 (`bbbd_eyes.json: both_minus_eyes/p`) | .918 |
| Eye tracking | Recordings | not quoted | 581 | 581 (`bbbd_eyes.json: n_recordings`) | 581 |
| Around-ear speaker, ds004015 | 10 min | .70 | not quoted | 0.695046 (`ceegrid.json: ba`) | .70 |
| Around-ear speaker, ds004015 | 10 min, uncorrected p | not quoted | not quoted | 0.0231954 (`ceegrid.json: p_permutation`) | .023 |
| Around-ear speaker, ds004015 | 30 min | .79 | not quoted | 0.788622 (`bbbd_followup.json: ceegrid_three_blocks/ba`) | .79 |
| Around-ear speaker, ds004015 | 30 min, uncorrected p | not quoted | not quoted | 0.00079984 (`bbbd_followup.json: ceegrid_three_blocks/p_permutation`) | 8 \times 10^{-4} |
| Around-ear speaker, ds004015 | 30 min, shifted reference | .48 | not quoted | 0.482828 (`bbbd_followup.json: ceegrid_three_blocks/shifted_reference`) | .48 |
| Around-ear speaker, ds004015 | 10 min, other study only | .70 | .70 | 0.69582 (`bbbd_revision.json: ds004015/10_min_references_other/all/ba`) | .70 |
| Around-ear speaker, ds004015 | 30 min, other study only | .81 | .81 | 0.810913 (`bbbd_revision.json: ds004015/30_min_references_other/all/ba`) | .81 |
| Around-ear speaker, ds004015 | 30 min, no beamforming, all references | .78 | .78 | 0.781192 (`bbbd_omnidirectional.json: all/ba`) | .78 |
| Around-ear speaker, ds004015 | 30 min, no beamforming, other references | not quoted | .77 | 0.765944 (`bbbd_omnidirectional.json: other/ba`) | .77 |
| Around-ear speaker, ds004015 | 30 min, no beamforming, same references | not quoted | .62 | 0.615015 (`bbbd_omnidirectional.json: same/ba`) | .62 |
| Around-ear speaker, ds004015 | 10 min, own study only | .60 | .60 | 0.597988 (`bbbd_revision.json: ds004015/10_min_references_same/all/ba`) | .60 |
| Around-ear speaker, ds004015 | 30 min, own study only | .71 | .71 | 0.706966 (`bbbd_revision.json: ds004015/30_min_references_same/all/ba`) | .71 |
| Ear-SAAD | scalp T7-T8, accuracy | .32 | .32 | 0.322222 (`ear_saad.json: scalp T7-T8/matching_accuracy`) | .32 |
| Ear-SAAD | scalp T7-T8, uncorrected p | 3 \times 10^{-4} | 3 \times 10^{-4} | 0.00029997 (`ear_saad.json: scalp T7-T8/p_permutation`) | 3 \times 10^{-4} |
| Ear-SAAD | around-ear, accuracy | .23 | .23 | 0.233333 (`ear_saad.json: around-ear/matching_accuracy`) | .23 |
| Ear-SAAD | around-ear, uncorrected p | .054 | .054 | 0.0535946 (`ear_saad.json: around-ear/p_permutation`) | .054 |
| Ear-SAAD | in-ear, accuracy | .26 | .26 | 0.255556 (`ear_saad.json: in-ear/matching_accuracy`) | .26 |
| Ear-SAAD | in-ear, uncorrected p | .017 | .017 | 0.0171983 (`ear_saad.json: in-ear/p_permutation`) | .017 |
| Ear-SAAD | around-ear, r with scalp | .51 | .51 | 0.511991 (`ear_saad.json: around-ear/r_with_scalp/mean`) | .51 |
| Ear-SAAD | in-ear, r with scalp | .43 | .43 | 0.426799 (`ear_saad.json: in-ear/r_with_scalp/mean`) | .43 |
| Negative results | Live lectures, difference | not quoted | .011 | 0.0106517 (`live_lectures.json: attentive_minus_wandering/mean`) | .011 |
| Negative results | Live lectures, p | .277 | .277 | 0.276855 (`live_lectures.json: attentive_minus_wandering/p`) | .277 |
| Negative results | Headband, shared signal, p | not quoted | .175 | 0.175354 (`edugage.json: isc_minus_shifted/p`) | .175 |
| Negative results | Headband, after delay estimation, p | not quoted | .821 | 0.820892 (`edugage_delay.json: isc_minus_shifted/p`) | .821 |
| Negative results | Tuned ear classifier, gain | not quoted | .020 | 0.0195175 (`bbbd_tuned_isc.json: tuned_minus_single/mean`) | .020 |
| Negative results | Tuned ear classifier, uncorrected p | not quoted | .214 | 0.213693 (`bbbd_tuned_isc.json: tuned_minus_single/p`) | .214 |
| SEED-VIG and STEW | SEED-VIG, new people | .65 | not quoted | 0.654826 (`ladder_seed_vig_summary.json: overlap_with_legacy/loso_vs_auto/new_mean`) | .65 |
| SEED-VIG and STEW | SEED-VIG, known people | .80 | not quoted | 0.796496 (`ladder_seed_vig_summary.json: overlap_with_legacy/pooled_vs_auto/new_mean`) | .80 |
| SEED-VIG and STEW | SEED-VIG, six ear channels | .67 | not quoted | 0.666602 (`seed_vig_ear_ladder.json: ear_6/mean_balanced_accuracy`) | .67 |
| SEED-VIG and STEW | STEW lohi, new people | .90 | not quoted | 0.9 (`stew_partition_gap_summary.json: framings/lohi/loso/balanced_accuracy`) | .90 |
| SEED-VIG and STEW | STEW lohi, known people | 1.00 | not quoted | 1 (`stew_partition_gap_summary.json: framings/lohi/pooled/balanced_accuracy`) | 1.00 |
| SEED-VIG and STEW | STEW rating, new people | .55 | not quoted | 0.551401 (`stew_partition_gap_summary.json: framings/rating/loso/balanced_accuracy`) | .55 |
| SEED-VIG and STEW | STEW rating, known people | 1.00 | 1.00 | 1 (`stew_partition_gap_summary.json: framings/rating/pooled/balanced_accuracy`) | 1.00 |
| SEED-VIG and STEW | STEW rating, ordinary accuracy, new people | .61 | not quoted | 0.611111 (`stew_partition_gap_summary.json: framings/rating/loso/accuracy`) | .61 |
| SEED-VIG and STEW | STEW rating, share of the largest class | .47 | not quoted | 0.466667 (`stew_partition_gap_summary.json: framings/rating/majority_class_prevalence`) | .47 |
| Holm, planned family of 3 | in-ear/p_permutation | .052 | .052 | 0.0515948 (`from ear_saad.json`) | .052 |
| Holm, planned family of 3 | p_permutation | .052 | not quoted | 0.0515948 (`from ceegrid.json`) | .052 |
| Holm, planned family of 3 | both_minus_eyes/p | .918 | not quoted | 0.917632 (`from bbbd_eyes.json`) | .918 |
| Holm, follow-up family of 5 | order_matched/p_permutation | .126 | .126 | 0.125874 (`from bbbd_followup.json`) | .126 |
| Holm, follow-up family of 5 | ceegrid_three_blocks/p_permutation | .004 | not quoted | 0.0039992 (`from bbbd_followup.json`) | .004 |
| Holm, follow-up family of 5 | non_inferiority/riemann/p_one_sided | not quoted | .007 | 0.00682389 (`from bbbd_followup.json`) | .007 |
| Holm, follow-up family of 5 | isc_minus_shifted/p | not quoted | not quoted | 0.820892 (`from edugage_delay.json`) | .821 |
| Holm, follow-up family of 5 | tuned_minus_single/p | not quoted | .427 | 0.427387 (`from bbbd_tuned_isc.json`) | .427 |
| Holm, follow-up with four thresholds family of 8 | order_matched/p_permutation | not quoted | not quoted | 0.163836 (`from bbbd_followup.json`) | .164 |
| Holm, follow-up with four thresholds family of 8 | order_matched/all_videos/weighted/p_permutation | not quoted | not quoted | 0.137862 (`from bbbd_threshold.json`) | .138 |
| Holm, follow-up with four thresholds family of 8 | order_matched/all_videos/scaled/p_permutation | not quoted | not quoted | 0.163836 (`from bbbd_threshold.json`) | .164 |
| Holm, follow-up with four thresholds family of 8 | order_matched/all_videos/weighted and scaled/p_permutation | not quoted | not quoted | 0.137862 (`from bbbd_threshold.json`) | .138 |
| Holm, main family of 11 | memory/unilateral_T7TP7_T8TP8/p_subject | .019 | not quoted | 0.0189095 (`from bbbd_bipolar.json`) | .019 |
| Holm, main family of 11 | memory/crosshead_T7T8/p_subject | .019 | not quoted | 0.0189095 (`from bbbd_bipolar.json`) | .019 |
| Holm, main family of 11 | eog/diff_wilcoxon_p | 7 \times 10^{-9} | not quoted | 6.51661e-09 (`from bbbd_reference.json`) | 7 \times 10^{-9} |
| Holm, main family of 11 | two_ear_repeat_mannwhitney_p | not quoted | .019 | 0.0189095 (`from bbbd_reference_montages.json`) | .019 |
| Holm, main family of 11 | paired/trees/p | 3 \times 10^{-4} | 3 \times 10^{-4} | 0.000262321 (`from bbbd_revision.json`) | 3 \times 10^{-4} |
| Holm, main family of 11 | paired/eegnet/p | 3 \times 10^{-6} | 3 \times 10^{-6} | 2.66622e-06 (`from bbbd_revision.json`) | 3 \times 10^{-6} |
| Final value | Fall of ISC, corrected for five signals and the main family | .025 | .025 | 0.0247975 (`from bbbd_robustness.json: selection/p_adjusted_five, in the main family`) | .025 |
