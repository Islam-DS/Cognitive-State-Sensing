"""Assembles the full SEED-VIG feature matrix: all 23 recordings, all 17 channels."""

import numpy as np

from src import features, seed_vig_data as svd


def build() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Returns (X, perclos, subject_ids, recording_names), one row per epoch."""
    X_parts, y_parts, group_parts, recording_parts = [], [], [], []
    for name in svd.list_recordings():
        raw, channels, sr = svd.load_raw(name)
        epochs = svd.epoch(raw, sr)
        perclos = svd.load_perclos(name)
        n = min(len(epochs), len(perclos))
        assert n == len(epochs) == len(perclos), (
            f"{name}: epoch count {len(epochs)} does not match PERCLOS length {len(perclos)}"
        )
        X_parts.append(features.band_power(epochs, sr))
        y_parts.append(perclos)
        group_parts.append(np.full(n, svd.subject_id(name), dtype=int))
        recording_parts.append(np.full(n, name))

    X = np.concatenate(X_parts, axis=0)
    y = np.concatenate(y_parts, axis=0)
    groups = np.concatenate(group_parts, axis=0)
    recordings = np.concatenate(recording_parts, axis=0)
    return X, y, groups, recordings


def build_identity_stripped() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Same as build(), except each subject's raw signal is z-scored per channel before
    epoching, using that subject's own mean and standard deviation pooled across all of
    their recordings (both sessions, for subjects 4 and 5), not per recording. Pooling
    matters: normalising each recording independently would remove not just the subject's
    identity but also any genuine within-subject drift between sessions, which per-recording
    normalisation would zero out along with everything else. This deliberately removes the
    broadband, spatially distributed signature Experiment 2 showed carries subject identity
    (docs/decisions.md, identity-stripping follow-up), to test whether the partition gap
    survives its removal. Kept separate from build() rather than added as a flag, so nothing
    about Experiments 1-3's already-reported numbers depends on this code path.
    """
    recordings_by_subject: dict[int, list[str]] = {}
    for name in svd.list_recordings():
        recordings_by_subject.setdefault(svd.subject_id(name), []).append(name)

    X_parts, y_parts, group_parts, recording_parts = [], [], [], []
    for subject, names in recordings_by_subject.items():
        raws, sr = {}, None
        for name in names:
            raw, _, sr = svd.load_raw(name)
            raws[name] = raw
        pooled = np.concatenate(list(raws.values()), axis=0)
        mean = pooled.mean(axis=0, keepdims=True)
        std = pooled.std(axis=0, keepdims=True)

        for name in names:
            normalized = (raws[name] - mean) / std
            epochs = svd.epoch(normalized, sr)
            perclos = svd.load_perclos(name)
            n = min(len(epochs), len(perclos))
            assert n == len(epochs) == len(perclos)
            X_parts.append(features.band_power(epochs, sr))
            y_parts.append(perclos)
            group_parts.append(np.full(n, subject, dtype=int))
            recording_parts.append(np.full(n, name))

    X = np.concatenate(X_parts, axis=0)
    y = np.concatenate(y_parts, axis=0)
    groups = np.concatenate(group_parts, axis=0)
    recordings = np.concatenate(recording_parts, axis=0)
    return X, y, groups, recordings
