"""Assembles STEW feature matrices under either label framing (decision 4).

Epoch length and step are required arguments, not defaults, so the experiment script that
calls this states its epoching choice explicitly rather than inheriting one silently: this
is a genuine methods choice (Rule 3), not a mechanical one, for STEW specifically, since
unlike SEED-VIG's PERCLOS-tied 8 seconds, nothing here fixes the length for us.
"""

import numpy as np

from src import features, stew_data


def build(epoch_seconds: float, step_seconds: float | None, framing: str):
    """framing: 'rating' (3-class low/moderate/high, decision 4's primary analysis) or
    'lohi' (binary rest-vs-task, decision 4's secondary comparison).

    Returns (X, y, groups, conditions): one row per epoch. groups is the subject id,
    for use with the same group-aware splitters as SEED-VIG (decision 1's machinery
    applies here unchanged, since it operates on subject id, not on dataset specifics).
    """
    if framing not in ("rating", "lohi"):
        raise ValueError(framing)

    ratings = stew_data.load_ratings()
    X_parts, y_parts, group_parts, cond_parts = [], [], [], []

    for subject_id in stew_data.list_subjects():
        for condition in ("lo", "hi"):
            signal = stew_data.load_signal(subject_id, condition)
            windows = stew_data.epoch(signal, epoch_seconds, step_seconds)
            feats = features.band_power(windows, stew_data.SAMPLE_RATE)
            n = len(feats)

            if framing == "lohi":
                label = 0 if condition == "lo" else 1
            else:
                rating = ratings[subject_id][0 if condition == "lo" else 1]
                label = 0 if rating <= 3 else (1 if rating <= 6 else 2)

            X_parts.append(feats)
            y_parts.append(np.full(n, label))
            group_parts.append(np.full(n, subject_id))
            cond_parts.append(np.full(n, condition))

    X = np.concatenate(X_parts, axis=0)
    y = np.concatenate(y_parts, axis=0)
    groups = np.concatenate(group_parts, axis=0)
    conditions = np.concatenate(cond_parts, axis=0)
    return X, y, groups, conditions


def build_identity_stripped(epoch_seconds: float, step_seconds: float | None, framing: str):
    """Same as build(), except each subject's raw signal is z-scored per channel before
    windowing, using that subject's own mean and standard deviation pooled across *both*
    their lo and hi recordings, not per recording. Pooling matters here more than it does
    for SEED-VIG: normalising the lo and hi files independently would zero out the lo-vs-hi
    contrast itself (exactly the signal both label framings are built on) rather than
    only the subject's identity. Kept separate from build() so Experiment 5's already-
    reported numbers do not depend on this code path. See the identity-stripping follow-up
    in docs/decisions.md.
    """
    if framing not in ("rating", "lohi"):
        raise ValueError(framing)

    ratings = stew_data.load_ratings()
    X_parts, y_parts, group_parts, cond_parts = [], [], [], []

    for subject_id in stew_data.list_subjects():
        raw = {c: stew_data.load_signal(subject_id, c) for c in ("lo", "hi")}
        pooled = np.concatenate(list(raw.values()), axis=0)
        mean = pooled.mean(axis=0, keepdims=True)
        std = pooled.std(axis=0, keepdims=True)

        for condition in ("lo", "hi"):
            normalized = (raw[condition] - mean) / std
            windows = stew_data.epoch(normalized, epoch_seconds, step_seconds)
            feats = features.band_power(windows, stew_data.SAMPLE_RATE)
            n = len(feats)

            if framing == "lohi":
                label = 0 if condition == "lo" else 1
            else:
                rating = ratings[subject_id][0 if condition == "lo" else 1]
                label = 0 if rating <= 3 else (1 if rating <= 6 else 2)

            X_parts.append(feats)
            y_parts.append(np.full(n, label))
            group_parts.append(np.full(n, subject_id))
            cond_parts.append(np.full(n, condition))

    X = np.concatenate(X_parts, axis=0)
    y = np.concatenate(y_parts, axis=0)
    groups = np.concatenate(group_parts, axis=0)
    conditions = np.concatenate(cond_parts, axis=0)
    return X, y, groups, conditions
