"""Shared evaluation harness for the subject-dependent vs. subject-independent comparison.

Every experiment in this project reuses run_loso / run_pooled_split rather than building
splits by hand, so the group-disjointness guarantee (decision 1) applies everywhere by
construction, not by convention.
"""

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, roc_auc_score
from sklearn.model_selection import GroupKFold, LeaveOneGroupOut, StratifiedKFold

# early_stopping is fixed rather than left at sklearn's "auto", which enables it only above
# 10,000 training samples and so silently differed between SEED-VIG and the smaller datasets
# (AUDIT.md P9, DELTA_LOG.md). With it off, no feature subsampling and fewer than 200,000
# training samples (below which binning does not subsample), the fitted model does not depend
# on random_state; seed-to-seed variation then comes from fold assignment alone.
GBT_PARAMS = dict(max_iter=200, early_stopping=False)


def gbt(random_state: int = 0) -> HistGradientBoostingClassifier:
    return HistGradientBoostingClassifier(**GBT_PARAMS, random_state=random_state)


def compute_block_ids(recording_keys: np.ndarray, block_size_epochs: int) -> np.ndarray:
    """One block id per epoch: recording_keys identifies which contiguous recording (or
    subject-condition) each epoch belongs to; within each, epochs are numbered in the order
    given and grouped into blocks of block_size_epochs. Used to build a split that holds
    subject identity constant while removing temporal adjacency between train and test
    (Experiment 7): distinct from grouping by subject id, which removes both at once."""
    s = pd.Series(recording_keys)
    within_index = s.groupby(s).cumcount()
    block_number = within_index // block_size_epochs
    return (s.astype(str) + "_" + block_number.astype(str)).to_numpy()


def assert_group_disjoint(train_groups: np.ndarray, test_groups: np.ndarray) -> None:
    overlap = set(np.unique(train_groups)) & set(np.unique(test_groups))
    assert not overlap, f"subject id(s) {overlap} present on both sides of a split"


def chance_level(y: np.ndarray) -> float:
    """Majority-class baseline accuracy, computed on whichever label array is passed in."""
    values, counts = np.unique(y, return_counts=True)
    return float(counts.max() / counts.sum())


def _fold_metrics(y_true: np.ndarray, y_pred: np.ndarray, y_prob_matrix: np.ndarray) -> dict:
    """y_prob_matrix is the full (n_samples, n_classes) output of predict_proba (not a
    single column) so this handles binary and multiclass labels alike (CL-Drive's 3-class
    cognitive-load rating included) rather than assuming two classes."""
    metrics = {
        "n": int(len(y_true)),
        "chance": chance_level(y_true),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
    }
    try:
        if y_prob_matrix.shape[1] == 2:
            metrics["roc_auc"] = float(roc_auc_score(y_true, y_prob_matrix[:, 1]))
        else:
            metrics["roc_auc"] = float(roc_auc_score(y_true, y_prob_matrix, multi_class="ovr", average="macro"))
    except ValueError:
        metrics["roc_auc"] = float("nan")  # a class absent from this fold
    return metrics


def run_loso(X: np.ndarray, y: np.ndarray, groups: np.ndarray, model_factory) -> dict[int, dict]:
    per_subject = {}
    for train_idx, test_idx in LeaveOneGroupOut().split(X, y, groups):
        assert_group_disjoint(groups[train_idx], groups[test_idx])
        subject = int(np.unique(groups[test_idx])[0])
        model = model_factory()
        model.fit(X[train_idx], y[train_idx])
        y_pred = model.predict(X[test_idx])
        y_prob = model.predict_proba(X[test_idx])
        per_subject[subject] = _fold_metrics(y[test_idx], y_pred, y_prob)
    return per_subject


def run_pooled_cv(
    X: np.ndarray, y: np.ndarray, groups: np.ndarray, model_factory,
    n_splits: int = 5, random_state: int = 0,
) -> tuple[dict, dict[int, dict]]:
    """Stratified n-fold CV over pooled epochs, ignoring subject identity in the split
    itself. Every epoch is held out exactly once across the folds; out-of-fold predictions
    are aggregated before computing per-subject metrics, so each subject's pooled-arm score
    draws on effectively all of their epochs rather than one fold's slice of them.

    Reproduces the published subject-dependent protocol described in docs/project_plan.md section 7:
    the split is stratified on the label, not on the subject. This replaced an earlier
    single 80/20 split (see docs/decisions.md, decision 8) once a five-fold LOSO-comparable
    design for the pooled arm was needed for Experiment 4: the single-split version
    under-characterised the pooled arm's variance relative to LOSO's 21-subject spread.
    """
    idx = np.arange(len(y))
    n_classes = len(np.unique(y))
    y_pred_all = np.empty(len(y), dtype=y.dtype)
    y_prob_all = np.empty((len(y), n_classes), dtype=float)

    for train_idx, test_idx in StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=random_state).split(idx, y):
        model = model_factory()
        model.fit(X[train_idx], y[train_idx])
        y_pred_all[test_idx] = model.predict(X[test_idx])
        y_prob_all[test_idx] = model.predict_proba(X[test_idx])

    overall = _fold_metrics(y, y_pred_all, y_prob_all)

    per_subject = {}
    for subject in np.unique(groups):
        mask = groups == subject
        per_subject[int(subject)] = _fold_metrics(y[mask], y_pred_all[mask], y_prob_all[mask])
    return overall, per_subject


def run_pooled_cv_blocked(
    X: np.ndarray, y: np.ndarray, groups: np.ndarray, block_ids: np.ndarray, model_factory,
    n_splits: int = 5,
) -> tuple[dict, dict[int, dict]]:
    """Pooled arm split at the temporal-block level (Experiment 7): whole blocks go to
    train or test together, via GroupKFold on block_ids, so no test epoch has a training
    epoch drawn from immediately nearby in the same recording. Subject identity remains
    fully available on both sides (a subject's other blocks stay in training) unlike
    LOSO, which removes both identity and adjacency at once. This isolates which of the two
    the random-pooled arm's leakage actually runs on."""
    idx = np.arange(len(y))
    n_classes = len(np.unique(y))
    y_pred_all = np.empty(len(y), dtype=y.dtype)
    y_prob_all = np.empty((len(y), n_classes), dtype=float)

    for train_idx, test_idx in GroupKFold(n_splits=n_splits).split(idx, y, groups=block_ids):
        model = model_factory()
        model.fit(X[train_idx], y[train_idx])
        y_pred_all[test_idx] = model.predict(X[test_idx])
        y_prob_all[test_idx] = model.predict_proba(X[test_idx])

    overall = _fold_metrics(y, y_pred_all, y_prob_all)

    per_subject = {}
    for subject in np.unique(groups):
        mask = groups == subject
        per_subject[int(subject)] = _fold_metrics(y[mask], y_pred_all[mask], y_prob_all[mask])
    return overall, per_subject


def bootstrap_ci(values: np.ndarray, n_boot: int = 10000, ci: float = 0.95, random_state: int = 0) -> tuple[float, float, float]:
    """Returns (observed mean, lower bound, upper bound) for the mean of `values`,
    resampling subjects with replacement."""
    rng = np.random.default_rng(random_state)
    n = len(values)
    boot_means = rng.choice(values, size=(n_boot, n), replace=True).mean(axis=1)
    lo = np.percentile(boot_means, (1 - ci) / 2 * 100)
    hi = np.percentile(boot_means, (1 + ci) / 2 * 100)
    return float(values.mean()), float(lo), float(hi)


def paired_wilcoxon(a: np.ndarray, b: np.ndarray):
    return stats.wilcoxon(a, b)


def paired_permutation_test(a: np.ndarray, b: np.ndarray, n_resamples: int = 10000,
                             random_state: int = 0) -> tuple[float, float]:
    """Sign-flip permutation test on paired per-subject differences a-b. Returns
    (observed mean difference, two-sided p-value). Unlike Wilcoxon's normal approximation,
    this makes no assumption about how many distinct values the differences take, so it
    remains valid when per-subject accuracy is built from only a handful of units and can
    only equal a few discrete fractions (AUDIT.md, P14: STEW per-subject LOSO accuracy
    takes only the values {0, .5, 1} under the rating framing)."""
    diff = a - b
    observed = float(diff.mean())
    rng = np.random.default_rng(random_state)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n_resamples, len(diff)))
    resampled_means = (signs * diff).mean(axis=1)
    p = float((np.abs(resampled_means) >= abs(observed)).mean())
    return observed, p


def run_loso_raw(X: np.ndarray, y: np.ndarray, groups: np.ndarray, model_factory) -> tuple[np.ndarray, np.ndarray]:
    """Same split as run_loso, but returns per-epoch (subject_id, correct) arrays over
    every held-out epoch instead of per-subject-aggregated metrics: the resolution a
    mixed-effects or GEE model needs, rather than a single summary fraction per subject."""
    subj_out, correct_out = [], []
    for train_idx, test_idx in LeaveOneGroupOut().split(X, y, groups):
        assert_group_disjoint(groups[train_idx], groups[test_idx])
        model = model_factory()
        model.fit(X[train_idx], y[train_idx])
        pred = model.predict(X[test_idx])
        subj_out.append(groups[test_idx])
        correct_out.append((pred == y[test_idx]).astype(int))
    return np.concatenate(subj_out), np.concatenate(correct_out)


def run_pooled_cv_raw(X: np.ndarray, y: np.ndarray, groups: np.ndarray, model_factory,
                       n_splits: int = 5, random_state: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Pooled-arm counterpart to run_loso_raw: per-epoch (subject_id, correct) over all
    epochs, predictions aggregated out-of-fold exactly as in run_pooled_cv."""
    idx = np.arange(len(y))
    pred_all = np.empty(len(y), dtype=y.dtype)
    for train_idx, test_idx in StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=random_state).split(idx, y):
        model = model_factory()
        model.fit(X[train_idx], y[train_idx])
        pred_all[test_idx] = model.predict(X[test_idx])
    correct = (pred_all == y).astype(int)
    return groups, correct


def cluster_robust_partition_test(subj_loso: np.ndarray, correct_loso: np.ndarray,
                                   subj_pooled: np.ndarray, correct_pooled: np.ndarray) -> dict:
    """Primary inferential model for the partition effect (AUDIT.md, P14): a generalized
    estimating equation (binomial family, exchangeable within-subject correlation) fit
    directly on per-epoch binary correctness, with subject as the clustering unit, rather
    than on a per-subject summary accuracy first. This is the population-averaged analogue
    of a mixed model with a random subject intercept; GEE was used as the primary estimate
    because it fits reliably on every dataset tested here, where the variational Bayesian
    mixed GLM (reported alongside it when available) did not always converge cleanly.
    Returns the condition (pooled vs LOSO) coefficient on the log-odds scale, its
    cluster-robust standard error, Wald p-value, and the two group sizes."""
    import pandas as pd
    from statsmodels.genmod.generalized_estimating_equations import GEE
    from statsmodels.genmod.families import Binomial
    from statsmodels.genmod.cov_struct import Exchangeable

    df = pd.concat([
        pd.DataFrame({"subject": subj_loso, "condition": 0, "correct": correct_loso}),
        pd.DataFrame({"subject": subj_pooled, "condition": 1, "correct": correct_pooled}),
    ], ignore_index=True)

    model = GEE.from_formula("correct ~ condition", groups="subject", data=df,
                              family=Binomial(), cov_struct=Exchangeable())
    result = model.fit()
    return {
        "method": "GEE (binomial, exchangeable, clustered by subject)",
        "condition_coef_log_odds": float(result.params["condition"]),
        "condition_se": float(result.bse["condition"]),
        "condition_pvalue": float(result.pvalues["condition"]),
        "n_epochs_loso": int(len(correct_loso)),
        "n_epochs_pooled": int(len(correct_pooled)),
        "n_subjects": int(len(np.unique(np.concatenate([subj_loso, subj_pooled])))),
    }


def mixed_glm_partition_test(subj_loso: np.ndarray, correct_loso: np.ndarray,
                              subj_pooled: np.ndarray, correct_pooled: np.ndarray) -> dict | None:
    """Secondary cross-check for the partition effect: a true mixed-effects model (random
    subject intercept) via statsmodels' variational Bayesian binomial GLM, rather than
    GEE's population-averaged approximation. Returns None, explicitly, rather than a
    silently-wrong number, if the variational fit raises: see AUDIT.md P14 for which
    datasets this happened on and why cluster_robust_partition_test (GEE) is reported as
    primary."""
    import warnings
    import pandas as pd
    from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM

    df = pd.concat([
        pd.DataFrame({"subject": subj_loso, "condition": 0, "correct": correct_loso}),
        pd.DataFrame({"subject": subj_pooled, "condition": 1, "correct": correct_pooled}),
    ], ignore_index=True)
    df["subject"] = df["subject"].astype(str)

    # fit_vb()'s own convergence flag (scipy's `minimize(...).success`) is not exposed on
    # the returned results object: the only signal statsmodels gives is a Python warning
    # ("VB fitting did not converge"). Catching exceptions alone previously missed this and
    # reported converged=True on a fit that had not actually converged; warnings are now
    # captured explicitly and checked.
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            model = BinomialBayesMixedGLM.from_formula(
                "correct ~ condition", {"subject": "0 + subject"}, data=df
            )
            result = model.fit_vb()
        did_not_converge = any("did not converge" in str(w.message) for w in caught)
    except Exception as exc:
        return {"method": "BinomialBayesMixedGLM (random subject intercept)",
                "converged": False, "error": str(exc)}

    if did_not_converge:
        return {"method": "BinomialBayesMixedGLM (random subject intercept)",
                "converged": False,
                "error": "statsmodels reported VB fitting did not converge"}

    fe_names = list(result.model.exog_names)
    i = fe_names.index("condition")
    mean = float(result.fe_mean[i])
    sd = float(result.fe_sd[i])
    z = mean / sd if sd > 0 else float("nan")
    p = float(2 * (1 - stats.norm.cdf(abs(z)))) if sd > 0 else float("nan")
    return {
        "method": "BinomialBayesMixedGLM (random subject intercept)",
        "converged": True,
        "condition_coef_log_odds_posterior_mean": mean,
        "condition_posterior_sd": sd,
        "wald_z": z,
        "wald_pvalue": p,
    }
