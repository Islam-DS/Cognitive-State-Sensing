"""Inspect STEW: column count, sample rate implied by row count, ratings file
format and coverage, and integrity (missing subjects, truncated files, NaNs,
flat channels) across all subjects.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent / "Datasets" / "STEW Dataset" / "STEW Dataset"
EXPECTED_SUBJECTS = list(range(1, 49))
EXPECTED_HZ = 128


def load_subject(sub_id: int, cond: str) -> np.ndarray:
    path = ROOT / f"sub{sub_id:02d}_{cond}.txt"
    return np.loadtxt(path)


def main():
    print("--- ratings.txt ---")
    with open(ROOT / "ratings.txt") as fh:
        lines = [l.strip() for l in fh if l.strip()]
    print(f"{len(lines)} non-empty lines")
    for l in lines[:5]:
        print(" ", l)
    parsed = [tuple(int(x) for x in l.replace(",", " ").split()) for l in lines]
    n_fields = {len(p) for p in parsed}
    print(f"field counts per line: {n_fields}")
    subj_ids_in_ratings = sorted(p[0] for p in parsed)
    print(f"subject ids listed in ratings.txt: {subj_ids_in_ratings}")
    missing_from_ratings = sorted(set(EXPECTED_SUBJECTS) - set(subj_ids_in_ratings))
    print(f"subjects 1-48 missing from ratings.txt: {missing_from_ratings}")
    if parsed:
        vals = [v for p in parsed for v in p[1:]]
        print(f"rating value range: min={min(vals)} max={max(vals)}")

    print("\n--- per-subject signal files ---")
    missing_files = []
    shape_summary = {}
    for sub_id in EXPECTED_SUBJECTS:
        for cond in ("lo", "hi"):
            path = ROOT / f"sub{sub_id:02d}_{cond}.txt"
            if not path.exists():
                missing_files.append(path.name)
                continue
            arr = load_subject(sub_id, cond)
            key = arr.shape
            shape_summary.setdefault(key, []).append(path.name)
            nan_count = int(np.isnan(arr).sum())
            stds = arr.std(axis=0)
            flat = np.where(stds == 0)[0].tolist()
            if nan_count or flat:
                print(f"{path.name}: shape={arr.shape} NAN={nan_count} flat_channels_idx={flat}")

    print(f"\nmissing subject files: {missing_files}")
    print("distinct shapes seen across all subject files:")
    for shape, names in shape_summary.items():
        print(f"  {shape}: {len(names)} files, e.g. {names[:3]}")
        print(f"    implied duration at {EXPECTED_HZ}Hz: {shape[0] / EXPECTED_HZ:.1f}s, n_channels={shape[1]}")

    print("\n--- dtype and value range, one subject ---")
    arr = load_subject(1, "lo")
    print(f"dtype={arr.dtype} min={arr.min():.2f} max={arr.max():.2f} mean={arr.mean():.2f}")


if __name__ == "__main__":
    main()
