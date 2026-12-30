# Deviations from the preregistration

This file is the record required by the project owner for the pipeline frozen under the tag
`pipeline-frozen-v1`. Any change made after the freeze to code, data handling or analysis
goes here before it is used. Each entry gives:

- the date;
- the commit;
- what changed and why;
- whether any result had been seen when the change was made;
- which results it affects.

Results affected by a deviation are reported both ways where possible.

## Implementation details fixed at the freeze (not deviations)

PREREG.md (d21f990, Addendum A.2 at 5bf8c6b) leaves some details to the implementation. The
code fixes them as follows. All were committed in 40273b8 before any real dataset passed
through the ladder.

1. **Scoring mask.** Epochs starting in the first 300 s of a recording are kept in training
   and excluded only from scoring, in every rung and method, on SEED-VIG and Cao.
   - SEED-VIG: scored epochs start at ≥ 300 s.
   - Cao: deviation onset ≥ 300 s.
   - Cao epochs whose 3-s window would begin before the recording are dropped entirely.
2. **EA-rest reference.**
   - SEED-VIG: the epochs lying wholly inside the first 300 s.
   - Cao: non-overlapping 3-s windows tiling the first 300 s of the band-passed recording,
     whatever the events in them.
3. **Alignment unit.** Alignment and z-scoring are per recording (EEG file). For the
   day-disjoint rung, same-date Cao recordings form one day (PREREG section 4). Alignment
   stays per recording.
4. **Block identity.** Block = recording × floor(time / block length); 120 s on SEED-VIG,
   300 s on Cao.
5. **Near-boundary flag.** A test epoch counts as near if a training epoch of the same
   recording lies within 90 s. It is keyed by recording because same-date recordings each
   start at time 0.
6. **Per-subject BA where a class is absent.** A subject whose scored epochs in a rung lack
   one class has an undefined BA for that rung. Paired analyses use subjects with defined
   BA in the pooled, block and LOSO rungs for every method. The number used is reported
   with each result. For Cao this can only bind if a subject passes the inclusion rule but
   loses a class to the scoring mask.
7. **Time-on-task input.** Seconds from recording start: epoch start on SEED-VIG, deviation
   onset on Cao.
8. **Bootstrap and permutation.** `ev.bootstrap_ci` (percentile, 10,000 resamples, seed 0)
   and `ev.paired_permutation_test` (10,000 sign flips, seed 0) on the per-subject values.
9. **Mixed model.** `ba ~ protocol * method`, random intercept for subject, REML,
   statsmodels MixedLM. Reference levels are LOSO and none; θ_MM is minus the interaction
   coefficient.
10. **Cao channels.** The files hold 33 channels. A1, A2 (mastoid references) and "vehicle
    position" (the lane trace) are dropped, leaving the 30 EEG channels named in the dataset
    paper. This was read from one file's channel metadata before the freeze.

## Deviations

### 1. Manifest dirty flag checks code only (2026-10-12)

- **What changed.** `src/results_io.git_state` marked a write "+dirty" when any tracked file
  differed from HEAD. `results/MANIFEST.json` is tracked and is modified by the first write
  of every run, so every later write in that run was stamped "+dirty" even with code
  unchanged. Two SEED-VIG smoke-test files (`ladder_seed_vig_group.csv`,
  `ladder_seed_vig_summary.json`) were stamped "40273b8+dirty". The check now covers only
  the code paths (src, experiments, figures/make_figures.py, requirements.txt).
- **Re-recorded entries.** The two entries were re-recorded as 40273b8 with unchanged
  hashes. `git diff 40273b8 523f556 -- src experiments figures/make_figures.py
  requirements.txt` is empty, which shows the code that wrote them was 40273b8.
- **Results seen.** The SEED-VIG smoke-test results had been seen. The change is to
  provenance bookkeeping only; no analysis code, data handling or result changed.
- **Affects.** Manifest labels only.
- **Timing.** Made after the `pipeline-frozen-v1` tag (523f556) and before any Cao fit. The
  tag is not moved.

### 2. pBCI 2021 adapter added to the ladder script (2026-10-12)

- **What changed.**
  - The frozen script had no pBCI 2021 path. Addendum A (Holm family of 7) requires S4 and
    S5 on pBCI 2021, so `build_pbci` and a `pbci` entry in `CONFIG` were added to
    `experiments/exp14_ladder.py`.
  - The 300-s scoring mask became a per-dataset setting. It stays on for SEED-VIG and Cao.
    For pBCI it is off: PREREG section 5 applies the mask to SEED-VIG and Cao only, and
    pBCI's 5-minute condition files would leave nothing to score.
- **Data handling the preregistration did not fix.** The adapter follows PREREG sections 4–6
  wherever they apply. Where pBCI's release differs:
  - The release is already epoched (2 s), band-passed (1–40 Hz) and average-referenced. The
    1–45 Hz filter of section 5 is not re-applied, because epochs cannot be filtered as a
    continuous recording.
  - The 61 channels of the release are used.
  - Labels come from the condition file names (MATBeasy/med/diff = 0/1/2). Sessions 1–2
    only: session 3 carries no labels.
  - EA-rest uses the preprocessed resting-state file of the same session (30 epochs). There
    is no block rung, no time-on-task baseline (workload task) and no baseline mask.
- **Results seen.** The Cao primary and S7 results had been seen and recorded
  (RESULTS_LOG.md, 21c6f70). No pBCI label had been used in any analysis.
- **Affects.** pBCI results only. Recomputing the Cao and SEED-VIG summaries from their saved
  per-subject files with the edited script matches the committed summaries to within
  5e-16, with no structural difference.

### 3. Secondary family computed by a separate script; S3 fraction CI added (2026-10-12)

- **What changed.**
  - The frozen summary computes the S-estimates for Cao but not the Holm adjustment, the
    pBCI tests S4 and S5, or the bootstrap CI of S3's fraction. PREREG section 8 requires
    all three ("Fractions in S3 have bootstrap CIs").
  - `experiments/exp15_secondary.py` computes S1–S7 from the saved per-subject results,
    with the same bootstrap and permutation functions, and applies Holm over the family
    of 7.
  - The S3 fraction CI resamples subjects jointly for numerator and denominator. It is
    reported as undefined when the denominator's 95% CI includes 0.
  - The script asserts that its Cao values for S1, S2, S3, S6 and S7 equal the frozen
    summary's to 1e-12.
- **Results seen.** The Cao primary and S7 had been seen; no other secondary estimate had
  been read.
- **Affects.** S3's fraction CI and the Holm-adjusted p-values. These are new quantities
  that the preregistration requires; no existing number changes.

### 4. COG-BCI adapter and replication script (2026-10-13)

- **What changed.**
  - `build_cogbci` and a `cogbci` entry in `CONFIG` were added to
    `experiments/exp14_ladder.py`. Rungs: pooled, LOSO, session-disjoint. No block rung,
    no time-on-task baseline and no baseline mask, as for pBCI 2021.
  - `experiments/exp18_cogbci_replication.py` was added. Its stages are: extract the needed
    members; preflight (the structural check of Addendum B2 and the overlap identification
    of B5); run the ladder unchanged; summarise sets (a) and (b).
- **Data handling** follows Addendum B4. Details the documentation does not fix:
  - **File matching.** Run and resting-state files are found by name patterns: "MATB_?easy",
    "MATB_?med", "MATB_?diff", and "RS_?Beg.*EO" for the start-of-session eyes-open rest.
    A role matching anything other than exactly one file in a session leaves that session
    incomplete, and the subject is then excluded by the inclusion rule.
  - **Signal.** Read with `mne.io.read_raw_eeglab` and converted from V to µV.
  - **Channels.** The intersection of channel names over all included subjects and
    sessions, minus ECG and Cz.
  - **Epochs.** Each run is band-passed as a continuous recording, then cut into
    non-overlapping 2-s epochs from its start. Any remainder under 2 s is dropped.
- **Results seen.** All Cao, pBCI 2021 and SEED-VIG results reported so far. No COG-BCI file
  had been opened or parsed when this was committed; the download was still in progress.
- **Affects.** COG-BCI results only.
- **Checks.** The Cao and SEED-VIG summaries recomputed with the edited script differ from
  the committed ones by at most 5e-16. The overlap rule recovered a known mapping on
  synthetic data.

### 5. Section 10 re-runs: STEW and CL-Drive adapters, RQ2, within-dataset Holm families (2026-10-13)

`experiments/exp17_section10.py` was added, and the builder lookup in `exp14_ladder.py`
became a module-level registry (`BUILDERS`) so that new datasets can register without
growing `exp14`. The frozen ladder runs unchanged. Choices PREREG section 10 left open,
fixed here before these runs:

- **STEW.**
  - *Alignment unit.* The subject: both recordings together, the same unit as z-scoring.
    Aligning each recording separately would remove the lo/hi contrast by construction,
    since each recording carries one label.
  - *Epochs and scoring.* Each recording is band-passed as a continuous signal and cut into
    4-s epochs, and the ladder scores per-subject BA over epochs. This differs from the
    legacy unit-level, soft-voted scoring, so the regenerated STEW numbers are a different
    metric. The legacy STEW script is also re-run under the early-stopping lock to check
    that the manuscript numbers reproduce.
  - *Rating framing.* Subjects whose two recordings fall in the same bin have one class only;
    their BA is undefined and they are dropped. n is reported.
  - *Rungs.* Pooled and LOSO only.
- **CL-Drive.**
  - *Alignment unit.* The participant (one session).
  - *NaN gaps.* Gaps are linearly interpolated only so that a level file can be band-passed
    as a continuous signal. Every 10-s window that contained a NaN in the original signal is
    then dropped, as in the legacy pipeline.
  - *Rungs.* Pooled and LOSO.
- **EA-rest** is not applicable to STEW or CL-Drive, which have no label-blind rest segment.
  The ladder computes it with the session's own epochs as reference, which makes it identical
  to EA, so it is excluded from every summary of these two datasets.
- **RQ2.** LOSO on SEED-VIG with the cached features restricted to the six ear-adjacent
  channels (columns 0–29), against all 17 channels. The full-montage BA is asserted to equal
  the frozen LOSO result. Read with the five-row rule on the 95% CI with δ = 0.03
  (PREREG section 8).
- **Holm families within each dataset.** PREREG section 9 says only "Holm within each
  dataset", so the families are fixed here, before the runs:

  | Dataset | Family | Size |
  |---|---|---|
  | SEED-VIG | θ for EA, RA, z and EA-rest, plus EEG minus time on task (LOSO) | 5 |
  | CL-Drive | θ for EA, RA and z | 3 |
  | STEW | LOSO BA of EA, RA and z minus none, both framings | 6 |

  RQ2 is read by its CI rule and is not part of a Holm family.
- **Results seen.** All Cao, pBCI 2021 and SEED-VIG ladder results. No STEW or CL-Drive
  ladder run and no RQ2 run existed.
- **Affects.** Section 10 results only.

### 6. COG-BCI: the ECG channel is named "ECG1" (2026-10-13)

- **What was found.** The first preflight confirmed none of the 15 pBCI 2021 participants and
  fell back to the conservative rule. Diagnosis, from resting-state data only: the COG-BCI
  ECG channel is named "ECG1", but the adapter dropped only a channel named exactly "ECG".
  ECG1 was therefore kept as an EEG channel, both in the overlap matching (where its
  variance dominated the distances) and in the channel set the ladder would have used.
  Addendum B states that ECG is dropped.
- **What changed.** A helper, `cogbci_eeg` in `exp14_ladder.py`, drops Cz and any channel
  whose name begins with "ECG". Both `_cogbci_channels` and the preflight use it. The
  matching rule itself, mutual nearest neighbour on log-variance, is unchanged.
- **Results seen.** No COG-BCI label had been read and no COG-BCI model had been fitted. The
  first preflight output was not committed and is superseded by the re-run.
- **Affects.** The COG-BCI channel set and the overlap identification. Nothing else.

### 7. Reproducibility tooling: pBCI 2021 extraction scripted; deterministic figures (2026-10-13)

- **What changed.**
  - The pBCI 2021 analysis reads files unpacked from the release zips. That unpacking had
    been done with an ad hoc command, so no committed code performed it.
    `src/fetch_public_data.py extract-pbci` now does it, with the same member selection:
    sessions 1–2, the MATB condition files and the preprocessed resting state.
  - `reproduce.sh` sets `SOURCE_DATE_EPOCH=0`, so figure PDFs carry no creation timestamp and
    regenerate bit for bit. The committed figures were regenerated this way; their content is
    unchanged.
  - `src/results_io.py` gains a `compare` command.
- **Results seen.** All results reported so far.
- **Affects.** No result. Tooling only.

### 8. Post hoc checks requested by the internal adversarial review (2026-10-13)

- **What changed.** A new script, `experiments/exp22_review_checks.py`, writes
  `results/review_checks.json`. It adds four exploratory checks, each answering a review point:
  - EA's pooled effect and LOSO effect, each with its own paired subject-bootstrap interval,
    on every dataset. The review noted that theta tests only their difference, so the paper's
    statement that pooled BA "rose" had no interval of its own.
  - The S3 block-minus-LOSO difference under EA, scored on far-from-training block epochs
    only. The paper reported this control for the unaligned decoder only.
  - An ocular and muscle sensitivity check of theta for EA on Cao, with two variants. One drops
    the delta and gamma features. The other drops the features of the frontopolar,
    lateral-frontal and temporal channels: FP1, FP2, F7, F8, FT7, FT8, T3, T4, T5, T6, TP7, TP8.
    The features are dropped after alignment, so the whitening still mixes all channels.
  - The numerical rank of each pBCI 2021 alignment unit.
- **Results seen.** All results reported so far. None of these checks had been run.
- **Affects.** No preregistered estimate, decision row or claim. Every output is labelled post
  hoc and exploratory, and the paper reports it as such.

### 9. Post hoc checks requested by the second internal review round (2026-10-13)

- **What changed.** A new script, `experiments/exp23_review_checks_round2.py`, writes
  `results/review_checks_round2.json`. It adds two exploratory checks.
  - **Cao.** It finds the epochs whose 3-s window contains a steering-response onset. It
    reports their fraction per class, then re-estimates theta for EA and S6 with those epochs
    removed from training and scoring. The review noted that drowsy trials follow long
    reaction times, so a preceding response may fall in the window more often for them.
  - **COG-BCI.** It reads each session's MATB run order from the release's `notebook.mat`.
    It counts how often a participant's order repeats across sessions, then re-estimates C4
    and C5 on the participants whose order never repeats. A repeated order would let the
    held-out-session rung learn a participant's drift-to-label mapping.
- **Results seen.** All results reported so far, including Deviation 8. Before this entry,
  the run orders had been tabulated once from `notebook.mat` (11 of 87 session pairs
  identical; 11 participants with a repeat). No model or estimate had been computed for
  either check.
- **Affects.** No preregistered estimate, decision row or claim.
- **Amendment (2026-10-13, after the first run).** The first run flagged only response onsets
  (event 253) inside the window. It found none, because the next deviation always follows a
  response onset by more than 3 s (minimum 4.63 s on the first recording checked). The
  steering movement lasts until the response offset (event 254), and the offset falls as
  little as 0.2 s before the next onset. The check now flags any epoch whose window overlaps
  the interval from a response onset to its offset. The first run's output (no epochs
  flagged; theta and S6 therefore unchanged) is superseded and was not committed.

### 10. Causal-filter check on Cao requested by the third internal review round (2026-10-13)

- **What changed.** A new script, `experiments/exp24_causal_filter_cao.py`, writes
  `results/review_checks_causal_filter.json`.
  - The frozen pipeline's zero-phase FIR band-pass reaches about 1.65 s either side of a
    sample, so activity after deviation onset leaks backwards into the 3-s pre-onset window.
    That activity includes the steering response, which comes sooner on alert trials.
  - The script rebuilds the Cao features with the same 1–45 Hz band-pass applied as a
    minimum-phase (causal) filter, for method none and for EA only. It then re-estimates θ_EA
    (pooled, five seeds; LOSO) and S6 on otherwise identical epochs.
- **Results seen.** All results reported so far, including Deviations 8 and 9. No
  causal-filter feature or estimate had been computed.
- **Affects.** No preregistered estimate, decision row or claim.

### 11. Reference-robustness checks requested by the fifth internal review round (2026-10-15)

- **What changed.** A new script, `experiments/exp25_robust_reference.py`, writes
  `results/review_checks_robust_reference.json`.
  - **Cao.** The review noted that the EA reference is one covariance over the concatenated
    samples of a recording, with no artefact rejection, so a few high-variance epochs could
    dominate it.
    - For each recording, the script reports the share of the reference's trace contributed by
      the top 5% of epochs.
    - It then refits the reference without epochs whose log total variance exceeds the
      recording's median by more than 3 scaled MADs. The rejected epochs are excluded from the
      reference only, not from training or scoring.
    - It re-estimates θ for EA (pooled, five seeds; LOSO) on otherwise identical epochs.
  - **pBCI 2021.** The per-unit Ledoit-Wolf shrinkage intensity and the condition number of the
    reference actually used.
- **Results seen.** All results reported so far, including Deviations 8 to 10. No robust
  reference, concentration or shrinkage value had been computed.
- **Affects.** No preregistered estimate, decision row or claim.

### 12. Reference-composition checks requested by the sixth internal review round (2026-10-15)

- **What changed.** A new script, `experiments/exp26_reference_composition.py`, writes
  `results/review_checks_reference_composition.json`.
  - **Cao.** Two reviewers noted that the high-variance epochs Deviation 11 excluded from the
    reference may be mostly drowsy. If so, the refit also changed each reference's class mix.
    The script reports:
    - the class make-up of the excluded epochs against all analysed epochs, overall and per
      recording;
    - the paired per-subject difference between theta with the robust reference and theta with
      the primary reference, refitted in the same run, with a subject-bootstrap interval.
  - **COG-BCI.** Cz was not recorded for participants 1–9, possibly because it was their online
    reference. The script reports EA's LOSO and pooled effects separately for participants 1–9
    and 10–29, from the existing per-subject results.
- **Results seen.** All results reported so far, including Deviation 11. The class make-up of
  the excluded epochs and the per-group COG-BCI effects had not been computed.
- **Affects.** No preregistered estimate, decision row or claim.

### 13. Class-balanced reference check on Cao requested by external pre-submission review (2026-10-24)

- **What changed.** A new script, `experiments/exp27_balanced_reference.py`, writes
  `results/review_checks_balanced_reference.json`.
  - Two pre-submission reviews asked for one experiment that discriminates between candidate
    explanations of the widening, naming a class-balanced reference.
  - For each included Cao recording with both classes among its analysed epochs, the script
    fits the EA reference on a class-balanced subsample: all epochs of the minority class and
    an equal number drawn at random from the majority class.
  - Because a smaller reference is also a noisier one, which alone could widen the gap, it
    also fits a size-matched control reference: the same number of epochs drawn at random
    from the recording regardless of class.
  - Recordings with only one class keep the primary reference in both arms; their number is
    reported.
  - Every epoch is whitened with each reference and θ for EA is re-estimated (pooled, five
    seeds; LOSO) on otherwise identical epochs. Draws are repeated with five draw seeds and
    per-subject BA is averaged over draws.
  - Balancing uses the labels of every recording, including the test subject's, so the
    balanced reference is a diagnostic probe of the class-mix route, not a method that could
    be deployed.
- **Reading, fixed before the run.** The discriminating estimate is the paired per-subject
  difference θ(balanced) − θ(size-matched), with a subject-bootstrap 95% CI.
  - It supports the class-mix route as a main contributor if that CI lies wholly above zero
    and θ(balanced)'s CI either includes zero or lies wholly above −0.04.
  - It does not support it as a main contributor if that CI includes zero and θ(balanced)'s CI
    lies wholly below zero.
  - Any other pattern is inconclusive.
  - The reading is descriptive and carries no multiplicity control.
- **Results seen.** All results reported so far, including Deviations 8 to 12. No balanced or
  size-matched reference had been computed.
- **Affects.** No preregistered estimate, decision row or claim.

### 14. Wording edits to PREREG.md (2026-10-26)

- **What changed.** Two passages of `PREREG.md` were reworded. No hypothesis, analysis,
  criterion, decision rule or result changed.
  - The declared exception to the fitting rule now cites the project plan by its current file
    name, `docs/project_plan.md`.
  - The sign-off line no longer carries a parenthetical note on how the sign-off was recorded.
- **Results seen.** All results reported so far, including Deviation 13.
- **Affects.** No preregistered estimate, decision row or claim. The signed-off text is
  unchanged in the original history at commit `6455147`.

### 15. Simulation of the operating characteristics of the inference (2026-11-04)

- **What changed.** A new script, `experiments/exp28_simulation.py`, writes
  `results/simulation_operating_characteristics.json`. It touches no EEG data.
  - **Generators.** A plasmode generator draws subjects with replacement from the observed
    per-subject four-cell vectors of the primary dataset (pooled and LOSO, without and with EA),
    after shifting each vector along the interaction contrast so that the mean contrast equals a
    chosen true value. Three parametric generators draw the contrasts directly: normal, t with
    3 degrees of freedom, and centred lognormal, each scaled to the observed standard deviation
    of the primary contrasts.
  - **Sample sizes.** n = 14, 15, 17 and 29, the sizes of the datasets analysed.
  - **Quantities.** For 2,000 replications per condition, with 10,000 bootstrap resamples and
    10,000 sign flips per replication as in the study: coverage of the 95% percentile
    bootstrap interval and of the paired t interval; coverage of the random-intercept
    mixed-model Wald interval (plasmode only, from the closed form of Proposition 3); the
    rejection rate of the sign-flip test at the 5% level when the true contrast is zero; and the
    distribution of decision rows when the true contrast is 0, 0.04, or the observed value.
- **Reading.** Descriptive. The operating characteristics are reported as found.
- **Results seen.** All results reported so far, including Deviation 14.
- **Affects.** No preregistered estimate, decision row or claim.

### 16. Further decoders and two mechanism checks on the primary dataset (2026-11-04)

- **What changed.** A new script, `experiments/exp29_decoders_mechanisms.py`, writes
  `results/decoders_mechanisms_cao.json`.
  - **Decoders.** Two decoders besides the primary gradient-boosted tree, each without and
    with EA (the primary reference), under the pooled protocol (five seeds) and LOSO:
    - logistic regression (scikit-learn defaults, L2, C = 1, at most 1,000 iterations) on the
      standardised log band-power features, the scaler fitted within each training fold;
    - tangent-space logistic regression: per-epoch Ledoit-Wolf covariances (pyRiemann
      defaults), projected to the tangent space at the Riemannian mean of each training fold,
      then the same logistic regression.
  - **Mechanism checks** with the primary decoder and features:
    - per-band EA: the signal is band-passed into each of the five feature bands, a separate EA
      reference is fitted per band, and each band's power is computed from its own whitened
      signal;
    - eigenvalue-floored EA: the eigenvalues of the primary reference are raised to at least
      10% of their mean before the inverse square root is taken.
- **Reading, fixed before the run.**
  - A decoder replicates the widening if its 95% interval for theta lies wholly below zero; it
    does not if the interval includes zero; it reverses it if the interval lies wholly above
    zero.
  - A mechanism check compares theta for the variant with theta for primary EA, refitted in
    the same run, as a paired per-subject difference. It supports that mechanism as a main
    contributor if the interval for the difference lies wholly above zero and the variant's
    interval either includes zero or lies wholly above -0.04. It does not support it if the
    interval for the difference includes zero and the variant's interval lies wholly below
    zero. Any other pattern is inconclusive.
  - All readings are descriptive and carry no multiplicity control.
- **Results seen.** All results reported so far, including Deviation 14. No result of these
  decoders or variants had been computed.
- **Affects.** No preregistered estimate, decision row or claim.

### 17. Finite-sample coverage of the random-intercept interval and its plug-in across datasets (2026-11-05)

- **What changed.** A new script, `experiments/exp31_coverage_theory.py`, writes
  `results/coverage_theory.json` and a figure for the Mathematics version. It fits no model.
  - **Theory.** Under multivariate normality of the per-subject four-cell vectors, the
    coverage of the random-intercept Wald interval for the interaction is computed exactly from
    the eigenvalues of the 3 x 3 covariance of the protocol, method and interaction contrasts
    (Imhof's method), for critical values z and t with 3(n - 1) degrees of freedom. A test,
    `tests/test_coverage_formula.py`, checks the formula against Monte Carlo draws.
  - **Plug-in.** For every dataset and method with all four cells (pooled and LOSO, without and
    with the method) in `results/ladder_*_per_subject.csv`, the sample covariance of the three
    contrasts gives the ratio r and the predicted coverage at that dataset's n. COG-BCI is
    taken as set (a), as preregistered for the replication. On STEW and CL-Drive, which have no
    rest recording, the EA-rest rows are identical to EA and are left out (found on the first
    run, 2026-11-05).
- **Reading.** Descriptive. Every dataset and method is reported, whichever side of r = 1 it
  falls on.
- **Results seen.** All results reported so far, including Deviations 15 and 16; the plug-in
  ratio had been computed only for the primary dataset.
- **Affects.** No preregistered estimate, decision row or claim.

### 18. EEGNet on the primary dataset, without and with EA (2026-11-07)

- **What changed.** A new script, `experiments/exp32_eegnet_cao.py`, writes
  `results/eegnet_cao.json`. It adds a convolutional decoder to the decoder checks of
  Deviation 16, because a reviewer of a deep-learning-oriented venue is expected to ask for one.
  - **Input.** The primary dataset's labelled epochs exactly as in the primary pipeline (same
    trials, labels, 3-s windows, 1 to 45 Hz zero-phase band-pass), without and with EA (the
    primary per-recording reference, applied at the original rate), then resampled to 128 Hz
    with a polyphase filter (scipy.signal.resample_poly). Channels are standardised with
    statistics from each fold's training portion only.
  - **Model and training.** braindecode EEGNet with its default architecture, and the training
    settings of `src/eegnet_train.py` unchanged (Adam, learning rate 1e-3, batch 64, at most
    150 epochs, early stopping with patience 20 on validation loss). Nothing is tuned.
  - **Protocols.** The primary pooled splits (`src/ladder.py`, five seeds) and LOSO splits.
    Early-stopping data come from the training portion only: a random 20% of training epochs
    in the pooled arm and four training subjects in the LOSO arm, as in Experiment 4. Network
    initialisation follows the split seed; LOSO uses seed 0.
  - **Scoring.** Per-subject balanced accuracy on scored epochs, averaged over seeds, and theta
    with the same bootstrap and sign-flip procedures as the primary analysis.
- **Reading, fixed before the run.**
  - If the 95% interval for EEGNet's LOSO balanced accuracy without alignment includes .5, the
    decoder is read as uninformative about theta, and theta is reported descriptively only.
  - Otherwise EEGNet replicates the widening if its 95% interval for theta lies wholly below
    zero, does not replicate it if the interval includes zero, and reverses it if the interval
    lies wholly above zero.
  - The result is reported in the manuscript whatever it is, alongside the logistic and
    tangent-space decoders, and carries no multiplicity control.
- **Results seen.** All results reported so far, including Deviations 15 to 17. No EEGNet
  model had been trained on this dataset.
- **Affects.** No preregistered estimate, decision row or claim.
- **Outcome, 2026-11-07.** Informative: LOSO balanced accuracy without alignment exceeded chance by
  +0.217 [+0.172, +0.264]. Theta = −0.021 [−0.073, +0.038], permutation p = .48: does not
  replicate the widening. LOSO effect −0.024 [−0.075, +0.034], pooled effect −0.002
  [−0.014, +0.010]; mean balanced accuracy .848 / .845 pooled and .717 / .693 LOSO, without / with
  EA. Median stopping epoch 71 (range 23 to 150). A first run was interrupted when the session
  that launched it ended; it was restarted unchanged, and its nine completed pooled results were
  reproduced exactly. No other configuration was run.

### 19. EA with a reference updated online, on the primary dataset (2026-11-24)

- **What changed.** A new script, `experiments/exp33_online_ea.py`, writes
  `results/online_ea_cao.json`. The primary EA reference is transductive: one covariance over
  all of a recording's analysed epochs, including epochs that come after the one being
  classified. A deployed system can use only the epochs seen so far. This check asks whether
  the widening survives a reference that respects that constraint, a limitation the manuscript
  names.
  - **Reference.** For the k-th analysed epoch of a recording, in time order, the reference is
    the Ledoit-Wolf covariance of the concatenated samples of epochs 1 to k, the same estimator
    as the primary reference, so the last epoch of each recording gets exactly the primary
    reference. Every recording, training and test alike, is aligned this way, so preprocessing
    stays identical across subjects and protocols. Scoring starts after the first 300 s, so the
    reference behind every scored epoch already includes the baseline period's epochs.
  - **Everything else** (epochs, band-power features, gradient-boosted trees, pooled splits
    with five seeds, LOSO, scoring) is the primary pipeline, unchanged.
- **Reading, fixed before the run.**
  - theta for online EA: the widening survives an online reference if its 95% interval lies
    wholly below zero, is not established under it if the interval includes zero, and reverses
    if the interval lies wholly above zero.
  - The per-subject difference between theta for online EA and theta for the primary EA is
    reported with its interval, descriptively.
  - The result is reported in the manuscript whatever it is and carries no multiplicity
    control.
- **Results seen.** All results reported so far, including Deviation 18. No online reference
  had been computed.
- **Affects.** No preregistered estimate, decision row or claim.
- **Outcome, 2026-11-24.** The online reference keeps the widening: theta = −0.078 [−0.094, −0.061],
  permutation p < .001, through a LOSO change of −0.077 [−0.106, −0.052] against a pooled change
  of +0.000 [−0.033, +0.030]. Difference from the primary EA estimate, refitted in the same run,
  +0.012 [−0.012, +0.038]. Mean balanced accuracy with the online reference .856 pooled and
  .688 LOSO.

### 20. A small library for the contrast and its diagnostics (2026-11-24)

- **What changed.** `src/interaction.py` collects, in one file that depends only on NumPy and
  SciPy, the computations a reader needs to apply the analysis to their own per-subject scores:
  theta with its two components and intervals, rho, the exact coverage of the random-intercept
  interval, and the exact power of the paired and random-intercept tests. The Imhof routine
  moved there from `experiments/exp31_coverage_theory.py`, which now imports it; exp31's outputs
  are byte-identical to the manifest. `tests/test_interaction_tool.py` checks that the library
  reproduces the primary analysis exactly and that its power formulas agree with Monte Carlo.
- **Affects.** No estimate, decision row or claim; no result changes.

### 21. Sample sizes for detecting theta, by analysis (2026-11-24)

- **What changed.** A new script, `experiments/exp35_sample_size.py`, writes
  `results/sample_size.json` and a figure. It fits no model. For a two-sided test at level .05
  and power .8 it computes the smallest number of subjects for the paired t test and for the
  random-intercept Wald test, both exactly under normality (`src/interaction.py`).
  - **Curves.** Against the standardised effect |theta| / sigma_theta from 0.3 to 1.5, for the
    paired test and for the random-intercept test at rho = 1, at the median rho of the plug-in
    pairs of Deviation 17, and at the primary dataset's rho, with a diagonal contrast covariance.
  - **Plug-in.** For every dataset-method pair of Deviation 17, its observed contrast covariance
    and three absolute effects, |theta| = 0.03, 0.05 and 0.09 (the primary estimate, rounded).
- **Reading.** Descriptive. The numbers hold under normality and for covariances equal to the
  observed ones; they are planning figures, not properties of the data. Every pair is reported.
- **Results seen.** All results reported so far.
- **Affects.** No preregistered estimate, decision row or claim.

### 22. EEGNet with hyperparameters chosen inside each training fold (2026-11-24)

- **What changed.** A new script, `experiments/exp34_eegnet_tuned.py`, writes
  `results/eegnet_tuned_cao.json`. It answers the limitation that the EEGNet of Deviation 18 was
  run in one untuned configuration.
  - **Grid.** Learning rate 1e-3 or 3e-4, dropout 0.25 or 0.5, and F1 = 8 or 16 temporal
    filters (D = 2, F2 = 2 F1): eight configurations. `src/eegnet_train.py` gained optional
    arguments for these; its defaults, and so Deviation 18's run, are unchanged.
  - **Selection.** In every outer fold each configuration is trained with early stopping on the
    fold's fitting portion, and the one with the highest balanced accuracy on the fold's
    validation portion (a random 20% of training epochs when pooled, four training subjects
    under LOSO, as in Deviation 18) predicts the test epochs. The choice never sees the test
    epochs or the test subject, and never sees theta.
  - **Everything else** (epochs, EA, resampling, normalisation, splits, seeds, scoring) is as in
    Deviation 18.
- **Feasibility check, before any theta was computed.** All eight configurations were trained
  on one LOSO fold without alignment; every one converged (validation loss fell, early stopping
  triggered between epochs 23 and 36), and the eight took about 6 minutes together, so the run
  was estimated at about 16 hours. The author decided to proceed.
- **Reading, fixed before the run.** As in Deviation 18: uninformative if the interval for LOSO
  balanced accuracy without alignment includes .5; otherwise replicates, does not replicate or
  reverses the widening according to where the interval for theta lies. Reported in the
  manuscript whatever it is, without multiplicity control.
- **Results seen.** All results reported so far, including Deviation 18. No tuned EEGNet had been
  trained beyond the feasibility fold, whose test predictions were not computed.
- **Affects.** No preregistered estimate, decision row or claim.

### 23. The contrast outside EEG: per-subject standardisation on three wearable datasets (2026-11-24)

- **What changed.** A new script, `experiments/exp36_wearables.py`, writes
  `results/wearables_feasibility.json` and, for datasets that pass the feasibility gate below,
  `results/wearables_theta.json`. It asks whether the quantities of the paper behave outside
  EEG, for a method meant to help a model generalise to new people.
  - **Datasets**, all public, all three attempted:
    - UCI HAR (smartphone inertial signals, 6 activities, 30 subjects): the 561 features
      supplied with the release, train and test parts merged.
    - WISDM 2019 (18 activities, 51 subjects): the features supplied with the release for 10-s
      windows of the watch accelerometer.
    - WESAD (15 subjects): chest-worn sensors (ECG, EDA, EMG, respiration, temperature,
      three-axis acceleration) at 700 Hz, stress against baseline and amusement as in the
      release paper's binary task. 60-s windows with a 30-s step that lie wholly inside one
      condition; per channel, and for the acceleration magnitude, the mean, standard deviation,
      minimum, maximum and the 10th, 50th and 90th percentiles. The release's pickled files are
      read with an unpickler restricted to NumPy types.
  - **Method.** Per-subject standardisation of every feature with that subject's own mean and
    standard deviation over all of the subject's windows (the paper's z method), against no
    standardisation.
  - **Decoder, tuned without reference to theta.** Candidate models are histogram gradient
    boosting (learning rate 0.05 or 0.2, 15 or 31 leaves, 200 iterations) and standardised
    logistic regression (C = 0.1, 1 or 10). In every outer fold the candidate with the highest
    mean balanced accuracy in a three-fold inner cross-validation of the training part is
    refitted on the whole training part. The inner folds mirror the outer protocol: random
    stratified folds of training windows when pooled, folds of training subjects under LOSO.
    Selection never sees the test windows, the test subject or theta.
  - **Divergence guard, added 2026-11-26 after the gate and before any theta.** In one pooled
    WISDM fold (seed 4, fold 4) the chosen gradient boosting model (learning rate 0.2) diverged
    on the full refit, scoring .329 against about .87 in the other folds, although it had done
    well in the inner folds. A refit whose balanced accuracy on its own training data falls more
    than 0.1 below its inner score is now treated as diverged and the next-best candidate is
    refitted. The check uses training data only. The WISDM gate arm was rerun with the guard so
    that both arms share one pipeline; UCI HAR and WESAD failed the gate on the ceiling
    criterion, which the guard cannot change, and were not rerun.
  - **Protocols and scoring.** Pooled five-fold stratified cross-validation with five seeds,
    and LOSO; per-subject balanced accuracy, averaged over seeds; theta, its two components and
    rho with the paper's bootstrap and sign-flip procedures.
- **Feasibility gate, applied to each dataset before theta is computed.** A dataset goes forward
  only if (i) at least 15 subjects have every class, (ii) the 95% interval for LOSO balanced
  accuracy without standardisation lies above chance (one over the number of classes), and
  (iii) mean pooled balanced accuracy without standardisation is below .95, the ceiling rule
  of Addendum B, because at the ceiling a pooled effect cannot be positive. Only the
  without-standardisation arm is run for the gate.
- **Reading, fixed before the run.** For each dataset that passes, theta is reported with both
  components, its interval, rho and the exact coverage of the random-intercept interval,
  whatever they show, without multiplicity control. A dataset that fails the gate is named in
  the manuscript with the criterion it failed, and no theta is computed for it.
- **Results seen.** All results reported so far. None of the three datasets had been analysed.
- **Affects.** No preregistered estimate, decision row or claim.
- **Outcome, 2026-11-26.** WESAD and UCI HAR failed the gate on the ceiling criterion (pooled
  mean balanced accuracy .992 and .994; LOSO .846 and .956), so no theta was computed for them.
  WISDM passed (45 subjects with every class; pooled .870, LOSO .704 against chance .056, with
  the divergence guard). On WISDM per-subject standardisation widened the gap: theta -0.028
  [-0.040, -0.015], permutation p .0001, 76% of subjects below zero. The pooled effect was
  +0.040 [+0.034, +0.045] and the subject-disjoint effect +0.012 [-0.002, +0.025]: the method
  raised pooled accuracy more than accuracy on new subjects. rho was 24.8, on the conservative
  side; the random-intercept standard error was 4.1 times the paired one and the exact coverage
  of its nominal 95% interval was 1.000.

### 24. Regularised Euclidean alignment on the primary dataset (2026-11-26)

Post hoc and exploratory, `experiments/exp37_regularised_ea.py`. The question was whether a
variant of EA keeps the pooled gain without the subject-disjoint loss. The variants and the
criterion were written into the script before any was scored: shrinkage of the reference
towards a scaled identity at a = 0.25, 0.5, 0.75 and 1, and unaligned and EA band power side
by side. A variant would count as not harming new subjects if its LOSO change against no
alignment had a non-negative mean and a 95% interval whose lower end lay above -delta.

Outcome, 2026-11-26. No variant met the criterion. Side-by-side features came closest, with a
LOSO change of -0.000 [-0.028, +0.028] against a pooled gain of +0.035 [+0.021, +0.051], so
the gap still widened (theta -0.035 [-0.060, -0.012]). Shrinkage at a = 0.25 to 0.75 reduced
the subject-disjoint loss to between -0.008 and -0.017 with intervals that include zero, but
it never raised LOSO accuracy, and every variant's gain was pooled only. Rescaling each
recording by its overall power alone (a = 1) cost -0.037 [-0.065, -0.008] under LOSO with no
pooled gain, about half of EA's loss, which points to the removal of each recording's power
level as one contributor. Since no variant helped new subjects, the planned replication on
motor-imagery data was not run and nothing here is reported in the paper.

### 25. BBBD earable analyses and what the paper claims from them (2026-12-03)

The BBBD analyses fall outside the original preregistration. Their analysis plan was fixed in stages:
- exp39's plan was fixed after the Experiment 2 pilot, and before Experiments 3 to 5 were loaded.
- exp40's primary derivation, the single-ear pairs, was fixed before that run.
- exp41's analyses were specified before that run.

The two-ear derivation was a secondary derivation in exp40. It became the derivation behind the paper's attention claim for one reason. With the single-ear pairs, the drop in ISC under distraction could not be told apart from the drop caused by watching a video again (exp41, Mann–Whitney p = 0.38). With the two-ear derivation it could. The paper states this limitation in its discussion. The quiz association holds for both derivations and was the pre-specified primary test.

Madsen & Parra (2025, iScience) already reported, on the same data with a 64-channel CorrCA montage, that ISC predicts quiz scores and is reduced by distraction. The paper presents those findings as prior work. Its own claims are three: the result holds for ear-level bipolar derivations, ISC beats trained decoders when tested on new students, and the practical requirements are small.

### 26. Full-cap CorrCA benchmark, EEGNet, Holm correction and time course for the BBBD paper (2026-12-03)

Added after reviewing what a referee would ask of the BBBD paper, and specified before each was
run. exp43 fits 64-channel CorrCA (average reference, within-student covariance shrunk with gamma
0.5, first three components summed) leave-one-student-out within each experiment, so the
benchmark is tested on new students as the ear-level ISC is. Gamma and the number of components
were fixed in the script before it ran and were not tuned. exp44 trains EEGNet with the
project's fixed defaults on the two-ear derivation under the same two splits as the boosted
trees. Holm's correction runs over the nine tests the paper reports.

The benchmark changed one claim. Earlier drafts said the two-ear quiz association matched "the
full cap"; that held against the 64-channel average of single-channel ISC (rho .21) but not
against CorrCA (rho .30). The paper now says the two-ear derivation retains most of the
full-cap method's association and accuracy, and reports both 64-channel figures.

### 27. Reference group, EOG ablation and dependence-aware inference for the BBBD paper (2026-12-04)

Prompted by an external review. The earlier attention analyses (exp40 to exp43) computed each
recording's ISC against co-viewers in the same condition, which uses the label of the recording
being classified. exp45 replaces this for every attention claim with a reference built only from
other participants' first, attentive viewing of the video, so attentive and distracted recordings
are compared with the same reference; exp46 applies it to the single-ear, 64-channel average and
CorrCA rows. The quiz analysis is unchanged, since every viewing before a quiz was attentive.

The headline changed. Two-ear new-viewer accuracy is .72 [.68, .77] with the attentive reference,
against .79 with the condition-specific one, which the paper now reports only as a label-using
comparison. An unlabelled reference (all other recordings, either condition) gave .69. CorrCA fell
from .84 to .78, so the two-ear share of its above-chance accuracy is 81%. The repetition ratio is
1.9 (cluster bootstrap 1.2 to 3.4), Mann-Whitney p .009. Without EOG regression the two-ear results
hold (.70, rho .22, ratio 2.2). The 64-channel average is now computed with an average reference
for both attention and quiz (rho .27), replacing the as-recorded figure (.21) used before.

Dependence: a cluster bootstrap that resamples participants within experiment and rebuilds every
reference (1000 resamples), and permutation tests with references rebuilt under relabelling (1000)
or quiz scores permuted within experiment (10000). All intervals exclude no effect.

### 28. References rebuilt inside each cross-validation fold for the BBBD paper (2026-12-05)

A third review pointed out that in exp45 and exp46 each recording's ISC was computed once,
against a reference excluding only its own participant, and then split into
leave-one-participant-out folds. A training participant's reference therefore contained the
held-out participant's attentive viewing. exp47 rebuilds every reference inside each fold from the
training participants alone; the held-out recording's reference leaves out one random training
participant so that test and training references have the same size. Every balanced accuracy in
the paper now comes from exp47. ISC is computed exactly from Gram matrices, which made it possible
to rerun the complete pipeline in a cluster bootstrap of 5000 resamples and in 10000 label
permutations (previously 1000 each, and the permutation covered only the attention difference).

The change made no material difference: two-ear .73 [.68, .78] against .72 computed once;
unlabelled .68, no EOG .69, one ear .62, 64-channel average .69, CorrCA .77, condition-specific
.79. Permutation p for both accuracy and difference is 1e-4, the minimum attainable; the null
accuracy is centred on .50 with 95th percentile .56. The two-ear share of CorrCA's above-chance
accuracy is 85%. Quiz heterogeneity across experiments (Cochran's Q on Fisher z) is not
significant, Q 3.3, p .34.

### 29. Omitted reference participant averaged over draws; terminology and counts (2026-12-05)

A fourth review asked whether the random omission that equalises test and training reference
sizes (exp47) affects the result. exp48 varies it. Over 100 seeded per-recording draws the
two-ear mean accuracy has SD .005 (range .71 to .74). The single draw used so far, seed 0, gave
.727, near the top of that range. To avoid reporting one favourable draw, the paper's two-ear and
CorrCA accuracies are now each participant's accuracy averaged over draws 0 to 99: two-ear .72
[.67, .77], CorrCA .77 [.72, .82], retention 82%. Leaving out each same-experiment training
participant in turn, in every video, gives a mean of .72. For 35% of participants no omission
changes their accuracy; the least and most favourable omissions average .68 and .76. With no
omission (test reference one larger) the accuracy is .725. The other configurations keep the
single seed-0 draw, and the cluster bootstrap and permutation test use one draw per replicate.

The text now separates the ISC computation, which involves no training, from the one
population-level threshold fitted on other participants, and states that there is no training or
calibration on the new viewer. The abstract gives 147 participants with EEG, 146 with quiz records.
The methods of the supporting SEED-VIG and STEW analyses are described in full. STEW's pooled 1.00
is explained: each class is one continuous recording per participant, so a pooled split shares
recordings between training and test.

### 30. SEED-VIG ear channels under the main pipeline (2026-12-05)

The BBBD paper compared SEED-VIG's six ear-adjacent channels (from exp03, earlier pipeline without
band-pass filtering or the 300-s exclusion) with the 17-channel result of the main pipeline
(exp14). exp49 repeats the subsets on the exp14 features, so every condition is processed
identically; its 17-channel result reproduces exp14 exactly (.6548). LOSO: 17 channels .65
[.60, .71], six ear channels .67 [.62, .72], four .65, T7 and T8 .64; six minus 17 is .012
[-.016, .034]. The paper now quotes these.

### 31. Paired comparison of ISC with the trained decoders (2026-12-05)

The BBBD paper compared ISC with boosted trees and EEGNet only through their separate intervals.
exp41 and exp44 now also save each participant's balanced accuracy, and exp42 tests the
per-participant difference from the draw-averaged two-ear ISC with a Wilcoxon signed-rank test and
a bootstrap interval; both tests join the Holm family, which grows from nine to eleven. Rerunning
exp41 reproduced every earlier figure exactly. EEGNet on the GPU is not bit-reproducible: its LOSO
mean moved from .528 to .525 and its median stopping epoch from 45 to 44, while the pooled result
was unchanged; the paper uses the new run, and every figure it prints is the same to two decimals.
ISC minus boosted trees .14 [.09, .20], p = 4e-5; ISC minus EEGNet .20 [.14, .26], p = 4e-7; the
largest Holm-corrected p remains .019.

### 32. External ear-EEG datasets, controls and tuned decoders (2026-12-28)

exp50 to exp56 follow docs/bbbd_upgrade_plan.md, written before any of their results. One change was
made before computation: the eye comparison uses gaze position instead of EOG, whose electrode numbering
differs between participants. The channel order of the live-lecture data is not stated by its authors
and was inferred from channel similarity against electrode distance (-.91 for the order used, -.73 for
the alternative) before any ISC was computed. The Riemannian classifier was rerun after two memory
failures that produced no result, with the features rotated into the row space of the training data,
which leaves an L2-penalised fit unchanged.

Consequences for the text. Repeated viewing alone moves the classifier (52% of second against 31% of
first attentive viewings called distracted), so the heading that called the effect attention and not
repetition was changed and the order confound is stated. A tuned Riemannian decoder on 64 channels
reaches .71 on new viewers, so the statement that trained decoders do not generalise was withdrawn.
Gaze ISC is more accurate than two-ear ISC and gains nothing from it. After Holm correction over the
three primary tests, in-ear matching and the around-ear attended side both have p = .052.

### 33. Follow-up analyses after the first external results (2026-12-28)

exp57 to exp59 follow Section 6 of docs/bbbd_upgrade_plan.md, written after the results of entry 32
were known and prompted by them; the paper labels them follow-up. exp57 was run twice: the CorrCA
non-inferiority comparison was missing in the first run because exp48 had not saved CorrCA accuracy per
participant, and one draw was recomputed; the other results were identical. The order-matched
permutation used 1000 permutations. Holm over five tests: around-ear three blocks .004, non-inferiority
.007, order-matched .13, tuned against single feature .43, headband .82.

### 34. BBBD paper rewritten in plain language, with a supplement (2026-12-28)

The manuscript was shortened from 16 to 11 pages and written in simpler language. No result changed. Detailed
settings and robustness checks moved to paper/bbbd/supplement.tex. Four analyses without a significant
result (around-ear excerpt matching, mind wandering in live lectures, the consumer headband, the tuned
ear-level classifier) are reported there and named in the main text. check_numbers_bbbd.py now also
checks the supplement.

### 35. Source studies of ds004015, paired differences, and weaker claims in the BBBD paper (2026-12-28)

exp61 follows Section 7 of docs/bbbd_upgrade_plan.md, written after all earlier results were known and
labelled exploratory. A first run was stopped before it printed any around-ear result because it was slow, and the resampling was
rewritten in matrix form with the same design. References from the other source study only gave .70 (ten minutes) and .81 (thirty
minutes); from the own study only .60 and .71.

The BBBD paper no longer claims non-inferiority to 64-channel methods, because the margin was set after the interval had been seen. It
describes the main contrast as first attentive against second distracted viewing. The statement in entry 25, that the
two-ear derivation became the main attention signal after results had been seen, had been lost in the rewrite of entry 34 and is restored.

### 36. Choice of the ear signal inside cross-validation; references without beamforming (2026-12-28)

exp62 follows Section 8 of docs/bbbd_upgrade_plan.md, written before it was run and labelled exploratory. Both selection rules chose T7-T8 in 57 of
57 folds (accuracy .72). Distraction against repetition, corrected for a choice among three derivations: p = .020. Thirty minutes of around-ear EEG
without beamforming references: .78 (all), .77 (other study), .62 (own study, p = .10). The beamforming analysis was run twice: in the first run some
permutations left one side of a reference group empty and gave undefined correlations. Such blocks are now skipped; the accuracies were identical and
one p-value moved from .1012 to .1008.

### 37. Reading of the selection-adjusted test (2026-12-28)

The permutation test in exp62 shuffles participants between Experiments 2 and 3 and Experiment 5. Participants were not randomly assigned to these experiments, so
exchangeability is an assumption. The paper now says so, for this test and for the Mann-Whitney test in the main family, and treats both p-values as exploratory. No analysis changed.

### 38. Permutation test that repeats the choice of signal (2026-12-29)

exp63 follows Section 9 of docs/bbbd_upgrade_plan.md, written before it was run. p = 1/10001 for the nested accuracy of .72; the largest permuted accuracy was .64. The fast
implementation gives the same per-participant accuracies as exp47 once scikit-learn's solver is run to convergence. With its default tolerance the solver stops early: accuracy
of the planned one-ear signal differed by .0015 in the true labels for one fixed omission, and the other two signals did not differ. The published accuracies keep the default setting.

### 39. Cluster bootstrap of the nested accuracy (2026-12-29)

exp63 was extended following Section 10 of docs/bbbd_upgrade_plan.md, written before the run. Interval of the nested accuracy: .64 to .78 (participant level: .67 to .77). Two ears were chosen for
97% of test participants across resamples and for all of them in 87% of resamples. The weighted code equals fold_ba of exp47 on resampled data. All 10000 permutations were rerun with the
extended script and every permutation value was identical to the first run.

### 40. Full audit: notch filters, EEG only, shared videos, STEW baseline (2026-12-29)

exp64 follows Section 11 of docs/bbbd_upgrade_plan.md, written before it was run. The number of permutations in its nested tests was lowered from 10000 to 2000 before any of these results was seen, to save computing time.
The main pipeline did not change. Accuracy with four choices of notch filter: .720 to .721. EEG only, all 623 recordings: .69. Three videos shared between Experiment 5 and Experiments 2 and 3: order-matched accuracy .49, fall of ISC .043
against .032 (p = .44), difference with equal weight per video .024 (.006 to .042).
Errors corrected in the paper: chance for the three-class STEW result (.33, not .47); the statement that the videos of Experiment 5 differed; Experiment 5 described as repetition only, although quiz questions were shown and payment
promised before the second viewing; 1131 recordings counted although one is flat (1130). The accuracy without eye-movement correction is now averaged over 100 draws of the omitted reference viewer.

### 41. All ear signals, participants in two experiments, muscle activity (2026-12-30)

exp65 follows Section 12 of docs/bbbd_upgrade_plan.md, written before it was run. The main pipeline did not change. The larger fall of ISC under the counting task is now called exploratory in the paper and corrected for all five ear signals and the main family together (p = .025).
Training on the own experiment only gave .69 (.65 to .74) instead of .72. Added after this result: the same analyses without the L2 penalty of the threshold, .73 and .73. The default penalty stays in the main analysis.
The field `chance` of stew_partition_gap_summary.json was renamed `majority_class_prevalence`; no value changed.

### 42. Fit of the threshold; matched participants also removed from references (2026-12-30)

exp66 follows Section 13 of docs/bbbd_upgrade_plan.md, written before it was run. The main analysis keeps the default logistic regression (C = 1, scores not scaled, recordings weighted equally). Two-ear accuracy: .72 as in the paper, .73 with equal weight of participants and conditions, .73 with scaled scores;
own experiment only .69, .72 and .73. Two ears were chosen in every fold. ISC averaged over 64 channels rises from .69 to .73 with scaling, so its difference from two ears is not interpreted. Order-matched accuracy .58 to .59, lowest p .023, .069 after correction.
Error corrected: the option `drop` of exp47, used for the accuracy with plausible matches removed, left these participants in the references of the other training participants of their experiment. They are now removed there too; the accuracy changed by .00003 and is still .72.

### 43. Correction of the order-matched p value of entry 42 (2026-12-30)

The value .069 in entry 42 put the lowest of four p values in the place of the original one and ignored that it was the lowest of four. Holm over the four thresholds and the other four follow-up tests gives .138 to .164. The original test (.042, corrected .126) stays in the follow-up family.
Added to exp66 on request of the review, after its results were known: paired difference between two ears and the 64-channel average, .028 (-.009 to .068) with the default threshold and -.001 (-.040 to .039) with scaled scores.
