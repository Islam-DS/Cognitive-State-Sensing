"""Follow-up logged in docs/decisions.md: does the partition gap survive removing the
broadband, spatially distributed signature Experiment 2 showed carries subject identity
(99.3% recoverable)?

Per-subject z-scoring is applied to the raw signal before feature extraction, pooling each
subject's own recordings/conditions for the mean and standard deviation used (never a
label, never another subject's data: see seed_vig_dataset.build_identity_stripped and
stew_dataset.build_identity_stripped for why pooling rather than per-recording matters).
Feature baseline only, both datasets, both STEW framings.

If the pooled-vs-LOSO gap collapses once identity is stripped, subject recognition is the
demonstrated mechanism rather than a plausible one. If it survives largely intact, something
else is driving it, and that gets reported instead of a tidier story.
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


model_factory = ev.gbt       


def seed_vig_gap(identity_stripped: bool) -> dict:
    if identity_stripped:
        X, perclos, groups, _ = seed_vig_dataset.build_identity_stripped()
    else:
        X, perclos, groups, _ = seed_vig_dataset.build()
    y = (perclos >= PERCLOS_CUTOFF).astype(int)

    loso = ev.run_loso(X, y, groups, model_factory)
    pooled_overall, pooled_per_subject = ev.run_pooled_cv(X, y, groups, model_factory)

    common = sorted(set(loso) & set(pooled_per_subject))
    loso_bacc = np.array([loso[s]["balanced_accuracy"] for s in common])
    pooled_bacc = np.array([pooled_per_subject[s]["balanced_accuracy"] for s in common])
    mean_diff, lo, hi = ev.bootstrap_ci(pooled_bacc - loso_bacc)
    wilcoxon = ev.paired_wilcoxon(pooled_bacc, loso_bacc)

    return {
        "mean_loso": float(loso_bacc.mean()), "mean_pooled": float(pooled_bacc.mean()),
        "gap": mean_diff, "gap_ci_95": [lo, hi],
        "wilcoxon_pvalue": float(wilcoxon.pvalue),
    }


def stew_gap(framing: str, identity_stripped: bool) -> dict:
    build_fn = stew_dataset.build_identity_stripped if identity_stripped else stew_dataset.build
    X, y, groups, conditions = build_fn(EPOCH_SECONDS, None, framing)

    loso_units = sev.run_loso(X, y, groups, conditions, model_factory)
    pooled_units = sev.run_pooled_cv(X, y, groups, conditions, model_factory)

    loso_metrics = sev.unit_metrics(loso_units[1], loso_units[2])
    pooled_metrics = sev.unit_metrics(pooled_units[1], pooled_units[2])

    per_subj_loso = sev.per_subject_accuracy(*loso_units)
    per_subj_pooled = sev.per_subject_accuracy(*pooled_units)
    common = sorted(set(per_subj_loso) & set(per_subj_pooled))
    a = np.array([per_subj_pooled[s] for s in common])
    b = np.array([per_subj_loso[s] for s in common])
    mean_diff, lo, hi = ev.bootstrap_ci(a - b)
    wilcoxon = ev.paired_wilcoxon(a, b) if not np.allclose(a, b) else None

    return {
        "mean_loso_balanced_accuracy": loso_metrics["balanced_accuracy"],
        "mean_pooled_balanced_accuracy": pooled_metrics["balanced_accuracy"],
        "gap": mean_diff, "gap_ci_95": [lo, hi],
        "wilcoxon_pvalue": float(wilcoxon.pvalue) if wilcoxon else None,
    }


def main():
    results = {}

    print("=== SEED-VIG ===")
    results["seed_vig"] = {"original": seed_vig_gap(False), "identity_stripped": seed_vig_gap(True)}
    for label, r in results["seed_vig"].items():
        print(f"{label}: LOSO {r['mean_loso']:.3f} pooled {r['mean_pooled']:.3f} "
              f"gap {r['gap']:+.3f} 95% CI {r['gap_ci_95']} p={r['wilcoxon_pvalue']}")

    for framing in ("rating", "lohi"):
        print(f"\n=== STEW, {framing} ===")
        results[f"stew_{framing}"] = {
            "original": stew_gap(framing, False),
            "identity_stripped": stew_gap(framing, True),
        }
        for label, r in results[f"stew_{framing}"].items():
            print(f"{label}: LOSO {r['mean_loso_balanced_accuracy']:.3f} "
                  f"pooled {r['mean_pooled_balanced_accuracy']:.3f} "
                  f"gap {r['gap']:+.3f} 95% CI {r['gap_ci_95']} p={r['wilcoxon_pvalue']}")

    json_path = RESULTS_DIR / "exp06_identity_stripping_summary.json"
    rio.write_json(json_path, results)
    print(f"\nwrote {json_path}")


if __name__ == "__main__":
    main()
