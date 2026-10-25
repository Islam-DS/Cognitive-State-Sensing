"""CL-Drive: a third dataset, and the first with a genuinely consumer-grade earbud
montage (Muse, TP9/AF7/AF8/TP10) rather than a research-cap electrode relabelled as
ear-adjacent. Two questions:

Part A; does the partition gap (RQ1) generalise to a third dataset, a different task
(cognitive load while driving) and real earbud hardware?

Part B: the question SEED-VIG's constructed ear/non-ear comparison could not settle
cleanly: on a real consumer earbud, does the true behind-ear pair (TP9, TP10) carry more
subject-independent signal than the frontal pair (AF7, AF8)? LOSO only, matching the
project's convention that the location question is asked under the honest protocol.

Feature baseline only (log band power, gradient-boosted tree), consistent with every other
dataset in this project. Cohort, epoching and label-binning choices are stated in
src/cl_drive_data.py and src/cl_drive_dataset.py; both are simplifications relative to a
full treatment of this dataset (no baseline-recording correction, per-epoch NaN exclusion
rather than per-participant), flagged rather than silently decided.
"""

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import cl_drive_data as cld, cl_drive_dataset, evaluation as ev, results_io as rio

RESULTS_DIR = ROOT / "results"




model_factory = ev.gbt


def paired_from_dicts(a_dict, b_dict, metric="balanced_accuracy"):
    common = sorted(set(a_dict) & set(b_dict))
    a = np.array([a_dict[s][metric] for s in common])
    b = np.array([b_dict[s][metric] for s in common])
    mean_diff, lo, hi = ev.bootstrap_ci(a - b)
    wilcoxon = ev.paired_wilcoxon(a, b) if not np.allclose(a, b) else None
    return {
        "n_subjects": len(common), "mean_a": float(a.mean()), "mean_b": float(b.mean()),
        "mean_diff_a_minus_b": mean_diff, "diff_ci_95": [lo, hi],
        "wilcoxon_pvalue": float(wilcoxon.pvalue) if wilcoxon else None,
    }


def main():
    print("building CL-Drive features (all 4 channels)...")
    X, y, groups = cl_drive_dataset.build()
    print(f"{X.shape[0]} epochs, {len(np.unique(groups))} subjects, "
          f"label distribution {np.bincount(y).tolist()}, chance {ev.chance_level(y):.3f}")

    print("\n=== Part A: partition gap (all 4 channels) ===")
    loso_all = ev.run_loso(X, y, groups, model_factory)
    _, pooled_all = ev.run_pooled_cv(X, y, groups, model_factory)
    partition_gap = paired_from_dicts(pooled_all, loso_all)
    print(f"LOSO {partition_gap['mean_b']:.3f} vs pooled {partition_gap['mean_a']:.3f}, "
          f"gap {partition_gap['mean_diff_a_minus_b']:+.3f} 95% CI {partition_gap['diff_ci_95']} "
          f"p={partition_gap['wilcoxon_pvalue']}")

    print("\n=== Part B: TP9/TP10 (behind-ear) vs AF7/AF8 (frontal), LOSO only ===")
    n_bands = X.shape[1] // len(cld.CHANNELS)
    channel_index = {ch: i for i, ch in enumerate(cld.CHANNELS)}

    def cols_for(chans):
        out = []
        for ch in chans:
            c = channel_index[ch]
            out.extend(range(c * n_bands, (c + 1) * n_bands))
        return out

    montages = {"all_4": cld.CHANNELS, "behind_ear": ["TP9", "TP10"], "frontal": ["AF7", "AF8"]}
    loso_by_montage = {"all_4": loso_all}
    for name, chans in montages.items():
        if name == "all_4":
            continue
        cols = cols_for(chans)
        loso_by_montage[name] = ev.run_loso(X[:, cols], y, groups, model_factory)
        mean_bacc = np.mean([m["balanced_accuracy"] for m in loso_by_montage[name].values()])
        print(f"{name} {chans}: mean balanced accuracy {mean_bacc:.3f}")

    location_comparison = paired_from_dicts(loso_by_montage["behind_ear"], loso_by_montage["frontal"])
    print(f"behind-ear vs frontal: {location_comparison['mean_a']:.3f} vs {location_comparison['mean_b']:.3f}, "
          f"diff {location_comparison['mean_diff_a_minus_b']:+.3f} 95% CI {location_comparison['diff_ci_95']} "
          f"p={location_comparison['wilcoxon_pvalue']}")

    all4_vs_behind = paired_from_dicts(loso_by_montage["all_4"], loso_by_montage["behind_ear"])
    print(f"all-4 vs behind-ear: diff {all4_vs_behind['mean_diff_a_minus_b']:+.3f} "
          f"95% CI {all4_vs_behind['diff_ci_95']} p={all4_vs_behind['wilcoxon_pvalue']}")

    # per-subject CSV
    rows = []
    for name, per_subj in loso_by_montage.items():
        for s, m in per_subj.items():
            rows.append({"montage": name, "subject": s, "balanced_accuracy": m["balanced_accuracy"],
                         "accuracy": m["accuracy"], "chance": m["chance"], "n": m["n"]})
    for s, m in pooled_all.items():
        rows.append({"montage": "all_4_pooled", "subject": s, "balanced_accuracy": m["balanced_accuracy"],
                     "accuracy": m["accuracy"], "chance": m["chance"], "n": m["n"]})
    csv_path = RESULTS_DIR / "cl_drive_per_subject.csv"
    with rio.atomic_open(csv_path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nwrote {csv_path}")

    summary = {
        "n_epochs": int(X.shape[0]), "n_subjects": int(len(np.unique(groups))),
        "label_distribution": np.bincount(y).tolist(), "chance": ev.chance_level(y),
        "partition_gap": partition_gap,
        "montage_means": {
            name: float(np.mean([m["balanced_accuracy"] for m in d.values()]))
            for name, d in loso_by_montage.items()
        },
        "location_comparison_behind_ear_vs_frontal": location_comparison,
        "all4_vs_behind_ear": all4_vs_behind,
    }
    json_path = RESULTS_DIR / "cl_drive_summary.json"
    rio.write_json(json_path, summary)
    print(f"wrote {json_path}")

    fig, ax = plt.subplots(figsize=(7, 6))
    names = ["all_4", "behind_ear", "frontal"]
    labels = ["All 4\n(TP9,AF7,AF8,TP10)", "Behind-ear\n(TP9, TP10)", "Frontal\n(AF7, AF8)"]
    means = [summary["montage_means"][n] for n in names]
    sds = [np.std([m["balanced_accuracy"] for m in loso_by_montage[n].values()]) for n in names]
    ax.bar(labels, means, yerr=sds, capsize=4, color=["black", "tab:red", "tab:blue"])
    ax.axhline(1 / 3, color="grey", linestyle="--", linewidth=1, label="3-class chance (reference)")
    ax.set_ylabel("LOSO balanced accuracy")
    ax.set_title("CL-Drive: real consumer earbud montage, cognitive load, LOSO")
    ax.legend()
    fig.tight_layout()
    plot_path = RESULTS_DIR / "cl_drive_plot.png"
    rio.save_figure(fig, plot_path, dpi=150)
    print(f"wrote {plot_path}")


if __name__ == "__main__":
    main()
