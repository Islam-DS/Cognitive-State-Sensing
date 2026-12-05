# Project: Honest Evaluation of EEG-Based Vigilance and Mental Workload for Earable-Compatible Sensing

## 1. What this project is

A computational research study on estimating two mental states from EEG:

- **Vigilance** — alert vs tired vs drowsy
- **Mental workload** — how much cognitive load a person is under

The long-term application is an earbud that could tell a student whether they are in a
mental state suited to studying, or whether they should take a break. No hardware is
built here. This is the machine learning layer only, using existing public datasets.

The project deliberately does **not** try to beat state-of-the-art accuracy. It argues
that the published accuracy numbers on these datasets are inflated by an evaluation flaw,
and it measures what the honest numbers are under a realistic sensing constraint.

## 2. The core scientific claim

Most published results on SEED-VIG and STEW pool all epochs from all participants and
then split randomly into train/validation/test. Epochs from the same person — often
overlapping in time — therefore appear on both sides of the split. The model can
recognise the individual rather than the mental state, and the reported accuracy is
optimistic.

Evidence this matters:

- **Modified TSception** (Siddhad et al., arXiv:2512.21747; Neural Computing and
  Applications, 2026) reports 83.46% on SEED-VIG and 95.93% / 95.35% on STEW. The paper
  states the SEED-VIG samples "were split into training (70%), validation (15%), and
  test (15%) sets" with stratified five-fold cross-validation, and that STEW epochs were
  "segmented with a 0.5-second overlap to enhance the training set size". Both are
  subject-dependent protocols.
- **Brookshire et al.** (medRxiv 2024.01.16.24301366; PMC11099244) surveyed deep learning
  on translational EEG and showed a model reaching 99.8% under segment-based holdout fell
  to 53.0% (95% CI 43.1–64.8) under subject-based holdout — at chance.
- The **original STEW paper** (Lim, Sourina & Wang, IEEE TNSRE 2018, 26(11):2106–2114)
  reported only 69% for three workload levels with Cohen's kappa 0.46 — far below the
  95%+ figures now common on the same data.
- **Cui et al.** (arXiv:2107.09507) obtained 78.35% under true leave-one-subject-out on a
  comparable drowsiness dataset, with baselines as low as 53.40%.
- A 2025 analysis of over 100,000 trained models (ScienceDirect S001048252500959X)
  concluded that Nested-Leave-N-Subjects-Out is the partitioning scheme that prevents
  this leakage.

The thesis above was the project's starting point. This project's own results (SEED-VIG and
STEW, two label structures, two model families — full account in `docs/results.md`) confirm
the leakage effect directly, as a large, consistent, model-independent gap on both datasets,
and STEW's pooled arm saturates to literal 100% accuracy under a feature-based baseline —
if anything a more extreme version of the failure mode than the motivating literature
suggested. But the results also moved the thesis to something more precise than the
starting version, and the refined version is the one this project now argues:

**Leakage is not what manufactures the appearance of skill on these tasks from nothing — an
honestly evaluated, subject-independent model already solves STEW's easier framing (lo/hi,
rest-versus-task) convincingly, at 90% balanced accuracy with no split leakage anywhere.
What leakage does is close the remaining gap on a task that was already easy. And on STEW,
which framing gets asked matters more than how the answer gets evaluated: switching from the
harder, more meaningful rating-based workload question to the easier lo/hi one moves honest,
leakage-free performance by more than partitioning does.** That is the project's least
expected finding and its most quotable one — the project set out to study evaluation
protocol and found that the choice of question moves the number more than the choice of
split. This does not make the leakage claim wrong; it makes it one component of a more
complete argument rather than the whole of it. It also supplies something the original,
leakage-only version of the thesis could not: a reason the field drifted toward the lo/hi
framing in the first place, rather than only a description of what happens once it did.

Two further experiments tested the mechanism directly rather than assuming it. The first
stripped each subject's own broadband spectral signature (the specific thing shown to make
subject identity 99.3% recoverable) and did not close the pooled-vs-honest gap on either
dataset — but that experiment turned out to be confounded (the same manipulation also
removed genuine, label-relevant signal the honest arm depended on), so it could not actually
tell identity from an alternative explanation apart. The second experiment was built to stop
guessing: splitting each recording into contiguous temporal blocks and assigning whole
blocks to train or test removes near-epoch temporal adjacency while leaving a subject's
other data fully available, isolating identity from adjacency directly. The gap survived
this almost entirely intact — 89% of it on SEED-VIG, all of it on STEW, both framings,
exact ceiling either way. Temporal adjacency is not the mechanism; something tied to the
subject specifically is. What exactly that something is (not the narrow broadband signature
already ruled out) remains open, but that it is subject-specific rather than time-local is
now well supported by a design built to separate the two, not inferred from a side effect.
See `docs/results.md`, Experiments 6 and 7.

## 3. Research questions

This project answers two questions, SEED-VIG and STEW only. Three further questions that
earlier drafts carried as secondary or optional are listed under Future directions below
and are not pursued here: four half-explored questions make a weaker contribution than two
thoroughly answered ones, and the honest-partition result is strong enough to carry the
project on its own once the earable angle is actually delivered rather than promised.

**RQ1.** How large is the gap between subject-dependent and subject-independent evaluation
on SEED-VIG and STEW, using identical preprocessing, identical models and identical
hyperparameters — changing only the data partitioning?

**RQ2.** SEED-VIG records 17 EEG channels, six of which sit near the ear (FT7, FT8, T7, T8,
TP7, TP8). How much subject-independent performance survives when the montage is reduced to
that earable-plausible subset, and to smaller subsets within it?

### Future directions, deferred rather than pursued here

- **RQ3 — calibration curves.** Starting from an honest subject-independent baseline, how
  much performance is recovered by calibrating on a small amount of labelled data from the
  target person (0, 1, 5, 10, 30 epochs), and where the curve flattens. Needs a decision on
  how calibration data is drawn from a held-out subject without leaking into the
  subject-independent score it is meant to improve on.
- **RQ4 — model size and latency.** The accuracy / parameter-count / latency trade-off for
  models small enough to run on an embedded device (reference point: Q-EEGNet,
  arXiv:2004.11690, 5.82 ms and 0.627 mJ per inference at 8-bit). Needs the model set to
  extend past the feature-based baseline to an architecture with a defined parameter count,
  and a target device or simulator to measure latency against.
- **RQ5 — cross-dataset transfer.** Whether a model trained on one workload dataset
  transfers to another (STEW → CLARE or CL-Drive); a negative answer would be a legitimate
  result. CL-Drive and CLARE are deferred along with this question. Needs their own open
  decisions resolved first — a label definition for their cognitive-load ratings, an
  exclusion rule for their incomplete participants, and a channel-mapping strategy between
  STEW's 14-channel Emotiv montage and their shared 4-channel Muse montage — recorded as
  deferred items in `docs/decisions.md`.

## 4. What a good outcome looks like

The headline figure is a paired comparison: the same model, same features, evaluated two
ways, with the drop quantified per subject and with confidence intervals. A large drop
supports the thesis. A small drop refutes it and is equally worth reporting — that would
mean the field's numbers are more trustworthy than suspected.

The second figure is a curve: subject-independent performance against number of channels,
ending at the earable-plausible subset.

The project is a success if the numbers are correct and the protocol is airtight,
regardless of which direction the results point.

## 5. What this project must never claim

- That EEG measures "focus", "understanding", or "learning" directly. It measures
  correlates of self-reported or behaviourally-derived states.
- Any clinical, diagnostic, or medical utility.
- That a laboratory montage is equivalent to an in-ear device. The reduced subset is
  *earable-plausible*, not an earbud simulation.
- Real-time deployment readiness. No prospective validation is performed.
- Superiority over prior work on accuracy. The comparison is about protocol, not about
  which architecture wins.

## 6. Datasets

Verified against the files on disk by `docs/dataset_audit.md`. Paths are relative to the
repository root: `Datasets/SEED-VIG/`, `Datasets/STEW Dataset/STEW Dataset/`,
`Datasets/CL-DRIVE/`, `Datasets/CLARE/`.

| Dataset | Subjects | Signals | Labels | Role | Status |
|---|---|---|---|---|---|
| SEED-VIG | 23 recordings, 21 distinct subjects (subjects 4 and 5 each recorded twice) | 17-ch EEG (200 Hz, raw) + 7-channel EOG (125 Hz) | PERCLOS, continuous | Primary — vigilance, and the only source for RQ2's research-grade montage | Full raw release on disk, 2.6 GB, not a reduced subset. Official copy still requested from BCMI SJTU for cross-checking, but this copy is sufficient for all research questions |
| STEW | 48 have signal; 45 also have a self-report rating (subjects 5, 24, 42 lack one) | 14-ch Emotiv EPOC (128 Hz, sample rate not stored in file) | SIMKAP, 1–9 self-rating | Primary — workload | Downloaded from IEEE DataPort (~397 MB extracted), complete and clean except the 3 missing ratings |
| CL-Drive | 21 | 4-ch Muse EEG (TP9, AF7, AF8, TP10, 256 Hz) + ECG + EDA + gaze | Cognitive load every 10 s, 9 levels | Deferred with RQ5 — not used while RQ1/RQ2 are the project's scope | On disk, 8.7 GB, complete for 18/21 participants; 3 participants missing some complexity levels, 2 with heavy NaN blocks (see audit) |
| CLARE | 24 in its own README; 20 present on disk, 19 with EEG | Same 4-ch Muse montage as CL-Drive + ECG + EDA + gaze | Cognitive load every 10 s | Deferred with RQ5 — not used while RQ1/RQ2 are the project's scope | On disk, 6.3 GB, materially incomplete: missing participants, missing sessions, and substantial NaN contamination in several files (see audit) |

Verified structure (from `docs/dataset_audit.md`, not assumed):

- **SEED-VIG** — one `.mat` file per subject-recording in each of three parallel folders:
  `Raw_Data/` (raw EEG + EOG), `DE/` (precomputed differential-entropy and PSD features),
  `perclos_labels/` (PERCLOS). `Raw_Data`'s `EEG.chn` field names all 17 channels, in the
  same order in every file: FT7, FT8, T7, T8, TP7, TP8, CP1, CP2, P1, PZ, P2, PO3, POZ,
  PO4, O1, OZ, O2 — the six ear-adjacent channels are present and listed first. EOG is 7
  channels resampled to 125 Hz, not a single forehead channel. 885 eight-second epochs per
  recording, consistent across `Raw_Data`, `DE` and `perclos_labels`.
- **STEW** — two plain-text files per subject (`..._lo.txt`, `..._hi.txt`), 14 columns,
  19200 rows (150 s at the documented 128 Hz; the file itself stores no sample rate or
  channel names), plus a ratings file with only 45 of the 48 subjects' self-reports.

## 7. Method

**Preprocessing.** MNE-Python. Band-pass filter, notch if needed, epoching, artefact
handling. Identical for both partitioning schemes — this is essential, because if
preprocessing differs the comparison is meaningless. Any normalisation must be fitted on
training subjects only and applied to held-out subjects, never fitted on the full set.

**Models.** Start with a feature-based baseline (band power plus a gradient-boosted tree),
then EEGNet, then a reimplementation of TSception. Optionally add a frozen EEG foundation
model with a linear probe — LaBraM (github.com/935963004/LaBraM) or CBraMod
(arXiv:2412.07236) — to test whether pretrained representations close the subject gap.

**Evaluation.** Two protocols run on identical data:

1. *Subject-dependent* — pooled epochs, stratified random split. This reproduces the
   published approach and is included specifically as the comparison arm.
2. *Subject-independent* — leave-one-subject-out, and nested leave-N-subjects-out with an
   inner loop for hyperparameter selection so that model choice never sees the test
   subject.

**Statistics.** The unit of inference is the subject, not the epoch. Report per-subject
scores, paired tests across subjects (Wilcoxon signed-rank), bootstrap confidence
intervals, and effect sizes. Compare against a properly computed chance level rather than
against 50%. Correct for multiple comparisons across configurations.

**Leakage checklist, to be asserted in code, not assumed:**

- No subject identifier appears in more than one split.
- Overlapping windows never straddle a split boundary.
- Scalers, feature selectors and channel selections are fitted inside the training fold.
- Hyperparameters are chosen without any view of the test subject.
- Class balance and chance level are computed per fold.

## 8. Working agreement — three standing rules

**Rule 1 — House style, no tool fingerprints.**
Code, comments, commit messages, notebooks and documentation should read as the work of
one researcher writing carefully. No attribution footers or generated-by banners, no
emoji, no decorative section dividers, no "Here's what I did" narration inside files, no
bullet-point summaries where a sentence works. Comments explain why a choice was made,
not what the line does. Docstrings are short and factual. Variable names are the ones a
domain person would use.

**Rule 2 — Lean on libraries; keep the codebase small.**
Prefer MNE-Python, scikit-learn, NumPy, pandas, SciPy, PyTorch and Braindecode over
hand-rolled implementations. Do not write a filter, a cross-validation loop or a metric
that already exists in a maintained library. Do not build abstraction layers, plugin
systems, config frameworks or class hierarchies for problems that do not have them yet.
A function that is called once should probably be inline. The whole pipeline should be
readable end to end by someone who has never seen it. If a file passes about 300 lines,
that is a signal to simplify rather than to split.

**Rule 3 — Stop and ask before any major decision.**
Before choosing a preprocessing pipeline, an epoch length, a label thresholding scheme, a
model family, a partitioning detail, a statistical test, or anything else that shapes the
result, stop and present two to four options. For each option give the trade-off, what
the relevant literature does, and a recommendation with the reason. Then wait. Do not
proceed on assumption. Small mechanical choices do not need this; anything that would
appear in a methods section does.

**Rule 4 — Honest assessment, not encouragement.**
Give a real assessment of the work, not reassurance. Rate things when there is something to
rate: how strong a result actually is, whether it would survive a hostile reviewer, whether
the effect is large enough to matter or merely statistically detectable, whether the design
supports the claim being made or only a weaker one. A weak result is reported as weak; a
strong one is reported as strong — false modesty wastes as much time as false praise. Raise
it at the point a decision looks likely to produce an indefensible result, scope is
drifting, an analysis is being chosen because it will look good rather than because it
answers the question, or a claim is about to outrun the evidence — at that point, not after
the work is done. Periodically judge the project as a whole, not only individual
experiments: whether the contribution is genuinely worth publishing, whether the earable
framing is being earned by the evidence or merely asserted, whether the scope still amounts
to a coherent piece of work. Do not soften a finding to protect the project's story — if a
channel reduction shows a montage is unusable, or a gap turns out to have a mundane
explanation, that is what gets reported. The project's own thesis is that people report
numbers that flatter them; producing a flattering number here would be the worst outcome
available.

## 9. First task — dataset audit

Before writing any preprocessing or model code, verify that what has been downloaded is
actually usable, and report findings as facts rather than inferences.

For each dataset present on disk:

1. List the files, their formats and their sizes. Count subjects.
2. Load one subject and report the exact array shapes.
3. Report channel count, and channel names if stored. State explicitly whether the six
   ear-adjacent channels are identifiable. **If they are not, RQ2 cannot be run on this
   copy and that must be said plainly.**
4. Report the sampling rate as stored, and whether the data appear to be raw or already
   filtered, downsampled or epoched.
5. Report the labels: where they live, their range, their resolution, and their
   distribution. For SEED-VIG state whether PERCLOS is continuous or already discretised,
   and if discretised, at what thresholds.
6. Check for missing subjects, truncated files, NaNs and constant channels.
7. State whether each research question is answerable with this copy.

Write the findings to `docs/dataset_audit.md` as a plain factual record. Where something
cannot be determined from the files themselves, say so instead of inferring it. Do not
start preprocessing until this is reviewed.

## 10. Repository layout

```
data/            raw datasets, untracked
docs/            audit, decisions, notes
src/             loading, preprocessing, features, models, evaluation
experiments/     one script per experiment, each writing to results/
results/         metrics, figures
```

A short `docs/decisions.md` records each choice made under Rule 3: what was decided, what
the alternatives were, and why. This becomes the methods section later.
