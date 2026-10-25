"""RQ2: how much subject-independent vigilance performance survives montage reduction,
and is any drop about channel location or merely channel count?

LOSO only: the pooled arm answered what it needed to in Experiment 1 and does not need
repeating for a channel-count question. The 17-channel condition reuses Experiment 1's
per-subject LOSO scores rather than rerunning them, since nothing about the model, cutoff
or features has changed for that condition.

Features are the full 85-column (17 channel x 5 band) matrix built by the same function
used in Experiment 1 (decision 3); each reduced condition selects the columns for its
channels rather than recomputing. This is not a shortcut around decision 3: Welch band
power is computed independently per channel (src/features.py never looks across channels),
so selecting columns from the full matrix is numerically identical to recomputing power
from Raw_Data restricted to that channel subset; there is no cross-channel step whose
result could differ.

Channel subsets (approved before running, see docs/decisions.md):
  ear-adjacent, narrowing anterior-to-posterior toward the ear canal:
    6: FT7 FT8 T7 T8 TP7 TP8 -> 4: T7 T8 TP7 TP8 -> 2: T7 T8
  non-ear contrast, same rule, narrowing toward the occipital pole:
    6: CP1 CP2 PO3 PO4 O1 O2 -> 4: PO3 PO4 O1 O2 -> 2: O1 O2
"""

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import evaluation as ev, results_io as rio, seed_vig_data as svd, seed_vig_dataset
from src.features import BANDS

RESULTS_DIR = ROOT / "results"
PERCLOS_CUTOFF = 0.5
N_BANDS = len(BANDS)

CONDITIONS = {
    "17_full": {"channels": None, "region": "full"},
    "ear_6": {"channels": ["FT7", "FT8", "T7", "T8", "TP7", "TP8"], "region": "ear"},
    "ear_4": {"channels": ["T7", "T8", "TP7", "TP8"], "region": "ear"},
    "ear_2": {"channels": ["T7", "T8"], "region": "ear"},
    "nonear_6": {"channels": ["CP1", "CP2", "PO3", "PO4", "O1", "O2"], "region": "nonear"},
    "nonear_4": {"channels": ["PO3", "PO4", "O1", "O2"], "region": "nonear"},
    "nonear_2": {"channels": ["O1", "O2"], "region": "nonear"},
}


model_factory = ev.gbt


def load_exp1_loso() -> dict[int, dict]:
    path = RESULTS_DIR / "seed_vig_partition_gap_per_subject.csv"
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    return {
        int(r["subject"]): {
            "n": int(r["loso_n"]),
            "chance": float(r["loso_chance"]),
            "accuracy": float(r["loso_accuracy"]),
            "balanced_accuracy": float(r["loso_balanced_accuracy"]),
            "roc_auc": float(r["loso_roc_auc"]),
        }
        for r in rows
    }


def main():
    print("building SEED-VIG feature matrix (full 17-channel, 5-band) once...")
    X, perclos, groups, _ = seed_vig_dataset.build()
    y = (perclos >= PERCLOS_CUTOFF).astype(int)
    channels = svd.load_raw(svd.list_recordings()[0])[1]
    channel_index = {ch: i for i, ch in enumerate(channels)}

    all_results: dict[str, dict[int, dict]] = {}
    for name, spec in CONDITIONS.items():
        if spec["channels"] is None:
            print(f"{name}: reusing Experiment 1 LOSO scores (all 17 channels)")
            all_results[name] = load_exp1_loso()
            continue
        cols = []
        for ch in spec["channels"]:
            c = channel_index[ch]
            cols.extend(range(c * N_BANDS, (c + 1) * N_BANDS))
        print(f"{name}: {spec['channels']} ({len(spec['channels'])} channels, "
              f"{len(cols)} features) -- running LOSO...")
        all_results[name] = ev.run_loso(X[:, cols], y, groups, model_factory)

    subjects = sorted(all_results["17_full"])

    rows = []
    for name, spec in CONDITIONS.items():
        n_ch = len(spec["channels"]) if spec["channels"] else 17
        for s in subjects:
            m = all_results[name][s]
            rows.append({
                "condition": name, "region": spec["region"], "n_channels": n_ch,
                "subject": s, "n": m["n"], "chance": m["chance"],
                "accuracy": m["accuracy"], "balanced_accuracy": m["balanced_accuracy"],
                "roc_auc": m["roc_auc"],
            })

    csv_path = RESULTS_DIR / "seed_vig_channel_reduction_per_subject.csv"
    with rio.atomic_open(csv_path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {csv_path}")

    condition_summary = {}
    for name, spec in CONDITIONS.items():
        bacc = np.array([all_results[name][s]["balanced_accuracy"] for s in subjects])
        acc = np.array([all_results[name][s]["accuracy"] for s in subjects])
        mean_bacc, lo_bacc, hi_bacc = ev.bootstrap_ci(bacc)
        mean_acc, lo_acc, hi_acc = ev.bootstrap_ci(acc)
        condition_summary[name] = {
            "n_channels": len(spec["channels"]) if spec["channels"] else 17,
            "region": spec["region"],
            "mean_balanced_accuracy": mean_bacc,
            "balanced_accuracy_ci_95": [lo_bacc, hi_bacc],
            "mean_accuracy": mean_acc,
            "accuracy_ci_95": [lo_acc, hi_acc],
        }
        print(f"{name}: balanced accuracy {mean_bacc:.3f} [{lo_bacc:.3f}, {hi_bacc:.3f}]")

    def paired_comparison(name_a: str, name_b: str) -> dict:
        a = np.array([all_results[name_a][s]["balanced_accuracy"] for s in subjects])
        b = np.array([all_results[name_b][s]["balanced_accuracy"] for s in subjects])
        mean_diff, lo, hi = ev.bootstrap_ci(a - b)
        wilcoxon = ev.paired_wilcoxon(a, b)
        return {
            "a": name_a, "b": name_b,
            "mean_a": float(a.mean()), "mean_b": float(b.mean()),
            "mean_diff_a_minus_b": mean_diff, "diff_ci_95": [lo, hi],
            "wilcoxon_statistic": float(wilcoxon.statistic), "wilcoxon_pvalue": float(wilcoxon.pvalue),
        }

    named_comparisons = {
        "ear_2_vs_nonear_2": paired_comparison("ear_2", "nonear_2"),
        "ear_6_vs_nonear_6": paired_comparison("ear_6", "nonear_6"),
        "17_full_vs_ear_2": paired_comparison("17_full", "ear_2"),
        "17_full_vs_nonear_2": paired_comparison("17_full", "nonear_2"),
        "17_full_vs_ear_6": paired_comparison("17_full", "ear_6"),
    }
    for key, comp in named_comparisons.items():
        print(f"{key}: ear {comp['mean_a']:.3f} vs non-ear {comp['mean_b']:.3f}, "
              f"diff {comp['mean_diff_a_minus_b']:+.3f} 95% CI [{comp['diff_ci_95'][0]:.3f}, "
              f"{comp['diff_ci_95'][1]:.3f}], Wilcoxon p={comp['wilcoxon_pvalue']:.4f}")

    summary = {
        "perclos_cutoff": PERCLOS_CUTOFF,
        "n_subjects": len(subjects),
        "conditions": condition_summary,
        "named_comparisons": named_comparisons,
    }
    json_path = RESULTS_DIR / "seed_vig_channel_reduction_summary.json"
    rio.write_json(json_path, summary)
    print(f"wrote {json_path}")

    fig, ax = plt.subplots(figsize=(7, 6))
    for region, color, label in [("ear", "tab:red", "Ear-adjacent"), ("nonear", "tab:blue", "Non-ear contrast")]:
        names = [n for n, s in CONDITIONS.items() if s["region"] == region]
        names_sorted = sorted(names, key=lambda n: condition_summary[n]["n_channels"])
        xs = [condition_summary[n]["n_channels"] for n in names_sorted]
        ys = [condition_summary[n]["mean_balanced_accuracy"] for n in names_sorted]
        los = [condition_summary[n]["balanced_accuracy_ci_95"][0] for n in names_sorted]
        his = [condition_summary[n]["balanced_accuracy_ci_95"][1] for n in names_sorted]
        yerr = [np.array(ys) - np.array(los), np.array(his) - np.array(ys)]
        ax.errorbar(xs, ys, yerr=yerr, marker="o", color=color, label=label, capsize=4)

    full = condition_summary["17_full"]
    ax.errorbar([17], [full["mean_balanced_accuracy"]],
                yerr=[[full["mean_balanced_accuracy"] - full["balanced_accuracy_ci_95"][0]],
                      [full["balanced_accuracy_ci_95"][1] - full["mean_balanced_accuracy"]]],
                marker="s", color="black", label="Full montage (17 ch)", capsize=4)
    ax.axhline(0.5, color="grey", linestyle="--", linewidth=1, label="chance (balanced accuracy)")
    ax.set_xlabel("Number of channels")
    ax.set_ylabel("Subject-independent (LOSO) balanced accuracy")
    ax.set_title("SEED-VIG: vigilance performance vs. montage size and location")
    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    plot_path = RESULTS_DIR / "seed_vig_channel_reduction_plot.png"
    rio.save_figure(fig, plot_path, dpi=150)
    print(f"wrote {plot_path}")


if __name__ == "__main__":
    main()
