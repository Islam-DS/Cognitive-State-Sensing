# Delta log: how headline numbers moved under each Step-1 fix

Every number here is read directly from a results file written by the script named; none
is estimated or rounded by hand. "auto" is the manuscript's original, already-committed
number (scikit-learn's `early_stopping="auto"` default). Where a fix produced no numeric
change (verified, not assumed), that is stated explicitly rather than omitted.

## P9: explicit early_stopping, both settings, all four dataset/framing combinations

Source: `experiments/exp11_early_stopping_sensitivity.py`, output
`results/exp11_early_stopping_sensitivity_es_{true,false}.json`. Core LOSO-vs-pooled
comparison only (STEW's overlap/faithfulness arms were not re-run under both settings;
see the script's own docstring and AUDIT.md P9 for why).

| dataset.metric | auto (original, committed) | es=True | es=False | max \|delta\| vs auto |
|---|---|---|---|---|
| seed_vig.loso | .6547 | .6547 | .6515 | .0032 |
| seed_vig.pooled | .7972 | .7972 | .8028 | .0055 |
| stew_rating.loso | .5514 | .5647 | .5514 | .0133 |
| stew_rating.pooled | 1.0000 | 1.0000 | 1.0000 | .0000 |
| stew_lohi.loso | .9000 | .9000 | .9000 | .0000 |
| stew_lohi.pooled | 1.0000 | 1.0000 | 1.0000 | .0000 |
| cl_drive.loso | .4080 | .3956 | .4080 | .0123 |
| cl_drive.pooled | .5624 | .5478 | .5624 | .0146 |

**Mechanism, confirmed directly, not inferred**: SEED-VIG has 20,355 epochs (>10,000), so
`auto` already meant `True` there; `es=True` reproduces `auto` exactly (0.0000 delta on
both numbers) and `es=False` is the only real change. STEW's core epochs (~3,552) and
CL-Drive (2,762) are both under 10,000, so `auto` already meant `False` there: `es=False`
reproduces `auto` exactly in both, and `es=True` is the only real change. This confirms
AUDIT.md's P9 finding mechanically rather than just by reading sklearn's documentation.

**Verdict**: every delta is small (largest is .0146, on CL-Drive pooled BA) and none
changes the direction or qualitative size of any partition gap, STEW's ceiling behaviour,
or CL-Drive's above-chance LOSO result. STEW lo/hi shows zero sensitivity in either
direction: a genuine null, reported as such. **Decision**: report both `early_stopping`
settings as a sensitivity check in Methods/Results, keep the original
`auto`-based numbers as the headline results throughout the rest of the manuscript (since
no qualitative conclusion depends on this choice), rather than silently replacing them.

## P10: identity-probe chance level

Source: `experiments/exp02_subject_identity_probe.py`, output
`results/seed_vig_identity_probe_summary.json`. Re-run complete. As expected, the
full-feature-vector result itself did not change (accuracy .9934, balanced accuracy
.9927, both still rounding to 99.3%, same classifier/split/seed as before), only which
chance quantities are computed and how they are labelled changed:
`uniform_chance_21way` = 0.047619 (1/21, new field), `majority_class_baseline_21way` =
0.086957 (same value previously mislabelled `chance_level_21way`). Figure 2 panel (a)
regenerated with three bars instead of two; panel (b)'s reference line relabelled
"majority baseline" (unchanged value, now correctly described rather than called
"chance"). One layout side effect from the longer label was caught and fixed before
rebuilding (label repositioned to avoid clipping against the top bar).

## P14: GEE / permutation / mixed-GLM partition-effect statistics (all four combinations)

Source: `experiments/exp12_cluster_robust_statistics.py`, output
`results/exp12_{seed_vig,stew_rating,stew_lohi,cl_drive}_stats.json`. Three methods per
dataset, run directly on per-epoch (SEED-VIG, CL-Drive) or per-unit (STEW, the project's
existing inferential granularity) binary correctness, not on a pre-aggregated per-subject
summary fraction first:

| dataset | GEE coef (log-odds) | GEE p | mixed-GLM | permutation diff | permutation p |
|---|---|---|---|---|---|
| seed_vig | 1.039 | 4.2e-8 | **did not converge** (reported honestly, not hidden) | .157 | 0.0000 |
| stew_rating | 33.1 (perfect separation, see note) | 0.0 | converged: 4.42, p=8.1e-7 | .389 | 0.0000 |
| stew_lohi | 28.4 (perfect separation, see note) | 0.0 | converged: 3.16, p=.0022 | .100 | .0038 |
| cl_drive | 1.095 | 1.1e-29 | converged: 1.133, p=0.0 | .259 | 0.0000 |

**Two honest findings, not swept under the rug.** (1) SEED-VIG's mixed-effects model
(variational Bayes, random subject intercept) did not converge: statsmodels' own
convergence check was initially missed by the code (caught exceptions only, not the
convergence *warning*; fixed before this table was produced: the bug would otherwise
have silently reported "converged: True" on a fit that had not converged). GEE is
reported as the primary method for exactly this reason: it fit reliably everywhere this
was tried, the mixed GLM did not. (2) STEW's GEE coefficients are driven to extreme,
not-meaningfully-interpretable values by perfect separation: the pooled arm scores every
unit correctly (BA = 1.000), so the maximum-likelihood log-odds coefficient for the
partition effect is technically unbounded and the optimizer simply returns a large
number before hitting its tolerance; a known property of (G)LMs under separation, not
a bug. The *p*-value's extreme smallness is still directionally meaningful (and agrees
with Wilcoxon/permutation), but the coefficient magnitude itself is not reported as an
effect size for STEW. The Bayesian mixed GLM, which converged for both STEW framings,
gives the more interpretable magnitude there.

**Verdict**: every dataset's partition effect remains significant and in the same
direction under every method that produced an interpretable result; the permutation
test's observed mean differences exactly reproduce the already-reported per-subject
differences (SEED-VIG .157 is the raw-accuracy gap, consistent with the .143 BA gap
already in the manuscript; STEW rating .389 and lo/hi .100 match the paper's existing
paired-accuracy figures exactly; CL-Drive .259 matches). None of the existing partition-
gap conclusions changes. **Decision**: report GEE (primary) and the permutation test
(secondary, assumption-light) as the paper's inferential framework going forward,
replacing reliance on Wilcoxon-on-a-degenerate-sample-space for STEW specifically; keep
Wilcoxon/bootstrap CIs as already reported for continuity, now triangulated rather than
solely relied upon.

## P18: STEW overlap and block-pooled arms

No new run required: both arms were already computed by the original, committed
`experiments/exp05_stew_partition_gap.py` / `experiments/exp07_block_split.py` runs under
the original `auto` setting. This fix added reporting, not new numbers:
- STEW block-pooled BA: 1.0000 for both framings, identical to random-pooled (0 delta);
`results/exp07_block_split_summary.json`.
- STEW overlap effect under LOSO: rating +0.0333 (95% CI [0, .0778], p=.083); lo/hi
  -0.0222 (95% CI [-.0778, .0333], p=.480); `results/stew_partition_gap_summary.json`.

## P19: log-floor sensitivity

No experiment re-run; a direct numerical sweep (not a classification run) on real SEED-VIG
and STEW epochs, floors 1e-12 through 1e6, confirms the current `1e-12` floor is
indistinguishable from `1e-6` on both datasets' actual feature values, and only begins
distorting features once the floor approaches the signal's real power scale (roughly
1e2-1e4 and up). No manuscript number changes; Methods gains a justification sentence.

## P20: sampling rates

No experiment re-run; both STEW's 128 Hz and CL-Drive's 256 Hz are confirmed directly
against their original papers (search-verified, STEW's own paper text and CL-Drive's
paper via Crossref for the new `angkan2024cldrive` bibliography entry). No manuscript
number changes; Methods wording changed from "inferred" to "confirmed against the source
paper" for both.

## Step 5: early stopping locked, units harmonised, atomic writes and hash manifest

**Early stopping.** `early_stopping=False` is now fixed for every experiment through one
factory, `src/evaluation.gbt`; the `GBT_EARLY_STOPPING` switch and the `_es_` file suffixes
are gone. `exp11_early_stopping_sensitivity.py` still fits both settings on purpose, as the
P9 record. The consequence for each headline number was measured in P9 and is read from
`results/exp11_early_stopping_sensitivity_es_false.json`: STEW and CL-Drive do not move,
because `auto` already meant `False` for them; SEED-VIG LOSO moves from .6547 to .6515 and
SEED-VIG pooled from .7972 to .8028. The legacy results files were not regenerated and still
hold the `auto` numbers the manuscript cites. They will be regenerated under the
preregistered pipeline, and until then the manifest labels them with the commit that last
wrote them.

With early stopping off, no feature subsampling and fewer than 200,000 training samples,
the fitted GBT does not depend on `random_state` (predicted probabilities identical for
seeds 0, 1 and 7 on a 20,000 x 85 synthetic problem). Seed-to-seed variation in this
pipeline therefore comes only from fold assignment.

**Units.** Every loader returns microvolts. STEW is converted from Emotiv ADC counts at
0.51 uV per count (Emotiv's own specification for the EPOC in 14-bit mode; some secondary
sources give 1.95 uV, recorded in `src/stew_data.py`). SEED-VIG and CL-Drive files state no
unit; their values are taken to be uV, and the assumption is written into each loader's
docstring. No number changes. On STEW, every log band-power feature shifts by exactly
2 log10(0.51) = -0.58486 (largest deviation 6.6e-13 over 12 subject-conditions), and a GBT
fitted on the two versions of the feature matrix gives predicted probabilities whose largest
difference is 0.0.

**Atomic writes and manifest.** `src/results_io.py` writes every results and figure file
to a temporary path and renames it only after a clean close, then records its SHA-256, size,
writing script and git commit in `results/MANIFEST.json`. All experiment scripts and
`figures/make_figures.py` now write through it. A simulated crash mid-write left neither the
file nor its temporary copy. The 61 existing results and figure files were adopted with the
commit that last touched each (33 at e90354c, 28 at 2ce53ee, none modified since), and
`python src/results_io.py verify` reports every file matching its hash.

## Section 10: legacy STEW re-run under the early-stopping lock (2026-10-13)

The legacy STEW script was re-run under `early_stopping=False` with
`experiments/exp05_stew_partition_gap.py`.

**What reproduced.** The core comparisons are identical to the committed results:
rating LOSO BA .5514, lo/hi .9000, both pooled 1.000.

**What changed.** The 0.5-s-step overlap arm. It has many more epochs than the 10,000-sample
threshold, so the old `auto` setting had early stopping on there. P9's sensitivity check did
not re-run this arm (see P9 above). Values from `results/stew_partition_gap_summary.json`,
before (auto) and after (off):

| Quantity | auto | off |
|---|---|---|
| Rating, overlap-arm LOSO BA | .5926 | .5647 |
| Rating, overlap effect under LOSO, mean | +0.033 | +0.011 |
| Rating, overlap effect, 95% CI | [.000, .078] | [−0.033, +0.056] |
| Rating, overlap effect, Wilcoxon p | .083 | .655 |
| Lo/hi, overlap-arm ROC AUC | .936 | .938 |

The lo/hi overlap effect (−0.022) and the lo/hi overlap BA are unchanged.

**Reading.** Unchanged: neither framing shows a reliable overlap effect. The earlier
manuscript's figure of +0.033 (p = .083) is superseded by +0.011 (p = .655) wherever the
overlap arm is reported.

The legacy CL-Drive re-run is byte-identical to the committed files.
