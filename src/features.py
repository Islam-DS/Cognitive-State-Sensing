"""Band-power feature extraction.

This is the one feature route used by every experiment in this project (decision 3):
recomputed from raw signal, never from a dataset's precomputed feature arrays, so that
every reported number comes from the same, inspectable code.
"""

import numpy as np
from scipy.signal import welch

BANDS = {
    "delta": (1.0, 4.0),
    "theta": (4.0, 8.0),
    "alpha": (8.0, 13.0),
    "beta": (13.0, 30.0),
    "gamma": (30.0, 45.0),
}


def band_power(epochs: np.ndarray, sample_rate: int) -> np.ndarray:
    """Log10 band power per channel per band.

    epochs: (n_epochs, n_samples, n_channels), in uV (every loader converts to uV)
    returns: (n_epochs, n_channels * n_bands), channel-major (all bands for channel 0,
    then all bands for channel 1, ...), matching feature_names(). Band power is the sum of
    Welch PSD bins (uV^2/Hz) inside the band. The 1e-12 floor only guards log10(0): it gives
    features indistinguishable from a 1e-6 floor on SEED-VIG and STEW, and starts to distort
    them only near the signals' own power scale (AUDIT.md P19, DELTA_LOG.md).
    """
    n_epochs, n_samples, n_channels = epochs.shape
    nperseg = min(n_samples, sample_rate * 2)
    freqs, psd = welch(epochs, fs=sample_rate, nperseg=nperseg, axis=1)

    out = np.empty((n_epochs, n_channels, len(BANDS)), dtype=np.float64)
    for b, (lo, hi) in enumerate(BANDS.values()):
        mask = (freqs >= lo) & (freqs < hi)
        out[:, :, b] = np.log10(psd[:, mask, :].sum(axis=1) + 1e-12)
    return out.reshape(n_epochs, n_channels * len(BANDS))


def feature_names(channels: list[str]) -> list[str]:
    return [f"{ch}_{band}" for ch in channels for band in BANDS]
