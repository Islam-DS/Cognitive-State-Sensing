"""STEW-specific evaluation: aggregates epoch-level predictions to the subject-condition
unit level before scoring.

STEW's label (under either framing) is a per-condition constant, not a per-epoch
measurement: every epoch drawn from one subject's lo (or hi) recording carries the same
label. Scoring at the epoch level would treat ~37 correlated windows per unit as that many
independent trials, understating variance by roughly two orders of magnitude (decision 4).
Every function here trains on epochs (more training data is not the same claim as more
independent test observations) but scores on units: one soft-voted prediction per
(subject, condition), compared against that unit's single true label.
"""

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, balanced_accuracy_score, roc_auc_score
from sklearn.model_selection import GroupKFold, LeaveOneGroupOut, StratifiedKFold, train_test_split

from src.evaluation import assert_group_disjoint, chance_level


def aggregate_to_units(y_true: np.ndarray, y_prob: np.ndarray, groups: np.ndarray, conditions: np.ndarray):
    df = pd.DataFrame({"subject": groups, "condition": conditions, "true": y_true})
    for i in range(y_prob.shape[1]):
        df[f"p{i}"] = y_prob[:, i]
    agg = df.groupby(["subject", "condition"], as_index=False).agg(
        {"true": "first", **{f"p{i}": "mean" for i in range(y_prob.shape[1])}}
    )
    unit_subject = agg["subject"].to_numpy()
    unit_true = agg["true"].to_numpy()
    unit_prob = agg[[f"p{i}" for i in range(y_prob.shape[1])]].to_numpy()
    return unit_subject, unit_true, unit_prob


def unit_metrics(unit_true: np.ndarray, unit_prob: np.ndarray) -> dict:
    unit_pred = unit_prob.argmax(axis=1)
    n_classes = unit_prob.shape[1]
    metrics = {
        "n_units": int(len(unit_true)),
        "chance": chance_level(unit_true),
        "accuracy": float(accuracy_score(unit_true, unit_pred)),
        "balanced_accuracy": float(balanced_accuracy_score(unit_true, unit_pred)),
    }
    try:
        if n_classes == 2:
            metrics["roc_auc"] = float(roc_auc_score(unit_true, unit_prob[:, 1]))
        else:
            metrics["roc_auc"] = float(roc_auc_score(unit_true, unit_prob, multi_class="ovr", average="macro"))
    except ValueError:
        metrics["roc_auc"] = float("nan")  # a class absent from this unit set
    return metrics


def per_subject_accuracy(unit_subject: np.ndarray, unit_true: np.ndarray, unit_prob: np.ndarray) -> dict[int, float]:
    """One accuracy value per subject, averaged over that subject's units (typically 2:
    lo and hi). This is the quantity paired-tested across subjects, matching the SEED-VIG
    convention: the unit of inference stays the subject, not the epoch and not the
    individual condition."""
    correct = (unit_prob.argmax(axis=1) == unit_true).astype(float)
    return {int(s): float(correct[unit_subject == s].mean()) for s in np.unique(unit_subject)}


def cluster_bootstrap_ci(unit_subject, unit_true, unit_prob, metric="balanced_accuracy",
                          n_boot=10000, ci=0.95, random_state=0):
    """Resamples subjects with replacement, carrying each resampled subject's full set of
    units along, and recomputes the aggregate metric each time: a subject's lo and hi
    units are not independent draws, so resampling units directly would overstate n."""
    rng = np.random.default_rng(random_state)
    subjects = np.unique(unit_subject)
    boot_vals = np.empty(n_boot)
    subject_positions = {s: np.where(unit_subject == s)[0] for s in subjects}
    for b in range(n_boot):
        sampled = rng.choice(subjects, size=len(subjects), replace=True)
        rows = np.concatenate([subject_positions[s] for s in sampled])
        boot_vals[b] = unit_metrics(unit_true[rows], unit_prob[rows])[metric]
    lo = np.percentile(boot_vals, (1 - ci) / 2 * 100)
    hi = np.percentile(boot_vals, (1 + ci) / 2 * 100)
    return float(boot_vals.mean()), float(lo), float(hi)


def run_loso(X, y, groups, conditions, model_factory):
    n_classes = len(np.unique(y))
    y_prob_all = np.zeros((len(y), n_classes))
    for train_idx, test_idx in LeaveOneGroupOut().split(X, y, groups):
        assert_group_disjoint(groups[train_idx], groups[test_idx])
        model = model_factory()
        model.fit(X[train_idx], y[train_idx])
        y_prob_all[test_idx] = model.predict_proba(X[test_idx])
    return aggregate_to_units(y, y_prob_all, groups, conditions)


def run_pooled_cv(X, y, groups, conditions, model_factory, n_splits=5, random_state=0):
    n_classes = len(np.unique(y))
    y_prob_all = np.zeros((len(y), n_classes))
    idx = np.arange(len(y))
    for train_idx, test_idx in StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=random_state).split(idx, y):
        model = model_factory()
        model.fit(X[train_idx], y[train_idx])
        y_prob_all[test_idx] = model.predict_proba(X[test_idx])
    return aggregate_to_units(y, y_prob_all, groups, conditions)


def run_pooled_cv_blocked(X, y, groups, conditions, block_ids, model_factory, n_splits=5):
    """Pooled arm split at the temporal-block level (Experiment 7): whole blocks go to
    train or test together via GroupKFold on block_ids, so subject identity stays fully
    available (a subject's other blocks remain in training) while temporal adjacency
    between train and test does not."""
    n_classes = len(np.unique(y))
    y_prob_all = np.zeros((len(y), n_classes))
    idx = np.arange(len(y))
    for train_idx, test_idx in GroupKFold(n_splits=n_splits).split(idx, y, groups=block_ids):
        model = model_factory()
        model.fit(X[train_idx], y[train_idx])
        y_prob_all[test_idx] = model.predict_proba(X[test_idx])
    return aggregate_to_units(y, y_prob_all, groups, conditions)


def run_repeated_holdout(X, y, groups, conditions, model_factory, n_repeats=5,
                          train_frac=0.7, val_frac=0.15):
    """Faithfulness interpretation 1: five repeated stratified 70/15/15 holdout splits.
    The model trains on the 70% portion only (the 15% validation slice is held out
    unused, to match the literature's stated training-set size rather than quietly folding
    it into training) and is scored on the 15% test slice. Returns one unit-level metrics
    dict per repeat; the caller averages across repeats."""
    idx = np.arange(len(y))
    test_frac = 1 - train_frac - val_frac
    results = []
    for repeat in range(n_repeats):
        train_idx, rest_idx = train_test_split(idx, test_size=val_frac + test_frac, stratify=y, random_state=repeat)
        val_idx, test_idx = train_test_split(
            rest_idx, test_size=test_frac / (val_frac + test_frac), stratify=y[rest_idx], random_state=repeat
        )
        model = model_factory()
        model.fit(X[train_idx], y[train_idx])
        y_prob_test = model.predict_proba(X[test_idx])
        _, unit_true, unit_prob = aggregate_to_units(y[test_idx], y_prob_test, groups[test_idx], conditions[test_idx])
        results.append(unit_metrics(unit_true, unit_prob))
    return results
