"""Inspect CLARE: EEG channel names/sample rate, per-participant file
completeness, labels, and integrity (NaNs, flat channels) across all
participants present in the EEG folder.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent / "Datasets" / "CLARE"
EEG_ROOT = ROOT / "EEG" / "EEG"
LABELS_ROOT = ROOT / "Labels" / "Labels"
SESSIONS = range(4)


def main():
    eeg_participants = sorted(p.name for p in EEG_ROOT.iterdir() if p.is_dir())
    label_participants = sorted(p.stem for p in LABELS_ROOT.glob("*.csv"))
    print(f"EEG participants: {len(eeg_participants)} -> {eeg_participants}")
    print(f"Label participants: {len(label_participants)} -> {label_participants}")
    print(f"in labels but not EEG: {sorted(set(label_participants) - set(eeg_participants))}")
    print(f"in EEG but not labels: {sorted(set(eeg_participants) - set(label_participants))}")

    print("\n--- EEG file completeness per participant (expect 8: 4 sessions x exp+baseline) ---")
    for pid in eeg_participants:
        files = sorted(f.name for f in (EEG_ROOT / pid).glob("*.csv"))
        expected = {f"eeg_data_exp_{s}.csv" for s in SESSIONS} | {f"eeg_baseline_{s}.csv" for s in SESSIONS}
        missing = sorted(expected - set(files))
        if missing or len(files) != 8:
            print(f"{pid}: {len(files)} files -> {files}, missing={missing}")

    print("\n--- EEG header / sample rate / integrity, one file per participant (exp session 0) ---")
    for pid in eeg_participants:
        f = EEG_ROOT / pid / "eeg_data_exp_0.csv"
        if not f.exists():
            print(f"{pid}: eeg_data_exp_0.csv MISSING")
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
    shapes = set()
    all_vals = []
    for f in label_files:
        df = pd.read_csv(f)
        shapes.add((df.shape, tuple(df.columns)))
        vals = df.values.ravel()
        all_vals.extend(v for v in vals if not np.isnan(v))
    print(f"distinct (shape, columns) across {len(label_files)} label files:")
    for s in shapes:
        print(f"  {s}")
    print(f"overall label range: min={min(all_vals)} max={max(all_vals)} n_values={len(all_vals)} "
          f"unique_values={sorted(set(all_vals))}")


if __name__ == "__main__":
    main()
