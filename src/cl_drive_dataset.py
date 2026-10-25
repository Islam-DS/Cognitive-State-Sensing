"""Assembles the CL-Drive feature matrix: 10-second epochs aligned to the self-report
cadence, self-reported cognitive load binned low/mid/high (same convention as STEW's
rating framing, decision 4), band power through the same shared feature function used
throughout the project (decision 3).
"""

import numpy as np

from src import cl_drive_data as cld, features

EPOCH_SAMPLES = 10 * cld.SAMPLE_RATE  # 2560 samples, matches the label file's 10 s cadence
N_LEVEL_EPOCHS = 18  # label rows per level (time = 10, 20, ..., 180)


def _epoch_level(df, epoch_samples=EPOCH_SAMPLES, n_epochs=N_LEVEL_EPOCHS) -> np.ndarray:
    values = df[cld.CHANNELS].to_numpy()
    n_available = min(len(values) // epoch_samples, n_epochs)
    if n_available == 0:
        return np.empty((0, epoch_samples, len(cld.CHANNELS)))
    return np.stack([values[i * epoch_samples:(i + 1) * epoch_samples] for i in range(n_available)])


def _bin_rating(rating: np.ndarray) -> np.ndarray:
    return np.where(rating <= 3, 0, np.where(rating <= 6, 1, 2))


def build():
    """Returns (X, y, groups). Windows touching a NaN are dropped (decision: per-epoch
    exclusion rather than per-participant, since NaNs are localised to specific levels;
see src/cl_drive_data.py)."""
    X_parts, y_parts, group_parts = [], [], []
    for pid in cld.list_participants():
        ratings = cld.load_ratings(pid)
        for level in cld.LEVELS:
            df = cld.load_eeg(pid, level)
            windows = _epoch_level(df)
            n = len(windows)
            if n == 0:
                continue
            level_ratings = ratings[f"lvl_{level}"].to_numpy()[:n]

            valid = ~np.isnan(windows).any(axis=(1, 2))
            windows, level_ratings = windows[valid], level_ratings[valid]
            if len(windows) == 0:
                continue

            feats = features.band_power(windows, cld.SAMPLE_RATE)
            X_parts.append(feats)
            y_parts.append(_bin_rating(level_ratings))
            group_parts.append(np.full(len(windows), pid))

    X = np.concatenate(X_parts, axis=0)
    y = np.concatenate(y_parts, axis=0)
    groups = np.concatenate(group_parts, axis=0)
    return X, y, groups
