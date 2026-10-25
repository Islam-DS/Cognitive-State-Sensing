"""P14 (AUDIT.md): replace per-subject-summary Wilcoxon, which is degenerate on STEW
(per-subject accuracy takes only 2-3 distinct values; see src/evaluation.py docstrings),
with inference run directly on raw per-epoch (SEED-VIG, CL-Drive) or per-unit (STEW, the
project's own chosen inferential granularity) binary correctness.

Primary method: a GEE (binomial, exchangeable correlation, clustered by subject); the
population-averaged analogue of a mixed model with a random subject intercept, and the one
that fits reliably on every dataset tried here. Secondary cross-check: a true mixed model
(BinomialBayesMixedGLM, random subject intercept) via variational Bayes, reported only when
statsmodels' own convergence check passes; on SEED-VIG it did not, and that is reported
as a negative result rather than hidden (see docstring in src/evaluation.py). A sign-flip
permutation test on the paired per-subject summary (the quantity already in the paper) is
included throughout as a secondary, assumption-light check against the discretization
concern specifically, independent of both model-based methods.

Writes one results file per dataset as soon as that dataset finishes, so a job that is
killed partway through this machine's background time limit does not lose completed work.
"""

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import (cl_drive_dataset, evaluation as ev, results_io as rio, seed_vig_dataset, stew_dataset,
                  stew_evaluation as sev)

RESULTS_DIR = ROOT / "results"
PERCLOS_CUTOFF = 0.5
STEW_EPOCH_SECONDS = 4.0


model_factory = ev.gbt


def run_full_stats(subj_loso, correct_loso, subj_pooled, correct_pooled,
                    per_subject_a, per_subject_b) -> dict:
    gee = ev.cluster_robust_partition_test(subj_loso, correct_loso, subj_pooled, correct_pooled)
    mixed = ev.mixed_glm_partition_test(subj_loso, correct_loso, subj_pooled, correct_pooled)
    common = sorted(set(per_subject_a) & set(per_subject_b))
    a = np.array([per_subject_a[s] for s in common])
    b = np.array([per_subject_b[s] for s in common])
    perm_obs, perm_p = ev.paired_permutation_test(a, b)
    return {
        "gee_primary": gee,
        "mixed_glm_secondary": mixed,
        "permutation_test_on_paired_per_subject": {
            "observed_mean_diff": perm_obs, "pvalue": perm_p, "n_subjects": len(common),
        },
    }


def seed_vig():
    print("\n=== SEED-VIG ===")
    X, perclos, groups, _ = seed_vig_dataset.build()
    y = (perclos >= PERCLOS_CUTOFF).astype(int)
    print("LOSO raw...")
    subj_loso, correct_loso = ev.run_loso_raw(X, y, groups, model_factory)
    print("pooled raw...")
    subj_pooled, correct_pooled = ev.run_pooled_cv_raw(X, y, groups, model_factory)

    import pandas as pd
    psa = pd.DataFrame({"s": subj_pooled, "c": correct_pooled}).groupby("s")["c"].mean().to_dict()
    psb = pd.DataFrame({"s": subj_loso, "c": correct_loso}).groupby("s")["c"].mean().to_dict()

    result = run_full_stats(subj_loso, correct_loso, subj_pooled, correct_pooled, psa, psb)
    out = RESULTS_DIR / "exp12_seed_vig_stats.json"
    rio.write_json(out, result)
    print(f"wrote {out}")
    print(json.dumps(result, indent=2))


def stew(framing):
    print(f"\n=== STEW {framing} ===")
    X, y, groups, conditions = stew_dataset.build(STEW_EPOCH_SECONDS, None, framing)
    print("LOSO (unit-level)...")
    us_l, ut_l, up_l = sev.run_loso(X, y, groups, conditions, model_factory)
    print("pooled (unit-level)...")
    us_p, ut_p, up_p = sev.run_pooled_cv(X, y, groups, conditions, model_factory)

    correct_loso = (up_l.argmax(axis=1) == ut_l).astype(int)
    correct_pooled = (up_p.argmax(axis=1) == ut_p).astype(int)
    psa = sev.per_subject_accuracy(us_p, ut_p, up_p)
    psb = sev.per_subject_accuracy(us_l, ut_l, up_l)

    result = run_full_stats(us_l, correct_loso, us_p, correct_pooled, psa, psb)
    out = RESULTS_DIR / f"exp12_stew_{framing}_stats.json"
    rio.write_json(out, result)
    print(f"wrote {out}")
    print(json.dumps(result, indent=2))


def cl_drive():
    print("\n=== CL-Drive ===")
    X, y, groups = cl_drive_dataset.build()
    print("LOSO raw...")
    subj_loso, correct_loso = ev.run_loso_raw(X, y, groups, model_factory)
    print("pooled raw...")
    subj_pooled, correct_pooled = ev.run_pooled_cv_raw(X, y, groups, model_factory)

    import pandas as pd
    psa = pd.DataFrame({"s": subj_pooled, "c": correct_pooled}).groupby("s")["c"].mean().to_dict()
    psb = pd.DataFrame({"s": subj_loso, "c": correct_loso}).groupby("s")["c"].mean().to_dict()

    result = run_full_stats(subj_loso, correct_loso, subj_pooled, correct_pooled, psa, psb)
    out = RESULTS_DIR / "exp12_cl_drive_stats.json"
    rio.write_json(out, result)
    print(f"wrote {out}")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "seed_vig"):
        seed_vig()
    if which in ("all", "stew_rating"):
        stew("rating")
    if which in ("all", "stew_lohi"):
        stew("lohi")
    if which in ("all", "cl_drive"):
        cl_drive()
