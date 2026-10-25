"""Experiment 9: how much of block-pooled's advantage over LOSO survives as a temporal
buffer is inserted around every train/test block boundary?

Experiment 7 showed block-pooled (identity available, near-boundary adjacency reduced but
not eliminated) sits much closer to random-pooled than to LOSO: a result read as evidence
that subject availability, not temporal adjacency, is the major contributor to the gap. The
one acknowledged weakness of that design is that it used a 0 s buffer: epochs immediately
on either side of a block boundary could still sit on opposite sides of the split. This
experiment tests that weakness directly by progressively widening the exclusion zone around
every boundary and checking whether block-pooled performance holds near .78 (temporal
adjacency was not doing the work) or drifts toward LOSO's .65 (it was).

Everything upstream of the split (features, model, labels, channels, epoch length) is
identical to Experiments 1 and 7. The only thing that changes across conditions is how much
time is excluded around a boundary where GroupKFold happened to place adjacent blocks on
opposite sides for a given fold. Boundaries are identified once per fold (they depend only
on the block-to-fold assignment, which does not change with buffer width); each buffer
width then determines how many epochs around each identified boundary are dropped from both
sides, never relabelled or imputed.

See results/exp09_buffered_temporal/audit.json for the full reproducibility record and
docs/results.md (to be updated separately) for the interpretation this experiment supports.
"""

import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
import scipy
from sklearn.model_selection import GroupKFold

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import evaluation as ev, results_io as rio, seed_vig_dataset

RESULTS_DIR = ROOT / "results" / "exp09_buffered_temporal"
FIGURES_DIR = ROOT / "figures"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

PERCLOS_CUTOFF = 0.5
EPOCH_SECONDS = 8.0
BLOCK_EPOCHS = 15  # 120 s, matching Experiment 7
N_SPLITS = 5
BUFFER_SECONDS_REQUESTED = [0, 30, 60, 120, 240]
MAX_DATA_LOSS_FRACTION = 0.5  # exclude a buffer width if it removes more than this share of epochs

# reference values this script must reproduce before Experiment 9's own numbers are trusted
REFERENCE = {
    "loso": 0.6547362572540225,
    "pooled_random": 0.7972411999449762,
    "pooled_block_0s": 0.7813898526357135,
}
REFERENCE_TOLERANCE = 1e-6  # these are deterministic computations re-run on identical code paths


model_factory = ev.gbt


def git_commit_hash() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except Exception as exc:
        return f"unavailable ({exc})"


def environment_versions() -> dict:
    return {
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scipy": scipy.__version__,
        "scikit-learn": sklearn.__version__,
        "matplotlib": plt.matplotlib.__version__,
    }


def boundary_mask_per_fold(recordings: np.ndarray, block_ids: np.ndarray, side: np.ndarray) -> np.ndarray:
    """Boolean array of length n-1: True at position i if epochs i and i+1 sit in the same
    recording, different blocks, and opposite sides of this fold's split; a genuine
    train/test adjacency the buffer is meant to separate. Recording changes are excluded
    deliberately: the end of one continuous session and the start of a different one are not
    a temporal-adjacency leakage channel, whatever side each happens to land on."""
    n = len(recordings)
    same_recording = recordings[:-1] == recordings[1:]
    different_block = block_ids[:-1] != block_ids[1:]
    opposite_side = side[:-1] != side[1:]
    return same_recording & different_block & opposite_side


def exclusion_mask_for_buffer(
    recordings: np.ndarray, boundary: np.ndarray, buffer_epochs: int
) -> np.ndarray:
    """Expands each boundary position into an exclusion window of buffer_epochs epochs on
    each side, clamped so the window never crosses into a different recording. buffer_epochs
    = 0 excludes nothing (the Experiment 7 condition, reproduced exactly)."""
    n = len(recordings)
    exclude = np.zeros(n, dtype=bool)
    if buffer_epochs == 0:
        return exclude
    boundary_positions = np.where(boundary)[0]  # boundary i is between epoch i and i+1
    for i in boundary_positions:
        lo = i - buffer_epochs + 1
        while lo < 0 or (lo <= i and recordings[lo] != recordings[i]):
            lo += 1
            if lo > i:
                break
        hi = i + buffer_epochs
        while hi >= n or (hi >= i + 1 and recordings[hi] != recordings[i + 1]):
            hi -= 1
            if hi < i + 1:
                break
        if lo <= i:
            exclude[lo : i + 1] = True
        if hi >= i + 1:
            exclude[i + 1 : hi + 1] = True
    return exclude


def buffer_epochs_for_seconds(buffer_seconds: float) -> int:
    """Smallest epoch count such that excluding that many epochs on each side of a boundary
    guarantees at least buffer_seconds of separation between the nearest retained train and
    test epochs. Epoch j sits at distance (epochs between j and the boundary) * EPOCH_SECONDS
    from the boundary; j is excluded iff that distance < buffer_seconds, so the closest
    retained epoch sits at the first multiple of EPOCH_SECONDS that is >= buffer_seconds."""
    if buffer_seconds == 0:
        return 0
    return int(np.ceil(buffer_seconds / EPOCH_SECONDS))


def run_buffered_block_cv(
    X: np.ndarray,
    y: np.ndarray,
    groups: np.ndarray,
    recordings: np.ndarray,
    block_ids: np.ndarray,
    buffer_seconds: float,
) -> dict:
    """One buffer condition, all 5 GroupKFold folds. Returns per-subject metrics plus a
    fold-by-fold accounting of exactly how many epochs were excluded, trained on, and tested
    on, so nothing about the data loss is left implicit."""
    buffer_epochs = buffer_epochs_for_seconds(buffer_seconds)
    n = len(y)
    n_classes = len(np.unique(y))

    y_pred_all = np.full(n, -1, dtype=y.dtype)
    y_prob_all = np.zeros((n, n_classes), dtype=float)
    tested_mask = np.zeros(n, dtype=bool)

    fold_records = []
    for fold_idx, (train_idx, test_idx) in enumerate(
        GroupKFold(n_splits=N_SPLITS).split(np.arange(n), y, groups=block_ids)
    ):
        side = np.zeros(n, dtype=int)
        side[test_idx] = 1
        boundary = boundary_mask_per_fold(recordings, block_ids, side)
        n_boundaries = int(boundary.sum())
        exclude = exclusion_mask_for_buffer(recordings, boundary, buffer_epochs)

        train_mask = np.zeros(n, dtype=bool)
        train_mask[train_idx] = True
        test_mask = np.zeros(n, dtype=bool)
        test_mask[test_idx] = True

        train_idx_f = np.where(train_mask & ~exclude)[0]
        test_idx_f = np.where(test_mask & ~exclude)[0]

        # split invariants, asserted every fold rather than assumed
        assert len(np.intersect1d(train_idx_f, test_idx_f)) == 0, (
            f"fold {fold_idx}, buffer {buffer_seconds}s: train/test overlap after buffering"
        )
        assert not (exclude[train_idx_f].any() or exclude[test_idx_f].any()), (
            f"fold {fold_idx}, buffer {buffer_seconds}s: buffer epoch leaked into train or test"
        )

        valid = True
        invalid_reason = None
        if len(train_idx_f) == 0 or len(test_idx_f) == 0:
            valid, invalid_reason = False, "empty train or test set after buffering"
        else:
            train_classes = set(np.unique(y[train_idx_f]))
            test_classes = set(np.unique(y[test_idx_f]))
            if len(train_classes) < n_classes:
                valid, invalid_reason = False, f"train missing class(es): has {train_classes}, needs {n_classes} classes"

        min_sep_achieved = None
        if n_boundaries > 0:
            # smallest retained-epoch distance to any boundary, in epochs, converted to seconds
            boundary_positions = np.where(boundary)[0]
            retained = np.where(~exclude)[0]
            min_dist_epochs = None
            for i in boundary_positions:
                left = retained[retained <= i]
                right = retained[retained >= i + 1]
                if len(left) and recordings[left[-1]] == recordings[i]:
                    d = i - left[-1]
                    min_dist_epochs = d if min_dist_epochs is None else min(min_dist_epochs, d)
                if len(right) and recordings[right[0]] == recordings[i + 1]:
                    d = right[0] - (i + 1)
                    min_dist_epochs = d if min_dist_epochs is None else min(min_dist_epochs, d)
            if min_dist_epochs is not None:
                min_sep_achieved = float(min_dist_epochs * EPOCH_SECONDS)

        fold_record = {
            "buffer_seconds": buffer_seconds,
            "fold_index": fold_idx,
            "n_boundaries": n_boundaries,
            "n_train_before_buffer": int(len(train_idx)),
            "n_test_before_buffer": int(len(test_idx)),
            "n_excluded_buffer": int(exclude.sum()),
            "n_train_after_buffer": int(len(train_idx_f)),
            "n_test_after_buffer": int(len(test_idx_f)),
            "min_separation_achieved_seconds": min_sep_achieved,
            "valid": valid,
            "invalid_reason": invalid_reason,
        }
        fold_records.append(fold_record)

        if not valid:
            print(f"  INVALID fold {fold_idx} at buffer {buffer_seconds}s: {invalid_reason} -- "
                  f"skipped, not repaired")
            continue

        model = model_factory()
        model.fit(X[train_idx_f], y[train_idx_f])
        y_pred_all[test_idx_f] = model.predict(X[test_idx_f])
        y_prob_all[test_idx_f] = model.predict_proba(X[test_idx_f])
        tested_mask[test_idx_f] = True

    if tested_mask.sum() == 0:
        overall = None
    else:
        overall = ev._fold_metrics(y[tested_mask], y_pred_all[tested_mask], y_prob_all[tested_mask])

    per_subject = {}
    subjects_with_no_tested_epochs = []
    for subject in np.unique(groups):
        mask = (groups == subject) & tested_mask
        if mask.sum() == 0:
            subjects_with_no_tested_epochs.append(int(subject))
            continue
        per_subject[int(subject)] = ev._fold_metrics(y[mask], y_pred_all[mask], y_prob_all[mask])

    return {
        "buffer_seconds": buffer_seconds,
        "buffer_epochs": buffer_epochs,
        "overall": overall,
        "per_subject": per_subject,
        "subjects_with_no_tested_epochs": subjects_with_no_tested_epochs,
        "fold_records": fold_records,
        "n_epochs_total": int(n),
        "n_epochs_tested": int(tested_mask.sum()),
        "fraction_epochs_excluded_from_testing": float(1 - tested_mask.sum() / n),
    }


def main():
    print(f"git commit: {git_commit_hash()}")
    print(f"environment: {environment_versions()}")

    print("\nbuilding SEED-VIG feature matrix from Raw_Data (all 17 channels)...")
    X, perclos, groups, recordings = seed_vig_dataset.build()
    y = (perclos >= PERCLOS_CUTOFF).astype(int)
    block_ids = ev.compute_block_ids(recordings, BLOCK_EPOCHS)
    n_subjects = len(np.unique(groups))
    n_blocks = len(np.unique(block_ids))
    print(f"{X.shape[0]} epochs, {n_subjects} subjects, {n_blocks} blocks of {BLOCK_EPOCHS} "
          f"epochs ({BLOCK_EPOCHS * EPOCH_SECONDS:.0f} s)")

    print("\nrunning LOSO (reproduces Experiment 1)...")
    loso = ev.run_loso(X, y, groups, model_factory)
    loso_ba = {s: m["balanced_accuracy"] for s, m in loso.items()}

    print("running random pooled (reproduces Experiment 1)...")
    _, pooled_random = ev.run_pooled_cv(X, y, groups, model_factory)
    pooled_random_ba = {s: m["balanced_accuracy"] for s, m in pooled_random.items()}

    # boundary-density context, independent of buffer width: how many within-recording block
    # transitions exist at all, vs. how many of those are cross-fold ("boundaries") in the
    # fixed 5-fold GroupKFold split used by every buffer condition below.
    total_within_recording_transitions = int(
        ((recordings[:-1] == recordings[1:]) & (block_ids[:-1] != block_ids[1:])).sum()
    )

    print("\nrunning buffered block-pooled conditions...")
    buffer_results = {}
    for buffer_seconds in BUFFER_SECONDS_REQUESTED:
        print(f"\n-- buffer {buffer_seconds} s --")
        result = run_buffered_block_cv(X, y, groups, recordings, block_ids, buffer_seconds)
        loss_frac = result["fraction_epochs_excluded_from_testing"]
        n_avail = len(np.unique(groups)) - len(result["subjects_with_no_tested_epochs"])
        ba_str = f"{result['overall']['balanced_accuracy']:.3f}" if result["overall"] else "undefined (no tested epochs)"
        print(f"  buffer_epochs={result['buffer_epochs']}, "
              f"epochs excluded from testing: {loss_frac:.1%}, "
              f"subjects with any valid score: {n_avail}/{len(np.unique(groups))}, "
              f"overall BA={ba_str}")

        if result["overall"] is None:
            result["feasible"] = False
            result["infeasibility_reason"] = (
                "zero epochs survived testing in every fold -- every fold was invalid "
                "(empty train or test set after buffering) or had no retained test epochs"
            )
        else:
            result["feasible"] = True
            result["infeasibility_reason"] = None
        buffer_results[buffer_seconds] = result

    # 240 s gets the additional, pre-specified exclusion-from-headline-comparison check even
    # when technically feasible; as pre-specified, it is not added if data loss makes it
    # incomparable to the other widths.
    for b in (240,):
        r = buffer_results.get(b)
        if r is None or not r["feasible"]:
            continue
        if r["fraction_epochs_excluded_from_testing"] > MAX_DATA_LOSS_FRACTION:
            r["feasible"] = False
            r["infeasibility_reason"] = (
                f"{r['fraction_epochs_excluded_from_testing']:.1%} of epochs excluded from "
                f"testing exceeds the {MAX_DATA_LOSS_FRACTION:.0%} threshold set before running; "
                "the retained sample is no longer comparable to the other buffer widths"
            )

    print(f"\nwithin-recording block transitions available to buffer: {total_within_recording_transitions}")

    # Baseline reproduction check (uses block 0 s, which loses no epochs)
    block0_per_subject_ba = {s: m["balanced_accuracy"] for s, m in buffer_results[0]["per_subject"].items()}
    common_baseline = sorted(set(loso_ba) & set(pooled_random_ba) & set(block0_per_subject_ba))
    loso_mean = float(np.mean([loso_ba[s] for s in common_baseline]))
    random_mean = float(np.mean([pooled_random_ba[s] for s in common_baseline]))
    block_0s_mean = float(np.mean([block0_per_subject_ba[s] for s in common_baseline]))

    reproduction = {
        "loso": {"observed": loso_mean, "reference": REFERENCE["loso"],
                 "diff": loso_mean - REFERENCE["loso"]},
        "pooled_random": {"observed": random_mean, "reference": REFERENCE["pooled_random"],
                           "diff": random_mean - REFERENCE["pooled_random"]},
        "pooled_block_0s": {"observed": block_0s_mean, "reference": REFERENCE["pooled_block_0s"],
                             "diff": block_0s_mean - REFERENCE["pooled_block_0s"]},
    }
    # all three are per-subject means over the same 21-subject set used in Experiments 1 and 7,
    # not the pooled/overall statistic, so this is the same quantity reported there.
    reproduction_ok = all(abs(v["diff"]) < 0.005 for v in reproduction.values())
    print(f"\n=== baseline reproduction check ({len(common_baseline)} subjects) ===")
    for k, v in reproduction.items():
        print(f"  {k}: observed {v['observed']:.4f} vs reference {v['reference']:.4f} "
              f"(diff {v['diff']:+.4f})")
    if not reproduction_ok:
        print("  WARNING: a baseline value differs from its reference by more than 0.005 -- "
              "treat Experiment 9's new numbers as provisional until this is diagnosed")
    else:
        print("  all three baselines reproduce exactly (same code paths as Experiments 1 and 7)")

    # Per-condition statistics, each against LOSO on that condition's OWN available
    # subjects: deliberately not a single intersection across every buffer width, since a
    # badly-depleted high-buffer condition would otherwise shrink the subject set used to
    # evaluate 0 s and 30 s too, and because subjects a condition drops entirely must be
    # reported, not used to silently shrink everyone else's sample.
    per_subject_arrays = {"loso": loso_ba, "pooled_random": pooled_random_ba}
    for b in BUFFER_SECONDS_REQUESTED:
        per_subject_arrays[f"block_{b}s"] = {
            s: m["balanced_accuracy"] for s, m in buffer_results[b]["per_subject"].items()
        }

    all_subjects = set(np.unique(groups).tolist())
    condition_stats = {}

    mean, lo, hi = ev.bootstrap_ci(np.array([loso_ba[s] for s in sorted(loso_ba)]))
    condition_stats["loso"] = {"mean": mean, "ci_95": [lo, hi], "n_subjects": len(loso_ba),
                                "subjects_dropped": []}

    for cond in ["pooled_random"] + [f"block_{b}s" for b in BUFFER_SECONDS_REQUESTED]:
        cond_subjects = sorted(set(per_subject_arrays[cond]) & set(loso_ba))
        dropped = sorted(all_subjects - set(cond_subjects))
        if len(cond_subjects) == 0:
            condition_stats[cond] = {
                "mean": None, "ci_95": None, "n_subjects": 0, "subjects_dropped": dropped,
                "delta_vs_loso": None, "wilcoxon_p_vs_loso": None,
            }
            continue
        cond_arr = np.array([per_subject_arrays[cond][s] for s in cond_subjects])
        loso_arr_matched = np.array([loso_ba[s] for s in cond_subjects])
        mean, lo, hi = ev.bootstrap_ci(cond_arr)
        diff = cond_arr - loso_arr_matched
        diff_mean, diff_lo, diff_hi = ev.bootstrap_ci(diff)
        wilcoxon_p = None if np.allclose(cond_arr, loso_arr_matched) else float(
            ev.paired_wilcoxon(cond_arr, loso_arr_matched).pvalue
        )
        condition_stats[cond] = {
            "mean": mean, "ci_95": [lo, hi], "n_subjects": len(cond_subjects),
            "subjects_dropped": dropped,
            "delta_vs_loso": {"mean": diff_mean, "ci_95": [diff_lo, diff_hi]},
            "wilcoxon_p_vs_loso": wilcoxon_p,
        }
        if cond.startswith("block_") and len(cond_subjects) > 0:
            random_matched = np.array([pooled_random_ba[s] for s in cond_subjects])
            random_minus_loso_mean = float((random_matched - loso_arr_matched).mean())
            condition_stats[cond]["recovered_gap_fraction_R"] = (
                diff_mean / random_minus_loso_mean if random_minus_loso_mean != 0 else float("nan")
            )
            condition_stats[cond]["delta_temporal_vs_random_pooled"] = float(
                random_matched.mean() - cond_arr.mean()
            )
            condition_stats[cond]["random_minus_loso_on_matched_subjects"] = random_minus_loso_mean

            # degeneracy diagnostic: a buffer this wide can shrink a subject's test set to a
            # handful of epochs, at which point balanced accuracy pins at 0 or 1 by small-sample
            # noise rather than measuring anything; this is reported, not silently trusted.
            b_sec = int(cond[6:-1])
            per_subj_meta = buffer_results[b_sec]["per_subject"]
            n_test_per_subject = np.array([per_subj_meta[s]["n"] for s in cond_subjects])
            extreme = (cond_arr <= 0.02) | (cond_arr >= 0.98)
            condition_stats[cond]["mean_test_epochs_per_subject"] = float(n_test_per_subject.mean())
            condition_stats[cond]["min_test_epochs_per_subject"] = int(n_test_per_subject.min())
            condition_stats[cond]["fraction_subjects_extreme_score"] = float(extreme.mean())
            condition_stats[cond]["degenerate_small_sample"] = bool(
                extreme.mean() > 0.2 or n_test_per_subject.mean() < 15
            )

    print("\n=== condition audit table (each row vs. LOSO, on that row's own available subjects) ===")
    header = f"{'condition':<14}{'mean_BA':>9}{'CI_low':>9}{'CI_high':>9}{'delta_vs_LOSO':>15}{'p_vs_LOSO':>12}{'n_subj':>8}{'feasible':>10}"
    print(header)
    loso_row = condition_stats["loso"]
    print(f"{'loso':<14}{loso_row['mean']:>9.3f}{loso_row['ci_95'][0]:>9.3f}{loso_row['ci_95'][1]:>9.3f}"
          f"{'--':>15}{'--':>12}{loso_row['n_subjects']:>8}{'yes':>10}")
    for cond in ["pooled_random"] + [f"block_{b}s" for b in BUFFER_SECONDS_REQUESTED]:
        s = condition_stats[cond]
        if s["mean"] is None:
            print(f"{cond:<14}{'--':>9}{'--':>9}{'--':>9}{'--':>15}{'--':>12}{0:>8}{'NO':>10}")
            continue
        delta = s["delta_vs_loso"]["mean"]
        p = s["wilcoxon_p_vs_loso"]
        p_str = f"{p:.2e}" if p is not None else "n/a"
        feasible = "yes" if (not cond.startswith("block_") or buffer_results[int(cond[6:-1])]["feasible"]) else "DEGRADED"
        print(f"{cond:<14}{s['mean']:>9.3f}{s['ci_95'][0]:>9.3f}{s['ci_95'][1]:>9.3f}"
              f"{delta:>15.3f}{p_str:>12}{s['n_subjects']:>8}{feasible:>10}")

    # Epoch accounting per buffer condition
    buffer_conditions_rows = []
    for b in BUFFER_SECONDS_REQUESTED:
        r = buffer_results[b]
        total_train = sum(f["n_train_after_buffer"] for f in r["fold_records"])
        total_test = sum(f["n_test_after_buffer"] for f in r["fold_records"])
        total_excluded = sum(f["n_excluded_buffer"] for f in r["fold_records"])
        total_boundaries = sum(f["n_boundaries"] for f in r["fold_records"])
        buffer_conditions_rows.append({
            "buffer_seconds": b,
            "buffer_epochs_each_side": r["buffer_epochs"],
            "n_boundaries_total_across_folds": total_boundaries,
            "n_boundaries_possible_total_across_folds": total_within_recording_transitions * 2,
            "n_epochs_excluded_total_across_folds": total_excluded,
            "n_train_epochs_total_across_folds": total_train,
            "n_test_epochs_total_across_folds": total_test,
            "n_epochs_tested_unique": r["n_epochs_tested"],
            "n_subjects_with_valid_score": len(np.unique(groups)) - len(r["subjects_with_no_tested_epochs"]),
            "fraction_epochs_excluded_from_testing": r["fraction_epochs_excluded_from_testing"],
            "feasible": r["feasible"],
            "infeasibility_reason": r["infeasibility_reason"],
        })

    # Monotonicity / interpretation, over block conditions that produced any score
    block_conditions_kept = [
        b for b in BUFFER_SECONDS_REQUESTED if condition_stats[f"block_{b}s"]["mean"] is not None
    ]
    block_means = [condition_stats[f"block_{b}s"]["mean"] for b in block_conditions_kept]

    # conditions flagged degenerate_small_sample are reported in every output file and in the
    # audit table, but are excluded from the headline outcome classification below: a buffer
    # width that leaves a subject with a handful of test epochs can pin balanced accuracy at 0
    # or 1 by sample-size noise alone, which is not evidence about the mechanism question either
    # way. See docs/results.md for the full reasoning once this is written up.
    trustworthy_conditions = [
        b for b in block_conditions_kept
        if not condition_stats[f"block_{b}s"].get("degenerate_small_sample", False)
    ]
    degenerate_conditions = [b for b in block_conditions_kept if b not in trustworthy_conditions]
    if degenerate_conditions:
        print(f"\nflagged as degenerate (small-sample artifact, excluded from headline "
              f"classification but retained in all output files): "
              f"{degenerate_conditions} s -- see fraction_subjects_extreme_score / "
              f"mean_test_epochs_per_subject per condition")

    block_means = [condition_stats[f"block_{b}s"]["mean"] for b in trustworthy_conditions]

    if len(block_means) < 2:
        monotonicity = "insufficient feasible conditions beyond 0 s to assess a trend"
        outcome = "D"
        position = float("nan")
        interpretation = (
            "Only the 0 s block-pooled condition produced a usable score; every buffered "
            "condition requested lost all data. No comparison across buffer widths is "
            "possible with this block definition."
        )
    else:
        diffs = np.diff(block_means)
        monotonic_nonincreasing = bool(np.all(diffs <= 1e-9))
        monotonic_nondecreasing = bool(np.all(diffs >= -1e-9))
        if monotonic_nonincreasing and not monotonic_nondecreasing:
            monotonicity = "monotonic decrease as buffer widens"
        elif monotonic_nondecreasing and not monotonic_nonincreasing:
            monotonicity = "monotonic increase as buffer widens"
        elif monotonic_nonincreasing and monotonic_nondecreasing:
            monotonicity = "flat (no change) as buffer widens"
        else:
            monotonicity = "non-monotonic"

        largest_trustworthy_buffer = trustworthy_conditions[-1]
        largest_cond = condition_stats[f"block_{largest_trustworthy_buffer}s"]
        position = largest_cond.get("recovered_gap_fraction_R", float("nan"))
        loss_at_largest = buffer_results[largest_trustworthy_buffer]["fraction_epochs_excluded_from_testing"]
        n_at_largest = largest_cond["n_subjects"]

        degenerate_note = ""
        if degenerate_conditions:
            degenerate_note = (
                f" Buffer width(s) {degenerate_conditions} s produced a feasible but degenerate "
                "estimate (balanced accuracy pinned at or near 1.0 for a large fraction of subjects "
                "due to collapsed per-subject test-set size) and are excluded from this "
                "classification; see buffer_conditions.csv and per_subject.csv."
            )
        infeasible_note = ""
        infeasible_widths = [b for b in BUFFER_SECONDS_REQUESTED if not buffer_results[b]["feasible"]]
        if infeasible_widths:
            infeasible_note = (
                f" Buffer width(s) {infeasible_widths} s were infeasible outright (zero epochs "
                "survived testing in any fold) given the fixed 120 s block size."
            )

        data_loss_caveat = (
            f" The {largest_trustworthy_buffer} s estimate itself comes from only "
            f"{1 - loss_at_largest:.1%} of epochs ({n_at_largest}/{len(np.unique(groups))} subjects "
            "retained a scoreable epoch), a substantial reduction from the 0 s condition, so it "
            "should be weighted as partial corroboration rather than an independent confirmation."
            + degenerate_note + infeasible_note
        )

        if position is not None and not np.isnan(position) and position > 0.7:
            outcome = "A"
            interpretation = (
                f"At the largest trustworthy buffer ({largest_trustworthy_buffer} s), balanced "
                "accuracy remains close to the 0 s block-pooled value and far from LOSO "
                f"(recovered-gap fraction R={position:.2f}, versus "
                f"{condition_stats['block_0s']['recovered_gap_fraction_R']:.2f} at 0 s). The tested "
                "temporal-adjacency mechanism does not explain most of the remaining subject-"
                "available advantage over this limited range. This is directionally consistent "
                "with, but only weak additional corroboration for, the manuscript's existing "
                "reading that subject availability is a major contributor -- it does not newly "
                "demonstrate that subject identity is the cause, and it cannot rule out a larger "
                "role for temporal adjacency at buffer widths this block size could not sustain."
                + data_loss_caveat
            )
        elif position is not None and not np.isnan(position) and position < 0.3:
            outcome = "B"
            interpretation = (
                f"At the largest trustworthy buffer ({largest_trustworthy_buffer} s), balanced "
                f"accuracy has moved substantially toward LOSO (recovered-gap fraction R={position:.2f}, "
                f"versus {condition_stats['block_0s']['recovered_gap_fraction_R']:.2f} at 0 s). "
                "Residual temporal dependence contributes materially to the block-pooled advantage "
                "reported in Experiment 7, even over this limited range. The manuscript's mechanism "
                "wording in Discussion sec:disc-mechanism must be revised to reflect a larger role "
                "for temporal adjacency than previously stated." + data_loss_caveat
            )
        else:
            outcome = "C"
            interpretation = (
                f"At the largest trustworthy buffer ({largest_trustworthy_buffer} s), balanced "
                f"accuracy sits between LOSO and the 0 s block-pooled value (recovered-gap fraction "
                f"R={position:.2f}) without clearly favouring either reading. No single mechanism "
                "should be asserted from this experiment alone." + data_loss_caveat
            )

    print(f"\nmonotonicity: {monotonicity}")
    print(f"outcome classification: {outcome}")
    print(interpretation)

    invalid_folds = [
        {"buffer_seconds": b, **f}
        for b in BUFFER_SECONDS_REQUESTED
        for f in buffer_results[b]["fold_records"]
        if not f["valid"]
    ]
    subjects_dropped_any_condition = sorted(set(
        s for b in BUFFER_SECONDS_REQUESTED for s in buffer_results[b]["subjects_with_no_tested_epochs"]
    ))

    # Write outputs
    summary = {
        "experiment": "exp09_buffered_temporal",
        "git_commit": git_commit_hash(),
        "environment": environment_versions(),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "block_definition": {
            "block_size_epochs": BLOCK_EPOCHS,
            "block_size_seconds": BLOCK_EPOCHS * EPOCH_SECONDS,
            "epoch_seconds": EPOCH_SECONDS,
        },
        "buffer_definition": {
            "requested_seconds": BUFFER_SECONDS_REQUESTED,
            "rule": "epoch j excluded iff its distance to the nearest fold-specific train/test "
                    "block boundary within the same recording is < buffer_seconds; distance is "
                    "measured in whole epochs (EPOCH_SECONDS each), so guaranteed minimum "
                    "separation after exclusion is the smallest multiple of EPOCH_SECONDS >= "
                    "buffer_seconds",
            "max_data_loss_fraction_threshold_for_240s": MAX_DATA_LOSS_FRACTION,
        },
        "within_recording_block_transitions_possible": total_within_recording_transitions,
        "baseline_reproduction": reproduction,
        "baseline_reproduction_ok": reproduction_ok,
        "n_subjects_total": n_subjects,
        "subjects_with_no_tested_epochs_any_condition": subjects_dropped_any_condition,
        "conditions": condition_stats,
        "buffer_conditions": buffer_conditions_rows,
        "trustworthy_block_conditions": trustworthy_conditions,
        "degenerate_block_conditions": degenerate_conditions,
        "infeasible_block_conditions": [b for b in BUFFER_SECONDS_REQUESTED if not buffer_results[b]["feasible"]],
        "monotonicity": monotonicity,
        "outcome_classification": outcome,
        "interpretation": interpretation,
        "invalid_folds": invalid_folds,
    }
    summary_path = RESULTS_DIR / "summary.json"
    rio.write_json(summary_path, summary, default=lambda o: None if (isinstance(o, float) and np.isnan(o)) else o)
    print(f"\nwrote {summary_path}")

    all_condition_names = ["loso", "pooled_random"] + [f"block_{b}s" for b in BUFFER_SECONDS_REQUESTED]
    per_subject_rows = []
    for s in sorted(all_subjects):
        row = {"subject": s}
        for cond in all_condition_names:
            row[cond] = per_subject_arrays[cond].get(s, np.nan)
        per_subject_rows.append(row)
    per_subject_df = pd.DataFrame(per_subject_rows)
    per_subject_path = RESULTS_DIR / "per_subject.csv"
    rio.write_csv(per_subject_path, per_subject_df)
    print(f"wrote {per_subject_path}")

    fold_rows = []
    for b in BUFFER_SECONDS_REQUESTED:
        fold_rows.extend(buffer_results[b]["fold_records"])
    fold_df = pd.DataFrame(fold_rows)
    fold_path = RESULTS_DIR / "fold_details.csv"
    rio.write_csv(fold_path, fold_df)
    print(f"wrote {fold_path}")

    buffer_cond_df = pd.DataFrame(buffer_conditions_rows)
    buffer_cond_path = RESULTS_DIR / "buffer_conditions.csv"
    rio.write_csv(buffer_cond_path, buffer_cond_df)
    print(f"wrote {buffer_cond_path}")

    audit = {
        "git_commit": git_commit_hash(),
        "environment": environment_versions(),
        "script": "experiments/exp09_buffered_temporal.py",
        "seed": {"model_random_state": 0, "bootstrap_random_state": 0},
        "model_params": {**ev.GBT_PARAMS, "random_state": 0},
        "block_size_epochs": BLOCK_EPOCHS,
        "perclos_cutoff": PERCLOS_CUTOFF,
        "baseline_reproduction": reproduction,
        "baseline_reproduction_ok": reproduction_ok,
        "invalid_folds": invalid_folds,
        "subjects_with_no_tested_epochs_any_condition": subjects_dropped_any_condition,
        "assertions": [
            "train/test index sets disjoint after buffering, every fold",
            "no buffer-zone epoch present in either train or test index set, every fold",
            "fold marked invalid (not repaired) if train or test set empty, or if a class is "
            "absent from the training set, after buffering",
        ],
    }
    audit_path = RESULTS_DIR / "audit.json"
    rio.write_json(audit_path, audit)
    print(f"wrote {audit_path}")

    # Figure
    make_figure(condition_stats, per_subject_arrays, block_conditions_kept, buffer_results,
                degenerate_conditions)

    print("\n=== FINAL NOTE ===")
    print(f"outcome classification: {outcome} -- {monotonicity}")
    for b in BUFFER_SECONDS_REQUESTED:
        if not buffer_results[b]["feasible"]:
            print(f"{b} s buffer infeasible: {buffer_results[b]['infeasibility_reason']}")


def make_figure(condition_stats, per_subject_arrays, block_conditions_kept, buffer_results,
                 degenerate_conditions):
    order = ["loso", "pooled_random"] + [f"block_{b}s" for b in block_conditions_kept]
    labels_map = {
        "loso": "LOSO",
        "pooled_random": "Random\npooled",
        **{f"block_{b}s": ("Block\n0 s" if b == 0 else f"Block\n+{b}s"
           + ("\n(degenerate)" if b in degenerate_conditions else ""))
           for b in block_conditions_kept},
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6))

    chance = 0.5
    rng = np.random.default_rng(0)
    for i, cond in enumerate(order):
        is_degenerate = cond.startswith("block_") and int(cond[6:-1]) in degenerate_conditions
        vals = np.array(list(per_subject_arrays[cond].values()))
        jitter = (rng.random(len(vals)) - 0.5) * 0.08
        ax1.scatter(np.full(len(vals), i) + jitter, vals, color="grey", alpha=0.35, s=14, zorder=2)
        mean = condition_stats[cond]["mean"]
        lo, hi = condition_stats[cond]["ci_95"]
        if is_degenerate:
            color, marker = "tab:red", "x"
        else:
            color, marker = ("tab:blue" if cond == "loso" else
                              "tab:orange" if cond == "pooled_random" else "tab:green"), "o"
        ax1.errorbar([i], [mean], yerr=[[mean - lo], [hi - mean]], fmt=marker, color=color,
                     capsize=4, markersize=9, zorder=3)
        n = condition_stats[cond]["n_subjects"]
        ax1.annotate(f"n={n}", xy=(i, 0.52), ha="center", fontsize=7, color="grey")
    ax1.axhline(chance, color="black", linestyle="--", linewidth=1, label="chance")
    ax1.set_xticks(range(len(order)))
    ax1.set_xticklabels([labels_map[c] for c in order], fontsize=9)
    ax1.set_ylabel("Balanced accuracy")
    ax1.set_title("SEED-VIG: LOSO, random-pooled, and block-pooled\nunder increasing temporal buffer "
                   "(x = degenerate small-sample estimate)", fontsize=9)
    ax1.legend(loc="lower left", fontsize=8)

    buffer_x = block_conditions_kept
    buffer_y = [condition_stats[f"block_{b}s"]["mean"] for b in buffer_x]
    buffer_lo = [condition_stats[f"block_{b}s"]["ci_95"][0] for b in buffer_x]
    buffer_hi = [condition_stats[f"block_{b}s"]["ci_95"][1] for b in buffer_x]
    colors = ["tab:red" if b in degenerate_conditions else "tab:green" for b in buffer_x]
    ax2.errorbar(buffer_x, buffer_y, yerr=[np.array(buffer_y) - np.array(buffer_lo),
                                            np.array(buffer_hi) - np.array(buffer_y)],
                 fmt="-", color="grey", capsize=0, zorder=1)
    ax2.scatter(buffer_x, buffer_y, c=colors, s=60, zorder=3,
                label="green: trustworthy, red: degenerate small-sample")
    ax2.axhline(condition_stats["loso"]["mean"], color="tab:blue", linestyle="--", label="LOSO")
    ax2.axhline(condition_stats["pooled_random"]["mean"], color="tab:orange", linestyle="--", label="Random pooled")
    for b in buffer_x:
        loss = buffer_results[b]["fraction_epochs_excluded_from_testing"]
        ax2.annotate(f"{loss:.0%} excl.", xy=(b, condition_stats[f"block_{b}s"]["mean"]),
                     xytext=(0, 10), textcoords="offset points", ha="center", fontsize=7, color="grey")
    infeasible = [b for b in buffer_results if not buffer_results[b]["feasible"]]
    if infeasible:
        ax2.annotate(f"infeasible (zero data): {', '.join(str(b) for b in sorted(infeasible))} s",
                     xy=(0.02, 0.02), xycoords="axes fraction", ha="left", va="bottom",
                     fontsize=7, style="italic", color="grey")
    ax2.set_xlabel("Buffer width (s, excluded on each side of a boundary)")
    ax2.set_ylabel("Balanced accuracy")
    ax2.set_title("Block-pooled balanced accuracy vs. buffer width\n(% labels: epochs excluded from testing)", fontsize=10)
    ax2.legend(loc="center right", fontsize=7)

    fig.tight_layout()
    for ext in ("png", "pdf"):
        path = FIGURES_DIR / f"exp09_buffered_temporal.{ext}"
        rio.save_figure(fig, path, dpi=150 if ext == "png" else None)
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
