# Novelty Assessment: N1–N5 Against the Literature Pass

This document synthesises the eight-batch literature pass recorded in `related_work_log.md`
(the original eight-category review plus batches B1–B8) into a decision about which novelty
directions this project should pursue. No new searching was done for it. Every prior-work
citation below is given as it appears in the log, including the log's own `[VERIFY]` caveats
where they matter. Where this assessment goes beyond the log, for example on feasibility with
the data actually on disk, it says so and gives the reason.

The five directions are:

- **N1**: decomposing the pooled-vs-honest gap into a subject-identity component and a
  temporal-adjacency component (Experiments 6 and 7 already do this in part).
- **N2**: calibration-budget curves, meaning performance against the number of labelled
  target-subject epochs, starting from an honest subject-independent baseline.
- **N3**: subject-invariance methods evaluated across the full protocol ladder (pooled, LOSO,
  block-pooled).
- **N4**: real ear-EEG hardware validation with formal equivalence testing (TOST).
- **N5**: cross-dataset transfer between workload or drowsiness datasets recorded on different
  hardware.

## N1: Identity-versus-adjacency decomposition of the leakage gap

### Closest prior work

The closest match is **Jeong, W. (2026). eeg-subject-leakage-audit.** GitHub repository
wwhite777/eeg-subject-leakage-audit. It is not a paper. It runs four protocols (trial-random,
run-disjoint but subject-overlapping, session-disjoint, subject-disjoint) on PhysioNet MMI and
BCI IV-2a with four decoders. The log records that "subject overlap alone inflates
tangent-space+LR accuracy by +0.068, ShallowFBCSPNet by +0.022, EEGNet by +0.024, and CSP+LDA
by +0.009, while run adjacency alone contributes close to zero or even a negative shift". That
is the same qualitative conclusion as this project's Experiment 7.

A second close match is **ema-pandilova (2026). affective-eeg-subject-leakage.** GitHub
repository, companion to a manuscript titled "Participant Identity and Evaluation Leakage in
EEG-Based Emotion Recognition", submitted to *Frontiers in Neuroscience* (manuscript 1953177)
and under revision. It runs a four-protocol ladder on DEAP, DREAMER and FACED that is
"explicitly designed to separate the contribution of trial-level overlap from the contribution
of participant-level overlap".

The nearest peer-reviewed work is **Yin, C., Yu, Q., Fang, Z., Peng, C., & Li, P. (2023, rev.
EMNLP 2025). Rethinking Cross-Subject Data Splitting for Brain-to-Text Decoding.**
arXiv:2312.10987. Read in full, it decomposes along a different axis. It compares five
existing splits, (a) to (e), against a proposal that is both subject-disjoint and
stimulus-disjoint, and its leakage metrics show (a) leaking text stimuli only and (b) leaking
brain signal only. On Narratives (fMRI), UniCoRN BLEU-1 is 49.56 under (a), 26.37 under (b)
and 22.83 under the proposal, so stimulus overlap dominates and subject overlap alone is worth
about 3.5 points. Its (d)-versus-(e) contrast, random versus contiguous splitting within each
story, has the same shape as this project's random-pooled versus block-pooled contrast, and
there the contiguous split removes most of the inflation (49.63 to 28.94), but the paper
attributes this to text overlap, a stimulus-repetition mechanism that SEED-VIG and STEW do not
have. The arms needed to separate identity from adjacency on EEG, (b) and (e), are not reported
for ZuCo. There are no subject-level statistics and no mechanism analysis.

An earlier draft of this document said Yin et al. defines the P0, P1, P1s and P2 protocols and
treated it as a peer-reviewed instance of the identical ladder. That came from a misattribution
in the literature log; the labels are the Jeong repository's. The log now records the
correction (B8, Yin et al. entry), and the risk rating below no longer depends on it.

Two other items bear on the mechanism. Wang, Li, Yan, Song & Zhang, "How to Evaluate Your
Medical Time Series Classification?" (arXiv:2410.03057), is cited in B8 as investigating "the
mechanism behind plain classifiers' leakage gap (distinguishing inter-subject variability from
subject-specific shortcut learning)" across motor imagery, emotion, ERP and disease EEG.
Arnau-González et al. (2020, IET book chapter) report that EEG person identification falls from
about 93% within a session to about 10–11% across sessions. That result means "subject
identity" may itself be session-specific.

### The explicit delta

On design alone, there is no delta. The two-axis decomposition (hold subject fixed and vary
temporal adjacency) has been built independently at least twice on EEG, both times in 2026 and
both times outside peer review. Peer-reviewed work separates subject leakage from stimulus
leakage (Yin et al.), not from temporal adjacency. What remains:

1. The decomposition has not been run on SEED-VIG or STEW, or on any vigilance or workload task.
2. It has not been run where the label varies continuously within a recording (SEED-VIG
   PERCLOS). That case matters because block assignment there changes the label distribution
   between train and test as well as removing adjacency. None of the comparison tasks
   (motor imagery, emotion, brain-to-text) has this structure.
3. The balance between the channels differs by dataset, and the project can show it. On
   SEED-VIG most of the gap survives block assignment (block-pooled recovers 89% of the
   random-pooled gap, `docs/results.md`, Experiment 7). On DREAMER the correlated-window channel
   dominates (valence +0.279 against +0.002 for participant overlap, Pandilova README). On
   Narratives stimulus overlap dominates (Yin et al.). A per-dataset decomposition is therefore
   informative in a way a single "adjacency does not matter" result is not.
4. If submitted before either repository becomes a paper, this would be the first
   peer-reviewed identity-versus-adjacency decomposition on EEG of any kind.

Subject-level bootstrap intervals are not a delta: the Jeong README reports them. Item 4 is
contingent on timing and should not be written as a claim. Items 1 to 3 are real and modest.
The delta stays thin unless the project says what the subject-specific component is, which is
where N3 comes in.

### Risk rating: medium-high

This was rated high in the first draft, partly on the strength of Yin et al. as a peer-reviewed
identical ladder. With that removed, two reasons remain:

1. The Frontiers manuscript is under revision and may be published before this project
   submits, and the Jeong audit could become a paper. Either removes item 4 of the delta.
2. There is a confound that a hostile reviewer will raise on STEW in particular. Each STEW
   recording holds one condition (`_lo` or `_hi`), so recording identity and the label are
   perfectly aligned. If Experiment 7 assigns contiguous blocks of the same recording to train
   and test, as docs/project_plan.md describes, the surviving gap can be explained by recording-specific
   signal (electrode contact, impedance, headset placement for that 150-second file) that
   carries the label. No stable subject trait is needed. On STEW, "subject-specific" and
   "recording-specific" cannot be told apart, which is the same caution Arnau-González et al.
   raise. SEED-VIG is less exposed because labels vary within a recording. Subjects 4 and 5
   were each recorded twice, so a two-subject cross-session check is possible, but it is too
   small to carry a claim.

### What would falsify this project's version

- **Session-bound effect.** On a multi-session dataset, or on the two SEED-VIG subjects with
  two recordings, a cross-session split (train on one session, test on another) removes most of
  the gap that survived block assignment. The surviving component would then be session-bound,
  not subject-bound, and the phrase "tied to the subject specifically" would be wrong. This is
  a live risk, not a formality: on BCI IV-2a the Jeong audit's subject-overlap gap roughly
  halves when train and test sessions differ (run-disjoint minus LOSO +0.051 to +0.098,
  session-disjoint minus LOSO +0.021 to +0.059).
- **Label-shift artefact.** On SEED-VIG, the surviving gap is largely explained by the label
  distribution changing between blocks rather than by identity. Matching block label
  distributions, or comparing against a label-permutation control within block-pooled
  assignment, removes it.
- **Prior publication on these tasks.** A published paper is found that runs an
  identity-versus-adjacency decomposition on EEG vigilance or workload data. Items 1 and 2 of
  the delta then go. (Yin et al. has now been read in full and does not do this.)

### Verdict: narrow, framed as replication and extension

The claim should read:

> "We extend to vigilance and workload EEG (SEED-VIG, STEW) the identity-versus-adjacency
> split ladder used in two 2026 audits of motor-imagery (Jeong) and emotion-recognition
> (Pandilova, under revision) EEG. On SEED-VIG, whose label varies continuously within a
> recording, most of the pooled-versus-LOSO gap survives contiguous block assignment, as in
> the motor-imagery audit and unlike DREAMER, where correlated windows dominate. Peer-reviewed
> work on brain-to-text decoding (Yin et al., EMNLP 2025) separates subject from stimulus
> leakage but not subject identity from temporal adjacency. On STEW the surviving component is
> subject-or-recording-specific and cannot be attributed to a stable subject trait."

The design is credited to the prior audits. The contributions are the new construct, the
continuous-label case and the cross-dataset comparison of which channel dominates. Whether the
surviving component is subject-bound or session-bound has to be tested on multi-session data
before "subject-specific" is used without qualification.

## N2: Calibration-budget curves from an honest baseline

### Closest prior work

The closest match is **Ding, N., Zhang, C., & Eskandarian, A. (2022, rev. 2023). EEG-Fest:
Few-Shot Based Attention Network for Driver's Vigilance Estimation with EEG Signals.**
arXiv:2211.03878. It reports "92%/94% accuracy for the drowsy class with 1-shot/5-shot support
on SEED-VIG and 62%/78% on SADT", using subject-independent few-shot classification. That is
the same quantity N2 measures, on the same dataset, at two points.

The general idea is long established elsewhere:

- Lotte & Guan (2010, ICASSP) on reducing calibration time by learning from other subjects.
- Giles, Ang, Phua & Arvaneh (2022), *Frontiers in Neuroergonomics* 3:837307, reporting a gain
  of over 4 points at two trials per class.
- Liu et al. (2025), MIRepNet, arXiv:2507.20254, reporting adaptation in "fewer than 30 trials
  per class".
- At the zero point, Kim, Han & Shin (2022), arXiv:2212.13887 (calibration-free drowsiness),
  and the test-time adaptation paper arXiv:2511.22030.

Abinaya & Dinakaran (2026, *MethodsX* 16:103913), logged under N5, is also a calibration result
that includes STEW: fine-tuning on "as few as 50 labeled calibration samples from the target
dataset" closes a 34.8-point cross-dataset gap to 6.6 points. That is dataset-level calibration,
not subject-level, but a reviewer will cite it.

### The explicit delta

- A five-point sweep (0, 1, 5, 10, 30 epochs) where EEG-Fest has two points.
- The calibration step sits on top of a fixed, leakage-audited LOSO baseline. EEG-Fest uses a
  bespoke meta-learning architecture.
- The curve is anchored at both ends by the project's own protocol ladder: the LOSO number at
  k = 0 and the block-pooled number as the empirical ceiling. A calibration curve then reads as
  "how much of the leakage gap can honest calibration buy", which no prior calibration paper
  frames this way.

The third point is the only part of the delta that the field does not already have. The first
two are incremental.

There is a design problem that makes even this delta hard to deliver. A STEW subject has one
recording per condition. Calibration epochs from the target subject must therefore come from
the same recordings as that subject's test epochs, which reintroduces the recording-specific
signal that N1 shows inflates accuracy. A STEW calibration curve would most likely measure
recording-fingerprint matching, not personalisation. On SEED-VIG, PERCLOS drifts across the
recording. Calibration epochs taken from the start are mostly alert, and epochs sampled at
random are adjacent to test epochs. docs/project_plan.md already flags this as unresolved. The log does not
say how EEG-Fest separated support from query epochs. If it sampled them from the same
recording, its 92% at one shot may be partly leakage, but that has not been established and must
not be claimed without reading the paper.

### Risk rating: medium-high

Prior-art risk is medium, because EEG-Fest is a known, non-identical precedent. Delta-collapse
risk is high, because the parts of the delta that are new depend on a calibration-sampling
design that may not work on STEW at all.

### What would falsify this project's version

- On SEED-VIG, with calibration and test epochs separated by a block gap, the curve rises to
  the block-pooled ceiling within one to five epochs. The "dense sweep" then carries no more
  information than EEG-Fest's two points, and the curve is a step, not a curve.
- Alternatively, on STEW, any non-zero calibration jumps straight to ceiling. The curve is then
  measuring the recording confound and cannot be read as calibration.
- If EEG-Fest's support and query sets turn out to be properly block-separated, the
  "leakage-aware" part of the delta loses its contrast.

### Verdict: narrow

The narrowed claim should read:

> "On SEED-VIG only, a calibration-budget curve (0/1/5/10/30 epochs) in which calibration
> epochs are separated in time from evaluation epochs, read against the project's LOSO floor
> and block-pooled ceiling. It extends EEG-Fest's two-point few-shot result, and its new
> contribution is showing how much of the leakage gap honest calibration recovers."

STEW should be excluded or reported as uninterpretable for this question, with the reason
stated. This is a reasonable secondary analysis and a weak primary contribution.

## N3: Subject-invariance methods across the full protocol ladder

### Closest prior work

The closest match in mechanism and task is **Licona Muñoz, R., Guetschel, P., Bruin, J.,
Yilmaz, E., & Brouwer, A.-M. (2026). Local Geometric Consistency for Cross-Subject EEG Transfer
Learning.** NAT 2026. It applies Riemannian re-centering with leave-one-subject-out on binary
workload classification, reporting "about 77.7% accuracy" for 34 UAV pilots. B5 states that it
"does not report a matched pooled-split accuracy figure alongside its LOSO figure". The log
marks its venue `[VERIFY]` and confirms it only through the authors' PyPI description.

The closest on SEED-VIG itself is **Ma, B.-Q., Li, H., Luo, Y., & Lu, B.-L. (2019).
Depersonalized Cross-Subject Vigilance Estimation with Adversarial Domain Generalization.**
IJCNN 2019, DOI 10.1109/IJCNN.2019.8852347. It applies DG-DANN and DResNet to SEED-VIG and is
subject-independent by design, with no pooled arm.

The method references are He & Wu (2020), Euclidean Alignment, *IEEE TBME* 67(2); Zanini et al.
(2018), *IEEE TBME* 65(5); and Rodrigues, Jutten & Congedo (2019), Riemannian Procrustes
Analysis, *IEEE TBME* 66(8). Bleuzé, Mattout & Congedo (2022), *Frontiers in Human Neuroscience*
16:1049985, compares Tangent Space Alignment against classical within-subject cross-validation
across 18 databases. That is a within-subject arm against a transfer arm, not pooled against
LOSO for the same method. B8 re-checked Klein, Minakowski & Sager (NeurIPS 2025) and found its
pooled and LOSO results come from different datasets and architectures.

### The explicit delta

The project would take the existing ladder (pooled, LOSO, block-pooled, as in Experiments 1 and
7) and run it with and without one or two standard subject-invariance steps (Euclidean
Alignment and Riemannian re-centering, the cheapest and most established), on both SEED-VIG and
STEW. The output is a per-method pooled-minus-LOSO gap with subject-level confidence intervals.
That gap is read as how much of the method's apparent quality depends on leakage. B8 searched
for this across five batches and found nothing of this shape, published or unpublished.

There is a second delta, and the B8 verdict does not mention it. Alignment methods remove each
subject's covariance mean, which is a principled, standard version of the manipulation
Experiment 6 attempted ad hoc. N3 is therefore a direct next test of N1's open question, "what
is the subject-specific component?":

- If re-centering closes the block-pooled gap, the component lives in second-order (covariance)
  structure.
- If it does not, that location is ruled out as well.

This second delta has partial precedent, found on re-reading the Jeong repository for N1. Its
README reports that removing each subject's mean reduced the tangent-space subject-overlap
inflation on PhysioNet motor imagery by "about 70 %", leaving "about 0.02" unexplained.
Subject-mean removal in tangent space is close to Riemannian re-centering. So the mechanism
test has been run once, unpublished, for one method on one motor-imagery dataset, and it found
that subject-mean structure carries most but not all of the identity inflation. N3's primary
comparison (Euclidean and Riemannian alignment evaluated under pooled, block-pooled and LOSO,
with a per-method gap, on vigilance and workload EEG) is still unreported anywhere found. The
mechanism half should be framed as testing whether the Jeong motor-imagery result holds on
vigilance and workload, and a falsifiable prediction can be taken from it: if re-centering
removes much less than most of the SEED-VIG identity gap, the subject-specific component on
this task does not live mainly in each subject's mean covariance.

### Risk rating: medium

The log's negative search is broad, but it is still absence of evidence in a very large
literature. One threat is not in the log and needs checking before the claim is written. In the
SEED emotion-recognition literature, methods with domain-adversarial components are routinely
reported under both a "subject-dependent" and a "subject-independent" protocol for the same
method; the regularised graph network work of Zhong, Wang & Miao is a likely example, cited
here from general knowledge and not from the log. There, "subject-dependent" usually means a
within-subject split of held-out trials, not a pooled random-epoch split, so it is not the same
comparison. A reviewer may still treat it as equivalent. The claim must therefore specify:

- the pooled random-epoch arm;
- the block-pooled arm;
- the explicit reading of the gap as leakage.

The claim should not be "first to report both numbers".

### What would falsify this project's version

The headline claim is that the protocol ladder shows something about invariance methods that a
LOSO-only evaluation hides. It is falsified if:

- every method shows the same pooled-minus-LOSO gap as the plain baseline (no method-by-protocol
  interaction), and
- method rankings are identical under pooled and LOSO.

The result would then be "the gap does not depend on the method", which is reportable but
largely restates RQ1. A second falsifier is that, at n = 21 (SEED-VIG) and n = 45–48 (STEW)
subjects, no invariance method's LOSO improvement over baseline survives the paired
subject-level test with multiple-comparison correction. The "genuine invariance" half of the
comparison would then be noise, and the decomposition would have nothing to decompose.

### Verdict: proceed

The claim should be scoped as:

> "For standard subject-alignment methods (Euclidean and Riemannian re-centering) on SEED-VIG
> and STEW, the same method evaluated under pooled, block-pooled and LOSO protocols, with the
> per-method leakage gap quantified at subject level, and a test of whether removing subject
> covariance structure closes the identity component identified in N1."

This is the cleanest surviving claim. It reuses existing pipeline code, it needs no new data,
and it strengthens N1 instead of competing with it.

## N4: Ear-EEG validation with formal equivalence testing

### Closest prior work

There are three real-hardware studies:

- **Kaveh, R., Schwendeman, C., Pu, L., Arias, A. C., & Muller, R. (2024). Wireless Ear EEG to
  Monitor Drowsiness.** *Nature Communications* 15:6914. It reports "93.3% leave-one-user-out
  accuracy on a never-before-seen user versus 93.2% on familiar users". This is the closest
  protocol match.
- **Crétot-Richert, G., De Vos, M., Debener, S., Bleichner, M. G., & Voix, J. (2023).**
  *Frontiers in Neuroscience* 17:895094. For workload it reports "96% (cap, 12-channel) versus
  95% (ear, 12-channel) for the N-back task, and 81% (cap) versus 84% (ear) for the arithmetic
  task".
- **Jeong, D.-H., & Jeong, J. (2020).** *Brain Sciences* 10(6):321. For attention it reports
  81.16% in-ear versus 82.44% on scalp, within-subject.

All three report a difference in accuracy without TOST. B7 and B8 both found no use of TOST, or
of a permutation-based equivalence null, for any EEG channel-reduction or ear-versus-scalp claim
anywhere in the pass. The nearest methodological precedent is Guttmann-Flury et al. (2025),
arXiv:2510.10770. It quantifies degradation from electrode reduction with a scaling law and does
not test for equivalence.

### The explicit delta

As defined, N4 cannot be done with this project's resources. docs/project_plan.md section 1 states that "no
hardware is built here", and none of the four datasets on disk contains ear-EEG; CL-Drive and
CLARE use a Muse headband at TP9/AF7/AF8/TP10, which is not in-ear. The log does not record
whether any of the three real-hardware datasets is public. Nothing here can deliver "real
ear-EEG hardware validation".

What can be delivered is TOST applied to RQ2: is subject-independent performance on SEED-VIG's
six ear-adjacent channels equivalent, within a stated margin, to the full 17-channel montage?
That is a genuine methodological gap. It is also the application of a standard statistical
procedure to a question the project already asks. A reviewer may fairly call it good practice,
not a contribution.

### Risk rating: low for prior art, high for the contribution's weight

Two searches and three hardware papers confirm that nobody has done this. The risk is not being
scooped. The risks are as follows:

1. The delta is a choice of statistical test.
2. With 21 SEED-VIG subjects, a TOST at any useful margin (for example ±5 points of balanced
   accuracy) is likely to be underpowered. The most probable outcome is "neither equivalent nor
   different". That is an honest result, but it is not a headline.
3. B7's own evidence predicts non-equivalence. Posterior alpha carries the vigilance signal
   (Santamaria & Chiappa 1987; Knaut et al. 2019). Temporal sites are peak locations for
   temporalis EMG (Goncharova et al. 2003), and ear-adjacent sites are more exposed to jaw
   artefact (Kappel et al. 2017). A clear non-equivalence result is publishable as an honest
   negative, but then TOST adds little beyond a standard paired test.

### What would falsify this project's version

The claim that equivalence testing changes the conclusion of an ear-adjacent channel-reduction
claim is falsified if TOST and an ordinary paired Wilcoxon test give the same verdict. That
happens with clear non-equivalence, or with TOST inconclusive because of low power. In either
case TOST adds nothing to the interpretation, and the methodological novelty has no consequence.
A separate falsifier is that a pre-registered margin justified from the literature (for example,
the 1–3 point ear-versus-scalp differences in the three hardware papers) is unattainable at
n = 21 even for a perfect subset. The analysis would then be uninformative by design.

### Verdict: narrow (drop the hardware claim; keep TOST as RQ2's analysis method, not as a novelty pillar)

The narrowed claim should read:

> "RQ2's earable-plausible subset result is reported with a pre-registered equivalence margin
> and a TOST, the first such analysis for an EEG channel-reduction claim located in the
> literature, with a power analysis stated in advance."

This should appear in the methods section and as a supporting point in the discussion. It
should not be one of the paper's headline contributions. The "real hardware" form of N4 should
be dropped from this project's scope and listed as future work that needs either a public
ear-EEG vigilance dataset or a collaborator with hardware.

## N5: Cross-dataset transfer

### Closest prior work

The closest match is **Abinaya, G., & Dinakaran, K. (2026). Multi-Source Domain Generalization
with Few-Shot Fine-Tuning (MSDG-FT) for Cross-Dataset EEG Mental Workload Classification.**
*MethodsX* 16:103913, DOI 10.1016/j.mex.2026.103913. It runs a full transfer matrix across
CogBCI, Neuro2021 and STEW (13 STEW subjects), with "a mean within-domain accuracy of 78.8%
collapsing to a mean cross-domain accuracy of 44.0% (a 34.8-point gap)", and few-shot
fine-tuning with as few as 50 target samples narrows the gap to 6.6 points.

Earlier, more distant precedent is Mahapatra (2026), SAIP conference contribution
(ds007262 to STEW, about 61% under target-side LOSO). Its `[VERIFY]` caveat applies: only the
contribution page was read.

### The explicit delta

What remains is the specific STEW ↔ CL-Drive/CLARE pairing (Emotiv 14-channel to Muse
4-channel), and that pairing is the hardest version of the problem. The project's own audit
records CLARE as materially incomplete, with missing participants and sessions and NaN
contamination. Mikhaylov et al. (2024), *Sensors* 24(24):8108, find that Muse "showed the
poorest signal quality" of the consumer devices tested. The labels also do not correspond:

- STEW has rest versus SIMKAP, plus a 1–9 rating per condition.
- CL-Drive has 9-level self-reports every 10 seconds.

A more interesting delta, not established by the log, is possible. The log does not record
whether Abinaya & Dinakaran's 78.8% within-domain figure was subject-independent. If it was
pooled, their 34.8-point gap mixes leakage with domain shift, and an honest version would split
the cross-dataset gap into a subject-shift part and a dataset-shift part. That is a real
question. It rests on an unverified premise and needs all of the deferred RQ5 decisions resolved
first.

### Risk rating: high

The core claim has been made. The remaining pairing is the one with the worst data quality, and
the likely result (substantial degradation, partly recoverable with target data) has already
been reported.

### What would falsify this project's version

- STEW to CL-Drive/CLARE transfer shows the same pattern as Abinaya & Dinakaran: collapse
  towards chance, partial recovery with target fine-tuning. The result would then add a dataset
  pair and nothing else.
- Abinaya & Dinakaran's within-domain arm turns out to be subject-independent. The
  leakage-versus-domain-shift reframing then has no gap to explain.

### Verdict: pivot (drop from this project)

N5 should stay deferred, as docs/project_plan.md already has it, and drop out of the novelty case entirely.
If it is revisited later, it should be built around the leakage-versus-domain-shift question,
positioned against Abinaya & Dinakaran (2026), and not around "does STEW transfer to CL-Drive".

## Recommended combination

### What the literature pass changed

The earlier preference was N1 + N2 (+N4). It was formed when N1 looked like the project's
cleanest, unanticipated claim (the B1 closing section called it "the strongest and cleanest
novelty claim available"). B8 overturned that: the design exists twice in 2026 repositories.
(B8 also listed Yin et al. as a peer-reviewed instance of the same ladder; read in full, it
separates subject from stimulus leakage instead, so it is related work, not the same design.) N2 had already been narrowed by EEG-Fest,
and on inspection its new part depends on a calibration-sampling design that probably fails on
STEW. N4 survives on prior art but cannot be done as defined, because there is no hardware and
no ear-EEG data. Of the original three, one is narrowed to a replication across domains, one is
narrowed and partly infeasible, and one shrinks to a statistical method.

N3 was not in the original preference. After the pass, it is the only direction with no close
prior work found anywhere. It also needs no new data and reuses the existing ladder. Most
importantly, it is the experiment best placed to rescue N1. N1's main weakness is that it shows
a subject-specific component exists without saying what it is. Alignment methods test one
specific, standard hypothesis about what it is: subject covariance structure. N1 and N3 together
make a single argument, "what the leakage is, and whether standard invariance methods remove it
or only appear to". N1 and N2 together are two loosely connected analyses, one of which repeats
EEG-Fest.

### Recommendation

Pursue **N1 (narrowed) + N3** as the paper's contribution. Keep TOST as the analysis method for
RQ2, which is already in scope, without presenting it as a novelty pillar. Treat N2 on SEED-VIG
as optional and add it only if N1 + N3 finish with time to spare. Drop N5. Drop the hardware
form of N4.

This is different from the earlier N1 + N2 (+N4) preference. The difference is deliberate, and
the reason is above: the pass removed most of N1's standalone novelty and moved N3 to the top,
and N3 is the direction that restores N1's value instead of competing with it.

Two honest caveats apply to this recommendation:

1. N1 + N3 is a methodology paper about evaluation, not an earable paper. The earable angle then
   rests on RQ2 alone, and RQ2 is a scalp-subset simulation that real-hardware papers (Kaveh et
   al. 2024; Crétot-Richert et al. 2023) have already overtaken in engineering terms. docs/project_plan.md
   section 4 says the project succeeds "if the numbers are correct and the protocol is
   airtight", and N1 + N3 fits that better than any combination built on N4. But the earable
   framing should be presented as motivation and as one research question, not as the
   contribution.
2. N3's survival rests on a negative search, and there is one specific threat outside the log
   (subject-dependent versus subject-independent reporting of domain-adversarial methods on SEED
   emotion). Check that before committing months to it. It is one targeted reading task.

### Options for the project owner

**Option A: N1 (narrowed) + N3, with TOST inside RQ2. Recommended.**
This option has the strongest prior-art position of any combination, a single connected
argument, and no new data or hardware. The required steps (Euclidean and Riemannian alignment
in pyriemann, the existing ladder) fit Rule 2. The trade-off is that the paper becomes clearly
about evaluation methodology, with a smaller earable story. It also needs N3's
alignment step designed so that it does not also strip label-relevant signal, or it repeats
Experiment 6's confound.

**Option B: N1 (narrowed) + N3 + N2 restricted to SEED-VIG.**
This adds the calibration curve, read against the ladder's floor and ceiling. It has the most
complete story ("how big is the leak, what is it, can invariance remove it, how much can honest
calibration recover") and is the most attractive for a PhD portfolio. The trade-offs are that it
roughly doubles the open Rule 3 decisions (calibration sampling, block gap size, which epochs
count as "calibration"), it still has to be positioned against EEG-Fest, and it risks four
half-explored questions, the outcome docs/project_plan.md section 3 already rejected once. Choose this only
with a fixed cut-off at which N2 is dropped if it is not working.

**Option C: the original N1 + N2 (+N4 as TOST in RQ2).**
This keeps continuity with earlier planning and the earable-calibration story ("how much
personal data does an earbud need"). The trade-off is that both pillars are narrowed: N1 to a
cross-domain replication, and N2 to an extension of EEG-Fest whose STEW half is probably
uninterpretable. Under hostile review this option has the weakest novelty position of the
three, and it leaves out the one direction the literature pass found clear. Not recommended.

**Option D: N1 (narrowed) + RQ2 with TOST only, no new novelty direction.**
This is the fastest route to submission: write up what already exists, honestly scoped, as a
leakage-audit and earable-subset paper. The trade-off is that the contribution is a careful
replication of the leakage effect on two new datasets plus a cross-domain replication of the
decomposition. That is publishable in a methods-focused venue but unlikely to clear a strong
journal on novelty, and it is weak as a portfolio centrepiece. It is reasonable only if time is
the binding constraint.

The decision between A and B is the real one. It turns on how much calendar time is available
before submission, which this document cannot assess.
