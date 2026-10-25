"""Loading and epoching for SEED-VIG raw recordings.

Channel names, sample rate and epoch boundaries all come from the files themselves
(see docs/dataset_audit.md) rather than from external documentation.
"""

from pathlib import Path

import numpy as np
import scipy.io as sio

ROOT = Path(__file__).resolve().parent.parent / "Datasets" / "SEED-VIG"
RAW_DIR = ROOT / "Raw_Data"
PERCLOS_DIR = ROOT / "perclos_labels"

EPOCH_SECONDS = 8


def subject_id(recording_name: str) -> int:
    """True subject id, shared by recordings from the same person on different dates."""
    return int(recording_name.split("_")[0])


def list_recordings() -> list[str]:
    return sorted(f.stem for f in RAW_DIR.glob("*.mat"))


def load_raw(recording_name: str) -> tuple[np.ndarray, list[str], int]:
    """data is (n_samples, 17) in the file's stored units, taken to be uV. The file does not
    state its unit; the values (about -4,500 to 13,500 for subject 1, dataset_audit.md
    section 4) are consistent with uV and with no other common unit."""
    m = sio.loadmat(RAW_DIR / f"{recording_name}.mat")
    eeg = m["EEG"][0, 0]
    data = eeg["data"]
    channels = [str(c[0]) for c in eeg["chn"][0]]
    sample_rate = int(eeg["sample_rate"][0, 0])
    return data, channels, sample_rate


def load_perclos(recording_name: str) -> np.ndarray:
    m = sio.loadmat(PERCLOS_DIR / f"{recording_name}.mat")
    return m["perclos"].ravel()


def epoch(data: np.ndarray, sample_rate: int, epoch_seconds: int = EPOCH_SECONDS) -> np.ndarray:
    """Non-overlapping windows aligned to the PERCLOS label boundaries (see audit section 2)."""
    samples_per_epoch = sample_rate * epoch_seconds
    n_epochs = data.shape[0] // samples_per_epoch
    trimmed = data[: n_epochs * samples_per_epoch]
    return trimmed.reshape(n_epochs, samples_per_epoch, data.shape[1])
