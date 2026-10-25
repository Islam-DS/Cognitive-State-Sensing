"""Inspect CL-Drive: EEG channel names/sample rate, per-participant file
completeness, labels, and integrity (NaNs, flat channels, truncated files)
across all 21 participants' EEG data.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent / "Datasets" / "CL-DRIVE"
EEG_ROOT = ROOT / "EEG" / "EEG"
LABELS_ROOT = ROOT / "Labels" / "Labels"
LEVELS = range(1, 10)


def main():
    participants = sorted(p.name for p in EEG_ROOT.iterdir() if p.is_dir())
    print(f"participants: {len(participants)} -> {participants}")

    print("\n--- EEG file completeness per participant (expect 18: 9 levels x data+baseline) ---")
    for pid in participants:
        files = sorted(f.name for f in (EEG_ROOT / pid).glob("*.csv"))
        expected = {f"eeg_data_level_{l}.csv" for l in LEVELS} | {f"eeg_baseline_level_{l}.csv" for l in LEVELS}
        missing = sorted(expected - set(files))
        if missing or len(files) != 18:
            print(f"{pid}: {len(files)} files, missing={missing}")

    print("\n--- EEG header / sample rate / integrity, one file per participant (level 1 data) ---")
    for pid in participants:
        f = EEG_ROOT / pid / "eeg_data_level_1.csv"
        if not f.exists():
            print(f"{pid}: eeg_data_level_1.csv MISSING")
            continue
        df = pd.read_csv(f)
        cols = list(df.columns)
        dt = df["Timestamp"].diff().dropna()
        sr = 1 / dt.median() if len(dt) else float("nan")
        eeg_cols = [c for c in cols if c != "Timestamp"]
        nan_count = int(df[eeg_cols].isna().sum().sum())
        stds = df[eeg_cols].std()
        flat = stds[stds == 0].index.tolist()
        duration = df["Timestamp"].iloc[-1] - df["Timestamp"].iloc[0]
        print(f"{pid}: cols={cols} n_rows={len(df)} sr~{sr:.2f}Hz duration~{duration:.1f}s nan={nan_count} flat={flat}")

    print("\n--- Labels ---")
    label_files = sorted(LABELS_ROOT.glob("*.csv"))
    print(f"{len(label_files)} label files")
    for f in label_files[:3]:
        df = pd.read_csv(f)
        print(f"{f.name}: shape={df.shape} columns={list(df.columns)}")
        vals = df.drop(columns=[c for c in df.columns if "time" in c.lower()]).values
        print(f"  value range: min={np.nanmin(vals)} max={np.nanmax(vals)}")

    all_vals = []
    row_counts = set()
    for f in label_files:
        df = pd.read_csv(f)
        row_counts.add(df.shape)
        vals = df.drop(columns=[c for c in df.columns if "time" in c.lower()]).values.ravel()
        all_vals.extend(v for v in vals if not np.isnan(v))
    print(f"distinct label file shapes across all participants: {row_counts}")
    print(f"overall label range: min={min(all_vals)} max={max(all_vals)} n_values={len(all_vals)} "
          f"unique_values={sorted(set(all_vals))}")


if __name__ == "__main__":
    main()
