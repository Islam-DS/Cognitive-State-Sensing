"""Raw-epoch data path for EEGNet, parallel to seed_vig_dataset.py's band-power path.

Band-pass filtering happens once, on each continuous recording, before epoching (not
per-epoch) to avoid filter edge artifacts at every 8-second boundary. The filter has
fixed cutoffs chosen by hand (not fitted from data), so applying it identically regardless
of subject or split introduces no leakage; only per-channel normalisation, done later with
training-fold statistics, needs that care.
"""

import mne
import numpy as np

from src import seed_vig_data as svd

L_FREQ = 0.5
H_FREQ = 45.0


def build_raw_epochs(l_freq: float = L_FREQ, h_freq: float = H_FREQ):
    """Returns (X, perclos, subject_ids, channels). X is (n_epochs, n_channels, n_times),
    float32, band-pass filtered, not yet normalised."""
    X_parts, y_parts, group_parts = [], [], []
    channels = None
    for name in svd.list_recordings():
        raw, ch_names, sr = svd.load_raw(name)
        if channels is None:
            channels = ch_names
        assert ch_names == channels, f"{name}: channel order differs from first recording"

        filtered = mne.filter.filter_data(
            raw.T.astype(np.float64), sfreq=sr, l_freq=l_freq, h_freq=h_freq, verbose=False
        )  # mne wants (n_channels, n_samples)

        epochs = svd.epoch(filtered.T, sr)  # (n_epochs, n_times, n_channels)
        perclos = svd.load_perclos(name)
        n = min(len(epochs), len(perclos))
        assert n == len(epochs) == len(perclos)

        X_parts.append(epochs[:n].transpose(0, 2, 1).astype(np.float32))  # -> (n, n_ch, n_times)
        y_parts.append(perclos[:n])
        group_parts.append(np.full(n, svd.subject_id(name), dtype=int))

    X = np.concatenate(X_parts, axis=0)
    y = np.concatenate(y_parts, axis=0)
    groups = np.concatenate(group_parts, axis=0)
    return X, y, groups, channels
