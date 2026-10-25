"""Loading for CL-Drive: per-participant Muse EEG and self-reported cognitive-load ratings.

Three of 21 participants are missing complexity levels entirely and are excluded from the
cohort, matching the exclude-rather-than-impute precedent set for STEW (decision 5). Two
more have localised NaN blocks in specific levels; those are handled per-epoch (dropped if
a window touches a NaN), not by excluding the participant, since most of their data is
clean.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent / "Datasets" / "CL-DRIVE"
EEG_ROOT = ROOT / "EEG" / "EEG"
LABELS_ROOT = ROOT / "Labels" / "Labels"
SAMPLE_RATE = 256
CHANNELS = ["TP9", "AF7", "AF8", "TP10"]
LEVELS = range(1, 10)
INCOMPLETE_PARTICIPANTS = {1629, 1744, 1868}  # missing complexity levels; see dataset_audit.md


def list_participants() -> list[int]:
    ids = sorted(int(p.name) for p in EEG_ROOT.iterdir() if p.is_dir())
    return [p for p in ids if p not in INCOMPLETE_PARTICIPANTS]


def load_eeg(participant: int, level: int) -> pd.DataFrame:
    """Channel columns are taken to be uV as exported from the Muse headset. The files do not
    state the unit; participant 1030, level 1 spans -898 to 987 with per-channel SD 46-72,
    consistent with uV."""
    return pd.read_csv(EEG_ROOT / str(participant) / f"eeg_data_level_{level}.csv")


def load_ratings(participant: int) -> pd.DataFrame:
    """Columns: time, lvl_1..lvl_9. Row at time=10 is the self-report for the 0-10s
    window of that level's drive, time=20 for the 10-20s window, and so on."""
    return pd.read_csv(LABELS_ROOT / f"{participant}.csv")
