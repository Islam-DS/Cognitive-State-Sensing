"""RQ1, smallest version: does changing only the data partition change measured performance
on SEED-VIG?

Feature-based baseline only (log band power, all 17 channels, through the shared feature
function from decision 3), a gradient-boosted tree, classification at the 0.5 PERCLOS
cutoff. Both protocols use identical features and identical model settings, built through
the shared harness in src/evaluation.py; the only thing that differs is the split.

The pooled arm runs as stratified five-fold CV with out-of-fold aggregation
(ev.run_pooled_cv), matching Experiment 4's design so the two are on the same footing:
an earlier version of this script used a single 80/20 split, which under-characterised the
pooled arm's variance relative to LOSO's 21-subject spread (see docs/decisions.md,
decision 8).
"""

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import evaluation as ev, results_io as rio, seed_vig_dataset

RESULTS_DIR = ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

PERCLOS_CUTOFF = 0.5
POOLED_N_SPLITS = 5
model_factory = ev.gbt


def main():
    print("building SEED-VIG feature matrix from Raw_Data (all 17 channels)...")
    X, perclos, groups, _ = seed_vig_dataset.build()
    y = (perclos >= PERCLOS_CUTOFF).astype(int)
    subjects = np.unique(groups)

    print(f"{X.shape[0]} epochs, {X.shape[1]} features, {len(subjects)} subjects")

    overall_chance = ev.chance_level(y)
    per_subject_positive_frac = {int(s): float(y[groups == s].mean()) for s in subjects}
    balance_range = (min(per_subject_positive_frac.values()), max(per_subject_positive_frac.values()))
    print(f"class balance at cutoff {PERCLOS_CUTOFF}: {y.mean():.3f} positive overall, "
          f"chance level {overall_chance:.3f}")
    print(f"per-subject positive fraction ranges from {balance_range[0]:.3f} to {balance_range[1]:.3f} "
          f"-- this is a materially imbalanced label at the subject level, not just in aggregate")

    print("running leave-one-subject-out...")
    loso = ev.run_loso(X, y, groups, model_factory)

    print("running pooled stratified 5-fold CV...")
    pooled_overall, pooled_per_subject = ev.run_pooled_cv(
        X, y, groups, model_factory, n_splits=POOLED_N_SPLITS
    )

    common = sorted(set(loso) & set(pooled_per_subject))
    missing = sorted(set(loso) - set(pooled_per_subject))
    if missing:
        print(f"WARNING: subject(s) {missing} had no epochs in the pooled test split "
              f"and are excluded from the paired comparison")

    rows = [
        {
            "subject": s,
            "loso_n": loso[s]["n"],
            "loso_chance": loso[s]["chance"],
            "loso_accuracy": loso[s]["accuracy"],
            "loso_balanced_accuracy": loso[s]["balanced_accuracy"],
            "loso_roc_auc": loso[s]["roc_auc"],
            "pooled_n": pooled_per_subject[s]["n"],
            "pooled_chance": pooled_per_subject[s]["chance"],
            "pooled_accuracy": pooled_per_subject[s]["accuracy"],
            "pooled_balanced_accuracy": pooled_per_subject[s]["balanced_accuracy"],
            "pooled_roc_auc": pooled_per_subject[s]["roc_auc"],
        }
        for s in common
    ]

    csv_path = RESULTS_DIR / "seed_vig_partition_gap_per_subject.csv"
    with rio.atomic_open(csv_path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {csv_path}")

    loso_acc = np.array([r["loso_accuracy"] for r in rows])
    pooled_acc = np.array([r["pooled_accuracy"] for r in rows])
    loso_bacc = np.array([r["loso_balanced_accuracy"] for r in rows])
    pooled_bacc = np.array([r["pooled_balanced_accuracy"] for r in rows])

    mean_diff_acc, ci_lo_acc, ci_hi_acc = ev.bootstrap_ci(pooled_acc - loso_acc)
    mean_diff_bacc, ci_lo_bacc, ci_hi_bacc = ev.bootstrap_ci(pooled_bacc - loso_bacc)
    wilcoxon_acc = ev.paired_wilcoxon(pooled_acc, loso_acc)
    wilcoxon_bacc = ev.paired_wilcoxon(pooled_bacc, loso_bacc)

    summary = {
        "n_epochs": int(X.shape[0]),
        "n_features": int(X.shape[1]),
        "n_subjects_paired": len(common),
        "subjects_excluded_from_pairing": missing,
        "perclos_cutoff": PERCLOS_CUTOFF,
        "overall_positive_fraction": float(y.mean()),
        "overall_chance_level": overall_chance,
        "per_subject_positive_fraction_range": balance_range,
        "model": {"type": "HistGradientBoostingClassifier", **ev.GBT_PARAMS, "random_state": 0},
        "pooled_split": {
            "scheme": "stratified k-fold, out-of-fold predictions aggregated per subject",
            "n_splits": POOLED_N_SPLITS, "stratified_on": "label",
        },
        "accuracy": {
            "mean_loso": float(loso_acc.mean()),
            "mean_pooled": float(pooled_acc.mean()),
            "mean_gap_pooled_minus_loso": mean_diff_acc,
            "bootstrap_ci_95": [ci_lo_acc, ci_hi_acc],
            "wilcoxon_statistic": float(wilcoxon_acc.statistic),
            "wilcoxon_pvalue": float(wilcoxon_acc.pvalue),
        },
        "balanced_accuracy": {
            "mean_loso": float(loso_bacc.mean()),
            "mean_pooled": float(pooled_bacc.mean()),
            "mean_gap_pooled_minus_loso": mean_diff_bacc,
            "bootstrap_ci_95": [ci_lo_bacc, ci_hi_bacc],
            "wilcoxon_statistic": float(wilcoxon_bacc.statistic),
            "wilcoxon_pvalue": float(wilcoxon_bacc.pvalue),
        },
        "pooled_split_overall": pooled_overall,
    }
    json_path = RESULTS_DIR / "seed_vig_partition_gap_summary.json"
    rio.write_json(json_path, summary)
    print(f"wrote {json_path}")

    fig, ax = plt.subplots(figsize=(7, 6.5))
    for i in range(len(rows)):
        ax.plot([0, 1], [loso_bacc[i], pooled_bacc[i]], color="grey", alpha=0.5, linewidth=1)
    ax.scatter(np.zeros(len(loso_bacc)), loso_bacc, color="tab:blue", zorder=3,
               label="Subject-independent (LOSO)")
    ax.scatter(np.ones(len(pooled_bacc)), pooled_bacc, color="tab:orange", zorder=3,
               label="Subject-dependent (pooled split)")
    ax.axhline(0.5, color="black", linestyle="--", linewidth=1, label="chance (balanced accuracy)")
    ax.set_xlim(-0.3, 1.3)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Subject-independent\n(LOSO)", "Subject-dependent\n(pooled split)"])
    ax.set_ylabel("Balanced accuracy")
    ax.set_title("SEED-VIG per-subject performance under both partition protocols\n"
                  "(log band power + gradient-boosted tree, 17 channels, PERCLOS cutoff 0.5)",
                  fontsize=10)
    ax.legend(loc="lower left")
    fig.tight_layout()
    plot_path = RESULTS_DIR / "seed_vig_partition_gap_plot.png"
    rio.save_figure(fig, plot_path, dpi=150)
    print(f"wrote {plot_path}")

    print("\n=== summary ===")
    print(f"accuracy:          LOSO {loso_acc.mean():.3f} vs pooled {pooled_acc.mean():.3f} "
          f"(gap {mean_diff_acc:+.3f}, 95% CI [{ci_lo_acc:.3f}, {ci_hi_acc:.3f}], "
          f"Wilcoxon p={wilcoxon_acc.pvalue:.4f})")
    print(f"balanced accuracy: LOSO {loso_bacc.mean():.3f} vs pooled {pooled_bacc.mean():.3f} "
          f"(gap {mean_diff_bacc:+.3f}, 95% CI [{ci_lo_bacc:.3f}, {ci_hi_bacc:.3f}], "
          f"Wilcoxon p={wilcoxon_bacc.pvalue:.4f})")


if __name__ == "__main__":
    main()
