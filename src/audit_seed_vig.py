"""Load one SEED-VIG subject from each provided folder (Raw_Data, DE, perclos_labels)
and report array shapes, dtypes and whatever channel metadata is stored alongside them.
"""

from pathlib import Path

import numpy as np
import scipy.io as sio

ROOT = Path(__file__).resolve().parent.parent / "Datasets" / "SEED-VIG"
SUBJECT_FILE = "1_20151124_noon_2.mat"


def describe_mat(path: Path):
    print(f"\n--- {path.relative_to(ROOT.parent)} ---")
    m = sio.loadmat(path, squeeze_me=False, simplify_cells=False)
    keys = [k for k in m.keys() if not k.startswith("__")]
    print("top-level keys:", keys)
    for k in keys:
        v = m[k]
        print(f"  {k}: type={type(v).__name__}", end="")
        if isinstance(v, np.ndarray):
            print(f" shape={v.shape} dtype={v.dtype}", end="")
            if v.dtype == object:
                print(f" (object array, first element type={type(v.flat[0]).__name__ if v.size else 'empty'})", end="")
        print()
    return m


def main():
    for sub in ("Raw_Data", "DE", "perclos_labels"):
        describe_mat(ROOT / sub / SUBJECT_FILE)

    print("\n--- Raw_Data EEG struct fields, unpacked ---")
    raw = sio.loadmat(ROOT / "Raw_Data" / SUBJECT_FILE)
    eeg_struct = raw["EEG"][0, 0]
    for field in eeg_struct.dtype.names:
        val = eeg_struct[field]
        print(f"EEG.{field}: type={type(val).__name__} shape={getattr(val, 'shape', None)} dtype={getattr(val, 'dtype', None)}")
        print(f"  value: {val}")

    print("\n--- Raw_Data EOG struct fields, unpacked ---")
    eog_struct = raw["EOG"][0, 0]
    for field in eog_struct.dtype.names:
        val = eog_struct[field]
        print(f"EOG.{field}: type={type(val).__name__} shape={getattr(val, 'shape', None)} dtype={getattr(val, 'dtype', None)}")
        if hasattr(val, "size") and val.size < 10:
            print(f"  value: {val}")

    print("\n--- EEG.data range check ---")
    data = eeg_struct["data"]
    print(f"data type={type(data).__name__}")
    if isinstance(data, np.ndarray) and data.dtype != object:
        print(f"shape={data.shape} dtype={data.dtype} min={np.nanmin(data):.4f} max={np.nanmax(data):.4f} "
              f"mean={np.nanmean(data):.4f} nan_count={np.isnan(data).sum()}")

    print("\n--- value ranges, DE ---")
    de = sio.loadmat(ROOT / "DE" / SUBJECT_FILE)
    for k in [k for k in de.keys() if not k.startswith("__")]:
        arr = de[k]
        if isinstance(arr, np.ndarray) and arr.dtype != object:
            print(f"{k}: shape={arr.shape} dtype={arr.dtype} min={np.nanmin(arr):.4f} max={np.nanmax(arr):.4f}")

    print("\n--- perclos_labels contents ---")
    pl = sio.loadmat(ROOT / "perclos_labels" / SUBJECT_FILE)
    for k in [k for k in pl.keys() if not k.startswith("__")]:
        arr = pl[k]
        print(f"{k}: shape={arr.shape} dtype={arr.dtype}")
        if isinstance(arr, np.ndarray) and arr.dtype != object:
            flat = arr.ravel()
            print(f"  min={np.nanmin(flat):.4f} max={np.nanmax(flat):.4f} unique_count={len(np.unique(flat))}")
            print(f"  first 20 values: {flat[:20]}")

    print("\n--- searching all subjects for any channel-name field ---")
    for sub in ("Raw_Data", "DE"):
        folder = ROOT / sub
        found_any = False
        for f in sorted(folder.glob("*.mat")):
            m = sio.loadmat(f)
            for k in m.keys():
                if "chan" in k.lower() or "label" in k.lower() or "name" in k.lower():
                    print(f"{sub}/{f.name}: candidate key '{k}'")
                    found_any = True
        if not found_any:
            print(f"{sub}: no key containing 'chan', 'label' or 'name' in any subject file")


if __name__ == "__main__":
    main()
