# Dataset audit

Date: 2026-09-08. Scripts used are under `src/audit_inventory.py`,
`src/audit_seed_vig.py`, `src/audit_seed_vig_full.py`, `src/audit_stew.py`,
`src/audit_cl_drive.py`, `src/audit_clare.py`. Each loads data with `scipy.io`,
`numpy` and `pandas` only; no MNE, no preprocessing, no models.

## 0. Note on paths, contradicting docs/project_plan.md section 6

The data does not live at `data/seed_vig/`, `data/stew/`, `data/cl_drive/` as
docs/project_plan.md section 6 describes. On this machine it lives at:

- `Datasets/SEED-VIG/` (not `data/seed_vig/`)
- `Datasets/STEW Dataset/STEW Dataset/` (double-nested; not `data/stew/`)
- `Datasets/CL-DRIVE/` (not `data/cl_drive/`)
- `Datasets/CLARE/`

docs/project_plan.md also states SEED-VIG is "roughly 220 MB" and "almost certainly a
preprocessed or reduced subset", CL-Drive is "still downloading", and CLARE
"is not available yet". None of that matches what is on disk:

- SEED-VIG is 2.6 GB and contains full raw time-series recordings, not a
  reduced subset (section 2 below).
- CL-Drive is fully present, 8.7 GB, with EEG, ECG, EDA, Gaze and Labels for
  21 participants.
- CLARE is present, 6.3 GB, but incomplete relative to its own README (20 of
  24 participants have any data; see section 6).

This is reported as fact, not as a criticism of docs/project_plan.md: the document was
presumably written before this copy of the data was placed on disk, or before
CL-Drive/CLARE finished downloading. Everything below describes what is
actually in the files.

## 1. Inventory

| Dataset | Files | Total size | Formats |
|---|---|---|---|
| SEED-VIG | 69 | 2.6 GB | `.mat`, all under `DE/`, `Raw_Data/`, `perclos_labels/` (23 each) |
| STEW | 97 | 397.3 MB | 96 `sub##_{lo,hi}.txt` + 1 `ratings.txt` |
| CL-Drive | 1465 | 8.7 GB | 1463 `.csv` + `README.txt` + `MANIFEST.TXT` |
| CLARE | 511 | 6.3 GB | 509 `.csv` + `README.txt` + `MANIFEST.TXT` |

**SEED-VIG.** Three parallel folders, 23 files each, filenames of the form
`{subject}_{date}_{noon|night}.mat`:

- `Raw_Data/`: raw EEG + EOG time series.
- `DE/`: precomputed differential-entropy and PSD band-power features.
- `perclos_labels/`: PERCLOS labels.

The 23 filenames encode only **21 distinct subject numbers**: subjects `4`
and `5` each appear twice (`4_20151105_noon.mat` / `4_20151107_noon.mat`,
`5_20141108_noon.mat` / `5_20151012_night.mat`), i.e. two recording sessions
per subject on different dates. docs/project_plan.md's dataset table lists "23" subjects
for SEED-VIG; the files themselves show 23 recordings from 21 distinct
subject numbers. This matters directly for Rule 3's leakage checklist: a
subject-independent split must group by the numeric subject id, not by file,
or the two sessions from subject 4 (or subject 5) could land on opposite
sides of a "subject-independent" split while being the same person.

**STEW.** All 48 expected subjects present, both `lo` and `hi` files each
(96 files), plus `ratings.txt`. No other documentation file (no channel list,
no README) ships with this copy.

**CL-Drive.** 21 participant folders under each of `EEG/`, `ECG/`, `EDA/`,
`Gaze/`; `Labels/` holds one flat CSV per participant (21 total). Matches the
README's stated participant count and structure exactly.

**CLARE.** Its own README states 24 participants. On disk: 20 participant
folders under `ECG/`, `EDA/`, `Gaze/`, `Labels/`; only **19** under `EEG/`
(participant `1936` has a label file and ECG/EDA/Gaze data but no EEG data
at all). So this copy is missing 4 of 24 participants outright, and missing
EEG specifically for a 5th.

## 2. One subject, exact shapes and dtypes

**SEED-VIG**, subject file `1_20151124_noon_2.mat`:

- `Raw_Data/...mat` to `EEG` is a MATLAB struct (loads as a `(1,1)` structured
  ndarray) with fields:
  - `EEG.data`: shape `(1416000, 17)`, `float64`. 1,416,000 samples ÷ 200 Hz
    = 7080 s = 118 minutes.
  - `EEG.chn`: `(1, 17)` object array of channel-name strings.
  - `EEG.sample_rate`: scalar `uint8`, value `200`.
  - `EEG.node_number`: scalar `uint8`, value `17`.
  - `EOG` struct: `eog_h` and `eog_v` each `(885000, 1)` float64, `eog`
    `(885000, 7)` float64, plus an `eog_config` sub-struct recording
    `node_number=7`, `source_sample_rate=1000`, `current_sample_rate=125`,
    `resample_rate=8`, `segment_duration=8`, `segment_number=885`. So the
    EOG signal is 7 channels resampled to 125 Hz, not the single "forehead
    EOG" channel implied by docs/project_plan.md's dataset table.
- `DE/...mat` to four top-level arrays, no struct: `psd_movingAve`,
  `psd_LDS`, `de_movingAve`, `de_LDS`, each `(17, 885, 5)` float64
  (channels × epochs × frequency bands).
- `perclos_labels/...mat` to `perclos`, shape `(885, 1)` float64.

**STEW**, subject 1: `sub01_lo.txt` and `sub01_hi.txt` each `(19200, 14)`,
`float64`, whitespace-delimited plain text, no header. 19200 rows ÷ 128 Hz =
150 s per file.

**CL-Drive**, participant `1030`, `eeg_data_level_1.csv`: columns
`Timestamp, TP9, AF7, AF8, TP10`, 46594 data rows, `float64`. Row spacing is
constant at 1/256 s (256 Hz). `Labels/1030.csv`: shape `(18, 10)`, columns
`time, lvl_1..lvl_9`.

**CLARE**, participant `1026`, `eeg_data_exp_0.csv`: same four-column Muse
layout (`Timestamp, TP9, AF7, AF8, TP10`), 141072 rows, 256 Hz. `Labels/1026.csv`:
shape `(54, 4)`, columns `level_0..level_3`.

## 3. SEED-VIG channel identity (the RQ2 question)

**17 channels are present, and they are named in the file.** `EEG.chn` in
every one of the 23 `Raw_Data/*.mat` files lists, in this exact order:

```
FT7, FT8, T7, T8, TP7, TP8, CP1, CP2, P1, PZ, P2, PO3, POZ, PO4, O1, OZ, O2
```

This order is identical across all 23 files (verified by direct comparison,
not assumed). All six ear-adjacent channels named in docs/project_plan.md's RQ2 (FT7,
FT8, T7, T8, TP7, TP8) are present and are, in fact, the first six channels
in the array on every subject.

**This directly reverses the premise stated in the initial brief for this
audit** (that the on-disk copy was probably a reduced subset without
per-channel data, making RQ2 uncertain pending the official BCMI copy). The
channel identity is fully recoverable from this copy. RQ2 does not need to
wait for the official SEED-VIG release.

One caveat, stated plainly rather than inferred: the `DE/*.mat` feature
files (`psd_movingAve`, `psd_LDS`, `de_movingAve`, `de_LDS`, all shaped
`(17, 885, 5)`) carry **no channel-name field of their own**. Their first
axis is presumably in the same channel order as `Raw_Data`'s `EEG.chn`, since
both come from the same official release and both have 17 channels, but
this file does not itself say so, and that order was not verified against
any external SEED-VIG documentation in this audit. It does not block RQ2
regardless, because RQ2's channel-reduction experiment should recompute
features from `Raw_Data` restricted to the six named channels, rather than
index into the precomputed `DE` arrays by position.

## 4. Sampling rate, raw vs. processed

- **SEED-VIG Raw_Data**: `EEG.sample_rate = 200` Hz, stored explicitly in
  the file. Values are continuous, unbounded floats (range roughly −4451 to
  13476 across subject 1, not clipped at any obvious ADC ceiling): consistent
  with raw or lightly preprocessed EEG in µV-like units, not epoched or
  band-limited to a narrow range. No further processing (filtering,
  re-referencing) is documented in the file; whether the vendor applied any
  amplifier-level filtering before this file was written is not stated
  anywhere in the file and is not knowable from the data alone.
- **SEED-VIG DE**: derived features (differential entropy and PSD, plain and
  LDS-smoothed) over 8-second, 5-band windows; clearly a processed product,
  not raw signal.
- **STEW**: no sample rate is stored in the files. 128 Hz is asserted only by
  docs/project_plan.md / the original STEW documentation, not by anything in this copy.
  Values range roughly 330–8000 with a mean near 4300, consistent with raw,
  unreferenced Emotiv EPOC ADC counts rather than baseline-corrected µV, but
  this copy carries no explicit statement of raw vs. filtered status.
- **CL-Drive / CLARE EEG**: no sample rate field is stored either; 256 Hz is
  inferred here from the median timestamp spacing in the `Timestamp` column
  (1/256 s exactly, both datasets). Values are unbounded floats consistent
  with raw Muse output.

## 5. Labels

- **SEED-VIG PERCLOS**: stored as a plain float column per subject, one
  value per 8-second epoch (885 per subject). Confirmed **continuous, not
  discretised**: 657–885 unique values out of 885 per subject depending on
  the recording (never fewer than 650). Range across all 23 subjects is
  [0.0221, 1.0000]. No threshold, bin edges or class labels are stored
  anywhere in this copy: any vigilance-class thresholding (e.g. alert /
  tired / drowsy cut points) is a decision this project has not yet made
  (Rule 3).
- **STEW ratings**: `ratings.txt` has 45 lines, three whitespace/comma-separated
  integer fields per line (subject id, rating under "lo" / no-task condition,
  rating under "hi" / SIMKAP condition), each rating on a 1–9 scale. **Only
  45 of the 48 subjects that have signal files are listed**: subjects 5, 24
  and 42 have EEG data but no row in `ratings.txt`. This is a real gap, not
  an artefact of parsing: every other subject id 1–48 (excluding those
  three) appears exactly once.
- **CL-Drive labels**: `Labels/<id>.csv`, shape `(18, 10)` for every one of
  21 participants; `time` (10, 20, ... 180 s) plus one self-reported
  cognitive-load column per complexity level (`lvl_1..lvl_9`), integer values
  1–9. No missing label files.
- **CLARE labels**: shape varies by participant; `(54, 3)` for participants
  who completed 3 sessions, `(54, 4)` for those who completed all 4;
  `level_0..level_N` columns, integer values 1–9. This is consistent with
  the incomplete EEG file sets described in section 6, not a labelling error.

## 6. Integrity

**SEED-VIG**: no NaNs and no flat (zero-variance) channels in any of the 23
raw files. Epoch counts are internally consistent across all three folders
for every subject: `raw_duration_seconds / 8 == DE epoch count == PERCLOS
length == 885`, exactly, for all 23 files. No missing subjects relative to
its own file-naming scheme (23/23 present in all three folders).

**STEW**: no missing subject files (96/96 present), no NaNs, no flat
channels in any subject file, all files exactly `(19200, 14)`. The only
integrity issue is the missing-ratings gap for subjects 5, 24, 42 (section 5).

**CL-Drive**: 3 of 21 participants have incomplete EEG file sets;
`1629` (missing levels 6 and 9), `1744` (missing levels 7–9), `1868` (missing
level 8–9), each missing both the `_data_` and `_baseline_` file for the
missing level(s). Among the level-1 files checked, 2 of 21 participants have
substantial NaN blocks: `1314` (19108 NaN values) and `1434` (33092 NaN
values), out of ~186–190k cells in that file. No flat channels found. Labels
are complete and clean for all 21 participants.

**CLARE**: 5 of 19 EEG participants have incomplete file sets: `1175`,
`1624`, `1688` are each missing 3 of 4 baseline files; `1194` is missing 2 of
4 sessions entirely (both baseline and experiment); `1674` has an
inconsistently named file (`eeg_baseline_3min.csv` instead of
`eeg_baseline_3.csv`) and is missing `eeg_data_exp_3.csv`. Among the
session-0 files checked, 6 of 19 participants have large NaN blocks:
`1106` (20620), `1194` (20600), `1544` (80316, roughly 58% of that file's
~138k cells), `1624` (13324), `1933` (27248), `1953` (17012). No flat
channels found. Participant `1936` has labels and other modalities but no
EEG data at all (section 1). CLARE, as it sits on disk, is the least clean
of the four datasets by a wide margin.

## 7. Research question answerability

| RQ | Answerable with data on disk? | Notes |
|---|---|---|
| **RQ1** (subject-dependent vs. subject-independent gap, SEED-VIG & STEW) | **Yes.** | Both datasets are complete, raw or near-raw, with clean per-subject labels. The only preexisting caveat is that SEED-VIG's 23 recordings map to 21 unique subjects (section 1): the subject-independent split must group by true subject number, not filename. |
| **RQ2** (earable-plausible 6-channel subset, SEED-VIG) | **Yes.** | FT7, FT8, T7, T8, TP7, TP8 are explicitly named in `Raw_Data`'s `EEG.chn` field, in the same order, in all 23 files. This reverses the concern in the original brief that this copy might not support RQ2. |
| **RQ3** (calibration curve from subject-independent baseline) | **Yes, on SEED-VIG and STEW.** | Both provide enough per-subject epochs (885 for SEED-VIG, ~150 s × 2 conditions for STEW) to support small calibration-set sizes (1, 5, 10, 30 epochs), pending the preprocessing/epoching decisions still to be made under Rule 3. |
| **RQ4** (accuracy / parameter-count / latency trade-off) | **Yes, in principle: not a data question.** | This depends on model architecture and target hardware, not on which dataset is used; nothing in this audit blocks it. |
| **RQ5** (STEW to CL-Drive / CLARE transfer) | **Partially: CL-Drive is usable now; CLARE is usable only with caveats.** | CL-Drive is complete for 18/21 participants and has clean, complete labels for all 21. CLARE is missing 4 of 24 participants entirely, missing EEG for a 5th, has incomplete session coverage for 5 more, and has heavy NaN contamination in several session files (section 6). Neither dataset shares STEW's 14-channel Emotiv montage: both use the 4-channel Muse montage (TP9, AF7, AF8, TP10): so RQ5 will need an explicit channel-mapping decision (Rule 3) regardless of which target dataset is used. |

## Summary

Nothing here is blocked by missing per-channel SEED-VIG data: the opposite
of what the original brief assumed. The concrete blockers found are: (1)
STEW is missing self-report labels for 3 of 48 subjects; (2) CL-Drive has
incomplete EEG for 3 of 21 participants and heavy NaN contamination in 2
more; (3) CLARE is materially incomplete (missing participants, missing
sessions, and substantial NaN contamination) and would need explicit,
documented exclusion or imputation rules before use. None of these prevent
starting RQ1–RQ4; RQ5 can proceed on CL-Drive now, with CLARE usable later
if its gaps are resolved or explicitly excluded subject-by-subject.

## BBBD, Experiment 2 (audited 2026-11-28)

Source: Brain, Body, and Behaviour Dataset 1.2.0 (Madsen, Kuppa and Parra, Scientific Data 2026,
doi:10.1038/s41597-026-07215-1), CC BY 4.0, BIDS 1.10.0. Archive `experiment2.zip`, 4.54 GB, from
fcp-indi S3. The EEG and phenotype files were extracted to `D:\Datasets\BBBD\experiment2` (3.3 GB),
which is outside this repository because G: is short of space. Site metadata (`recordings.csv`,
`experiments.csv`, the electrode table) is in `Datasets/BBBD/meta/`.

- 30 subjects with EEG. Session 1 is the attentive condition and session 2 the distracted one
  (silent counting backwards in steps of 7 from a random prime). All 30 have both sessions: 149
  attentive files and 142 distracted files, one per subject and video. There are five videos of
  143 to 389 s, 19.9 h of EEG in total.
- Each file is BioSemi `.bdf`, 64 EEG channels at 128 Hz, with names stored in the files.
  FT7, FT8, T7, T8, TP7 and TP8 are present, the same ear-adjacent six as SEED-VIG; TP9 and TP10
  are not. The data are already filtered: 0.3 Hz high-pass and a 60 Hz notch, both 5th-order
  Butterworth, with no re-reference. They are cut to each video's start and end and are not
  epoched further.
- No NaNs and no flat channels in any of the 291 files. Median channel SD is 6.6 to 82.5 uV.
  sub-30 is the outlier (36 to 83 uV on four files) and should be inspected before use.
- Quiz: `phenotype/stimuli_questionnaire_scores.tsv`, 29 subjects by 5 videos (145 rows),
  covering the attentive session only. It holds counts of memory and domain questions correct.
  Memory accuracy averages 0.55 (SD 0.21); the between-subject SD of 0.155 is close to the
  within-subject SD across videos of 0.15. `participants.tsv` holds age, sex, occupation,
  self-rated tiredness, study time, GPA and caffeine. ASRS and digit span are separate tables.
- Design facts that shape any analysis:
  - The distracted session always came second, so condition is confounded with session order,
    repeated viewing and time on task.
  - The distracted condition is a mental-arithmetic dual task, so a classifier may detect the
    arithmetic rather than inattention as such.
  - The README contradicts itself on whether questions came after each video or all at the end
    (it calls the design incidental learning). This cannot be settled from the files.

## BBBD, Experiments 3 to 5 (audited 2026-11-29)

Downloaded from the same S3 bucket. Each zip was tested and then deleted after extraction. EEG, EOG, phenotype, derivatives and root files were kept, at D:\Datasets\BBBD\experimentN.

Experiment 3 has 29 subjects. In ses-01 (attentive, intentional learning) subjects watched six videos and took a quiz after each one. In ses-02 (distracted, counting backwards by 7, no quiz) they watched the same videos again in the same order. The folder holds 332 EEG files and 332 EOG files. The quiz score in `stimuli_questionnaire_scores.tsv` is fractional: the column is `score` out of 12, and the file does not say how the fraction arises. There are 174 rows, 29 subjects × 6 videos.

Experiment 4 has 43 subjects. Both sessions are attentive. In ses-01 subjects watched stimuli 4 to 6 with no quiz. In ses-02 they watched stimuli 1 to 3 and took a quiz afterwards. The folder holds 256 EEG files and 258 EOG files. The quiz has 129 rows, with `total_correct` out of 12.

Experiment 5 has 48 subjects, with 47 of them in the EEG. In ses-01 subjects watched stimuli 1 to 3 attentively. In ses-02 they watched the same videos again after an intervention: they were shown the questions beforehand and paid for each correct answer. The quiz followed ses-02. The folder holds 279 EEG files and 288 EOG files. The quiz has 144 rows, with `total_correct` out of 12.

For Experiments 4 and 5 the README's description of ses-02 is copied from the distracted-condition text. It contradicts the summary at the top of the same file. This audit follows the summary, which also matches the quiz table.

Subject identifiers are numbered within each experiment. Nothing in the release says whether the same person took part in more than one experiment, so subjects are treated as distinct per experiment. That cannot be verified from the files.
