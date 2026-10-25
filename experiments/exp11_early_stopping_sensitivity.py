"""P9 sensitivity check (AUDIT.md): does scikit-learn's early_stopping="auto" default
(enabled above 10,000 samples, disabled below) produce different headline partition-gap
numbers than running every dataset with the SAME explicit setting?

Deliberately narrow: only the core LOSO-vs-pooled comparison already reported as each
dataset's headline result (Results sec:res-gap). STEW's overlap and faithfulness arms
(Methods sec:protocols, Results sec:res-block's STEW paragraph, P18) are not re-run here --
they answer a different question and were already computed once under the original
setting; re-running them under both early_stopping values is additional work this script
does not attempt. Reuses the exact data-loading and evaluation code each original
experiment uses, so a true apples-to-apples comparison against the already-committed
original (early_stopping="auto") numbers.
"""

import json
import sys
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import (cl_drive_dataset, evaluation as ev, results_io as rio, seed_vig_dataset, stew_dataset,
                  stew_evaluation as sev)

RESULTS_DIR = ROOT / "results"
PERCLOS_CUTOFF = 0.5
STEW_EPOCH_SECONDS = 4.0

ORIGINAL_AUTO = {
    "seed_vig": {"loso": 0.6547362572540225, "pooled": 0.7972411999449762},
    "stew_rating": {"loso": 0.5514009661835749, "pooled": 1.0},
    "stew_lohi": {"loso": 0.9, "pooled": 1.0},
    "cl_drive": {"loso": 0.40795174892624647, "pooled": 0.562390477406233},
}


def model_factory(early_stopping):
    return lambda: HistGradientBoostingClassifier(max_iter=200, random_state=0,
                                                     early_stopping=early_stopping)


def seed_vig_core(early_stopping):
    X, perclos, groups, _ = seed_vig_dataset.build()
    y = (perclos >= PERCLOS_CUTOFF).astype(int)
    mf = model_factory(early_stopping)
    loso = ev.run_loso(X, y, groups, mf)
    _, pooled = ev.run_pooled_cv(X, y, groups, mf)
    common = sorted(set(loso) & set(pooled))
    loso_ba = np.mean([loso[s]["balanced_accuracy"] for s in common])
    pooled_ba = np.mean([pooled[s]["balanced_accuracy"] for s in common])
    return {"loso": float(loso_ba), "pooled": float(pooled_ba), "n_subjects": len(common)}


def stew_core(framing, early_stopping):
    X, y, groups, conditions = stew_dataset.build(STEW_EPOCH_SECONDS, None, framing)
    mf = model_factory(early_stopping)
    loso_units = sev.run_loso(X, y, groups, conditions, mf)
    pooled_units = sev.run_pooled_cv(X, y, groups, conditions, mf)
    loso_metrics = sev.unit_metrics(loso_units[1], loso_units[2])
    pooled_metrics = sev.unit_metrics(pooled_units[1], pooled_units[2])
    return {"loso": float(loso_metrics["balanced_accuracy"]),
            "pooled": float(pooled_metrics["balanced_accuracy"]),
            "n_units": loso_metrics["n_units"]}


def cl_drive_core(early_stopping):
    X, y, groups = cl_drive_dataset.build()
    mf = model_factory(early_stopping)
    loso = ev.run_loso(X, y, groups, mf)
    _, pooled = ev.run_pooled_cv(X, y, groups, mf)
    common = sorted(set(loso) & set(pooled))
    loso_ba = np.mean([loso[s]["balanced_accuracy"] for s in common])
    pooled_ba = np.mean([pooled[s]["balanced_accuracy"] for s in common])
    return {"loso": float(loso_ba), "pooled": float(pooled_ba), "n_subjects": len(common)}


def run_one_setting(es: bool) -> dict:
    tag = "es_true" if es else "es_false"
    print(f"\n{'='*20} early_stopping={es} {'='*20}")
    out = {}
    print("SEED-VIG...")
    out["seed_vig"] = seed_vig_core(es)
    for framing in ("rating", "lohi"):
        print(f"STEW {framing}...")
        out[f"stew_{framing}"] = stew_core(framing, es)
    print("CL-Drive...")
    out["cl_drive"] = cl_drive_core(es)

    out_path = RESULTS_DIR / f"exp11_early_stopping_sensitivity_{tag}.json"
    rio.write_json(out_path, out)
    print(f"\nwrote {out_path}")
    return out


def report(results_true: dict, results_false: dict) -> None:
    print(f"\n{'dataset':<18}{'auto(orig)':>12}{'es=True':>12}{'es=False':>12}{'max |delta|':>14}")
    for key in ("seed_vig", "stew_rating", "stew_lohi", "cl_drive"):
        orig = ORIGINAL_AUTO[key]
        t, f = results_true[key], results_false[key]
        for metric in ("loso", "pooled"):
            deltas = [abs(t[metric] - orig[metric]), abs(f[metric] - orig[metric])]
            print(f"{key+'.'+metric:<18}{orig[metric]:>12.4f}{t[metric]:>12.4f}"
                  f"{f[metric]:>12.4f}{max(deltas):>14.4f}")


if __name__ == "__main__":
    # run one setting per invocation (`python exp11_... true` / `... false`) so each stays
    # well under this machine's observed background-job time ceiling; `report` (no args)
    # combines both already-written result files into the comparison table.
    arg = sys.argv[1] if len(sys.argv) > 1 else "both"
    if arg == "true":
        run_one_setting(True)
    elif arg == "false":
        run_one_setting(False)
    elif arg == "report":
        rt = json.load(open(RESULTS_DIR / "exp11_early_stopping_sensitivity_es_true.json"))
        rf = json.load(open(RESULTS_DIR / "exp11_early_stopping_sensitivity_es_false.json"))
        report(rt, rf)
    else:
        rt = run_one_setting(True)
        rf = run_one_setting(False)
        report(rt, rf)
