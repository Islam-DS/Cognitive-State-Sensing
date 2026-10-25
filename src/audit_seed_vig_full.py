"""Full-corpus SEED-VIG integrity check: channel names and order, sample rate,
epoch counts, NaNs and flat channels, across every subject file in Raw_Data, DE
and perclos_labels. Loads one file at a time and keeps only summary statistics.
"""

from pathlib import Path

import numpy as np
import scipy.io as sio

ROOT = Path(__file__).resolve().parent.parent / "Datasets" / "SEED-VIG"

EAR_ADJACENT = {"FT7", "FT8", "T7", "T8", "TP7", "TP8"}


def subject_id_from_name(name: str) -> str:
    return name.split("_")[0]


def main():
    raw_files = sorted((ROOT / "Raw_Data").glob("*.mat"))
    de_files = sorted((ROOT / "DE").glob("*.mat"))
    pl_files = sorted((ROOT / "perclos_labels").glob("*.mat"))

    print(f"Raw_Data files: {len(raw_files)}, DE files: {len(de_files)}, perclos files: {len(pl_files)}")

    subject_ids = [subject_id_from_name(f.name) for f in raw_files]
    from collections import Counter
    counts = Counter(subject_ids)
    repeated = {sid: n for sid, n in counts.items() if n > 1}
    print(f"unique subject numbers in filenames: {len(counts)}")
    print(f"subject numbers appearing more than once: {repeated}")

    print("\n--- Raw_Data: channel names, sample rate, sample counts, NaNs, flat channels ---")
    reference_chn = None
    for f in raw_files:
        m = sio.loadmat(f)
        eeg = m["EEG"][0, 0]
        chn = [str(c[0]) for c in eeg["chn"][0]]
        sr = int(eeg["sample_rate"][0, 0])
        data = eeg["data"]
        n_samples, n_channels = data.shape
        nan_count = int(np.isnan(data).sum())
        stds = data.std(axis=0)
        flat_channels = [chn[i] for i, s in enumerate(stds) if s == 0]
        ear_present = EAR_ADJACENT.issubset(set(chn))
        if reference_chn is None:
            reference_chn = chn
        order_matches_reference = chn == reference_chn
        print(f"{f.name}: sr={sr}Hz shape={data.shape} n_ch={n_channels} "
              f"duration_s={n_samples / sr:.1f} nan={nan_count} flat_ch={flat_channels} "
              f"ear_channels_present={ear_present} chn_matches_first_subject_order={order_matches_reference}")
        if chn != reference_chn:
            print(f"    channel order: {chn}")

    print(f"\nreference channel order (from first subject): {reference_chn}")

    print("\n--- DE: shapes, epoch counts, value ranges ---")
    for f in de_files:
        m = sio.loadmat(f)
        de_lds = m["de_LDS"]
        nan_count = int(np.isnan(de_lds).sum())
        print(f"{f.name}: de_LDS shape={de_lds.shape} nan={nan_count} "
              f"min={np.nanmin(de_lds):.3f} max={np.nanmax(de_lds):.3f}")

    print("\n--- perclos_labels: shapes, ranges, distinct values ---")
    for f in pl_files:
        m = sio.loadmat(f)
        p = m["perclos"].ravel()
        print(f"{f.name}: n={p.shape[0]} min={p.min():.4f} max={p.max():.4f} "
              f"mean={p.mean():.4f} unique={len(np.unique(p))} nan={int(np.isnan(p).sum())}")

    print("\n--- cross-check: epoch count consistency (Raw_Data duration/8s vs DE epochs vs perclos length) ---")
    for rf, df, pf in zip(raw_files, de_files, pl_files):
        assert rf.name == df.name == pf.name, (rf.name, df.name, pf.name)
        m_raw = sio.loadmat(rf)
        eeg = m_raw["EEG"][0, 0]
        sr = int(eeg["sample_rate"][0, 0])
        n_samples = eeg["data"].shape[0]
        expected_epochs = n_samples / sr / 8
        m_de = sio.loadmat(df)
        de_epochs = m_de["de_LDS"].shape[1]
        m_pl = sio.loadmat(pf)
        pl_len = m_pl["perclos"].shape[0]
        flag = "OK" if abs(expected_epochs - de_epochs) < 1 and de_epochs == pl_len else "MISMATCH"
        print(f"{rf.name}: raw_duration/8s={expected_epochs:.2f} de_epochs={de_epochs} perclos_len={pl_len} [{flag}]")


if __name__ == "__main__":
    main()
