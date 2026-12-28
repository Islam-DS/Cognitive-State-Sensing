"""EduGage: does two-ear ISC from a consumer headband follow reported attention during video lectures?

    python experiments/exp56_edugage.py

Section 5 of docs/bbbd_upgrade_plan.md, exploratory. Muse EEG while people watched instructional
videos and rated how hard it was to attend (1 effortless, 5 heavy struggle), so a negative
correlation is the expected direction. For each rating, ISC of TP9-TP10 over the preceding 44 s
of video against the mean of the other viewers of the same video, aligned on video time.

Samples arrive in Bluetooth bursts, so sample times come from a straight line fitted to arrival
time against sample number around each window; a residual constant delay per person remains and
would weaken ISC. ISC against circularly shifted windows shows whether any alignment is left.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import butter, sosfiltfilt
from scipy.stats import spearmanr, wilcoxon

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import boot  # noqa: E402

DATA = ROOT / "Datasets" / "EduGage"
FS, WIN, PAD, OUT_FS = 256, 44, 20, 32


def windows(f):
    """One row per rating: viewer, video, video time, rating, signal on a 32 Hz video-time grid."""
    sub = f.name.split("_")[0]
    log = pd.read_csv(f, dtype={"engagement_report": str})
    log["engagement_report"] = pd.to_numeric(log.engagement_report, errors="coerce")  # X marks an outside interruption
    e = pd.read_csv(str(f).replace("engagement_log", "EEG"), usecols=["timestamp", "tp9", "tp10"])
    t, x = e.timestamp.to_numpy(float) / 1000, (e.tp9 - e.tp10).interpolate(limit_direction="both").to_numpy()
    rows = []
    for v, d in log[log.video_uid != "training"].groupby("video_uid"):
        play = d[d.is_paused == 0]
        for r in d[d.engagement_report.notna()].itertuples():
            grid = r.video_timestamp_sec - WIN + np.arange(WIN * OUT_FS) / OUT_FS
            p = play[(play.system_time_sec <= r.system_time_sec) & (play.video_timestamp_sec > grid[0] - 2)]
            if grid[0] < 0 or len(p) < 0.8 * WIN * 10:
                continue
            clock = np.interp(grid, p.video_timestamp_sec, p.system_time_sec / 1000)
            a, b = np.searchsorted(t, [clock[0] - PAD, clock[-1] + PAD])
            if b - a < 0.95 * (clock[-1] - clock[0] + 2 * PAD) * FS:
                continue
            n = np.arange(b - a)
            y = sosfiltfilt(butter(4, (1, 15), "band", fs=FS, output="sos"), x[a:b] - np.median(x[a:b]))
            w = np.interp(clock, np.polyval(np.polyfit(n, t[a:b], 1), n), y)
            w -= w.mean()
            if np.linalg.norm(w) > 0:
                rows.append({"sub": sub, "video": v, "t": r.video_timestamp_sec, "rating": r.engagement_report,
                             "w": w / np.linalg.norm(w)})
    return rows


def main():
    z = pd.DataFrame([r for f in sorted(DATA.glob("*_engagement_log.csv")) for r in windows(f)])
    # ratings fall within a second or two of the scheduled time; the reference uses each viewer's own window there
    z["probe"] = z.groupby("video").t.transform(lambda s: s.sort_values().diff().gt(10).cumsum().reindex(s.index))
    isc, null, k = [], [], []
    for r in z.itertuples():
        o = z[(z.video == r.video) & (z.probe == r.probe) & (z["sub"] != r.sub)]
        k.append(o["sub"].nunique())
        if k[-1] < 2:
            isc.append(np.nan), null.append(np.nan)
            continue
        # put the others' windows on this window's video time
        ref = np.mean([np.roll(w, round((t - r.t) * OUT_FS)) for w, t in zip(o.w, o.t)], 0)
        isc.append(np.corrcoef(r.w, ref)[0, 1])
        null.append(np.mean([np.corrcoef(np.roll(r.w, s * OUT_FS), ref)[0, 1] for s in range(8, WIN - 8)]))
    z["isc"], z["null"], z["n_ref"] = isc, null, k
    z = z.dropna(subset=["isc"])
    m = (z.isc - z.null).groupby(z["sub"]).mean()
    rho = z.groupby("sub").apply(lambda d: spearmanr(d.isc, d.rating).statistic if d.rating.nunique() > 1 and len(d) >= 5 else np.nan,
                                 include_groups=False).dropna()
    out = {"label": "EduGage: TP9-TP10 ISC and attention rating", "exploratory": True, "n_windows": len(z),
           "n": int(z["sub"].nunique()), "median_reference": float(z.n_ref.median()),
           "ratings": {str(a): int(b) for a, b in z.rating.value_counts().sort_index().items()},
           "isc_minus_shifted": {"mean": float(m.mean()), "ci95": boot(m), "p": float(wilcoxon(m).pvalue)},
           "rho_with_rating": {"mean": float(rho.mean()), "ci95": boot(rho), "p": float(wilcoxon(rho).pvalue), "n": len(rho)}}
    print(out, flush=True)
    rio.write_json(ROOT / "results" / "edugage.json", out)


if __name__ == "__main__":
    main()
