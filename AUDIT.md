# Audit of reviewer problems P1-P26

Source of the problem list: a review received on 2026-10-03. No `REVIEW.md` exists in the
repository (`find . -iname "REVIEW*"` finds nothing), so the P1-P26 text recorded here is the
only record of that review.
If a fuller review document exists elsewhere, I have not seen it.

Method: for every item below I either (a) ran code against the actual results files and
report exact numbers, (b) read the relevant source file directly and quote it, or (c) say
plainly that I have not verified it yet rather than guess. Status values: **CONFIRMED**
(checked against code/data myself, in this pass), **ALREADY DOCUMENTED** (the manuscript
already states this limitation, so the finding is real but not new), **PLAUSIBLE,
UNVERIFIED** (I have not checked), **DISPUTED** (the claim as stated doesn't match what I
found). This file does not yet include a fix recommendation for every item: several
depend on the scope decision requested at the end of this document.

---

## P1: Core finding already known (Brookshire 2024, Del Pup 2025)

**ALREADY DOCUMENTED, and already narrower than the review assumes.** The manuscript does
not claim the pooled>LOSO gap itself is novel; Related Work and Introduction cite both
papers and frame the contribution as the specific combination (SEED-VIG + STEW + CL-Drive,
mechanism decomposition, framing comparison, channel reduction) rather than the gap's
existence. A literature-verification pass earlier in this project (not re-run for this
audit) independently found a closer prior-work collision specifically on the STEW
framing finding (Raufi & Longo, cited only in a secondary source, never independently
confirmed or added to the bibliography): that remains the sharpest open novelty risk,
not Brookshire/Del Pup. I have not re-run a fresh literature search for this audit; P23
below covers that properly.

## P2: Block-pooled split flawed (98.3% of boundaries are train/test boundaries)

**CONFIRMED: already measured and reported, not a new finding.** This exact number
(98.3%, 2622/2668 transitions) is in `results/exp09_buffered_temporal/summary.json` and
already stated in Results \S4.3/Limitations. The buffer sweep the review asks for
(0/30/60/120/240 s) was already run (`experiments/exp09_buffered_temporal.py`); verified
outcome: 30 s is the only width that produces a non-degenerate result (BA .781 -> .771);
60 s is degenerate (10/21 subjects pin at 1.000 from collapsed test sets, explicitly
flagged `degenerate_small_sample` in the result file and excluded from inference); 120 s
and 240 s leave zero valid test data under the current 120 s block size. The review's
proposed alternative (contiguous 5-segment holdout, forward-chaining,
leave-one-recording-out for subjects 4/5) is a reasonable redesign of the block/buffer
geometry itself, not yet implemented: this is real new work, not a re-verification.

## P3: Subject/recording/session confounded

**PLAUSIBLE, PARTIALLY ADDRESSED.** SEED-VIG already groups subjects 4 and 5's two
sessions together under one subject ID for every split (`seed_vig_data.subject_id`,
verified in Methods \S3.2 and the LOSO/pooled code). STEW and CL-Drive are single-session
per participant, so session cannot be separated from subject there: this should be
stated explicitly rather than left implicit. No multi-session dataset is currently in the
repo to test session effects directly; that requires P21/DATASETS work.

## P4: Identity probe is leaky and untested against per-subject LOSO failure

**CONFIRMED on the leakiness point; the "untested" point is correct.** Read
`experiments/exp02_subject_identity_probe.py` directly: it uses
`train_test_split(..., stratify=subject_id)`, i.e. a random within-subject epoch split,
explicitly NOT leave-one-subject-out: the script's own docstring says this is
deliberate ("the question is whether identity is recoverable at all, not whether it
generalises"). That's a defensible design for the question it asks, but the manuscript
never tests whether per-subject identifiability predicts per-subject LOSO failure, which
is the review's real point and is new analysis, not yet done.

## P5: Identity-stripping experiment unreported in Methods/Results

**DISPUTED as stated: it is reported, but thinly.** `docs/decisions.md`-level detail
aside, the manuscript's Discussion \S5.2 and Limitations both describe the experiment
(per-subject broadband channel-average removal), its exact numbers (SEED-VIG .143->.155,
STEW rating .389->.511, STEW lo/hi .100->.244), and explicitly flag that STEW rating's
subject-disjoint performance fell below chance and why the manipulation cannot isolate
identity as a cause. It is not in a dedicated Methods subsection or its own figure, which
is the review's real complaint and is fair. The "explain the below-chance behaviour" ask
(class-prior shift under leave-one-out) is not currently explained mechanistically beyond
"removes absolute spectral level": that's a real gap.

## P6: STEW pooled arm is a degenerate recording-lookup task

**CONFIRMED, and already partially disclosed, but the review's deeper point is fair.**
Verified directly: STEW's unit-level scoring gives exactly 2 units per subject (lo,
hi), so pooled BA = 1.000 follows mechanically once the model can key on
recording identity; this is already stated ("every subject reaches exact ceiling in
the pooled arm"). What is NOT currently done: treating this gap as commensurable with
SEED-VIG/CL-Drive's gaps in summary language ("margins ranging from .100 to .389") when
STEW's pooled arm is categorically different (ceiling by construction, not just a larger
instance of the same leakage). This is a real framing fix, not a numbers fix.

## P7: LOSO baseline is weak ("honest" unearned)

**PLAUSIBLE, UNVERIFIED claim about what a stronger baseline would show.** The current
LOSO numbers are real and correctly computed for the single GBT configuration used
(verified: `max_iter=200, random_state=0`, no tuning, stated as such in Methods). Whether
a baseline ladder (Riemannian/tangent-space, regularized linear, multi-seed) would
materially raise the LOSO ceiling is an empirical question I have not tested. This is new
experimental work.

## P8: GBT vs EEGNet is a pipeline comparison, not a model comparison

**CONFIRMED as described, already partially disclosed.** Methods already states GBT uses
Welch band-power features and EEGNet uses raw filtered signal: these are different
pipelines, and Results \S4.4 already hedges ("only two model families were examined") but
does not call this out as a pipeline, not model, comparison. Matching preprocessing across
families and adding subject-disjoint early-stopping splits in the pooled arm (currently:
pooled arm uses epoch-level 20% holdout, not subject-disjoint, per Methods \S3.7) is new
work.

## P9: sklearn early-stopping behaviour unverified, may differ by dataset size

**FIXED.** Sensitivity to both settings measured for all datasets (commit 2ce53ee); from Step 5
on, `early_stopping=False` is fixed for every experiment through `src/evaluation.gbt`. See
DELTA_LOG.md (P9 and Step 5). Original finding below.

**CONFIRMED: this is real and consequential, and I verified it directly.**
`HistGradientBoostingClassifier`'s default is `early_stopping="auto"`
(confirmed: `m.early_stopping == 'auto'` on the exact installed scikit-learn 1.8.0).
Per sklearn's own documented behaviour, `"auto"` enables early stopping only when
`n_samples > 10000`. Checked against this project's actual epoch counts:
- SEED-VIG: 20,355 epochs -> **early stopping ENABLED** (silently carves out a 10%
  internal validation split, `validation_fraction=0.1`, `n_iter_no_change=10`)
- STEW (4 s core epochs): on the order of a few thousand epochs per framing -> **early
  stopping DISABLED**, trains the full 200 iterations
- CL-Drive: 2,762 epochs (confirmed from `results/cl_drive_summary.json`) -> **early
  stopping DISABLED**

Methods \S3.5 already contains one honest sentence flagging this as unverified
("Scikit-learn's automatic early-stopping behavior was not independently verified for
these dataset sizes"), so this was not hidden, but it was also not resolved, and the
review is right that it means the three datasets' GBT models are not actually using the
same effective training procedure. This is a real, fixable methods inconsistency: either
set `early_stopping=False` (or `True`) explicitly and identically everywhere and re-run,
or report the discrepancy and bound its effect.

## P10: Chance-level inconsistency (identity probe 8.7% vs 1/21 = 4.8%)

**FIXED** (commit 2ce53ee): both quantities are now computed, named and plotted separately.
See DELTA_LOG.md (P10). Original finding below.

**CONFIRMED, exactly as the review states, and I traced the exact mechanism.**
`results/seed_vig_identity_probe_summary.json` stores `"chance_level_21way":
0.08695652173913043`. `1/21 = 0.047619...`: these are not the same number, and the
manuscript's own text and Figure 2 caption both call 8.7% "a chance level" / "a 21-way
chance level" for a result reported as **balanced accuracy** (99.3%). Traced the cause in
`experiments/exp02_subject_identity_probe.py` line 60: `chance =
ev.chance_level(subject_id[test_idx])`, where `chance_level()` (defined in
`src/evaluation.py`) is the **majority-class baseline** (`counts.max()/counts.sum()`),
not `1/K`. This is the same function the rest of the manuscript correctly uses only as
the raw-accuracy reference and explicitly distinguishes from the BA reference
(Methods \S3.9: "Its chance level is 1/K ... The majority-class (raw-accuracy) baseline is
a distinct quantity ... not used as the BA reference"). The identity probe breaks the
paper's own stated convention: it reports BA (99.3%) against a majority-class-accuracy
chance figure (8.7%), not against 1/21. This needs a real fix (report both, correctly
labelled, or report 1/21 as the BA-appropriate reference), not just a wording change.

## P11: Multiple overlapping effect sizes (.449/.389/.349/.2889)

**ALREADY DOCUMENTED as distinct quantities, not merged.** Confirmed throughout
Results/Discussion/Figure 5's caption: these four numbers are explicitly labelled as
different estimands (group-level BA difference, paired per-subject accuracy gap,
descriptive framing difference, paired accuracy framing difference) every time they
appear, including a dedicated caption passage walking through why they differ. The
review's ask for ONE primary estimand per question named in a PREREG.md is a real
process change (pre-registration didn't exist for this analysis, which was run before
preregistration was requested) but is not evidence the current paper conflates these
numbers: it doesn't, as far as I can verify by reading every instance.

## P12: Framing comparison confounds class count, balance, label source

**CONFIRMED as a real limitation, already partly disclosed, controls not yet run.**
Methods/Discussion already state plainly that rating vs. lo/hi differ in class count,
class balance, and label source simultaneously, and that the comparison "does not
identify which of these ... accounts for the difference." The five controlled variants
the review proposes (binary hi/lo on rating dropping the middle, balanced 3-bin rating,
PERCLOS threshold sweep, per-subject rating re-standardisation) are not implemented. This
is real new experimental work, not a re-verification.

## P13: Per-subject BA noise / base-rate learning

**CONFIRMED as a real, already-disclosed property; per-subject-prior baseline not yet
built.** The 8-84% per-subject positive-fraction range is already stated in
`experiments/exp01_seed_vig_partition_gap.py`'s own printed diagnostic and referenced in
Methods. A per-subject-prior / threshold-calibrated baseline model is not currently in
the repo.

## P14: Statistics: comparisons table, multiplicity, mixed-effects, Wilcoxon-on-ties

**FIXED.** Originally confirmed and verified the exact degeneracy: pulled
`results/stew_partition_gap_per_subject.csv` directly and found per-subject LOSO accuracy
for the **rating** framing takes only the values **{0.0, 0.5, 1.0}** across all 45
subjects; for **lo/hi**, only **{0.5, 1.0}**; a real, verified consequence of STEW's
2-units-per-subject design, meaning every STEW Wilcoxon test in the paper was run on a
severely discretized sample space with guaranteed ties.

Fix implemented in `src/evaluation.py` (`cluster_robust_partition_test`,
`mixed_glm_partition_test`, `paired_permutation_test`, `run_loso_raw`,
`run_pooled_cv_raw`) and run for all four dataset/framing combinations via
`experiments/exp12_cluster_robust_statistics.py`. A cluster-robust GEE (binomial,
exchangeable, clustered by subject) run directly on per-epoch/per-unit binary correctness
is now the primary partition-effect test; a sign-flip permutation test on the paired
per-subject summary is a secondary, assumption-light check; a true mixed-effects model
(`BinomialBayesMixedGLM`) is a tertiary cross-check, reported only when it converges (it
did not for SEED-VIG: disclosed, not hidden; see `DELTA_LOG.md`). Every partition effect
remained significant and in the same direction under every method that produced an
interpretable result; STEW's GEE coefficients are driven to uninterpretable magnitudes by
perfect separation in its pooled arm and are explicitly not read as effect sizes there.
Integrated into `paper/sections/methods.tex` \S3.9 and `paper/sections/results.tex`
\S\ref{sec:res-gap}. Full numbers in `DELTA_LOG.md`. The Bonferroni-26-comparisons
correction already existed in prose and is unchanged by this fix.

## P15: Channel-reduction claim unsupported

**PLAUSIBLE, UNVERIFIED claim that it's wrong; CONFIRMED that the asked-for controls
don't exist yet.** The current channel claim is explicitly hedged already ("this absence
of a detectable difference does not establish equivalence," confidence intervals
reported). TOST equivalence testing, full 1-17 channel-count curves with >=200 random-
subset nulls, and nested-fold greedy selection are not implemented. New work.

## P16: SEED-VIG is not an earable

**ALREADY DOCUMENTED, real ear-EEG not yet added.** The manuscript already states this
explicitly and repeatedly ("SEED-VIG contains neither TP9/TP10 nor earbud hardware," the
montages are "electrode subsets of a research cap, not physical earable devices"). CL-
Drive is already the genuine-consumer-hardware arm. A true ear-EEG/cEEGrid dataset is not
in the repo; that's P21/N4/DATASETS work.

## P17: Ocular/EMG contamination on ear-adjacent channels

**PLAUSIBLE, UNVERIFIED.** No artifact-handling ablation (ASR, ICA-EOG removal, EOG-
regression, EMG-band contamination probe) currently exists in the pipeline (Methods \S3.3
explicitly states no artifact rejection is applied, by design, for comparability across
arms, but that design choice means this specific confound has never been quantified).
New work.

## P18: Specified-but-unreported arms (STEW 87.5% overlap, 20 s block-pooled)

**FIXED** (commit 2ce53ee): both arms are now reported in Results. See DELTA_LOG.md (P18).
Original finding below.

**CONFIRMED, partially: the overlap arm exists and IS used; block-pooled for STEW
exists and IS used.** Checked `results/stew_partition_gap_summary.json` directly: it
contains `pooled_overlap`, `loso_overlap`, and `overlap_effect_under_loso` fields with
real numbers (e.g. `overlap_effect_under_loso` diff .033, CI [0, .078], p=.083): these
are computed but I could not find them stated anywhere in the current manuscript text
after checking Results/Methods/Discussion. The STEW 20 s block-pooled arm is used in
Experiment 7 and appears in `exp07_block_split_summary.json`'s `stew_rating`/`stew_lohi`
entries but, like the overlap arm, I do not see it surfaced in the manuscript prose
beyond the Methods description of the block-pooled protocol itself. This looks like a
genuine case of "computed but not reported": needs either reporting or explicit removal
from Methods.

## P19: Eq. 1 floor unit-dependent, units never stated

**FIXED.** Floor sensitivity checked (commit 2ce53ee); from Step 5 every loader returns uV
with the conversion or assumption stated in its docstring (STEW 0.51 uV per count, verified
to change no prediction). See DELTA_LOG.md (P19 and Step 5). Original finding below.

**CONFIRMED.** Checked `src/features.py` and Methods \S3.4 directly: band power is
computed from `scipy.signal.welch` on the raw signal array as loaded from each dataset's
native file, with a fixed additive floor of `1e-12` before the log, and neither
`features.py` nor Methods states what physical units the raw signal is in (SEED-VIG's
`.mat` files do not document units in a way this project has independently verified
either, per `docs/dataset_audit.md`). A `1e-12` floor is unit-dependent: it behaves very
differently if the signal is in volts vs. microvolts vs. an arbitrary ADC-count scale.
This has not been checked for sensitivity.

## P20: Inferred sampling rates (STEW from file length, CL-Drive from timestamps)

**FIXED** (commit 2ce53ee): both rates confirmed against the source papers. See DELTA_LOG.md
(P20). Original finding below.

**ALREADY DOCUMENTED, not independently re-verified against original dataset papers in
this audit.** Methods already states both inferences explicitly as inferences ("128 Hz
(nominal)," "256 Hz (inferred from timestamps)"). Cross-checking against the original
STEW/CL-Drive papers' stated sampling rates, and a band-definition sensitivity check, has
not been done.

## P21: Narrow dataset coverage (many analyses SEED-VIG-only)

**CONFIRMED, already disclosed as a limitation, not resolved.** True of the mechanism
decomposition (Experiments 6, 7, 9 are SEED-VIG only), the identity probe (SEED-VIG
only), and the channel-reduction curve work (SEED-VIG + CL-Drive only, not STEW). Already
stated as a limitation; resolving it requires either new analysis on existing datasets or
new datasets.

## P22: Siddhad et al. (2026) reproduction never attempted

**CONFIRMED.** No reproduction attempt exists in the repo. Siddhad et al.'s exact
preprocessing/split protocol was not independently re-extracted from the paper in this
session (a prior literature pass confirmed title/authors/venue/DOI and the headline
numbers only, not enough procedural detail to attempt faithful reproduction without
re-reading the paper's Methods closely).

## P23: Literature too thin (7 references)

**CONFIRMED.** `paper/references.bib` currently has exactly 7 entries. Building a
verified 40-60 reference bibliography is a large, separate literature task (see
`related_work_log.md` requirement in the workflow below), not started in this audit
pass.

## P24: Writing: repetition, abstract length, inconsistent claims

**PARTIALLY CONFIRMED.** Abstract word count measured directly: **270 words** (the
review says ">300"; it's actually 270, still over a typical <=200-word journal limit, so
the underlying complaint is correct even though the exact number in the review is
slightly off). I have not completed a full repetition/consistency sweep of the whole
manuscript for this audit.

## P25: Figures and missing summary table

**CONFIRMED missing.** There is no single master summary table (dataset x protocol x
model x metric) anywhere in the current manuscript: results are spread across four
separate figures and prose. The new figures the review asks for (protocol ladder,
buffer-sweep curve, calibration curve, channel-count curve with null bands, identifiability-
vs-LOSO-failure scatter, framing-control panel, artifact-sensitivity panel) do not exist;
most depend on experiments not yet run.

## P26: No code/data availability, no clean-environment reproduction

**ALREADY PARTIALLY ADDRESSED, confirmed gap on the harder claim.** Git repository exists
locally with pinned `requirements.txt` (verified exact version match to the live
environment in an earlier audit); this is **not yet public** and a **clean-
environment end-to-end reproduction has explicitly not been performed**: the manuscript
itself already says so in Limitations, rather than claiming otherwise. A one-command
`reproduce.sh` does not exist yet.

---

## Overall assessment and the honest scope problem

Of the 26 items: **8 are already explicitly disclosed in the current manuscript** as
limitations (P2's buffer finding, P3 partially, P5 partially, P6 partially, P16, P20,
P21, P26's harder claim); the review is correct that they're problems, but they are not
undiscovered problems. **5 are confirmed, previously-unflagged, real defects I verified
directly against code or data in this pass** (P9 early-stopping, P10 chance-level, P14
Wilcoxon-on-ties, P18 computed-but-unreported arms, P19 unit-free floor): these are
genuine findings from this audit and should be fixed regardless of what else happens.
**The remaining ~13 (P1, P4's untested half, P7, P8's fix, P11's process ask, P12's
controls, P13's baseline, P15, P17, P22, P23, P24's full sweep, P25) require new
experiments, new literature work, or new datasets**: none of these are verifiable by
reading existing code, because the thing being asked for does not exist in the repo yet.

I am not going to pretend the second group is smaller than it is. The request also asks
for N1+N2(+N4): a leakage-decomposition framework released as a library, a calibration-
budget curve (few-shot/unsupervised adaptation), and real ear-EEG validation, on top of
4+ additional datasets (Cao et al. 2019, COG-BCI, DROZY, a cEEGrid/ear-EEG dataset), a
full baseline ladder including Riemannian geometry and domain-adaptation methods, TOST
equivalence testing, mixed-effects models, and a 40-60-reference literature review, on
a single 6 GB laptop GPU, with no datasets beyond SEED-VIG/STEW/CL-Drive currently on
disk. This is a multi-month research program, realistically a second paper or a
dissertation chapter on its own, not an extension of the frozen manuscript. Saying
otherwise now would repeat exactly the failure mode this project's own standing rule
warns against: producing a number (or a timeline) that flatters rather than one that's
true.

**What I have not done, and will not do without your go-ahead:** write PREREG.md,
download or request access to any new dataset, start any new training run, or touch the
frozen manuscript's claims. Per your own workflow ("stop and show me AUDIT.md and the
novelty shortlist for approval," "I must approve before heavy compute") and per this
project's standing rule to stop before major decisions, that is the right point to pause.
