# Results log

Confirmatory results are entered here as soon as they are seen, with the commit that produced
them, before anything that could influence their reading is done. Entries are never edited
afterwards; corrections are new entries.

## 2026-10-12. Cao et al. 2019, primary (PREREG section 2)

- **Code.** Run on `pipeline-frozen-v1` plus Deviation 1; outputs written at 6455147,
  committed at 9748cb9. n = 17.
- **Primary.** θ_EA = −0.090, 95% bootstrap CI [−0.116, −0.066], **row D (reversed)**;
  permutation p = .0001. Mixed model: −0.090 [−0.141, −0.040], row D.
- **What row D means here.** Euclidean alignment lowers LOSO BA from .765 to .690 and
  raises pooled BA from .856 to .870, so the pooled-minus-LOSO gap widens from .090 to .180.
  This is the opposite of the preregistered prediction (θ > 0) and is reported as found.

## 2026-10-12. Cao et al. 2019, S7

Recorded before any pBCI 2021 file was opened.

- **Result.** θ(EA-rest) = −0.062, 95% bootstrap CI [−0.105, −0.024], unadjusted
  permutation p = .0067, row D. Mixed model: −0.062 [−0.121, −0.002], row D.
- **Effect on each arm.** Aligning to a label-blind reference (the first 5 minutes of each
  recording, never scored) also lowers LOSO BA, from .765 to .710, and leaves pooled BA
  almost unchanged (.856 to .862).
- **How it reads against the preregistration.** S7's preregistered "if not" reading assumed
  that full-session EA would close the gap; it did not, so neither preregistered reading
  applies as written. What the result does show is that the reversal is not confined to
  alignment fitted on the scored, labelled trials. A label-blind reference reverses the gap
  too, smaller in point estimate, with overlapping CIs.
- **Effect on an earlier interpretation.** It weakens the post hoc explanation, offered in
  the primary-result report, that EA hurts because its reference absorbs each session's
  class mix.
- **Holm.** The Holm-adjusted decision for S7 is pending until S4 and S5 exist (family of
  7, Addendum A).

## 2026-10-12. Secondary family S1–S7

- **Setup.** Holm over the family of 7, as recorded in Addendum A. S4 and S5 are on pBCI 2021
  (n = 15, 2 labelled sessions each), run at 018d1c2 under Deviation 2. Computed by
  `experiments/exp15_secondary.py` (Deviation 3). Its Cao values match the frozen summary
  to 1e-12.
- **Results.** Each row gives the estimate, the 95% bootstrap CI, the unadjusted
  permutation p and the Holm-adjusted p.

| Test | Estimate | 95% CI | p | Holm p | Holm decision | Preregistered reading |
|---|---|---|---|---|---|---|
| S7 θ EA-rest, Cao | −0.062 | [−0.105, −0.024] | .0067 | .027 | reject | Reversed: label-blind alignment also widens the gap |
| S1 θ RA, Cao | −0.029 | [−0.060, −0.002] | .066 | .198 | not rejected | No effect established. The CI excludes 0 but the permutation test does not; both are reported |
| S2 θ z, Cao | +0.011 | [−0.006, +0.030] | .315 | .630 | not rejected | CI inside ±0.04: z leaves the gap unchanged on Cao |
| S3 identity-rung reduction by EA, Cao | −0.071 | [−0.096, −0.048] | .0001 | .0007 | reject | Fraction −0.95 [−1.48, −0.62], wholly below 0.25. EA enlarges the identity rung rather than reducing it; Jeong's motor-imagery result does not carry over |
| S4 session − LOSO, pBCI | +0.036 | [+0.014, +0.062] | .005 | .025 | reject | A subject component survives a week between sessions. It is smaller than Cao's block − LOSO (.075) |
| S5 reduction of S4 by EA, pBCI | −0.0001 | [−0.023, +0.024] | .998 | .998 | not rejected | CI inside ±0.04: EA does not remove the cross-session subject component |
| S6 EEG − time on task, LOSO, Cao | +0.246 | [+0.206, +0.284] | .0001 | .0007 | reject | EEG adds vigilance information beyond elapsed time |

- **pBCI mean per-subject BA** (three classes, chance .333):

  | Rung | none | EA | EA-rest | RA | z | subject prior |
  |---|---|---|---|---|---|---|
  | Pooled | .811 | .899 | .931 | .912 | .704 | .302 |
  | Session-disjoint | .528 | .533 | .468 | .532 | .609 | .333 |
  | LOSO | .492 | .498 | .455 | .504 | .600 | .333 |

## 2026-10-13. PREREG section 10 re-runs

Exploratory-confirmatory, outside the family of 7. Holm is applied within each dataset
(DEVIATIONS.md 5). Source: `results/section10_summary.json` and `results/rq2_seed_vig.json`.

### RQ2 (SEED-VIG, LOSO)

- Ear-adjacent 6 minus full 17 = +0.012, 95% CI [−0.016, +0.034], **row E (inconclusive)**
  at δ = 0.03.
- The smallest margin the data support is ±0.034; the planned power for an equivalence
  result was 0.14.

### SEED-VIG (Holm over 5)

| Estimate | Value | 95% CI | Row | Holm p | Holm decision |
|---|---|---|---|---|---|
| θ EA | +0.008 | [−0.024, +0.041] | E | 1.00 | retain |
| θ RA | +0.017 | [−0.016, +0.051] | E | 1.00 | retain |
| θ z | +0.062 | [+0.027, +0.098] | A | .017 | reject |
| θ EA-rest | +0.002 | [−0.030, +0.037] | C | 1.00 | retain |
| EEG − time on task | +0.158 | [+0.107, +0.211] | — | .0005 | reject |

### CL-Drive (Holm over 3; n = 18; new pipeline, LOSO BA none .393, pooled .562)

| Estimate | Value | 95% CI | Row | Holm p | Holm decision |
|---|---|---|---|---|---|
| θ EA | −0.017 | [−0.060, +0.025] | E | .92 | retain |
| θ RA | +0.006 | [−0.048, +0.062] | E | .92 | retain |
| θ z | +0.072 | [+0.028, +0.119] | A | .017 | reject |

### STEW (Holm over 6; n = 45 per framing; LOSO effect of each method minus none)

The pooled arm is near ceiling (none: lo/hi .935, rating .918), so only LOSO effects are
estimated, as preregistered. The five-row table has no preregistered reading for a LOSO
effect, so the row given here is descriptive.

| Framing | Method | Effect | 95% CI | Holm p | Holm decision |
|---|---|---|---|---|---|
| lo/hi | EA | −0.052 | [−0.102, −0.001] | .25 | retain |
| lo/hi | RA | +0.042 | [+0.002, +0.085] | .25 | retain |
| lo/hi | z | +0.045 | [+0.012, +0.080] | .068 | retain |
| rating | EA | −0.076 | [−0.154, +0.003] | .25 | retain |
| rating | RA | −0.020 | [−0.075, +0.034] | .47 | retain |
| rating | z | +0.038 | [−0.008, +0.089] | .27 | retain |

**Epoch-level scoring.** These STEW numbers are per-subject BA over epochs, a different
metric from the legacy unit-level scoring (DEVIATIONS.md 5).

### Legacy re-runs under the lock

- CL-Drive is byte-identical.
- STEW core numbers reproduce. The rating overlap arm changed; see DELTA_LOG.md.

## 2026-10-13. COG-BCI preflight (Addendum B2 and B5), before any label was read

Source: `results/cogbci_preflight.json`, written after Deviation 6 (4c18c87).

- **Extraction.** Only the MATB runs (easy, med, diff) and the start-of-session eyes-open
  resting state were extracted: 87 files of each (29 subjects × 3 sessions), 11 GB.
- **B2 structure.** All 29 subjects have all three MATB conditions in all three sessions,
  so n included = 29 and the Cao-style θ (C1, C2) is eligible.
- **B5 overlap identification.** None of the 15 pBCI 2021 participants was confirmed. The
  pre-declared conservative fallback therefore applies: set (b) = COG-BCI subjects 16–29
  (n = 14).
- **Why matching failed** (descriptive, resting data only; the rule was not changed). Over
  58 common channels, session 1 gave 7 mutual nearest-neighbour pairs and session 2 gave 5,
  and no pair agreed between sessions. Many pBCI participants had the same COG-BCI nearest
  neighbour. The log-variance profiles of the two releases' resting files therefore do not
  identify individuals.
- **Consequence.** Set (b) rests on an unverified assumption, that the 2021 competition used
  COG-BCI participants 1–15. If it used others, set (b) may contain pBCI participants, and it
  is then not fully independent of C4 and C5. This is stated wherever set (b) is reported.

## 2026-10-13. Did the 2021 competition use COG-BCI participants 1–15? (documentation only)

**Result: not verifiable from the documentation.** Sources read:

- **Roy et al. (2022), the competition retrospective (PMC10790860).** It gives only "Fifteen
  participants (6 females; average 25 y.o.)". It does not name COG-BCI, give participant IDs,
  or say how the 15 were selected.
- **Hinss et al. (2023), the COG-BCI paper (PMC9918545; first 100,000 characters read).**
  It cites the competition dataset (Zenodo 5055046) and states "Participants are numbered
  from 1 to 29" and "For participants 1–9 the electrode Cz was not recorded". It does not
  map competition participants to COG-BCI numbers, and it does not say that the numbering
  follows recording order.
- **Zenodo 5055046 description.** The competition used "only one task and half the
  participants" of a database "currently being created", released on 2021-07-01. This
  implies the participants recorded by mid-2021, but it does not say those are numbers 1–15.
- **Competition documentation PDF.** "One electrode could not be used" for its participants.
  COG-BCI lacks Cz for participants 1–9 only, and 15 participants cannot all be among 1–9.
  Either the unused electrode was dropped uniformly in the competition release, or it was
  not Cz for everyone. Which is true cannot be determined from documentation.

**Status.** Set (b) (COG-BCI 16–29) remains independent of pBCI 2021 only under an
unverified assumption. Only the dataset authors (Hinss or Roy, ISAE-SUPAERO) could confirm
the mapping. That is an action for the project owner, if wanted.

## 2026-10-13. COG-BCI replication (Addendum B), outside the family of 7

**Run.** `experiments/exp18_cogbci_replication.py run`, on code at 241f1c0 (frozen pipeline
plus Deviations 4 and 6). The run started at 11:11, finished at 14:26 and produced no
errors. Source: `results/cogbci_replication_summary.json`.

**Labelling and reading.** Every p-value here is unadjusted, from a replication outside the
preregistered family. The decision rows use δ = 0.04 on the 95% subject-bootstrap CI. The
mixed model's interval is reported beside it; where the two disagree, the bootstrap row
stands (PREREG section 2). statsmodels warned that some mixed-model fits lie on the boundary
of the parameter space (random-intercept variance near zero).

**B2 ceiling check.** Mean pooled BA for method none was .783 in set (a) and .784 in set (b),
below the .95 threshold. The C1 and C2 estimates are therefore not bounded by a ceiling.

### Set (a): all 29 included subjects

Set (a) is a replication on participants partly shared with pBCI 2021. The shared
participants are the same people in the same sessions, reprocessed from raw signal.

| Claim | Estimate | 95% CI | p | Row | Mixed model |
|---|---|---|---|---|---|
| C4, session-disjoint − LOSO | +0.051 | [+0.035, +0.068] | < .0001 | not inside ±0.04 | — |
| C5, θ EA (session rung) | +0.025 | [+0.008, +0.044] | .010 | A | +0.025 [−0.010, +0.061], row E |
| C1, θ EA (pooled − LOSO) | −0.086 | [−0.117, −0.055] | < .0001 | D | −0.086 [−0.136, −0.036], row D |
| C2, θ EA-rest (pooled − LOSO) | −0.148 | [−0.178, −0.116] | < .0001 | D | −0.148 [−0.202, −0.095], row D |

Mean BA (three classes, chance .333):

| Rung | none | EA | EA-rest |
|---|---|---|---|
| Pooled | .783 | .898 | .919 |
| Session-disjoint | .581 | .585 | .558 |
| LOSO | .531 | .560 | .519 |

### Set (b): subjects 16–29, n = 14

**Caveat.** Set (b) is independent of pBCI 2021 only if the competition used COG-BCI
participants 1–15. That assumption is unverified (see the preflight and documentation
entries above), and it applies to every number in this subsection.

| Claim | Estimate | 95% CI | p | Row | Mixed model |
|---|---|---|---|---|---|
| C4 | +0.064 | [+0.037, +0.092] | .0004 | not inside ±0.04 | — |
| C5 | +0.026 | [−0.006, +0.059] | .16 | E | +0.026 [−0.024, +0.075], row E |
| C1 | −0.074 | [−0.118, −0.030] | .0062 | D | −0.074 [−0.151, +0.004], row E |
| C2 | −0.127 | [−0.170, −0.078] | .0009 | D | −0.127 [−0.214, −0.039], row D |

Mean BA:

| Rung | none | EA | EA-rest |
|---|---|---|---|
| Pooled | .784 | .891 | .906 |
| Session-disjoint | .631 | .638 | .612 |
| LOSO | .567 | .600 | .562 |

### How these bear on the claims

| Claim | Set (a) | Set (b) | Bearing on the claim |
|---|---|---|---|
| C1, C2 (the reversal) | Rows D, with mixed-model agreement | Rows D; for C1 the mixed model gives row E | The reversal **replicates** on a workload task. The mechanism of the widening differs from Cao's: here EA raises pooled BA by .115 while LOSO moves by +.029, whereas on Cao LOSO fell |
| C4 (subject beyond session) | Replicates | Replicates | Replicates in both sets |
| C5 (equivalence on pBCI 2021) | Bootstrap row A (EA reduces the cross-session component by 0.025, upper CI bound above 0.04); mixed model row E | Inconclusive | **Does not replicate.** The pBCI 2021 equivalence reading is not supported here |

## 2026-10-13. Correction to the COG-BCI entry above

Four values in that entry were rounded by hand from four-decimal printouts and differ in
the third decimal from the values in `results/cogbci_replication_summary.json`. Exact
values, with their three-decimal form:

| Quantity | Entry above | Exact | 3 dp |
|---|---|---|---|
| Set (b) C1, upper CI bound | −0.030 | −0.029477 | −0.029 |
| Set (b) C4, estimate | +0.064 | +0.063492 | +0.063 |
| Set (b) C5, lower CI bound | −0.006 | −0.005486 | −0.005 |
| Set (a) C2, mixed-model lower bound | −0.202 | −0.201488 | −0.201 |

No reading or decision row changes. CLAIMS.md and the draft now use the file values, and
the replication table is generated from the file.

## 2026-10-13. Correction: Cao pooled BA without alignment is .855, not .856

The Cao primary and S7 entries above give pooled BA without alignment as .856. The value in
`results/ladder_cao_per_subject.csv` (mean over subjects of seed-averaged BA) is 0.855471,
which is .855 to three decimals. It was double-rounded by hand: first to 0.8555, then to
.856. θ, its CI and every decision row are computed from the file and do not change; only
this quoted mean was wrong. The manuscript prose now takes every number from generated
macros (`experiments/exp21_paper_numbers.py`), and `tests/check_numbers.py` fails on any
hand-typed result.

## 2026-10-13. Post hoc review checks (Deviation 8)

`experiments/exp22_review_checks.py` was committed at a0a561b before it was run; two fixes
for the column selection followed and changed no computation. Its output,
`results/review_checks.json`, is post hoc and exploratory, with no multiplicity control.

- **EA's pooled effect on Cao is not established.** The paired change is +0.014
  [−0.007, +0.035], p = .22. The LOSO change is −0.076 [−0.105, −0.049]. The primary widening
  is therefore a LOSO fall. The draft's statement that a pooled-only study "would report an
  improvement" had no test behind it and has been withdrawn.
- **EA raises both protocols on the workload data.**
  - COG-BCI (a): pooled +0.115 [+0.098, +0.133]; LOSO +0.029 [+0.002, +0.056].
  - COG-BCI (b): pooled +0.106 [+0.083, +0.132]; LOSO +0.033 [+0.001, +0.067].
  - pBCI 2021: pooled +0.088 [+0.065, +0.110]; LOSO +0.006 [−0.036, +0.048].
  - The protocols agree on the sign there, so the replication shows a widening, not a reversal.
- **SEED-VIG.** EA raises both protocols: pooled +0.020 [+0.013, +0.028]; LOSO +0.029
  [−0.005, +0.061].
- **S3 on Cao.** Scored on far-from-training block epochs only, −0.064 [−0.094, −0.038],
  against −0.071 on all block epochs.
- **Eye and muscle sensitivity of θ_EA on Cao.**
  - All features: −0.090 [−0.116, −0.066]. This equals the stored primary estimate, so the
    script reproduces the frozen pipeline.
  - Without delta and gamma: −0.092 [−0.146, −0.047].
  - Without the frontopolar, lateral-frontal and temporal channels: −0.123 [−0.196, −0.064].
- **pBCI 2021 covariance rank.** Every subject-session alignment unit has rank 61 of 61.

No preregistered estimate, decision row or claim changes.

## 2026-10-13. Post hoc checks from review round 2 (Deviation 9)

`experiments/exp23_review_checks_round2.py` was committed at 10bc9ea before it was run.

- **First run, superseded and not committed.** It flagged only response onsets inside the 3-s
  Cao window and found none. The next deviation always follows a response onset by more than
  3 s, but the steering movement ends as little as 0.2 s before it. The check was amended to
  flag any overlap with the movement interval, from response onset to response offset. The
  amendment was logged and committed at e811862 before the rerun.
- **Rerun.**
  - The window overlaps a movement for 4.4% of scored alert and 5.9% of scored drowsy epochs,
    483 epochs in all.
  - Without them, θ_EA = −0.069 [−0.098, −0.044], against −0.090 with them.
  - S6 = +0.266 [+0.219, +0.310].
- **COG-BCI run order, from `notebook.mat`.**
  - 11 of 87 session pairs repeat a participant's MATB order.
  - On the 18 participants whose order never repeats, held-out session − LOSO =
    +0.044 [+0.027, +0.063], and EA's change of it = +0.019 [−0.001, +0.042].

No preregistered estimate, decision row or claim changes.

## 2026-10-13. Correction: two pBCI values in CLAIMS X4

CLAIMS.md X4 gave RA pooled BA as .912 and EA LOSO BA as .498. Both were hand-rounded.
`results/paper_master_summary.csv` gives .911 and .497. The values are corrected in CLAIMS.md;
the manuscript takes these numbers from the generated table.

## 2026-10-13. Causal-filter check on Cao (Deviation 10)

`experiments/exp24_causal_filter_cao.py` was committed at 1c87cf3 before it was run. The
features for method none and EA were rebuilt with the same 1–45 Hz FIR band-pass applied as a
minimum-phase (causal) filter. The epochs are the same (asserted).

- θ_EA = −0.087 [−0.128, −0.049], permutation p = .0006, against −0.090 with the frozen
  zero-phase filter.
- S6 = +0.250 [+0.205, +0.291].
- Mean BA: pooled none .853, pooled EA .869, LOSO none .770, LOSO EA .698.

No preregistered estimate, decision row or claim changes.

## 2026-10-15. Reference-robustness checks (Deviation 11)

`experiments/exp25_robust_reference.py` was committed at 1765be0 before it was run.

- **Cao reference concentration.** The top 5% of epochs by variance supply a median 30% of the
  reference trace (min 12%, max 86%).
- **Cao with an outlier-robust reference.** 226 epochs were excluded from the reference only.
  θ_EA = −0.054 [−0.080, −0.029], permutation p = .0003, against −0.090 [−0.116, −0.066] for
  the primary. Mean BA: pooled none .855, pooled EA-robust .864, LOSO none .765, LOSO
  EA-robust .721.
- **pBCI 2021.** Ledoit-Wolf shrinkage per unit ranges from 0 to 0.0004. The condition number
  of the reference ranges from 9,359 to 344,910.

No preregistered estimate, decision row or claim changes. The primary claim's scope is now
stated as raw signal without artefact rejection.

## 2026-10-15. Reference-composition checks (Deviation 12)

`experiments/exp26_reference_composition.py` was committed at 35bd5dd before it was run.

- **Cao excluded epochs.** The 226 epochs excluded from the robust reference were 49% drowsy,
  against 43% of all analysed epochs. Per recording (34 with exclusions), excluded minus all
  drowsy fraction = −0.08 [−0.183, +0.025].
- **Cao paired difference.** θ_EA with the robust reference minus θ_EA with the primary
  reference, both refitted in this run, = +0.037 [+0.010, +0.071], permutation p = .017. The
  primary refit reproduces −0.090 [−0.116, −0.066]; the robust refit gives −0.054
  [−0.080, −0.029].
- **COG-BCI by participant group.** EA's LOSO effect:
  - participants 1–9: +0.039 [−0.014, +0.093];
  - participants 10–29: +0.024 [−0.005, +0.055].
  - Pooled effects: +0.117 and +0.114.

No preregistered estimate, decision row or claim changes.

## 2026-10-17. Correction: SEED-VIG θ EA-rest upper bound

The PREREG section 10 entry above gives θ EA-rest on SEED-VIG as +0.002 [−0.030, +0.037]. The value
in `results/section10_summary.json` is 0.03647546, which rounds to +0.036. It was hand-rounded. The
estimate and the decision row are unchanged. CLAIMS.md E9 is corrected, and the manuscript takes the
value from the generated table.

## 2026-10-23. Clean full reproduction from raw data: passed

`reproduce.sh` was run in full mode on a clean worktree of commit f6c49d8 with no feature caches.
- **Environment.** A fresh venv with Python 3.14.0 and the versions pinned in `requirements.txt`:
  scikit-learn 1.8.0, NumPy 2.3.4, SciPy 1.16.3, pandas 2.3.3, MNE 1.13.0, statsmodels 0.14.6,
  pyRiemann 0.12 and matplotlib 3.10.7. torch and braindecode were not installed; only the legacy
  EEGNet experiment uses them, and it is not part of the manuscript.
- **Data.** Cao 2019, pBCI 2021 and COG-BCI were fetched and checksum-verified. SEED-VIG, STEW and
  CL-Drive were linked from the local copies.
- **Duration.** 2026-10-21T20:34Z to 2026-10-22T19:32Z, about 23 hours on a laptop CPU.
- **Outcome.** Exit code 0. All 46 regenerated output files matched the committed manifest bit for
  bit, the number and citation checks passed, and the manuscript built. The run's standard output
  is kept in `docs/reproduction_2026-10-23.log`. Its standard error held only library warnings.
- **Earlier attempts did not complete, for reasons unrelated to the code.**
  - Two runs, of ac3b859 and 3fca752, were interrupted when the session ended.
  - Two more, of 012d7a3 and a restart, failed because Windows' temp cleanup deleted files from an
    environment kept in the temp folder.
  - The successful run used an environment and worktree outside the temp folder.
