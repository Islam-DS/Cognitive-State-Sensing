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
