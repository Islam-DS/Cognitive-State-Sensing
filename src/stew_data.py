"""Loading for STEW: per-subject signal files and ratings, with the decision-5 exclusion
applied at the source rather than filtered out downstream.
"""

from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent / "Datasets" / "STEW Dataset" / "STEW Dataset"
SAMPLE_RATE = 128  # documented in the original paper; not stored in the files themselves
EXCLUDED_SUBJECTS = {5, 24, 42}  # no self-report rating; decision 5

# The files hold Emotiv EPOC ADC counts with the headset's DC offset of roughly 4,000 counts
# still in them. Emotiv's technical specification gives 0.51 uV per least significant bit in
# 14-bit mode (EPOC v1.0 and EPOC+); some secondary sources quote 1.95 uV. No result depends
# on which is right, because a constant scale shifts every log band-power feature by the same
# amount; the constant only fixes the unit the features are stated in.
UV_PER_COUNT = 0.51


def load_ratings() -> dict[int, tuple[int, int]]:
    """subject id -> (lo_rating, hi_rating), 1-9 scale. Only the 45 subjects present in
    ratings.txt: already excludes 5, 24, 42, matching decision 5 rather than needing to
    filter them out separately."""
    ratings = {}
    with open(ROOT / "ratings.txt") as fh:
        for line in fh:
            if not line.strip():
                continue
            subject_id, lo, hi = (int(x) for x in line.replace(",", " ").split())
            ratings[subject_id] = (lo, hi)
    return ratings


def list_subjects() -> list[int]:
    """The 45-subject cohort used for every STEW analysis in this project (decision 5)."""
    return sorted(load_ratings())


def load_signal(subject_id: int, condition: str) -> np.ndarray:
    """condition is 'lo' or 'hi'. Returns (19200, 14) float64 in uV, DC offset retained
    (Welch's per-segment constant detrend removes it before band power is computed)."""
    path = ROOT / f"sub{subject_id:02d}_{condition}.txt"
    return np.loadtxt(path) * UV_PER_COUNT


def epoch(data: np.ndarray, epoch_seconds: float, step_seconds: float | None = None) -> np.ndarray:
    """Windows of length epoch_seconds, stepped by step_seconds (defaults to epoch_seconds,
    i.e. non-overlapping). Returns (n_epochs, n_samples_per_epoch, n_channels)."""
    step_seconds = epoch_seconds if step_seconds is None else step_seconds
    n_samples = int(round(epoch_seconds * SAMPLE_RATE))
    step = int(round(step_seconds * SAMPLE_RATE))
    starts = range(0, data.shape[0] - n_samples + 1, step)
    return np.stack([data[s:s + n_samples] for s in starts], axis=0)
