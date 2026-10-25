"""List files, formats and sizes for each dataset without loading any array data."""

from pathlib import Path

DATASETS_ROOT = Path(__file__).resolve().parent.parent / "Datasets"


def human(nbytes: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if nbytes < 1024:
            return f"{nbytes:.1f}{unit}"
        nbytes /= 1024
    return f"{nbytes:.1f}TB"


def inventory(root: Path):
    files = [p for p in root.rglob("*") if p.is_file()]
    total = sum(p.stat().st_size for p in files)
    by_ext = {}
    for p in files:
        by_ext.setdefault(p.suffix.lower(), []).append(p.stat().st_size)
    print(f"\n=== {root.name} ===")
    print(f"total files: {len(files)}, total size: {human(total)}")
    for ext, sizes in sorted(by_ext.items()):
        print(f"  {ext or '(no ext)'}: {len(sizes)} files, {human(sum(sizes))}")
    return files


def main():
    for name in ("SEED-VIG", "STEW Dataset", "CL-DRIVE", "CLARE"):
        d = DATASETS_ROOT / name
        if not d.exists():
            print(f"\n=== {name} === NOT PRESENT")
            continue
        inventory(d)

    print("\n--- SEED-VIG subfolder subject counts ---")
    for sub in ("DE", "Raw_Data", "perclos_labels"):
        p = DATASETS_ROOT / "SEED-VIG" / sub
        if p.exists():
            names = sorted(f.name for f in p.iterdir() if f.is_file())
            print(f"{sub}: {len(names)} files")
            print(" ", names)

    print("\n--- STEW subject file count ---")
    stew_dir = DATASETS_ROOT / "STEW Dataset" / "STEW Dataset"
    txts = sorted(f.name for f in stew_dir.glob("sub*.txt"))
    print(f"{len(txts)} sub*.txt files")

    print("\n--- CL-DRIVE / CLARE participant folder counts per modality ---")
    for name in ("CL-DRIVE", "CLARE"):
        d = DATASETS_ROOT / name
        if not d.exists():
            continue
        for modality in ("EEG", "ECG", "EDA", "Gaze", "Labels"):
            m = d / modality
            if not m.exists():
                continue
            inner = m / modality
            m = inner if inner.exists() else m
            subs = sorted(p.name for p in m.iterdir() if p.is_dir())
            print(f"{name}/{modality}: {len(subs)} participant folders -> {subs}")


if __name__ == "__main__":
    main()
