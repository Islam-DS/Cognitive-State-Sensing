# Datasets for separating subject from session

Date: 2026-10-11. Supersedes the 2026-10-04 draft, which was organised around the earable
brief. The project now pursues N1 (identity-versus-adjacency decomposition, narrowed) and N3
(subject-invariance methods across the protocol ladder); see `NOVELTY.md`. Both depend on a
question SEED-VIG and STEW cannot answer: whether the component that survives block assignment
belongs to the subject or to the recording session. The Jeong audit already shows the answer
can be "partly session" (its BCI IV-2a subject-overlap gap roughly halves across sessions), so
a multi-session dataset is required before the word "subject-specific" is used without
qualification.

A dataset is useful for this only if it meets all three conditions:

1. Each subject is recorded in two or more sessions on different days.
2. The label varies within a session. If one session carries one label, a session-disjoint
   split confounds session with label, which is STEW's problem at the level of the recording.
3. The construct is vigilance or workload.

No label values from any dataset below have been opened. Under the project's preregistration
rule, labels of new datasets are not inspected until `PREREG.md` is committed. File listings,
documentation and published design descriptions have been read, because they fix the
structure of the data without revealing outcomes.

## Ranking

| Rank | Dataset | Subjects × sessions | Session gap | Label within session | Construct | Access | On disk |
|---|---|---|---|---|---|---|---|
| 1 | COG-BCI | 29 × 3 | 7 days | Varies (blocked by condition) | Workload (MATB, N-back), vigilance (PVT) | Public, CC BY 4.0, 31.7 GB | No: disk space, see below |
| 2 | Cao et al. 2019 | 27 subjects, 62 sessions; 17 subjects on 2–5 distinct dates | Days to about 3 years | Varies per trial (reaction time) | Vigilance | Public, CC BY 4.0, 19.6 GB | Downloading |
| 3 | pBCI 2021 | 15 × 3 (session 3 labels possibly withheld) | 7 days | Varies (blocked by condition) | Workload (MATB) | Public, CC BY-SA 4.0, 2.7 GB | Downloading |
| 4 | DROZY | 14 × 3, six sessions missing | Sleep-deprivation schedule | KSS once per session; PVT reaction time per trial | Vigilance | Licence agreement | No: needs your action |
| 5 | SEED-VIG | 2 subjects recorded twice | Not stated | Varies (PERCLOS) | Vigilance | On disk | Yes |
| 6 | STEW | 1 session | n/a | Constant per recording | Workload | On disk | Yes |

SEED-VIG's two repeat subjects (4 and 5) allow a cross-session sanity check but cannot carry a
claim. STEW is protocol-only for decomposition purposes: each recording holds one label, so
subject, recording and label cannot be separated, and STEW results bear on the size of the
pooled-versus-LOSO gap but not on what produces it.

## 1. COG-BCI

Hinss, M. F., Jahanpour, E. S., Somon, B., Pluchon, L., Dehais, F. & Roy, R. N. (2023).
COG-BCI database: a multi-session and multi-task EEG cognitive dataset for passive
brain-computer interfaces. *Scientific Data* 10:85. DOI 10.1038/s41597-022-01898-y. Zenodo
record 6923638, version 3 (corrects participants 17–24 of earlier versions).

| Field | Detail |
|---|---|
| Subjects | 29, three sessions each, one week apart |
| Signals | 64 ActiCap electrodes with ActiCHamp, 500 Hz; one position records ECG; Cz missing for participants 1–9 |
| Tasks | MATB-II (three difficulty levels), N-back (0, 1, 2), PVT, Flanker; 2-min resting state at start and end |
| Labels | Experimental condition per block; RSME and KSS self-reports per session |
| Format | BIDS, EEGLAB `.set`/`.fdt`, one zip per subject (1.03–1.14 GB each) |
| Size | 34 files, 31.69 GB (queried from the Zenodo API on 2026-10-11) |
| Licence | CC BY 4.0 |

Why it ranks first: it is the only candidate with all three conditions for both constructs,
raw rather than preprocessed signal, and enough subjects (29) for subject-level inference.

Design caveat that PREREG must handle. Each difficulty level is one contiguous block within a
session, so inside a session the label is constant within a block. A within-session random
split therefore reproduces, at block level, the recording-label confound STEW has at file
level. A session-disjoint split does not: every session contains every level, so session and
label are not aligned. The ladder on this dataset should be pooled (random), block-pooled,
session-disjoint (same subject, unseen session) and LOSO, and the interpretable steps are
session-disjoint versus LOSO (subject beyond session) and block-pooled versus
session-disjoint (session beyond adjacency).

## 2. Cao et al. 2019: sustained-attention driving

Cao, Z., Chuang, C.-H., King, J.-K. & Lin, C.-T. (2019). Multi-channel EEG recordings during a
sustained-attention driving task. *Scientific Data* 6:19. DOI 10.1038/s41597-019-0027-4.
Figshare article 6427334. Details below read from the paper on PMC (PMC6472414) and from the
figshare file listing.

| Field | Detail |
|---|---|
| Subjects | 27, aged 22–28; 62 sessions; 19 subjects have two or more sessions and 17 have two or more distinct dates (counted from file names, which encode the date) |
| Signals | 30 EEG channels plus two mastoid references (A1, A2), Neuroscan, 500 Hz, 16 bit |
| Task | 90-min simulated night-time highway drive with random lane-departure events; the participant corrects by steering |
| Labels | Per trial: deviation onset (event 251 left, 252 right), response onset (253), response offset (254). Reaction time is deviation onset to response onset. The paper defines optimal-, suboptimal- and poor-performance epoch groups and says the first 10 minutes' reaction times form "a null distribution of optimal RTs", but it does not give the cutoffs |
| Release | This article holds the raw recordings (62 `.set` files); a separately released preprocessed version applies 1–50 Hz FIR filtering, manual blink removal and the AAR plug-in |
| Size | 64 files, 19.56 GB |
| Licence | CC BY 4.0 |

Caveats. The label is behavioural (reaction time), not PERCLOS, so it is not the same target
as SEED-VIG and the label definition is an open Rule 3 decision. Session gaps range from days to
about three years (for example subject 22: 2008-05-13 to 2009-10-06), so "session" here also
carries equipment and protocol drift; a session-disjoint gap on this dataset is an upper bound
on pure day-to-day variation. Subjects 01, 12 and 14 each have two sessions on the same date,
which must be treated as one day for any across-day split.

## 3. Neuroergonomics 2021 passive-BCI competition (pBCI 2021)

Zenodo record 5055046, version 2, CC BY-SA 4.0. Documentation read from
`documentation_pBCI_hackathon.pdf` in the record.

| Field | Detail |
|---|---|
| Subjects | 15 (6 female, mean age 25), three sessions exactly 7 days apart |
| Task | 1 min eyes-open rest, then MATB-II in three 5-min blocks (easy 0, medium 1, difficult 2), pseudorandom order |
| Signals | 62 EEG channels after removing ECG and one unusable electrode; recorded at 500 Hz |
| Release | Preprocessed only, except resting-state raw: 2-s non-overlapping epochs, right-mastoid reference, 1 Hz high-pass, bad-channel interpolation, SOBI with ICLabel rejection of muscle, heart and eye components, 40 Hz low-pass, average reference, 250 Hz |
| Size | 20 files, 2.72 GB |

Caveats. The Zenodo description states that this is one task and half the participants of the
database then being built, which became COG-BCI, so pBCI 2021 is not an independent replication
of COG-BCI. The competition timetable says version 2 added session 3 "without labels"; whether
those labels were later released is not stated and will be checked after PREREG is committed.
Its preprocessing includes ICA-based artefact removal that the project's pipeline does not
apply, so cross-dataset comparisons with it are not matched. Its value is as a small, fast
first run of the session-disjoint arm while COG-BCI's storage is resolved.

**Update 2026-10-13.**

- *Session 3 labels.* Session 3 was confirmed to carry no labels (`testset` file only).
  `estimation_results_session3.csv` is an example submission, not ground truth.
- *Which COG-BCI participants these are: unresolved.* The resting-state matching rule of
  Addendum B confirmed no pair across sessions. The competition retrospective (Roy et al.
  2022) and the COG-BCI paper (Hinss et al. 2023) give no mapping. Only the dataset authors
  could settle it (RESULTS_LOG.md).

## 4. DROZY

Massoz, Q., Langohr, T., François, C. & Verly, J. G. (2016). The ULg multimodality drowsiness
database (called DROZY) and examples of use. IEEE WACV. ORBi handle 2268/191620.

14 subjects, three sessions of increasing sleep deprivation, PSG including EEG at 512 Hz (at
least Fz, Cz, C3; full channel list not retrieved), KSS once per session and PVT reaction time
per trial. Tests 7-1, 9-1, 10-2, 12-2, 12-3 and 13-3 are missing. 2.46 GB. Access requires
accepting a licence agreement, which has not been read.

Limited use. KSS is per session, so it is session-aligned. Only PVT reaction time varies within
a session, and with 14 subjects and few channels it can at most corroborate.

## Considered and excluded

- **Xiang et al. (2024), resting-state sleep-deprivation EEG**, *Scientific Data*, DOI
  10.1038/s41597-024-03268-2. 71 participants, two sessions (after sleep deprivation and after
  normal sleep). Session is the condition and the recording is resting state, so it fails
  condition 2. Details taken from the abstract only.
- **PhysioNet neuro-stress-resilience-hci** (MATB-II, 33 usable participants, 32-channel EEG,
  250 Hz). One session per participant; the primary label is trait resilience.
- **SEED-VLA / SEED-VRW** (BCMI, 18-channel dry electrode, 300 Hz, PERCLOS). Closest label
  match to SEED-VIG, but sessions per subject are not documented on the portal and access needs
  an application. Worth requesting alongside the pending SEED-VIG cross-check.
- **Ear-EEG sets** (Aarhus EESM17, EESM19, EESM23 and the Surrey cEEGrid set on OpenNeuro;
  Imperial College ear-EEG attention on Zenodo; Nanjing cEEGrid, embargoed). Sleep-staging or
  auditory-attention labels, and the hardware form of N4 has been dropped. The 2026-10-04 draft
  recorded their accession numbers and licences; none is needed now.

## Downloads in progress

`src/fetch_public_data.py` downloads each file from the host's API, writes it to a `.part`
path, checks the MD5 published by the host and renames only on a match, then appends to
`MANIFEST.json` in the dataset folder. Rerunning it resumes. Files go under `Datasets/`, which
is untracked.

- Cao et al. 2019: started 2026-10-11, about 2 MB/s, roughly 2.7 hours for 19.6 GB.
- pBCI 2021: started 2026-10-11, 2.72 GB.

## Requires your action

1. **Storage for COG-BCI.** Free space on 2026-10-11: G: 52 GB, C: 32 GB, D: 28 GB. Cao et al.
   takes 19.6 GB of G:, leaving about 32 GB, and COG-BCI's zips alone are 31.7 GB before
   extraction. Options: (a) an external or additional drive; (b) free space on G:; (c) after
   PREREG fixes the preprocessing, process COG-BCI one subject at a time and keep only the
   derived features, re-downloading raw data with the checksum-verified script when needed;
   (d) use pBCI 2021 for MATB and drop COG-BCI, which gives up N-back, PVT, raw signal and 14
   subjects. Recommendation: (a) if a drive is available, otherwise (c).
2. **DROZY licence.** Read and accept the agreement at https://orbi.uliege.be/handle/2268/191620
   or https://www.drozy.ulg.ac.be/. Low priority given the limits above.
3. **SEED-VLA / SEED-VRW.** Apply through https://bcmi.sjtu.edu.cn/~seed/seed-VLA.html, ideally
   in the same message as the outstanding SEED-VIG cross-check request. Low priority.
