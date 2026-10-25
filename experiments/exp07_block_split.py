"""Experiment 7: does the pooled arm's leakage run on subject identity, on near-epoch
temporal adjacency, or both? Experiment 6 could not answer this: per-subject normalisation
confounded removing identity with removing real, label-correlated signal. This experiment
separates the two variables directly instead.

Three conditions, same features, same model, same data, differing only in what is allowed
to sit on opposite sides of the split:

  random pooled; identity available, temporal adjacency available (Experiments 1, 5)
  block pooled; identity available, temporal adjacency NOT available (new, this file)
  LOSO; neither available (Experiments 1, 5)

Block size is stated before running, not tuned to the result: 120 seconds (15 epochs) for
SEED-VIG, 20 seconds (5 epochs) for STEW; long enough relative to short-range EEG signal
similarity that only a small fraction of test epochs sit near a block boundary, short
enough relative to the recording that both sides see a representative spread of it. See
docs/results.md, Experiment 7, for the full reasoning.

Feature baseline only, both datasets, both STEW framings.
"""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import evaluation as ev, results_io as rio, seed_vig_dataset, stew_dataset, stew_evaluation as sev

RESULTS_DIR = ROOT / "results"
PERCLOS_CUTOFF = 0.5
EPOCH_SECONDS = 4.0
SEED_VIG_BLOCK_EPOCHS = 15   # 120 s
STEW_BLOCK_EPOCHS = 5        # 20 s


model_factory = ev.gbt


def seed_vig_three_way():
    X, perclos, groups, recordings = seed_vig_dataset.build()
    y = (perclos >= PERCLOS_CUTOFF).astype(int)
    block_ids = ev.compute_block_ids(recordings, SEED_VIG_BLOCK_EPOCHS)
    print(f"SEED-VIG: {len(np.unique(block_ids))} blocks across {len(np.unique(recordings))} recordings")

    loso = ev.run_loso(X, y, groups, model_factory)
    _, pooled_random = ev.run_pooled_cv(X, y, groups, model_factory)
    _, pooled_block = ev.run_pooled_cv_blocked(X, y, groups, block_ids, model_factory)

    return {
        "loso": {s: m["balanced_accuracy"] for s, m in loso.items()},
        "pooled_random": {s: m["balanced_accuracy"] for s, m in pooled_random.items()},
        "pooled_block": {s: m["balanced_accuracy"] for s, m in pooled_block.items()},
    }


def stew_three_way(framing: str):
    X, y, groups, conditions = stew_dataset.build(EPOCH_SECONDS, None, framing)
    recording_keys = np.array([f"{s}_{c}" for s, c in zip(groups, conditions)])
    block_ids = ev.compute_block_ids(recording_keys, STEW_BLOCK_EPOCHS)
    print(f"STEW {framing}: {len(np.unique(block_ids))} blocks across {len(np.unique(recording_keys))} recordings")

    loso_units = sev.run_loso(X, y, groups, conditions, model_factory)
    pooled_random_units = sev.run_pooled_cv(X, y, groups, conditions, model_factory)
    pooled_block_units = sev.run_pooled_cv_blocked(X, y, groups, conditions, block_ids, model_factory)

    return {
        "loso": sev.per_subject_accuracy(*loso_units),
        "pooled_random": sev.per_subject_accuracy(*pooled_random_units),
        "pooled_block": sev.per_subject_accuracy(*pooled_block_units),
        "unit_metrics": {
            "loso": sev.unit_metrics(loso_units[1], loso_units[2]),
            "pooled_random": sev.unit_metrics(pooled_random_units[1], pooled_random_units[2]),
            "pooled_block": sev.unit_metrics(pooled_block_units[1], pooled_block_units[2]),
        },
    }


def summarize(per_subject_by_condition: dict, label: str) -> dict:
    common = sorted(set.intersection(*(set(d) for d in per_subject_by_condition.values())))
    arrays = {cond: np.array([per_subject_by_condition[cond][s] for s in common]) for cond in per_subject_by_condition}

    result = {"n_subjects": len(common)}
    for cond, arr in arrays.items():
        mean, lo, hi = ev.bootstrap_ci(arr)
        result[cond] = {"mean": mean, "ci_95": [lo, hi]}

    block_vs_loso = arrays["pooled_block"] - arrays["loso"]
    random_vs_loso = arrays["pooled_random"] - arrays["loso"]
    diff_mean, diff_lo, diff_hi = ev.bootstrap_ci(block_vs_loso)
    wilcoxon = ev.paired_wilcoxon(arrays["pooled_block"], arrays["loso"]) if not np.allclose(arrays["pooled_block"], arrays["loso"]) else None
    result["block_minus_loso"] = {
        "mean_diff": diff_mean, "ci_95": [diff_lo, diff_hi],
        "wilcoxon_pvalue": float(wilcoxon.pvalue) if wilcoxon else None,
    }
    result["random_minus_loso_for_reference"] = {"mean_diff": float(random_vs_loso.mean())}

    print(f"\n{label}:")
    for cond in ("loso", "pooled_block", "pooled_random"):
        print(f"  {cond}: {result[cond]['mean']:.3f} 95% CI {result[cond]['ci_95']}")
    print(f"  block - LOSO: {diff_mean:+.3f} 95% CI [{diff_lo:.3f}, {diff_hi:.3f}] "
          f"p={result['block_minus_loso']['wilcoxon_pvalue']}")
    print(f"  (for reference, random - LOSO: {random_vs_loso.mean():+.3f})")
    return result


def main():
    results = {}

    seed_vig_raw = seed_vig_three_way()
    results["seed_vig"] = summarize(seed_vig_raw, "SEED-VIG")

    for framing in ("rating", "lohi"):
        stew_raw = stew_three_way(framing)
        results[f"stew_{framing}"] = summarize(
            {k: v for k, v in stew_raw.items() if k != "unit_metrics"}, f"STEW {framing}"
        )
        results[f"stew_{framing}"]["unit_metrics"] = stew_raw["unit_metrics"]

    json_path = RESULTS_DIR / "exp07_block_split_summary.json"
    rio.write_json(json_path, results)
    print(f"\nwrote {json_path}")


if __name__ == "__main__":
    main()
