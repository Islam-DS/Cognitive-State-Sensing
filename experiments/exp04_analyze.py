"""Turns the Experiment 4 checkpoint (890 raw training runs) into per-subject scores,
named comparisons, and diagnostics. Kept separate from the training script so re-analysis
never requires retraining.

Seeds are a precision factor on top of each subject's score, not additional subjects: the
unit of inference stays the subject (docs/project_plan.md section 7). Each subject's score in a given
condition is the mean of its balanced accuracy across seeds; seed-to-seed spread is reported
alongside as a separate diagnostic, not folded into the paired tests.
"""

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import accuracy_score, balanced_accuracy_score, roc_auc_score

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import evaluation as ev, results_io as rio

RESULTS_DIR = ROOT / "results"
CHECKPOINT_PATH = RESULTS_DIR / "exp04_checkpoint.jsonl"


def load_records():
    with open(CHECKPOINT_PATH) as fh:
        return [json.loads(line) for line in fh]


def metrics_from_predictions(y_true, y_pred, y_prob):
    y_true, y_pred, y_prob = np.array(y_true), np.array(y_pred), np.array(y_prob)
    m = {
        "n": len(y_true),
        "chance": ev.chance_level(y_true),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
    }
    m["roc_auc"] = float(roc_auc_score(y_true, y_prob)) if len(set(y_true.tolist())) == 2 else float("nan")
    return m


def build_loso_scores(records, part, montage):
    """Returns {subject: {seed: metrics}}."""
    out = defaultdict(dict)
    for r in records:
        if r["part"] != part or r["arm"] != "loso" or r["montage"] != montage:
            continue
        out[r["test_subject"]][r["seed"]] = metrics_from_predictions(r["y_true"], r["y_pred"], r["y_prob"])
    return out


def build_pooled_scores(records, part, montage):
    """Aggregates each seed's 5 fold-predictions into one out-of-fold set (every epoch is
    tested exactly once across the 5 folds), then computes per-subject metrics from that."""
    by_seed = defaultdict(list)
    for r in records:
        if r["part"] != part or r["arm"] != "pooled" or r["montage"] != montage:
            continue
        by_seed[r["seed"]].append(r)

    out = defaultdict(dict)
    for seed, fold_records in by_seed.items():
        subj_true, subj_pred, subj_prob = defaultdict(list), defaultdict(list), defaultdict(list)
        for r in fold_records:
            for g, yt, yp, ypr in zip(r["groups_test"], r["y_true"], r["y_pred"], r["y_prob"]):
                subj_true[g].append(yt)
                subj_pred[g].append(yp)
                subj_prob[g].append(ypr)
        for subject in subj_true:
            out[subject][seed] = metrics_from_predictions(subj_true[subject], subj_pred[subject], subj_prob[subject])
    return out


def seed_averaged(scores_by_subject: dict, metric: str):
    """subject -> (mean across seeds, sd across seeds, n_seeds)."""
    out = {}
    for subject, per_seed in scores_by_subject.items():
        vals = np.array([m[metric] for m in per_seed.values()])
        out[subject] = (float(vals.mean()), float(vals.std()), len(vals))
    return out


def paired_comparison(scores_a, scores_b, metric="balanced_accuracy"):
    avg_a = seed_averaged(scores_a, metric)
    avg_b = seed_averaged(scores_b, metric)
    subjects = sorted(set(avg_a) & set(avg_b))
    a = np.array([avg_a[s][0] for s in subjects])
    b = np.array([avg_b[s][0] for s in subjects])
    mean_diff, lo, hi = ev.bootstrap_ci(a - b)
    wilcoxon = ev.paired_wilcoxon(a, b)
    return {
        "n_subjects": len(subjects), "mean_a": float(a.mean()), "mean_b": float(b.mean()),
        "mean_diff_a_minus_b": mean_diff, "diff_ci_95": [lo, hi],
        "wilcoxon_statistic": float(wilcoxon.statistic), "wilcoxon_pvalue": float(wilcoxon.pvalue),
    }


def condition_summary(scores_by_subject: dict, metric="balanced_accuracy"):
    avg = seed_averaged(scores_by_subject, metric)
    subjects = sorted(avg)
    vals = np.array([avg[s][0] for s in subjects])
    mean, lo, hi = ev.bootstrap_ci(vals)
    seed_sds = [avg[s][1] for s in subjects]
    return {
        "n_subjects": len(subjects), "mean": mean, "ci_95": [lo, hi],
        "mean_seed_sd": float(np.mean(seed_sds)),
    }


def main():
    records = load_records()
    print(f"{len(records)} raw run records loaded")

    stop_eps = np.array([r["stopping_epoch"] for r in records])
    print(f"stopping epoch: mean={stop_eps.mean():.1f} median={np.median(stop_eps):.0f} "
          f"min={stop_eps.min()} max={stop_eps.max()} hit_cap(150)={int((stop_eps == 150).sum())}/{len(stop_eps)}")

    partA_loso = build_loso_scores(records, "A", "17ch")
    partA_pooled = build_pooled_scores(records, "A", "17ch")

    partA_comparison = paired_comparison(partA_pooled, partA_loso)  # a=pooled, b=loso
    print(f"\nPart A -- EEGNet, 17ch: LOSO {partA_comparison['mean_b']:.3f} vs "
          f"pooled {partA_comparison['mean_a']:.3f}, gap {-partA_comparison['mean_diff_a_minus_b']:+.3f}... ")
    # report as pooled - loso for readability, matching Experiment 1's convention
    gap = paired_comparison(partA_pooled, partA_loso)
    print(f"gap (pooled - LOSO) = {gap['mean_diff_a_minus_b']:+.3f}, "
          f"95% CI [{gap['diff_ci_95'][0]:.3f}, {gap['diff_ci_95'][1]:.3f}], "
          f"Wilcoxon p={gap['wilcoxon_pvalue']:.4f}")

    montages_B = ["ear_6", "ear_4", "ear_2", "nonear_6", "nonear_4", "nonear_2"]
    partB_scores = {m: build_loso_scores(records, "B", m) for m in montages_B}
    partB_scores["17ch"] = partA_loso  # reuse Part A's LOSO as the 17-channel point

    conditions = {}
    for name, scores in partB_scores.items():
        conditions[name] = condition_summary(scores)
        print(f"{name}: balanced accuracy {conditions[name]['mean']:.3f} "
              f"[{conditions[name]['ci_95'][0]:.3f}, {conditions[name]['ci_95'][1]:.3f}] "
              f"(mean within-subject seed SD {conditions[name]['mean_seed_sd']:.3f})")

    named_comparisons = {
        "partA_pooled_vs_loso": gap,
        "ear_2_vs_nonear_2": paired_comparison(partB_scores["ear_2"], partB_scores["nonear_2"]),
        "ear_6_vs_nonear_6": paired_comparison(partB_scores["ear_6"], partB_scores["nonear_6"]),
        "17ch_vs_ear_2": paired_comparison(partB_scores["17ch"], partB_scores["ear_2"]),
        "17ch_vs_nonear_2": paired_comparison(partB_scores["17ch"], partB_scores["nonear_2"]),
        "17ch_vs_ear_6": paired_comparison(partB_scores["17ch"], partB_scores["ear_6"]),
    }
    for key, comp in named_comparisons.items():
        print(f"{key}: {comp['mean_a']:.3f} vs {comp['mean_b']:.3f}, diff {comp['mean_diff_a_minus_b']:+.3f} "
              f"95% CI [{comp['diff_ci_95'][0]:.3f}, {comp['diff_ci_95'][1]:.3f}] p={comp['wilcoxon_pvalue']:.4f}")

    # per-subject CSV, long format, one row per (condition, subject)
    rows = []
    all_conditions = {**{f"partB_{k}": v for k, v in partB_scores.items()}, "partA_pooled_17ch": partA_pooled}
    for cond_name, scores in all_conditions.items():
        avg_bacc = seed_averaged(scores, "balanced_accuracy")
        avg_acc = seed_averaged(scores, "accuracy")
        for subject in sorted(scores):
            rows.append({
                "condition": cond_name, "subject": subject,
                "n_seeds": avg_bacc[subject][2],
                "balanced_accuracy_mean": avg_bacc[subject][0], "balanced_accuracy_seed_sd": avg_bacc[subject][1],
                "accuracy_mean": avg_acc[subject][0], "accuracy_seed_sd": avg_acc[subject][1],
            })
    csv_path = RESULTS_DIR / "exp04_per_subject.csv"
    with rio.atomic_open(csv_path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nwrote {csv_path}")

    summary = {
        "n_raw_runs": len(records),
        "stopping_epoch": {
            "mean": float(stop_eps.mean()), "median": float(np.median(stop_eps)),
            "min": int(stop_eps.min()), "max": int(stop_eps.max()),
            "hit_cap_150": int((stop_eps == 150).sum()), "total": len(stop_eps),
        },
        "conditions": conditions,
        "named_comparisons": named_comparisons,
    }
    json_path = RESULTS_DIR / "exp04_summary.json"
    rio.write_json(json_path, summary)
    print(f"wrote {json_path}")

    # stopping-epoch histogram, by part/montage
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.hist(stop_eps, bins=30, color="tab:blue", edgecolor="white")
    ax.axvline(150, color="black", linestyle="--", label="epoch cap (150)")
    ax.set_xlabel("Stopping epoch")
    ax.set_ylabel("Number of runs")
    ax.set_title(f"Experiment 4: early-stopping epoch across all {len(records)} runs")
    ax.legend()
    fig.tight_layout()
    rio.save_figure(fig, RESULTS_DIR / "exp04_stopping_epoch_hist.png", dpi=150)
    print(f"wrote {RESULTS_DIR / 'exp04_stopping_epoch_hist.png'}")

    # channel-count curve, EEGNet
    fig, ax = plt.subplots(figsize=(7, 6))
    for region, color, label, names in [
        ("ear", "tab:red", "Ear-adjacent", ["ear_6", "ear_4", "ear_2"]),
        ("nonear", "tab:blue", "Non-ear contrast", ["nonear_6", "nonear_4", "nonear_2"]),
    ]:
        sizes = {"ear_6": 6, "ear_4": 4, "ear_2": 2, "nonear_6": 6, "nonear_4": 4, "nonear_2": 2}
        names_sorted = sorted(names, key=lambda n: sizes[n])
        xs = [sizes[n] for n in names_sorted]
        ys = [conditions[n]["mean"] for n in names_sorted]
        los = [conditions[n]["ci_95"][0] for n in names_sorted]
        his = [conditions[n]["ci_95"][1] for n in names_sorted]
        yerr = [np.array(ys) - np.array(los), np.array(his) - np.array(ys)]
        ax.errorbar(xs, ys, yerr=yerr, marker="o", color=color, label=label, capsize=4)

    full = conditions["17ch"]
    ax.errorbar([17], [full["mean"]],
                yerr=[[full["mean"] - full["ci_95"][0]], [full["ci_95"][1] - full["mean"]]],
                marker="s", color="black", label="Full montage (17 ch)", capsize=4)
    ax.axhline(0.5, color="grey", linestyle="--", linewidth=1, label="chance")
    ax.set_xlabel("Number of channels")
    ax.set_ylabel("Subject-independent (LOSO) balanced accuracy -- EEGNet")
    ax.set_title("SEED-VIG: EEGNet vigilance performance vs. montage size and location")
    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    rio.save_figure(fig, RESULTS_DIR / "exp04_channel_reduction_plot.png", dpi=150)
    print(f"wrote {RESULTS_DIR / 'exp04_channel_reduction_plot.png'}")

    # Part A: GBT vs EEGNet, pooled vs LOSO, side by side
    fig, ax = plt.subplots(figsize=(6, 6))
    gbt = json.load(open(RESULTS_DIR / "seed_vig_partition_gap_summary.json"))
    labels = ["GBT\nLOSO", "GBT\npooled", "EEGNet\nLOSO", "EEGNet\npooled"]
    means = [gbt["balanced_accuracy"]["mean_loso"], gbt["balanced_accuracy"]["mean_pooled"],
             gap["mean_b"], gap["mean_a"]]
    colors = ["tab:blue", "tab:orange", "tab:blue", "tab:orange"]
    ax.bar(labels, means, color=colors)
    ax.axhline(0.5, color="grey", linestyle="--", linewidth=1, label="chance")
    ax.set_ylabel("Balanced accuracy")
    ax.set_title("Does a better model change the ceiling or the gap?")
    ax.legend()
    fig.tight_layout()
    rio.save_figure(fig, RESULTS_DIR / "exp04_gbt_vs_eegnet_plot.png", dpi=150)
    print(f"wrote {RESULTS_DIR / 'exp04_gbt_vs_eegnet_plot.png'}")


if __name__ == "__main__":
    main()
