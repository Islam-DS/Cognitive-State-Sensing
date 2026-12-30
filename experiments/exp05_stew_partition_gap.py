"""RQ1 on STEW: is the partition gap present, how does it compare to SEED-VIG's, and how
much of any inflation in the literature is attributable to label framing, window overlap,
and partitioning, separately (decisions 4-7).

Feature-based baseline only (log band power, 14 channels, gradient-boosted tree): whether
EEGNet is needed on STEW is a decision for after this result is in.

Four pieces, all evaluated at the subject-condition unit level (src/stew_evaluation.py),
never the epoch level (decision 4):

1. Core comparison: non-overlapping 4-second epochs (matching the original STEW paper's
   window size, decision 6), pooled stratified 5-fold CV vs. leave-one-subject-out. This
   isolates the partitioning effect cleanly, with nothing else differing between arms.
2. Framing comparison: the same core design run under both label framings (rating-based
   3-class, primary; lo/hi binary, secondary), so the framing effect can be read off
   directly rather than conflated with anything else.
3. Overlap comparison: the same pooled 5-fold CV design repeated on 0.5-second-step
   overlapping epochs (the literature's window recipe), isolating the overlap effect by
   holding the partition method fixed and changing only the epoching.
4. Faithfulness check, run both ways rather than resolved by judgment (decision 7's source
   description is genuinely ambiguous): five repeated stratified 70/15/15 holdout splits,
   and plain stratified 5-fold CV at 80/20, both on the overlapping epochs.
"""

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import evaluation as ev, results_io as rio, stew_dataset, stew_evaluation as sev

RESULTS_DIR = ROOT / "results"


EPOCH_SECONDS = 4.0
OVERLAP_STEP_SECONDS = 0.5
FRAMINGS = ("rating", "lohi")


model_factory = ev.gbt


def paired_comparison(units_a, units_b):
    """units_a, units_b: (unit_subject, unit_true, unit_prob) tuples, e.g. pooled vs LOSO."""
    per_subj_a = sev.per_subject_accuracy(*units_a)
    per_subj_b = sev.per_subject_accuracy(*units_b)
    common = sorted(set(per_subj_a) & set(per_subj_b))
    a = np.array([per_subj_a[s] for s in common])
    b = np.array([per_subj_b[s] for s in common])
    mean_diff, lo, hi = ev.bootstrap_ci(a - b)
    wilcoxon = ev.paired_wilcoxon(a, b) if not np.allclose(a, b) else None
    return {
        "n_subjects": len(common), "mean_a": float(a.mean()), "mean_b": float(b.mean()),
        "mean_diff_a_minus_b": mean_diff, "diff_ci_95": [lo, hi],
        "wilcoxon_statistic": float(wilcoxon.statistic) if wilcoxon else None,
        "wilcoxon_pvalue": float(wilcoxon.pvalue) if wilcoxon else None,
    }


def unit_label_distribution(y, groups, conditions):
    import pandas as pd
    df = pd.DataFrame({"subject": groups, "condition": conditions, "y": y})
    units = df.groupby(["subject", "condition"], as_index=False).first()
    counts = units["y"].value_counts().sort_index()
    return {int(k): int(v) for k, v in counts.items()}, len(units)


def name_baselines(summary):
    """The metrics call the share of the largest class "chance". For balanced accuracy chance is one over the number of classes, so both are stored under their own names."""
    def rename(v):
        if isinstance(v, dict):
            return {"majority_class_prevalence" if k == "chance" else k: rename(w) for k, w in v.items()}
        return [rename(w) for w in v] if isinstance(v, list) else v
    out = rename(summary)
    for f in out["framings"].values():
        f["balanced_accuracy_chance"] = 1 / len(f["unit_label_distribution"])
    return out


def main():
    all_results = {}
    core_units = {}  # framing -> (loso_units, pooled_units), reused for the per-subject CSV

    for framing in FRAMINGS:
        print(f"\n{'=' * 60}\nframing: {framing}\n{'=' * 60}")
        result = {}

        print("building core (non-overlapping) features...")
        X, y, groups, conditions = stew_dataset.build(EPOCH_SECONDS, None, framing)
        dist, n_units = unit_label_distribution(y, groups, conditions)
        chance = max(dist.values()) / n_units
        print(f"unit-level class distribution: {dist} (n={n_units} units), chance={chance:.3f}")

        print("running LOSO (core)...")
        loso_units = sev.run_loso(X, y, groups, conditions, model_factory)
        loso_metrics = sev.unit_metrics(loso_units[1], loso_units[2])
        loso_ci = sev.cluster_bootstrap_ci(*loso_units)
        print(f"  LOSO: {loso_metrics}, cluster-bootstrap balanced_accuracy CI {loso_ci}")

        print("running pooled 5-fold CV (core)...")
        pooled_units = sev.run_pooled_cv(X, y, groups, conditions, model_factory)
        pooled_metrics = sev.unit_metrics(pooled_units[1], pooled_units[2])
        pooled_ci = sev.cluster_bootstrap_ci(*pooled_units)
        print(f"  pooled: {pooled_metrics}, cluster-bootstrap balanced_accuracy CI {pooled_ci}")

        partition_comparison = paired_comparison(pooled_units, loso_units)
        print(f"  partition effect (pooled - LOSO): {partition_comparison['mean_diff_a_minus_b']:+.3f} "
              f"95% CI {partition_comparison['diff_ci_95']} p={partition_comparison['wilcoxon_pvalue']}")
        core_units[framing] = (loso_units, pooled_units)

        print("building overlapping (0.5s step) features for faithfulness/overlap comparison...")
        Xo, yo, groupso, conditionso = stew_dataset.build(EPOCH_SECONDS, OVERLAP_STEP_SECONDS, framing)

        print("running pooled 5-fold CV (overlapping)...")
        pooled_overlap_units = sev.run_pooled_cv(Xo, yo, groupso, conditionso, model_factory)
        pooled_overlap_metrics = sev.unit_metrics(pooled_overlap_units[1], pooled_overlap_units[2])
        pooled_overlap_ci = sev.cluster_bootstrap_ci(*pooled_overlap_units)
        print(f"  pooled+overlap: {pooled_overlap_metrics}")

        overlap_comparison = paired_comparison(pooled_overlap_units, pooled_units)
        print(f"  pooled overlap vs core diff: {overlap_comparison['mean_diff_a_minus_b']:+.3f} "
              f"95% CI {overlap_comparison['diff_ci_95']} p={overlap_comparison['wilcoxon_pvalue']} "
              f"-- UNINTERPRETABLE if core pooled is already at ceiling; see loso_overlap below instead")

        print("running LOSO (overlapping) -- the only way to isolate overlap's effect when "
              "pooled is already saturated at ceiling and has no room left to move...")
        loso_overlap_units = sev.run_loso(Xo, yo, groupso, conditionso, model_factory)
        loso_overlap_metrics = sev.unit_metrics(loso_overlap_units[1], loso_overlap_units[2])
        loso_overlap_ci = sev.cluster_bootstrap_ci(*loso_overlap_units)
        print(f"  LOSO+overlap: {loso_overlap_metrics}")

        loso_overlap_comparison = paired_comparison(loso_overlap_units, loso_units)
        print(f"  overlap effect under LOSO (overlap - core, no partition leakage present in either arm): "
              f"{loso_overlap_comparison['mean_diff_a_minus_b']:+.3f} "
              f"95% CI {loso_overlap_comparison['diff_ci_95']} p={loso_overlap_comparison['wilcoxon_pvalue']}")

        print("faithfulness interpretation 1: 5x repeated 70/15/15 holdout (overlapping epochs)...")
        holdout_repeats = sev.run_repeated_holdout(Xo, yo, groupso, conditionso, model_factory)
        holdout_avg = {k: float(np.mean([r[k] for r in holdout_repeats])) for k in ("accuracy", "balanced_accuracy", "roc_auc", "chance")}
        holdout_spread = {k: float(np.std([r[k] for r in holdout_repeats])) for k in ("accuracy", "balanced_accuracy")}
        print(f"  mean across 5 repeats: {holdout_avg}, spread (sd) {holdout_spread}")

        print("faithfulness interpretation 2: plain stratified 5-fold CV at 80/20 (overlapping epochs)...")
        # this is the same computation as pooled_overlap_units above: both interpretations
        # run on the same overlapping data, differing only in split mechanics
        cv_metrics_for_faithfulness = pooled_overlap_metrics

        result.update({
            "unit_label_distribution": dist, "n_units": n_units, "chance": chance,
            "loso": loso_metrics, "loso_balanced_accuracy_ci": loso_ci,
            "pooled": pooled_metrics, "pooled_balanced_accuracy_ci": pooled_ci,
            "partition_effect": partition_comparison,
            "pooled_overlap": pooled_overlap_metrics, "pooled_overlap_ci": pooled_overlap_ci,
            "pooled_overlap_vs_core_UNINTERPRETABLE_at_ceiling": overlap_comparison,
            "loso_overlap": loso_overlap_metrics, "loso_overlap_ci": loso_overlap_ci,
            "overlap_effect_under_loso": loso_overlap_comparison,
            "faithfulness_repeated_holdout": {"per_repeat": holdout_repeats, "mean": holdout_avg, "spread_sd": holdout_spread},
            "faithfulness_5fold_cv": cv_metrics_for_faithfulness,
        })
        all_results[framing] = result

    print("\nframing effect (rating vs lohi, both pooled/core):")
    framing_effect = {
        "rating_pooled_balanced_accuracy": all_results["rating"]["pooled"]["balanced_accuracy"],
        "lohi_pooled_balanced_accuracy": all_results["lohi"]["pooled"]["balanced_accuracy"],
        "diff": all_results["lohi"]["pooled"]["balanced_accuracy"] - all_results["rating"]["pooled"]["balanced_accuracy"],
    }
    print(f"  {framing_effect}")

    summary = {
        "epoch_seconds": EPOCH_SECONDS, "overlap_step_seconds": OVERLAP_STEP_SECONDS,
        "model": {"type": "HistGradientBoostingClassifier", **ev.GBT_PARAMS, "random_state": 0},
        "framings": all_results,
        "framing_effect_pooled_core": framing_effect,
    }
    json_path = RESULTS_DIR / "stew_partition_gap_summary.json"
    rio.write_json(json_path, name_baselines(summary))
    print(f"\nwrote {json_path}")

    # per-subject CSV, core LOSO vs pooled, both framings
    rows = []
    for framing in FRAMINGS:
        loso_units, pooled_units = core_units[framing]
        loso_acc = sev.per_subject_accuracy(*loso_units)
        pooled_acc = sev.per_subject_accuracy(*pooled_units)
        for s in sorted(set(loso_acc) & set(pooled_acc)):
            rows.append({"framing": framing, "subject": s, "loso_accuracy": loso_acc[s], "pooled_accuracy": pooled_acc[s]})
    csv_path = RESULTS_DIR / "stew_partition_gap_per_subject.csv"
    with rio.atomic_open(csv_path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {csv_path}")

    # plot: bar chart, LOSO vs pooled vs pooled+overlap, both framings
    fig, ax = plt.subplots(figsize=(9, 6))
    labels, values, colors = [], [], []
    for framing in FRAMINGS:
        r = all_results[framing]
        for cond_name, key, color in [("LOSO", "loso", "tab:blue"), ("pooled", "pooled", "tab:orange"),
                                       ("pooled+overlap", "pooled_overlap", "tab:red")]:
            labels.append(f"{framing}\n{cond_name}")
            values.append(r[key]["balanced_accuracy"])
            colors.append(color)
    ax.bar(labels, values, color=colors)
    ax.axhline(0.5, color="grey", linestyle="--", linewidth=1, label="binary chance (reference only)")
    ax.set_ylabel("Balanced accuracy (unit level)")
    ax.set_title("STEW: partitioning and overlap effects, both label framings")
    ax.legend()
    fig.tight_layout()
    plot_path = RESULTS_DIR / "stew_partition_gap_plot.png"
    rio.save_figure(fig, plot_path, dpi=150)
    print(f"wrote {plot_path}")


if __name__ == "__main__":
    main()
