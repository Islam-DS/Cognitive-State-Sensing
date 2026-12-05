# Paper outline

Draft, 2026-10-13. Built around C1–C7 in CLAIMS.md. Bracketed IDs say which claim a
section may rest on, and a section cannot say more than its claims. No mechanism is
stated anywhere; Discussion lists candidate explanations as untested questions.

## Working title

*When subject alignment widens the leakage gap: protocol-dependent evaluation of
cross-subject EEG vigilance and workload decoders*

Alternative: *The same method, two verdicts: subject alignment under pooled and
subject-disjoint evaluation of EEG state decoders*

## Abstract (at most 200 words; content only)

1. **Problem.** Cross-subject EEG methods are usually scored under a single split, and the
   pooled split common in vigilance and workload work lets a test subject's data into
   training.
2. **What we did.** A preregistered protocol ladder: pooled, reduced adjacency, held-out
   day, held-out subject. Three alignment methods and two non-EEG baselines.
3. **Primary result (C1).** On a held-out vigilance dataset, Euclidean alignment widened the
   gap rather than closing it: pooled accuracy rose while subject-disjoint accuracy fell
   (θ = −0.090).
4. **Supporting results.**
   - The same widening with a label-blind reference (C2).
   - Alignment enlarged the subject-specific component (C3).
   - A subject component that survives a week (C4), which alignment leaves untouched (C5).
   - EEG beats elapsed time (C6).
5. **Implication.** Whether an alignment method looks helpful depends on the evaluation
   protocol, so method claims need the protocol ladder, not one split.
6. **Statement.** Preregistered; deviations logged; data and code public.

## 1. Introduction

- **Background.** Leakage in EEG evaluation is well documented (Brookshire et al.; Saeb
  et al.; Del Pup et al.). This project's own earlier results showed the pooled-versus-LOSO
  gap on SEED-VIG, STEW and CL-Drive; that is background here, not the contribution.
- **The usual remedy.** Subject alignment (Euclidean alignment, Riemannian re-centering,
  per-session normalisation) is the standard way to close the cross-subject gap. It is
  almost always evaluated under one protocol.
- **The open question.** Does a method's measured benefit depend on the protocol? The
  emotion literature's "subject-dependent" protocol is within-subject trial holdout, not the
  pooled cross-subject split studied here; say so explicitly (related_work_log.md, N3
  follow-up).
- **Contributions.**
  1. A preregistered protocol ladder applied to alignment methods.
  2. The finding that alignment can reverse direction between protocols (C1, C2).
  3. A decomposition showing what alignment does and does not touch (C3, C4, C5).
  4. Non-EEG baselines that bound what the numbers mean (C6, D2).
- **Prior art credited for the ladder design:** the Jeong (2026) and Pandilova (under
  revision) audits.

## 2. Related work

- **2.1 Evaluation leakage and split design in EEG and biosignals.** Brookshire; Saeb; Little;
  Roberts; Yin et al. (EMNLP 2025), which separates subject from stimulus leakage and not
  from temporal adjacency; Jeong 2026; Pandilova.
- **2.2 Subject alignment and domain adaptation for EEG.** He & Wu 2020 (EA); Zanini et al.
  2018; Rodrigues et al. 2019; Bleuzé et al. 2022; LGC-RCT; the DG-DANN work on SEED-VIG
  (Ma et al. 2019).
- **2.3 Dual-protocol reporting in EEG emotion recognition** (RGNN, DGCNN, BiDANN) and why
  its "subject-dependent" protocol is not this paper's pooled arm.
- **2.4 Vigilance and workload datasets and labels.** SEED-VIG; Cao et al. 2019 with the
  Cui et al. 2023 reaction-time labels; COG-BCI and the pBCI 2021 subset.

## 3. Methods

- **3.1 Preregistration and deviations.** PREREG.md (v2 d21f990; Addendum A.2 5bf8c6b;
  sign-off 6455147). Datasets were classed confirmatory or exploratory-confirmatory.
  Deviations 1–3 are summarised in one table.
- **3.2 Datasets.**
  - Cao et al. 2019, primary: 27 subjects, 17 included by the pre-declared rule, 14 with
    several days.
  - pBCI 2021: 15 subjects, two labelled sessions.
  - SEED-VIG: exploratory-confirmatory.
  - The selection effect is stated here.
- **3.3 Labels.** Cui et al. (2023) reaction-time rule with the exact thresholds and the
  three interpretation choices; MATB condition labels; PERCLOS ≥ 0.5.
- **3.4 Pipeline.** Band-pass, epochs, log band power, GBT with early stopping off. No
  tuning and no artefact rejection. Units in µV.
- **3.5 Alignment methods.** EA, EA-rest, RA, z. Fitted per recording on unlabeled data,
  with the transductive exception stated.
- **3.6 Protocol ladder.** Pooled, reduced adjacency (block), held-out day or session,
  LOSO. Five fold-assignment seeds, which are not independent runs. Why the block rung is
  only "reduced adjacency" (D3).
- **3.7 Non-EEG baselines.** Per-subject prior; time on task.
- **3.8 Statistics.**
  - θ defined algebraically.
  - Decision table A–E on the 95% subject-level bootstrap CI; equivalence margin ±0.04,
    with its justification.
  - Mixed-model counterpart.
  - Permutation tests; Holm over the family of 7.
  - Power at the realised n.

## 4. Results

- **4.1 The primary result: alignment reverses direction between protocols (C1).**
  Figure 1. Table 1, the ladder.
- **4.2 The reversal does not depend on fitting alignment on the scored trials (C2).**
- **4.3 What alignment does to the subject-specific component (C3).**
- **4.4 A cross-week subject component, and alignment's null effect on it (C4, C5).** The
  scope limits of pBCI 2021 are stated in the text.
- **4.5 Bounds from the non-EEG baselines (C6, D2).**
- **4.6 Other methods.**
  - z: equivalence reading on Cao (C7); contrasted with SEED-VIG (E3), labelled
    exploratory-confirmatory.
  - RA: no effect established, with the CI and permutation disagreement shown (N1).
- **4.7 Exploratory-confirmatory results on SEED-VIG (E1–E5), labelled.**
- **4.8 Exploratory characterisation (X1–X4), labelled post hoc.**
  - The reversal is broad.
  - It is not a uniform threshold shift.
  - No subject-level correlate was found.
  - The pBCI pooled-versus-LOSO pattern.

## 5. Discussion

- **Protocol dependence.** A method can look better under the pooled protocol and worse for
  new users. This is a claim about evaluation, not about EEG physiology.
- **Implications for reporting.**
  - Report every method under at least pooled and subject-disjoint evaluation.
  - Report θ, not two separate accuracies.
  - Report non-EEG baselines: D2 shows class base rates alone reach .71 group-level BA under
    a pooled split.
- **Relation to prior work.**
  - The Jeong motor-imagery mean-removal result does not carry over (C3).
  - z's SEED-VIG gain did not replicate (C7).
  - Possible differences between paradigms are stated as open, not explained.
- **Open questions, explicitly untested.** These are listed, not argued:
  - between-subject covariance structure that is correlated with vigilance level;
  - reference and montage differences;
  - alignment unit (recording against subject).

  What experiment would answer each.

## 6. Limitations

- **Sample and model.** Seventeen subjects selected by class availability; one model
  family; one vigilance dataset for the primary result.
- **pBCI 2021.** 15 subjects, preprocessed with ICA, a subset of COG-BCI, and low LOSO
  performance. S4/S5 ran on pBCI because COG-BCI could not be stored when the family was
  fixed. The COG-BCI replication (PREREG Addendum B) is reported in its own rows if it
  completes.
- **Design.** Transductive alignment; the block rung reduces adjacency without removing it;
  Cao's labels are smoothed over 90 s.
- **Section 10 results** (RQ2, regenerated STEW and CL-Drive) are in the supplement, labelled
  exploratory-confirmatory.
- **Scope of the claims.** No in-ear data; no deployment claim.

## 7. Conclusion

Two or three sentences: the same alignment method received opposite verdicts from two
protocols on a preregistered test, so method evaluation in cross-subject EEG needs the
protocol ladder.

## Figures and tables

| Item | Content | Claims |
|---|---|---|
| Fig. 1 | Per-subject θ for EA and EA-rest on Cao. Paired points, pooled and LOSO, none against EA. | C1, C2, X1 |
| Fig. 2 | The ladder: BA by rung × method, Cao (14 matched subjects) and pBCI, with the non-EEG baselines as reference lines. | D1, C4, C6, D2 |
| Fig. 3 | Identity rung with and without EA (Cao); cross-session component with and without EA (pBCI). | C3, C4, C5 |
| Fig. 4 (supplement) | Per-subject recall and prior shift under EA. | X2 |
| Table 1 | Ladder means with CIs for all methods, Cao. | C1, C2, C7, N1 |
| Table 2 | Secondary family: estimate, CI, p, Holm p, decision. | C2–C7, N1 |
| Table 3 | Deviations and the pipeline version behind each claim. | All |
| Supplementary | SEED-VIG exploratory-confirmatory results; preregistration text; label-rule code. | E1–E5 |

## Supplement

Everything here is labelled by status, and none of it supports the abstract.

- **S-A. Preregistration, Addenda A, A.2 and B, and the Deviations log**, verbatim.
- **S-B. Exploratory-confirmatory re-runs (PREREG section 10).**
  - SEED-VIG ladder (E1–E5).
  - RQ2: ear-adjacent 6 against full 17 channels, a TOST read by the five-row rule with
    δ = 0.03 and planned power 0.14.
  - Regenerated STEW and CL-Drive results, with each dataset's Holm family
    (DEVIATIONS.md 5).
- **S-C. Legacy results kept for continuity.**
  - The pooled-versus-LOSO gap on SEED-VIG, STEW and CL-Drive under the earlier pipeline,
    with the reproduction check under the early-stopping lock.
  - The STEW framing comparison (rating against lo/hi): descriptive only. It was not
    preregistered as a directional test, and the framings differ in classes, balance and
    label source at once.
  - The SEED-VIG channel-reduction curve and the ear-adjacent against non-ear comparisons
    from the earlier manuscript, superseded where RQ2 overlaps.
- **S-D. Exploratory post hoc characterisation (X1–X4)**, with Fig. 4.
- **S-E. COG-BCI replication rows** (Addendum B), if completed: set (a) and the independent
  set (b), unadjusted, outside the family.

## A possible second paper: evaluation practice and channel reduction

The material that does not serve the alignment question could form a separate, smaller
paper. It would need its own preregistration, or be framed as exploratory throughout.

- The STEW framing effect.
- Channel reduction toward ear-adjacent montages, with RQ2's TOST as the analysis model.
- The non-EEG baselines as a reporting standard, including the subject-prior result that
  base rates alone give .71 group-level BA under a pooled split.

Its contribution would be evaluation practice, not a new estimate. It is not drafted here.
