"""EduGage with one constant delay per viewer, estimated on other videos.

    python experiments/exp58_edugage_delay.py

Section 6, item 4, of docs/bbbd_upgrade_plan.md. Whole-video TP9-TP10 signals on a common video-time
grid. For each held-out video, every viewer's delay (within 1 s) is found on their other videos by
aligning them in turn to the mean of the other viewers; the delays are then applied to the held-out
video, which played no part in choosing them.
"""

import sys

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.signal import butter, sosfiltfilt
from scipy.stats import spearmanr, wilcoxon

from exp56_edugage import DATA, FS, OUT_FS, ROOT, WIN
from exp39_bbbd_full import boot
from src import results_io as rio

MAXLAG, ROUNDS, CHUNK = OUT_FS, 5, 60


def load(f):
    """{video: signal on the 32 Hz video-time grid} and the ratings of one viewer."""
    sub = f.name.split("_")[0]
    log = pd.read_csv(f, dtype={"engagement_report": str})
    log["engagement_report"] = pd.to_numeric(log.engagement_report, errors="coerce")
    e = pd.read_csv(str(f).replace("engagement_log", "EEG"), usecols=["timestamp", "tp9", "tp10"])
    t = e.timestamp.to_numpy(float) / 1000
    x = (e.tp9 - e.tp10).interpolate(limit_direction="both").to_numpy()
    n, c = np.arange(len(t)), CHUNK * FS
    # local straight lines undo the bursts without assuming one clock rate for the whole session
    clock = np.concatenate([np.polyval(np.polyfit(n[a:a + c] - a, t[a:a + c], 1), n[a:a + c] - a) for a in range(0, len(t), c)
                            if len(n[a:a + c]) > 1])
    clock = np.maximum.accumulate(clock)
    y = sosfiltfilt(butter(4, (1, 15), "band", fs=FS, output="sos"), x[:len(clock)] - np.median(x))
    sig, rate = {}, []
    for v, d in log[log.video_uid != "training"].groupby("video_uid"):
        p = d[d.is_paused == 0].drop_duplicates("video_timestamp_sec").sort_values("video_timestamp_sec")
        grid = np.arange(0, p.video_timestamp_sec.max(), 1 / OUT_FS)
        w = np.interp(np.interp(grid, p.video_timestamp_sec, p.system_time_sec / 1000), clock, y)
        # clip artefacts at five robust standard deviations so that they do not set the delay
        s = 1.4826 * np.median(np.abs(w))
        if s > 0:
            sig[v] = np.clip(w / s, -5, 5)
        rate += [(sub, v, r.video_timestamp_sec, r.engagement_report) for r in d[d.engagement_report.notna()].itertuples()]
    return sub, sig, rate


def norm(x):
    x = x - x.mean(-1, keepdims=True)
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def delays(S, videos):
    """Delay in samples per viewer, by alternating alignment to the mean of the others."""
    subs = sorted({s for v in videos for s in S[v]})
    lag = dict.fromkeys(subs, 0)
    for _ in range(ROUNDS):
        for s in subs:
            c = np.zeros(2 * MAXLAG + 1)
            for v in videos:
                if s in S[v] and len(S[v]) > 2:
                    ref = np.mean([np.roll(x, -lag[o]) for o, x in S[v].items() if o != s], 0)
                    c += [np.roll(S[v][s], -k) @ ref / np.linalg.norm(ref) for k in range(-MAXLAG, MAXLAG + 1)]
            lag[s] = int(np.argmax(c)) - MAXLAG
    return lag


def held_out(S, v):
    lag = delays(S, [u for u in S if u != v])
    rows, al = [], {s: np.roll(x, -lag.get(s, 0)) for s, x in S[v].items()}
    raw = {}
    for s, x in al.items():
        ref = np.mean([o for k, o in al.items() if k != s], 0)
        f = np.fft.irfft(np.fft.rfft(x) * np.conj(np.fft.rfft(ref)), len(x)) / np.linalg.norm(ref)
        rows.append((s, v, f[0], f[10 * OUT_FS:-10 * OUT_FS].mean(), lag.get(s, 0)))
        raw[s] = (x, ref)
    return rows, raw


def main():
    data = Parallel(n_jobs=4)(delayed(load)(f) for f in sorted(DATA.glob("*_engagement_log.csv")))
    S, rate = {}, [r for d in data for r in d[2]]
    for v in sorted({v for _, sig, _ in data for v in sig}):
        have = {s: sig[v] for s, sig, _ in data if v in sig}
        L = min(map(len, have.values()))
        S[v] = {s: norm(x[:L]) for s, x in have.items()}
        print(v, len(have), "viewers", L / OUT_FS, "s", flush=True)
    res = Parallel(n_jobs=4)(delayed(held_out)(S, v) for v in S)
    z = pd.DataFrame([r for rows, _ in res for r in rows], columns=["sub", "video", "isc", "null", "lag"])
    d = (z.isc - z.null).groupby(z["sub"]).mean()
    raw = {v: x for v, (_, x) in zip(S, res)}
    w = []
    for s, v, t, r in rate:
        a = int((t - WIN) * OUT_FS)
        if v in raw and s in raw[v] and a >= 0 and a + WIN * OUT_FS <= len(raw[v][s][0]):
            x, ref = (k[a:a + WIN * OUT_FS] for k in raw[v][s])
            w.append((s, r, np.corrcoef(x, ref)[0, 1]))
    w = pd.DataFrame(w, columns=["sub", "rating", "isc"]).dropna()
    rho = pd.Series({s: spearmanr(g.isc, g.rating).statistic for s, g in w.groupby("sub") if len(g) >= 5 and g.rating.nunique() > 1})
    out = {"label": "EduGage with delays estimated on other videos", "n": int(len(d)),
           "isc_minus_shifted": {"mean": float(d.mean()), "ci95": boot(d), "p": float(wilcoxon(d).pvalue), "n_positive": int((d > 0).sum())},
           "delay_s": {"median_abs": float(z.lag.abs().median() / OUT_FS),
                       "sd_across_folds": float(z.groupby("sub").lag.std().median() / OUT_FS)},
           "rho_with_rating": {"mean": float(rho.mean()), "ci95": boot(rho), "p": float(wilcoxon(rho).pvalue), "n": int(len(rho))}}
    print(out, flush=True)
    rio.write_json(ROOT / "results" / "edugage_delay.json", out)


if __name__ == "__main__":
    main()
