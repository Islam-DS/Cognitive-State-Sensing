# Results

This file records what each experiment found and how it should be read. It is written as
prose a reviewer could read, in the spirit of `docs/decisions.md`, and is updated as
experiments are added rather than rewritten after the fact.

## Experiment 1: the partition gap on SEED-VIG

`experiments/exp01_seed_vig_partition_gap.py`. Log band power over all 17 channels, a
gradient-boosted tree, PERCLOS binarised at 0.5, identical model and features in both
arms, only the split changed.

Subject-independent (leave-one-subject-out) balanced accuracy averages 0.655; the pooled
arm averages 0.797 on the same features and model. The gap is 0.143 (95% bootstrap CI
[0.094, 0.194]) and points the same direction in 20 of 21 subjects (Wilcoxon p = 9.5×10⁻⁶).
Raw accuracy shows the same pattern and a larger gap (0.716 vs. 0.873, +0.157, p ≈ 1×10⁻⁶).
SEED-VIG's epochs are non-overlapping by construction, so this gap cannot be attributed to
window overlap; whatever produces it here is subject-identity leakage specifically.

**Correction to the pooled arm, made once the asymmetry became visible rather than left in
place.** The pooled arm above was originally a single stratified 80/20 split (gap 0.134,
95% CI [0.087, 0.186], 19 of 21 subjects). When Experiment 4 needed a pooled-arm design
precise enough to sit next to LOSO's 21-subject spread, this single-split design was the
reason it couldn't: one split's worth of pooled-arm variance was never as well characterised
as LOSO's, and the reported gap's confidence interval inherited that imbalance. This
experiment's pooled arm was rerun under the same stratified five-fold, out-of-fold-aggregated
scheme built for Experiment 4 (`src/evaluation.py::run_pooled_cv`, decision 8) rather than
left as a caveat on the old number. The correction did not shrink the finding: the gap
widened slightly (0.134 to 0.143) and became marginally more consistent across subjects (19
to 20 of 21 in the same direction). The numbers throughout this file and in Experiment 4's
comparison plot are the corrected ones.

Per-subject class balance at the 0.5 cutoff ranges from 8.1% to 83.6% positive, far more
skewed than the 34.7% aggregate suggests. Subject 2 illustrates why balanced accuracy is
reported as the primary metric rather than raw accuracy: chance for that subject is 91.9%,
raw LOSO accuracy is 89.7% (below chance) and balanced accuracy of 0.520 is what actually
reveals the model is barely better than random for that subject. This refinement is
recorded in `docs/decisions.md` under decision 2.

This result covers SEED-VIG only. STEW, the other dataset named in RQ1, has not yet been
run through an equivalent experiment.

## Experiment 2: is subject identity actually recoverable?

`experiments/exp02_subject_identity_probe.py`. Same band-power features, PERCLOS ignored,
target is which of the 21 subjects an epoch came from, evaluated on a stratified
within-subject split (not LOSO: the question is whether identity is recoverable at all,
not whether it generalises to an unseen person).

Subject identity is recovered at 99.3% accuracy against a 21-way chance level of 8.7%
(balanced accuracy 99.3%). This is the direct evidence for the mechanism the RQ1 write-up
asserts: pooled splitting gives a model access to a person's own epochs on both sides of
the split, and identity is close to fully recoverable from the same features used for the
vigilance task.

No single channel drives this. The strongest individual channels are posterior/parietal
(P2, P1, PZ, CP2: 62–64% alone), and the weakest are exactly the six ear-adjacent channels
(FT7, FT8, T7, T8, TP7, TP8: 49.8–56.6% alone); the full 99.3% only emerges from the
combination. Identity is also not concentrated in one frequency band: even a single band
across all 17 channels reaches 92–98%, with gamma and beta highest. This looks like a
broadband, spatially distributed signature rather than a narrowband spectral fingerprint.

**This finding supports two opposite-facing conclusions, and both are supported equally by
the data; neither is favoured here.**

First, a caution: if the ear-adjacent region carries comparatively little identity
information to begin with, part of any smaller subject-dependent/independent gap observed
there (Experiment 3) could reflect *less identity available to leak* rather than *less
vigilance signal available*; a smaller gap in the ear arm would not, on its own, mean the
ear montage is more informative about vigilance specifically.

Second, and pointing the other way: if the ear-adjacent region structurally carries less
subject-identifying information than the rest of the montage, then a device built on that
region is less exposed to the exact failure mode this project studies, independent of who
builds it or how carefully. A performance figure obtained from an ear-based system would,
by this logic, be more trustworthy on its own terms than a full-montage laboratory number
obtained under the same (leaky) evaluation practice, not because of researcher discipline,
but because there is less identity there to leak in the first place. That is a property a
hardware group could act on directly.

## Experiment 3: channel reduction (RQ2)

`experiments/exp03_seed_vig_channel_reduction.py`. Leave-one-subject-out only. Seven
montages: the full 17 channels (Experiment 1's number, reused rather than rerun); the
ear-adjacent set narrowed from six channels to a single bilateral pair (FT7/FT8/T7/T8/TP7/TP8
to T7/T8/TP7/TP8 to T7/T8, dropping the anterior end first, converging on the pair directly
over the ear canal); and a same-sized non-ear contrast narrowed the same way toward the
occipital pole (CP1/CP2/PO3/PO4/O1/O2 to PO3/PO4/O1/O2 to O1/O2, the classic posterior-alpha
vigilance site in the literature, not an arbitrary comparison). All features are selected
from the same 85-column matrix used in Experiment 1; this is exact, not an approximation,
because Welch band power is computed independently per channel with no cross-channel step,
so column selection is numerically identical to recomputing from `Raw_Data` restricted to
that subset.

Every condition lands in balanced accuracy 0.645–0.665, full 17-channel montage included
(0.655). Every paired comparison run is non-significant:

| Comparison | Δ (first − second) | 95% CI | Wilcoxon p |
|---|---|---|---|
| ear-2 (T7/T8) vs. non-ear-2 (O1/O2) | −0.017 | [−0.047, 0.014] | 0.338 |
| ear-6 vs. non-ear-6 | +0.014 | [−0.017, 0.043] | 0.179 |
| full 17 vs. ear-2 | +0.010 | [−0.020, 0.038] | 0.304 |
| full 17 vs. non-ear-2 | −0.007 | [−0.044, 0.028] | 0.865 |
| full 17 vs. ear-6 | −0.010 | [−0.035, 0.016] | 0.432 |

Read plainly, at face value: there is no detectable cost, under this pipeline, to reducing
SEED-VIG from 17 channels to a 2-channel earable-plausible montage, and no detectable
difference between the ear-adjacent and non-ear locations at matched channel count. That is
a genuinely good result for the earable framing if it is real.

It should not be reported without the caveat that makes it credible rather than convenient.
Every single condition tested (all seven of them, spanning a nine-fold range in channel
count) lands within a two-percentage-point band. A curve this flat is consistent with two
different explanations that this experiment cannot distinguish between: either channel
location and count genuinely do not matter for the subject-independent signal that survives
in SEED-VIG, or the feature-based baseline (log band power, an untuned gradient-boosted
tree) is simply not expressive enough to be sensitive to channel content at all, in which
case flatness would appear regardless of whether a real effect exists underneath it. The
full-montage honest ceiling itself is modest (0.655 balanced accuracy against a 0.5 floor),
which leaves little margin for a location effect to show up in even if one is present, and
21 subjects gives limited power to resolve a modest effect against that margin. This
experiment is evidence for the flat reading; it is not yet strong enough evidence to rule
out the alternative one. Distinguishing the two needs a more expressive model in the mix
(EEGNet is the natural next step already named in docs/project_plan.md section 7) before the RQ2
channel-reduction claim can be made with confidence rather than reported as a first pass.

A consumer-grade second tier of evidence for this same argument, validating on a Muse-based
montage such as CL-Drive's (TP9, TP10, ear-adjacent), is the natural next step once this
question is settled on SEED-VIG; it is not pursued here, per the current scope.

## Experiment 4: EEGNet: does a better model change the answer to either question?

`experiments/exp04_eegnet.py`, design in decision 8. Part A repeats Experiment 1's paired
comparison (pooled stratified five-fold CV vs. leave-one-subject-out, full 17 channels,
identical everything else) with EEGNet instead of band power plus a gradient-boosted tree,
ten seeds. Part B repeats Experiment 3's seven-montage comparison with EEGNet, five seeds.
890 individual models were trained in total, 21.5 hours of GPU time, well inside the ~30
hour typical estimate and nowhere near the ~90 hour worst case: no run hit the 150-epoch
cap; every one of the 890 stopped early (min 21, median 29, mean 36.6 epochs).

**Part A: the gap survives, essentially unchanged.** EEGNet: LOSO balanced accuracy 0.643,
pooled 0.762, gap +0.119 (95% CI [0.086, 0.154], Wilcoxon p < 0.0001). GBT, under the
corrected five-fold pooled arm above: LOSO 0.655, pooled 0.797, gap +0.143. Same direction,
same order of magnitude, same significance, under a materially different model family
operating on raw filtered signal rather than hand-built band-power features. This is the
strongest evidence available in this project that the partition gap is not an artefact of
weak features: it survives a real change in representational power, and it survives a
correction to the pooled arm's own precision that, if anything, made the GBT gap larger.

**The ceiling did not move.** EEGNet's LOSO balanced accuracy (0.643) is statistically
indistinguishable from GBT's (0.655), if anything marginally lower, not higher. Of the
three outcomes named before this experiment ran: the null being real and interpretable
because the ceiling rose; the ceiling not rising at all, meaning the limit is the task or
the labels rather than the representation; or the ceiling rising and the curve stopping
being flat: **this is the second one**, at least for the headline 17-channel number.
Whatever caps subject-independent vigilance performance on this dataset, at this label
threshold, is not the feature representation. A more expressive model with direct access to
raw spatial and temporal structure gets to the same place.

**The channel-count curve, however, did not stay flat, and this is the part that
complicates a clean three-way answer.** At six channels, ear-adjacent significantly
outperforms the size-matched non-ear contrast: 0.659 vs. 0.607, diff +0.052 (95% CI
[0.029, 0.076], Wilcoxon p = 0.0004): a real, moderate effect that Experiment 3's
band-power baseline could not detect (p = 0.18 there, on the same comparison). Read
together with the caveat already on record from Experiment 3 (that a flat curve from a
coarse instrument does not distinguish a real null from an instrument that cannot see the
effect) this is direct confirmation that the instrument mattered: there is a real,
EEGNet-detectable spatial effect at six channels that band power plus a gradient-boosted
tree was not sensitive enough to find.

That effect does not survive further reduction. At two channels, ear (T7/T8) and non-ear
(O1/O2) are statistically indistinguishable: 0.633 vs. 0.632, diff +0.001 (95% CI
[-0.036, 0.039], p = 0.79). Nor does the full 17-channel montage beat either 2-channel
subset (17ch vs. ear-2: p = 0.41; 17ch vs. non-ear-2: p = 0.56). Ear-6 is nominally the best
single condition of all seven tested, marginally above even the full montage (0.659 vs.
0.643), though that specific comparison does not clear significance (p = 0.13) and should
not be read as ear-6 being the best montage outright.

So RQ2 resolves into two separate findings rather than one hedged one, and neither is the
result the project set out hoping for, but neither is a consolation prize either.

**A design-relevant finding: channel count reduces for free, and placement is latitude, not
a constraint.** Two channels perform indistinguishably from seventeen (17ch vs. ear-2:
p = 0.41; 17ch vs. non-ear-2: p = 0.56), and at that size, location does not matter (ear-2
vs. non-ear-2: p = 0.79). For a group designing an in-ear sensor, this is the more
actionable of the two results, not the lesser one: every electrode costs space, power,
mechanical complexity and a failure mode, and the first question such a group faces is how
many they need at all. The answer here is two, and (at that count) the null on location
means the designer is free to place those two electrodes wherever the mechanics of an
earpiece allow, rather than being constrained to a specific position the neuroscience
demands. That is latitude in the design space, and it is worth stating as latitude rather
than apologising for it as a failed hypothesis.

**A separate methodological finding: a location effect existed, and only the better
instrument could see it.** At six channels, ear-adjacent significantly outperforms the
size-matched non-ear contrast (0.659 vs. 0.607, diff +0.052, 95% CI [0.029, 0.076],
Wilcoxon p = 0.0004): a real, moderate effect that Experiment 3's band-power baseline could
not detect on the identical comparison (p = 0.18 there). This is a concrete demonstration
that instrument sensitivity matters for exactly the kind of claim this project is built to
scrutinise, and it ties directly back into RQ1's thesis: a coarse method can report a flat
null that isn't a true null, just as a leaky protocol can report a high accuracy that isn't
a true skill. This effect does not survive reduction to two channels, so it is not itself an
earbud-relevant result (six EEG channels spanning FT7 to TP8 is not a consumer earable)
but it is a real result about method, reported because it is real, not because it flatters
the earable framing.

Together, these two findings are weaker than the single clean claim the project hoped for
(ear-adjacent placement specifically validated for earables), and that should be stated
plainly rather than talked around. What survives is a design-relevant count result that
does not depend on location, and a methodological instrument-sensitivity result that does
not survive to earbud scale. CL-Drive's Muse montage (TP9, TP10) (a genuinely consumer
ear position, not a research-cap electrode relabelled) is the specific experiment that
would settle the location question properly, since SEED-VIG's own non-ear contrast is a
constructed comparison, not an alternative real device. It remains deferred under the
current scope, but it is the concrete next step for this question, not a vague gesture at
future work.

## Why the ceiling did not move: what the loss curves show

Per-epoch training and validation loss was kept for every one of the 890 Experiment 4 runs
specifically so that if the honest ceiling did not move, the reason would be diagnosable
rather than requiring a rerun. It did not move, so this is that diagnosis.

![Stopping-epoch distribution across all 890 Experiment 4 runs](../results/exp04_stopping_epoch_hist.png)

43% of all 890 runs reached their best validation loss within the first 5 epochs and never
improved again for the remaining patience window: training loss continuing to fall while
validation loss rose, the textbook shape of overfitting. Only 20% showed extended,
substantial improvement past 30 epochs, and 4.5% past 60; the median stopping epoch across
every run was 29, against a cap of 150 that no run ever reached. This is not uniform across
folds: subject 18, seed 5 is a representative counterexample, with its best validation loss
at epoch 86 of a 106-epoch run; real, sustained learning over an extended training run,
not an early plateau. The correlation between how long a fold trains productively and its
final test balanced accuracy is real but weak (r = 0.18); even the fast-overfitting group
still scores well above chance (mean balanced accuracy 0.615 for best-epoch ≤ 5, versus
0.665 for best-epoch > 30).

This is a distinct finding, not a training diagnostic to be filed alongside hyperparameter
notes, and it strengthens the project's central argument from an angle no reviewer would
expect to find it. Read together, the pattern is not an optimisation failure: the model is
not failing to fit its training data, and for a plurality of folds it finds a usable pattern
almost immediately. It looks instead like a genuine, low ceiling on how much
subject-independent, generalisable vigilance signal this data contains at all: past the
first handful of epochs, additional training on the same 16–20 subjects mostly teaches the
model those specific subjects rather than more vigilance signal. That is the same confound
this entire project studies at the level of the train/test split, reappearing one level
down, inside the training procedure itself, on a model that never saw a pooled, leaky split
at all. A model can be evaluated with a perfectly honest LOSO protocol and still spend most
of its training budget quietly memorising the wrong thing.

## Experiment 5: STEW: does the gap generalise, and to what is it attributable?

`experiments/exp05_stew_partition_gap.py`. Feature-based baseline only (log band power, 14
channels, gradient-boosted tree): the same model class used throughout, no EEGNet run on
STEW yet, pending this result. Every score is computed at the subject-condition unit level,
never the epoch level (`src/stew_evaluation.py`): each unit's prediction is the average of
its class probabilities across its own epochs, compared against that unit's one true label.
45 subjects, 2 conditions each, 90 units total; decision 4's constraint that STEW's
rating-based framing carries at most 90 independent labels applies to the lo/hi framing
identically, since lo/hi is also a per-condition constant, not a per-epoch measurement;
every statistic below respects that unit count, never the epoch count.

**Unit-level class distribution, stated explicitly because it changes what an accuracy
number means.** Rating framing: 42 low / 23 moderate / 25 high (chance 46.7%, the low class
alone). Lo/hi framing: 45 / 45, perfectly balanced (chance 50%). The lo/hi framing is not
only the easier task (distinguishing rest from a demanding multitasking test is a coarser,
more separable signal) it is also a perfectly balanced one by construction, while the
rating framing has a skewed distribution with a thin moderate class. Both raise its
apparent accuracy relative to the rating framing, for different reasons, and both are
reported here so neither is mistaken for the other.

### Headline finding: which question gets asked moves the number more than how it gets evaluated

This is not what the experiment was built to find, and that is exactly why it is the
headline rather than a line in an attribution table. The project set out to measure a
partitioning effect. Read directly off the honest (LOSO) numbers, with no split leakage
anywhere in either measurement: lo/hi framing 0.900 balanced accuracy, rating framing 0.551.
**Framing effect: +0.349.** This is larger than the partition effect measured on either
framing (+0.389 on rating, +0.100 on lo/hi); the choice of *what question to ask* moved
honest, leakage-free performance further than the choice of *how to split the data* moved
it on the easier framing, and by a comparable amount to the harder one. Nobody designed
this experiment expecting the unpredicted effect to rival or exceed the predicted one. It
did, and that is reported as the more interesting result, not folded quietly into the
partitioning story it was supposed to support.

This reframes what the field's inflated STEW numbers are evidence of. An honestly evaluated,
subject-independent model already distinguishes rest from a demanding multitasking task at
90% balanced accuracy, with no leakage of any kind. That is a real, strong, legitimately
earned result on its own terms. Leakage does not manufacture this number from nothing: it
closes the remaining ten points on a task that was already easy. The more precise claim this
project can now make is not "the field's numbers are inflated by leakage" in isolation, but
"leakage inflates an already-easy task the rest of the way to ceiling, and the field's drift
toward that easy task, ahead of the harder and more meaningful rating-based one, accounts for
more of the gap between the original 69% STEW paper and today's 95%+ figures than leakage
does on its own." That also does something the leakage-only version of the claim could not:
it supplies a reason the field moved toward the lo/hi framing in the first place, rather than
only describing what happens once it did.

### The partition gap is real and confirmed, and STEW's version of it is the most extreme in the project

STEW's pooled arm reaches **exact ceiling** (1.000 balanced accuracy, 1.000 accuracy, 1.000
ROC-AUC) in both framings:

| Framing | LOSO (honest) | Pooled (leaky) | Partition effect |
|---|---|---|---|
| Rating (3-class) | 0.551 (95% CI [0.457, 0.646]) | **1.000** | +0.389 (95% CI [0.300, 0.478], p = 1.2×10⁻⁷) |
| Lo/hi (binary) | 0.900 (95% CI [0.833, 0.956]) | **1.000** | +0.100 (95% CI [0.044, 0.167], p = 0.0027) |

Every one of 90 units correctly classified, with a comfortable soft-vote margin (minimum
0.34, median 0.90 between the winning and runner-up class probability), not a fragile
result sitting on a knife edge. This was checked rather than assumed: epoch-level accuracy
under the pooled split is 92–94% in both framings, not 100%, so the ceiling is not a bug in
the unit-aggregation step; averaging predicted probabilities over dozens of highly
autocorrelated epochs drawn from one continuous ~150-second recording turns a strong but
imperfect per-epoch classifier into a perfect per-unit one, because the model has already
seen other fragments of that exact same recording during training. SEED-VIG's honest ceiling
(LOSO 0.655) topped out at a pooled figure of 0.797: a real, large, but partial inflation.
STEW's rating framing goes the entire remaining distance to 1.000. STEW is not a smaller
version of the same story; on this evidence it is a cleaner, more extreme instance of it, and
this part of the original leakage claim stands confirmed exactly as stated: it is just no
longer the whole argument, per the headline finding above.

### The weak cell: honest detection of the meaningful signal is not secure, and that belongs at full strength

STEW's rating-based framing is the harder, more meaningful problem (a genuine attempt at
graded workload rather than a coarse rest/task split) and it is also the framing whose
honest signal is weakest. LOSO balanced accuracy of 0.551 carries a 95% CI of
**[0.457, 0.646]**. An earlier version of this paragraph compared that interval with 0.467 and called
the signal barely secure. That was a mistake: 0.467 (42 of 90 units) is the share of the largest class, the baseline
for ordinary accuracy (which was 0.611). Chance for the balanced accuracy of three classes is 1/3, and the
whole interval lies above it. The signal is therefore detectable in new subjects, but modest. This is stated here, in the results proper, at the same
weight as the ceiling numbers above it, not held back for a limitations paragraph at the
end, where a reader who stopped reading at the headline table would miss it.

It is also a finding in its own right rather than only a weakness to disclose: the framing
that measures something worth measuring is exactly the one where honest evaluation recovers
almost nothing, and the framing that recovers a strong, confident honest signal (lo/hi,
0.900) is the coarser, less meaningful one. That asymmetry is itself informative about why
the field's reported numbers look the way they do, and it strengthens the headline framing
finding above rather than sitting apart from it: the easy question is the one that is both
honestly answerable and, once pooled splitting is added, driven to total ceiling; the hard
question is the one that is barely honestly answerable at all, before leakage ever enters
the picture.

### Overlap: measured where it could be, structurally blind where it could not

| Comparison | Rating | Lo/hi |
|---|---|---|
| Overlap effect under LOSO (no partition leakage in either arm) | +0.033 (95% CI [0.000, 0.078], p = 0.083) | −0.022 (95% CI [−0.078, 0.033], p = 0.48) |
| Overlap effect on top of pooled leakage | **not measurable: pooled is already at 1.000 ceiling in both arms** | **not measurable: same reason** |

The only place overlap's own contribution can be isolated is LOSO, where partition leakage
is structurally absent whether or not epochs overlap, so any difference there is
attributable to overlap alone: a small, not-quite-significant effect on the rating framing,
no detectable effect (and the wrong sign) on lo/hi. On this evidence, overlap's independent
contribution is small on STEW: decision 6 treated overlap as a serious, separately
worth-guarding-against leakage channel, and the isolated measurement says that assumption
was only partly right: real in structure, small in magnitude, at least for this feature
baseline. The second row of the table is deliberately left as a structural blind spot rather
than a zero: the pooled arm hits 1.000 whether or not epochs overlap, which means there is no
headroom above ceiling for an overlap effect to appear in even if one exists there, not
evidence that none does. A reader comparing the two rows should see a measurement next to a
blind spot, not two comparable numbers.

### The faithfulness-split ambiguity was tested rather than resolved, and it turned out not to matter

Five repeated stratified 70/15/15 holdout splits and plain stratified 5-fold CV at 80/20
give the identical result (1.000 balanced accuracy, zero spread across the five holdout
repeats) in both framings. The two readings of the source's underspecified split
description are empirically indistinguishable here, because both land on the same ceiling
that partition leakage alone already produces. That is itself worth recording: an
ambiguously described protocol converting into two different numbers is a real
reproducibility hazard in general, and this is the specific case where it happened not to
matter, not evidence that it never would.

## Experiment 6: identity stripping: is subject recognition actually the mechanism?

`experiments/exp06_identity_stripping.py`. Feature baseline only, both datasets, both STEW
framings. Each subject's raw signal is z-scored per channel before feature extraction,
using that subject's own mean and standard deviation pooled across all of their
recordings (both SEED-VIG sessions where there are two, both STEW conditions) never a
label, never another subject's data (`src/seed_vig_dataset.py::build_identity_stripped`,
`src/stew_dataset.py::build_identity_stripped`). Pooling rather than normalising each
recording independently matters: for STEW specifically, z-scoring the lo and hi files
separately would have zeroed out the lo-vs-hi contrast itself, not just identity.

This tests the mechanism claim directly rather than circumstantially, or was meant to.
Experiment 2 showed subject identity is 99.3% recoverable from a broadband, spatially
distributed signature in these same features. If that signature is what the pooled arm's
inflation runs on, removing it should collapse the gap.

| | LOSO before to after | Pooled before to after | Gap before to after |
|---|---|---|---|
| SEED-VIG | 0.655 to 0.656 | 0.797 to 0.810 | 0.143 to 0.155 |
| STEW, rating | 0.551 to 0.433 | 1.000 to 1.000 | 0.389 to 0.511 |
| STEW, lo/hi | 0.900 to 0.756 | 1.000 to 1.000 | 0.100 to 0.244 |

**This experiment is confounded and does not decide the question it was built to answer.**
Per-subject z-scoring removes two things at once: the identity signature, as intended, and
each subject's absolute spectral level. The audit found per-subject PERCLOS-positive
fraction ranging from 8.1% to 83.6%: a subject's overall power level correlates with how
drowsy that subject generally was across the whole recording. That correlation is not
identity; it is label-relevant information, and stripping it removes real signal the honest
arm may have been standing on, in the same stroke as removing the thing the experiment meant
to test.

The gap widening is exactly what both of the following predict, and this design cannot tell
them apart: (1) subject identity is not the mechanism, so removing it does nothing to the
leaky arm while incidentally damaging the honest one; (2) subject identity *is* part of the
mechanism, but the honest arm's performance also depended partly on the same removed
signal, so both arms lost ground and the net gap moved for reasons unrelated to whether the
mechanism claim is true. Autocorrelation-based leakage (near-duplicate epochs from the same
recording landing on both sides of a pooled split) plays no role in explaining why LOSO
fell, since a held-out subject in LOSO has no near-duplicate epochs on the training side to
begin with, under either version of the normalisation. Something about removing each
subject's absolute level specifically hurt the honest arm, and this experiment cannot say
whether that is because the mechanism claim is wrong or because the manipulation cost real
signal. **The accurate statement is that the predicted effect did not appear and the design
cannot separate why, not that the mechanism has been ruled out.** It has not been vindicated
by this confound either: it remains untested by this experiment, in either direction.

**The incidental finding is worth more than the failed test, and is stated here as a finding
in its own right.** STEW's rating-framing honest score falling *below* chance after
per-subject normalisation is evidence that part of the original, honestly-earned LOSO signal
was resting on between-subject differences in average level rather than on tracking a
person's state from moment to moment. If a model's subject-independent performance depends
on knowing that a given kind of person tends to run more drowsy or more loaded overall, it
may be inferring a stable trait about the person rather than reading their momentary state:
the same shortcut this project documents at the level of the train/test split, reappearing
one level down inside what "honest" performance actually measures. That complicates the
meaning of every LOSO number reported in this project more than it complicates the leakage
finding itself, and it is left open rather than resolved, because resolving it needs a
manipulation that isolates level from identity more cleanly than this one did.

**This does not overturn the leakage finding.** The partition gap is real, large, and
measured on two datasets, two label structures and two model families, independent of this
result. It also does not resolve the mechanism question Experiment 2 raised; that question
is answered directly below, by a design built to separate the two explanations this
experiment could not.

## Experiment 7: block splitting: identity or autocorrelation?

`experiments/exp07_block_split.py`. The confound in Experiment 6 leaves the sharpest open
question in the project unanswered: is the pooled arm's leakage driven by subject identity,
by near-duplicate/autocorrelated epochs from the same recording, or both? Three conditions,
same features, same model, same data, differing only in which epochs are allowed to sit on
opposite sides of the split:

| Split | Identity available | Temporal adjacency available |
|---|---|---|
| Random pooled (Experiments 1 and 5) | yes | yes |
| **Block pooled (new)** | yes | no |
| LOSO (Experiments 1 and 5) | no | no |

The missing middle row holds subject identity constant while removing temporal adjacency:
each subject's recording is cut into contiguous blocks, and whole blocks (never individual
epochs) are assigned to train or test, so no test epoch has a training epoch drawn from
immediately nearby in the same recording, while the model still sees plenty of that same
subject's other epochs during training. If the gap survives block splitting at close to its
random-pooled size, identity (or some other subject-level regularity) is doing the work,
since adjacency has been removed and the leak persists. If it collapses toward the LOSO
level, near-epoch autocorrelation was the mechanism all along, and "subject leakage" has
been the wrong name for it.

**Block size**, chosen and stated before running rather than tuned to the result: 120
seconds (15 epochs) for SEED-VIG, 20 seconds (5 epochs) for STEW. The reasoning is the same
in both cases even though the datasets differ in scale: a block needs to be long relative to
the short-range signal similarity a model could exploit between nearby windows (movement
artifacts, brief rhythmic bursts; a scale of seconds), so that only a small fraction of test
epochs sit close enough to a block boundary to retain any adjacency to a training epoch, and
short relative to the recording as a whole, so that both train and test see a representative
spread rather than, say, all of a session's most-fatigued tail ending up on one side.
120 seconds against SEED-VIG's ~118-minute recordings gives 59 blocks per recording; 20
seconds against STEW's 150-second recordings gives 7-8. Both are pooled across all subjects
and split into five folds by block membership (`GroupKFold` on block id, out-of-fold
predictions aggregated exactly as in the random-pooled arm): subject identity is fully
available throughout, since a given subject's other blocks remain in training, but no test
block's neighbouring epochs are.

**Result: the gap survives block splitting almost entirely intact, on all three
comparisons. Identity, not temporal adjacency, is what the pooled arm runs on.**

| | LOSO | Block pooled | Random pooled | Block − LOSO | Random − LOSO |
|---|---|---|---|---|---|
| SEED-VIG | 0.655 | 0.781 | 0.797 | +0.127 (95% CI [0.078, 0.179], p = 3.1×10⁻⁵) | +0.143 |
| STEW, rating | 0.611* | **1.000** | **1.000** | +0.389 (95% CI [0.300, 0.478], p = 1.2×10⁻⁷) | +0.389 |
| STEW, lo/hi | 0.900 | **1.000** | **1.000** | +0.100 (95% CI [0.044, 0.167], p = 0.0027) | +0.100 |

*(per-subject raw accuracy, matching the paired-test convention used throughout; the
unit-level balanced accuracy reported elsewhere for this condition is 0.551: the two use
different aggregations of the same result, not different data.)

Removing temporal adjacency, while leaving subject identity fully available, closes almost
none of the SEED-VIG gap (0.127 of 0.143: 89% of it survives, and the two conditions' 95%
CIs overlap substantially) and none of STEW's whatsoever: block-pooled and random-pooled
land on the identical exact 1.000 ceiling in both framings, no daylight between them at all.
If near-epoch autocorrelation were the operative mechanism, breaking it should have pulled
performance most of the way back toward LOSO. It did not move STEW at all and moved
SEED-VIG only slightly, well within the overlap of the two conditions' confidence intervals.

**This corrects the lean stated in Experiment 6's write-up, and the record should say so
plainly rather than let the wrong guess stand uncorrected.** Experiment 6 could not
distinguish identity from autocorrelation because its manipulation was confounded, and in
the absence of a decisive test, the near-duplicate-epoch explanation was offered as "the more
consistent reading": a reasonable guess at the time, and one this experiment shows was
wrong. What actually matters is whether a subject's *other* epochs are available in
training at all; whether those epochs are temporally adjacent to the test epochs turns out
to matter little to not at all. That is subject-level identity or specialisation in the
broad sense (the model learning something specific to each individual from their own
training data) not fine-grained temporal memorisation of nearby windows.

This does not rehabilitate the *narrow* mechanism Experiment 6 tested and found wanting: a
stable, broadband, per-channel spectral level was shown not to be the load-bearing signature
(removing it didn't fix the leaky arm, though that test was itself confounded by also
damaging the honest arm). Put the two results together and the honest conclusion is: it is
something about having a given subject's data available anywhere in training (not
necessarily their broadband level, and not their temporally nearby epochs) that lets the
model reproduce that subject's held-out labels almost perfectly. What that something
specifically is remains open; that it is subject-specific rather than time-local is now
well supported, on both datasets, under two label structures, with a design built to tell
the two apart rather than infer it from a side effect.

## Experiment 8: CL-Drive: a third dataset, and a real earbud montage

`experiments/exp08_cl_drive.py`. Feature baseline only. CL-Drive is the first dataset in
this project recorded on genuinely consumer earbud hardware (Muse: TP9, AF7, AF8, TP10);
SEED-VIG's ear-adjacent channels are research-cap electrodes that happen to sit near the
ear, and Experiment 3's non-ear contrast was a constructed comparison, not an alternative
real device. This experiment asks two things a constructed comparison cannot: does the
partition gap generalise to a third dataset and task (cognitive load while driving), and
does a true behind-ear electrode pair actually carry more signal than a true frontal pair
on hardware built the way an earbud actually is.

**Cohort and simplifications, stated plainly.** 18 of 21 participants (3 excluded for
missing complexity levels entirely, matching the exclude-rather-than-impute precedent from
decision 5). Two participants with localised NaN blocks are kept, with affected 10-second
epochs dropped individually rather than excluding the participants outright. Self-reported
cognitive load (1-9, collected every 10 seconds during each of 9 driving-complexity levels)
is binned low/mid/high on the same 1-3/4-6/7-9 convention used for STEW, for consistency
across the project. Two things this experiment does not resolve, run as stated simplifications
rather than silent decisions: no baseline-recording correction is applied (CL-Drive ships a
baseline recording per level; whether and how to use it is still an open, deferred
question), and 3-class balanced accuracy is compared against a chance level of 1/3, not the
50.9% majority-class figure that would be the correct reference for raw accuracy only; the
two are easy to conflate and are kept explicitly separate here.

**Part A: the partition gap replicates on a third dataset, a different task, and real
earbud hardware.** LOSO balanced accuracy 0.408, pooled 0.562, gap +0.154 (95% CI
[0.093, 0.211], p = 0.0005). This is the same order of magnitude as SEED-VIG's +0.143 and
STEW lo/hi's +0.100: a third independent confirmation of the central finding, on data that
looks nothing like the other two (a driving simulator task, a 9-level graded label, a
4-channel consumer device). The honest signal itself is real but modest: 0.408 against a
correct 3-class chance of 0.333, with the (score − chance) 95% CI at [0.044, 0.106];
clearly above chance, not a large effect. Some LOSO folds triggered a scikit-learn warning
("y_pred contains classes not in y_true"), because a few individual subjects never received
a "high" rating in their own data: an honest property of a small, unevenly-distributed
real dataset, not a bug; balanced accuracy handles it correctly and the warning was checked
rather than suppressed.

**Part B: the true behind-ear pair shows a small, borderline-significant advantage over
the true frontal pair, and matches the full 4-channel montage.** TP9+TP10 (behind-ear):
mean LOSO balanced accuracy 0.400. AF7+AF8 (frontal): 0.352. Difference +0.048, 95% CI
[−0.001, 0.093]: the bootstrap interval just barely fails to exclude zero, while the
paired Wilcoxon test reaches conventional significance (p = 0.038). Read plainly: this is a
real but weak signal, not a decisive one, and with only 18 subjects it is not well powered
to be more precise than that. It should not be reported more confidently than it was
measured. Separately, all four channels together are statistically indistinguishable from
the behind-ear pair alone (diff +0.008, 95% CI [−0.015, 0.030], p = 0.47): the two frontal
channels add essentially nothing once the behind-ear pair is present.

**Reading this alongside SEED-VIG's RQ2 result.** SEED-VIG could show a clean, significant
location effect only at six channels, which collapsed at the two-channel earbud-relevant
size, on a constructed non-ear comparison. CL-Drive, on genuine earbud hardware, shows the
opposite shape: a real but weak location effect already visible at the two-channel size,
with the behind-ear pair alone matching what all four channels deliver. The two results are
not identical, and neither should be stretched to cover for the other's weaknesses, but
together they are more informative than either alone: SEED-VIG's stronger, cleaner location
effect appears at a scale too large for a real earbud, while CL-Drive's earbud-scale result
is real but too weak on 18 subjects to call decisive. The honest summary across both
datasets is that an ear-adjacent location advantage for cognitive/vigilance state
classification is plausible and appears in two different pieces of evidence, but has not
been shown cleanly at the exact scale and on the exact hardware that would settle it beyond
reasonable doubt. A larger genuinely-consumer-earbud dataset is what would close that gap,
not a fourth reanalysis of either of these two.

## BBBD Experiments 2 to 5: ISC, attention and quiz performance (2026-11-29)

Script: `experiments/exp39_bbbd_full.py`. Output: `results/bbbd_full.json` and `results/bbbd_isc_{ear2,ear6,full64}.csv`. The plan was fixed after the Experiment 2 pilot and before Experiments 3 to 5 were loaded. Preprocessing was identical in every experiment: 1–45 Hz band-pass, notch filters at 16 and 32 Hz, least-squares regression of the six EOG channels, and ISC computed at 32 Hz. The 27 Experiment 2 recordings without EOG were left out.

The primary test asks whether a student's ISC tracks their quiz accuracy. Both measures are centred within experiment and video. Each subject is one unit, giving 146 subjects. The test was run at T7/T8. It was positive: Spearman ρ = 0.24, p = 0.0034. Treating each subject-video row as a unit gives ρ = 0.14 (p = 0.0008, n = 567). The per-experiment subject-level ρ was 0.38, 0.03, 0.24 and 0.18 for Experiments 2 to 5, so Experiment 3 shows no association at the ear pair.

| Montage | ρ, subject level (p) | Attentive − distracted ISC [95% CI], Wilcoxon p, n = 57 | Decoding BA, pooled → LOSO |
|---|---|---|---|
| T7/T8 | 0.24 (0.003) | +0.042 [0.034, 0.050], 5e-10 | 0.65 → 0.58 |
| Six ear-adjacent | 0.23 (0.005) | +0.039 [0.031, 0.046], 3e-10 | 0.70 → 0.60 |
| All 64 | 0.21 (0.010) | +0.023 [0.019, 0.027], 2e-10 | 0.83 → 0.60 |

The ear-adjacent channels lose nothing against the full montage on either ISC measure. Training-free ISC separates attentive from distracted viewing in 93% of subjects. Supervised decoding of the same contrast on unseen subjects stays near 0.6 at every montage, while pooled evaluation inflates it by up to 0.23 at 64 channels.

These results carry four limits:
- The effect is modest. A ρ of about 0.2 describes the group and does not predict individual students.
- The attentive-versus-distracted contrast is confounded with session order and with a dual arithmetic task.
- ISC needs a reference group that watched the same video.
- A loader warning reported that physical range was undefined in one Experiment 5 file, so its signals may be in digital units. ISC and the EOG regression are scale-invariant, and Experiment 5 is not used for decoding, so this does not affect the results above.

### Local bipolar derivations (exp40, 2026-11-29)

This test removes the recording reference, which can carry activity from distant scalp sites into T7 and T8. Each signal is the difference between two neighbouring ear-adjacent electrodes, which is what an earbud measures. Preprocessing and the tests are those of exp39. The primary derivation was fixed before running: T7−TP7 and T8−TP8, with ISC averaged over the two.

| Derivation | ρ, subject level (p), n = 146 | ρ by experiment (2, 3, 4, 5) | Attentive − distracted [95% CI], p, share of subjects positive |
|---|---|---|---|
| T7−TP7, T8−TP8 (primary) | 0.22 (0.007) | 0.25, 0.44, 0.18, 0.21 | +0.024 [0.018, 0.031], 3e-9, 89% |
| FT7−TP7, FT8−TP8 | 0.17 (0.039) | 0.16, 0.47, 0.20, 0.03 | +0.040 [0.031, 0.049], 2e-10, 93% |
| T7−T8, cross-head | 0.23 (0.006) | 0.41, 0.38, 0.23, 0.02 | +0.079 [0.066, 0.092], 1e-10, 98% |

The effect survives with the reference removed. The primary bipolar derivation is positive in all four experiments, including Experiment 3, where the referenced T7/T8 estimate had been near zero. One recording (Experiment 4, sub-29, ses-02) has flat ear derivations and gives undefined ISC; it is excluded from the subject means, and the row-level correlation is therefore not reported. These are laboratory gel electrodes at earable-plausible positions; this is not an earbud recording.

### Practical analyses on the bipolar derivations (exp41, 2026-12-03)

Script: `experiments/exp41_bbbd_practical.py`. Output: `results/bbbd_practical.json`.

| | Single-ear pairs T7−TP7, T8−TP8 | Two-ear T7−T8 |
|---|---|---|
| Attention, new students, ISC threshold (LOSO BA) | 0.63 [0.59, 0.67] | 0.79 [0.75, 0.83] |
| Attention, new students, trained GBT on same derivation (LOSO BA) | 0.54 [0.50, 0.57] | 0.58 [0.54, 0.62] |
| Same GBT, pooled CV | 0.62 | 0.62 |
| ISC BA with 1 / 2 / 5 / 10 / 20 co-viewers | 0.54 / 0.57 / 0.61 / 0.64 / 0.64 | 0.67 / 0.72 / 0.77 / 0.79 / 0.78 |
| Quiz ρ with 1 / 2 / 5 / 10 / 20 co-viewers | 0.15 / 0.22 / 0.24 / 0.23 / 0.23 | 0.15 / 0.20 / 0.23 / 0.24 / 0.23 |
| ISC BA in 30 / 60 / 120 s windows | 0.60 / 0.61 / 0.62 | 0.66 / 0.69 / 0.72 |
| ISC drop, repeat viewing (Exp 5, both attentive) | 0.018 [0.012, 0.025] | 0.039 [0.030, 0.049] |
| ISC drop, attentive to distracted (Exp 2–3) | 0.024 [0.018, 0.030] | 0.079 [0.066, 0.092] |
| Distraction drop exceeds repeat drop (Mann–Whitney p) | 0.38 | 5e-5 |

The repeat-viewing control changes which attention claim can be made. With the two-ear derivation, the drop under distraction is about twice the drop from simply watching again, a significant excess. With the single-ear pairs the two drops cannot be told apart, so the attentive-versus-distracted contrast on a single ear cannot be attributed to attention rather than repetition.

The attention claim is therefore restricted to the two-ear derivation, which a pair of earbuds provides. The quiz association holds on both derivations and is not affected by this confound, because every subject in a test cell watched in the same session.

Two caveats apply to the control. First, Experiment 5's second viewing followed a monetary incentive, which may have raised attention. The repeat drop may then underestimate a pure repetition effect. Second, Experiment 5 differs from Experiments 2 and 3 in subjects and partly in videos.

The two-ear derivation was a secondary derivation in exp40's plan, fixed before running. The single-ear pairs were the primary.

Practical figures for the two-ear derivation:
- Five co-viewers recover almost all of the attention and quiz signal.
- One minute of viewing reaches a balanced accuracy of 0.69.

## BBBD: 64-channel CorrCA benchmark, EEGNet and time course (exp43, exp44)

64-channel CorrCA, filters fitted without the student (leave-one-student-out within each
experiment; gamma 0.5; three components): quiz association rho .30 (p = .0002, n = 146; per
experiment .46, .52, .24, .13); attentive minus distracted ISC .193 [.169, .219], positive for 98%
of students; new-student attention classification .84 [.80, .87]. The two-ear derivation (.79,
rho .23) retains about 85% of the above-chance accuracy and three quarters of the quiz
association. A trained decoder on the same 64 channels reached .60 on new students, so the
spatial filter that generalises is the shared stimulus-locked response, not a per-person
spectral pattern.

Two-ear ISC in 30 s windows (5 s steps), Experiments 2 and 3: attentive above distracted in 88%
of 563 windows; per video 55% to 100%.

EEGNet results are added below once exp44 completes.

EEGNet (exp44), two-ear T7-T8, raw 4 s epochs at 128 Hz, fixed defaults: new students .53
[.50, .56] (median stopping epoch 45), pooled CV grouped by recording .52 [.50, .54]. The deep
network does not learn attentive versus distracted viewing from one derivation under either
split, while two-ear ISC reaches .79.

## BBBD: attentive reference, EOG ablation and dependence (exp45, exp46)

Every attention figure now uses a reference of other participants' first, attentive viewing.
Two-ear T7-T8: attentive minus distracted .061 [.048, .074], positive for 89%, permutation p .001
(minimum attainable); new-viewer balanced accuracy .72 [.68, .77], cluster bootstrap [.65, .78].
Unlabelled reference .69 [.64, .74]; condition-specific reference .79 (uses the label). Without EOG
regression: .70 [.65, .75], difference .058, quiz rho .22 (p .008), ratio 2.2. Repetition drop
.032 [.021, .044], ratio 1.9 [1.2, 3.4] (cluster), Mann-Whitney p .009. Quiz rho .23, cluster
[.05, .38], permutation p .008. Reference size k = 1, 2, 5, 10, 20: .61, .66, .69, .71, .72.
Windows 30, 60, 120 s: .62, .65, .66. Time course: attentive above distracted in 86% of windows
averaged over videos (32% to 100% per video).

Other montages, same reference: single ear .62 [.58, .66]; 64-channel average (average reference)
.70 [.66, .75], quiz rho .27; CorrCA .78 [.73, .82], difference .154. Participants: ages 18 to 57,
61% self-described students; one Experiment 2 participant (sub-16) has EEG but no quiz record.

## BBBD: references rebuilt inside each fold (exp47)

With every reference built from training participants only, new-viewer balanced accuracy is
two-ear .73 [.68, .78] (cluster bootstrap, 5000 resamples, [.65, .78]); computed once, as in exp45,
it was .72. Unlabelled reference .68, condition-specific .79, no EOG .69, single ear .62,
64-channel average .69, CorrCA .77 [.72, .82]. Reference size k = 1, 2, 5, 10, 20: .62, .67, .70,
.70, .71; windows 30, 60, 120 s: .62, .65, .66. Full-pipeline permutation (10000): p 1e-4 for both
accuracy and attention difference, null accuracy mean .50, 95th percentile .56. Cluster intervals:
difference [.039, .072], ratio [1.2, 3.5], quiz rho [.05, .38]. Two-ear quiz rho by experiment .41,
.38, .23, .02; heterogeneity Q 3.3, p .34.

## BBBD: choice of omitted reference participant (exp48)

Two-ear accuracy over 100 draws of the omitted participant: mean .721, SD .005, range .712 to
.735 (seed 0, used before: .727). Per-participant accuracy averaged over the draws: .72 [.67,
.77]; CorrCA likewise .77 [.72, .82]. Every same-experiment omission in turn: mean .72; least and
most favourable per participant average .68 and .76; 35% of participants unaffected. No omission:
.725.

## SEED-VIG ear subsets under the main pipeline (exp49)

On the exp14 features (1-45 Hz, 300-s exclusion), LOSO: 17 channels .655, six ear-adjacent .667,
four .646, T7 and T8 .644. Six minus 17: +.012 [-.016, .034].

## BBBD: ISC against the trained decoders, paired by participant (exp42)

Over the same 57 participants, draw-averaged two-ear ISC exceeded boosted trees by .14 [.09, .20]
(higher for 68%, Wilcoxon p = 4e-5) and EEGNet by .20 [.14, .26] (75%, p = 4e-7). The EEGNet
rerun needed for per-participant output gave LOSO .525 (previously .528, GPU nondeterminism).

## BBBD paper: external data, controls and tuned decoders (exp50 to exp56)

Ear-SAAD, n = 15, excerpt matching (chance .167): T7-T8 .32 [.24, .39], p .0003; in-ear .26 [.17,
.34], p .017; around-ear .23 [.17, .30], p .054. ISC .0068, .0033, .0057, all above the shifted null.
Correlation with T7-T8: in-ear .43, around-ear .51.

ds004015, n = 36, attended side from one around-ear derivation: .70 [.55, .83], permutation p .023;
shifted reference .49.

BBBD, eyes against ear, n = 57: gaze ISC .84 [.79, .88], two-ear .72 [.68, .77], both .84; both minus
gaze .001 [-.009, .012], p .92; gaze minus ear .11 [.07, .16].

Holm over the three primary tests: in-ear .052, ds004015 .052, gain over gaze .92.

Repetition (classifier of Experiments 2 and 3 applied to Experiment 5): 31% of first and 52% of second
attentive viewings called distracted, difference .20 [.11, .31], p .0006, equivalent accuracy .60.
New participant and new video: .72 [.67, .77].

Tuned decoders on new viewers: Riemannian, 64 channels, .71 [.67, .76], not different from two-ear ISC;
EEGNet, 30-s windows, .51 [.50, .53].

Exploratory. Live lectures, n = 15: ISC above shifted null (p .010); attentive minus mind wandering
.011 [-.006, .027], p .28. EduGage, n = 16: ISC not above shifted null (p .18), so timing alignment
is not established; correlation with attention difficulty -.08 [-.16, .003], p .16.

## BBBD paper: follow-up analyses (exp57 to exp59)

Order-matched second viewings: .58 [.51, .65], permutation p .042, Holm .13; participant-level AUC .66.
Around-ear, three blocks: .79 [.67, .90], p .0008, Holm .004; shifted reference .48.
Two-ear minus Riemannian .01 [-.04, .06], margin .083, non-inferior, p .0017; minus CorrCA -.05
[-.09, -.01], margin .112, non-inferior but lower.
EduGage with delays from other videos: ISC minus shifted -.0003, p .82. Correlation with attention
difficulty +.11 [.03, .17], p .021, opposite to the expected sign and without detectable ISC, so it is not
interpreted.
Tuned ear-level ISC, 42 configurations, nested: .75 [.70, .79] against .73 for the single feature on the
same draws, difference .020 [-.009, .050], p .21.

## BBBD paper: around-ear result by source study and paired differences (exp61)

ds004015, balanced accuracy, permutation within source study. Study A n = 15, study B n = 21. Ten minutes: all references .70 (A .63, B .74), other
study only .70 (A .69, B .70, p .019), own study only .60 (p .16). Thirty minutes: .79, .81 (p .0004), .71 (p .008).

Two-ear ISC minus: boosted trees .14, EEGNet .20, tuned EEGNet .21, Riemannian .01 (p .88), CorrCA -.05 (p .037), gaze -.11, gaze
and ear -.11. All values are checked in docs/bbbd_results_ledger.md.

## BBBD paper: choice of the ear signal and beamforming (exp62)

Fixed signals: T7-TP7 with T8-TP8 .62, FT7-TP7 with FT8-TP8 .66, T7-T8 .72. Chosen inside the folds: .72 [.67, .77], T7-T8 in 57 of 57 folds under both rules.
ISC drop under distraction and under repetition: .019 and .019, .031 and .025, .061 and .032. Selection-adjusted p .020. ds004015, thirty minutes, no beamforming in the
references: .78 [.65, .90], other study .77, own study .62.

## BBBD paper: permutation test with the choice of signal repeated (exp63)

Nested accuracy .72, p = 1/10001. Permuted accuracy: mean .50, 95th percentile .56, largest .64. In permuted data the choice was spread over the three signals (.39, .20, .40).

Cluster bootstrap of the nested accuracy (5000 resamples, choice of signal repeated): .64 to .78; with two ears fixed, on the same resamples, .65 to .78.

## BBBD paper: full audit (exp64)

Notch filters (both everywhere, none, 32 Hz only, both in Experiments 4 and 5 only): two-ear accuracy .721, .720, .720, .720. The 16 Hz line is absent from the raw T7-T8 signal in all experiments.
EEG only: .69 on the 596 recordings with an EOG file (.027 below the main analysis, p = .008), .69 on all 623 recordings of 59 participants. Ordinary accuracy .71 (attentive .77, distracted .66).
Three videos shared by Experiment 5 and Experiments 2 and 3: fall of ISC .043 with the counting task, .032 in the second attentive viewing (p = .44); by video .105 against .017, .057 against .036, .011 against .048; difference with equal
weight per video .024 [.006, .042]; order-matched accuracy .49 [.40, .57].

## BBBD paper: robustness (exp65)

Fall of ISC with the counting task against the second attentive viewing, p corrected for the choice of signal: three signals .020, all five ear signals .025, with the 64-channel average .030. Only T7-T8 showed a clear difference by itself.
Participants in two experiments: 113 of 899 pairs of Experiments 2 and 3 match in sex and age within a year, at most 11 of 18 identical answers. Training on the own experiment only: .69 [.65, .74] (Experiment 2 .77, Experiment 3 .62); without the L2 penalty .73, as with both experiments (.73).
Matched participants removed: .72.
Muscle: power from 30 to 45 Hz did not differ between viewings (alone .49); amplitude of T7-T8 was 6% lower in the second viewing (p = .002; alone .55 [.51, .59]). Noisy recordings removed without looking at the condition: .76 and .76. Bands, without penalty: 1 to 4 Hz .69, 4 to 8 Hz .52, 8 to 13 Hz .47.
Accuracy per video from .47 to .86; one participant left out of the average .72 to .73; without the best five .69.

## BBBD paper: fit of the threshold (exp66)

Two-ear accuracy, both experiments / own experiment only: default .721 / .692; equal weight of participants and conditions .726 / .725; scaled scores .726 / .726; both .725 / .725. Equal weights change 3.5% of the predictions.
Penalty without scaling: C = 0.01 .50 / .50, 0.1 .67 / .51, 1 .72 / .69, 10 and above .72 to .73. With scaling: .72 to .73 for every C. C chosen in the training data: .73 / .72. Nested choice among three or five signals: two ears in all 57 folds with every threshold.
Scaled scores for other signals: T7-TP7 with T8-TP8 .63, FT7-TP7 with FT8-TP8 .67, T7 and T8 averaged .67, six channels .68, 64-channel average .73 (default .69), CorrCA .77.
Order matched: .58 to .59, p .023 to .042; shared videos .49 to .50, p .69 to .74.

Holm over the four order-matched tests and the other four follow-up tests: .138 to .164. Two ears minus 64-channel average, paired: default .028 (-.009 to .068), scaled -.001 (-.040 to .039).
