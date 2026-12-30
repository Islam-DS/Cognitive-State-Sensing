"""Preprocessing sensitivity: notch filters, recordings without EOG files, a wider choice of signals, shared videos.

    python experiments/exp64_preprocessing.py signals
    python experiments/exp64_preprocessing.py main
    python experiments/exp64_preprocessing.py nested
    python experiments/exp64_preprocessing.py overlap

Section 11 of docs/bbbd_upgrade_plan.md, exploratory. `signals` filters the six ear-adjacent channels of every
EEG recording, also those without an EOG file, in each variant and stores them at 32 Hz.
"""

import sys
from itertools import combinations

import mne
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.signal import welch
from scipy.stats import mannwhitneyu, spearmanr, wilcoxon

from exp39_bbbd_full import DATA, EPOCH_S, SR, boot, eog_path
from exp41_bbbd_practical import decode
from exp43_bbbd_corrca import CACHE, build_cache
from exp45_bbbd_reference import paired, quiz_points
from exp47_bbbd_foldwise import ROOT, fold_hits, grams, subset, table
from exp57_followup import mean_ba, second_viewings, threshold_accuracy
from exp62_selection import SIGNALS
from exp63_nested_permutation import arrays, nested, permuted
from src import features
from src import results_io as rio

CHANNELS = ["FT7", "FT8", "T7", "T8", "TP7", "TP8"]
NOTCH = {"none": [], "n32": [32.0], "n16n32": [16.0, 32.0]}
PIPELINES = {"A": ("n16n32", "n16n32"), "B": ("none", "none"), "C": ("n32", "n32"), "D": ("none", "n16n32")}  # Experiments 2 and 3, 4 and 5
STORE, N_DRAWS, N_PERM = CACHE / "notch", 100, 2000
# experiment and video of the three videos of Experiment 5 in the other experiments, from the READMEs of the release
SHARED = {("task-stim01"): (2, "task-stim01"), ("task-stim02"): (2, "task-stim03"), ("task-stim03"): (3, "task-stim02")}
TWO = "two ears, T7-T8"


def prepare(f, e):
    """One file per recording: 32 Hz signals per variant, band power of T7-T8 at 128 Hz, raw spectrum."""
    out = STORE / f"e{e}_{f.stem}.npz"
    if out.exists():
        return
    raw = mne.io.read_raw_bdf(f, preload=True, verbose=False).pick(CHANNELS).reorder_channels(CHANNELS)
    pair = lambda x: x[:, 2] - x[:, 3]  # noqa: E731
    d = {"spectrum": welch(pair(raw.get_data().T * 1e6), SR, nperseg=4 * SR)[1]}
    raw.filter(1.0, 45.0, verbose=False)
    eog = None
    if eog_path(f).exists():
        eog = pd.read_csv(eog_path(f), sep="\t", header=None).to_numpy()
        n = min(raw.n_times, len(eog))
        eog = mne.filter.filter_data(eog[:n].T.astype(np.float64), SR, 1.0, 45.0, verbose=False).T
        eog = np.column_stack([eog, np.ones(n)])
    for name, lines in NOTCH.items():
        x = (raw.copy().notch_filter(lines, verbose=False) if lines else raw).get_data().T * 1e6
        d[f"{name}_raw"] = mne.filter.resample(x, down=SR // 32, axis=0).astype(np.float32)
        if eog is None:
            continue
        x = x[:n] - eog @ np.linalg.lstsq(eog, x[:n], rcond=None)[0]
        d[f"{name}_eog"] = mne.filter.resample(x, down=SR // 32, axis=0).astype(np.float32)
        k = n // (SR * EPOCH_S)
        d[f"{name}_power"] = features.band_power(pair(x)[: k * SR * EPOCH_S].reshape(k, -1, 1).astype(np.float32), SR)
    np.savez(out, **d)


def recordings():
    rows = []
    for e in (2, 3, 4, 5):
        for f in sorted((DATA / f"experiment{e}").glob("sub-*/ses-*/eeg/*_eeg.bdf")):
            sub, ses, task = f.stem.split("_")[:3]
            rows.append({"experiment": e, "subject": f"e{e}-{sub}", "session": ses, "video": task, "path": f"e{e}_{f.stem}.npz", "eog": eog_path(f).exists()})
    return pd.DataFrame(rows)


def signal_grams(index, pipeline, kind, signal):
    """Gram matrices of one derivation (pairs) or of single channels against the reference of the release."""
    def load(r):
        with np.load(STORE / r.path) as z:
            x = z[f"{PIPELINES[pipeline][r.experiment > 3]}_{kind}"]
        cols = [CHANNELS.index(c) for c in np.ravel(signal)]
        return x[:, cols[::2]] - x[:, cols[1::2]] if isinstance(signal[0], tuple) else x[:, cols]
    return grams(index, load)


def averaged(pool, g):
    """Per-participant balanced accuracy and per-recording hit rate over the draws of the omitted reference viewer."""
    h = pd.concat([x.reset_index(drop=True).assign(rec=range(len(x))) for x in pool(delayed(fold_hits)(g, rng=np.random.default_rng(s)) for s in range(N_DRAWS))])
    return h.groupby(["sub", "y"]).hit.mean().groupby("sub").mean(), h


def score(ba):
    return {"ba": float(ba.mean()), "ci95": boot(ba), "n": int(len(ba))}


def pipeline_results(pool, index, p):
    g = signal_grams(index, p, "eog", SIGNALS[TWO])
    t = table(g, "attentive")
    d, rep = paired(t, [2, 3]), paired(t, [5])
    level = t[t.experiment.isin([2, 3])].groupby(["session", "subject"]).isc.mean().groupby("session").mean()
    ba, h = averaged(pool, subset(g, [2, 3]))
    out = {"isc_attentive": float(level["ses-01"]), "isc_distracted": float(level["ses-02"]), "difference": float(d.mean()), "difference_ci95": boot(d),
           "difference_p": float(wilcoxon(d).pvalue), "repeat_drop": float(rep.mean()), "ratio": float(d.mean() / rep.mean()),
           "excess_p": float(mannwhitneyu(d, rep).pvalue), "accuracy": score(ba)}
    i23 = index[index.experiment < 4]
    out["accuracy_no_eog"] = score(averaged(pool, signal_grams(i23, p, "raw", SIGNALS[TWO]))[0])
    for name, s in (("one_ear", next(iter(SIGNALS))), ("two_ears", TWO)):
        q = quiz_points(table(g if s == TWO else signal_grams(index, p, "eog", SIGNALS[s]), "condition"))
        r = spearmanr(q.isc_c, q.acc_c)
        out[f"quiz_{name}"] = {"rho": float(r.statistic), "p": float(r.pvalue)}
    rows = [{"subject": r.subject, "y": int(r.session == "ses-02"), "file": r.path, "X": np.load(STORE / r.path)[f"{PIPELINES[p][0]}_power"]} for r in i23.itertuples()]
    trees = decode(rows, np.arange(5))["loso"]
    out["trees"] = {"ba": trees["mean_ba"], "ci95": trees["ci95"]}
    x = (ba - pd.Series(trees["per_subject"])).dropna()
    out["accuracy_minus_trees"] = {"mean": float(x.mean()), "ci95": boot(x), "p": float(wilcoxon(x).pvalue)}
    print(p, out, flush=True)
    return out, ba, h


def line_db(P, f, line):
    side = (np.abs(f - line) >= 1) & (np.abs(f - line) <= 2)
    with np.errstate(invalid="ignore", divide="ignore"):
        return 10 * np.log10(P[..., f == line][..., 0] / P[..., side].mean(-1))


def worst_channel(path, e, f):
    """Largest line among the 64 single channels of a recording, and whether the whole recording is flat."""
    x = mne.io.read_raw_bdf(DATA / f"experiment{e}" / path.split("_")[1] / path.split("_")[2] / "eeg" / f"{path[3:-4]}.bdf", preload=True, verbose=False).get_data() * 1e6
    if (x.std(1) < 1e-6).all():
        return np.nan, np.nan, True
    P = welch(x, SR, nperseg=4 * SR)[1]
    return *(float(np.nanmax(np.where(np.isfinite(d), d, np.nan))) for d in (line_db(P, f, k) for k in (16, 32))), False


def spectra(pool, index):
    """Power at 16 and 32 Hz over the mean of the 1 to 2 Hz on either side, in dB, per recording: T7-T8 and the worst of the 64 channels."""
    f = np.arange(0, SR / 2 + 0.25, 0.25)
    P = np.stack([np.load(STORE / p)["spectrum"] for p in index.path])
    rows = index[["experiment", "subject", "session", "video"]].copy()
    rows[["max16_db", "max32_db", "flat"]] = pool(delayed(worst_channel)(p, e, f) for p, e in zip(index.path, index.experiment))
    for line in (16, 32):
        rows[f"line{line}_db"] = line_db(P, f, line)
    pd.concat([pd.DataFrame({"experiment": e, "hz": f, **{f"q{q}": np.percentile(10 * np.log10(P[index.experiment == e] + 1e-12), q, axis=0) for q in (10, 50, 90)}})
               for e in (2, 3, 4, 5)]).to_csv(ROOT / "results" / "bbbd_spectra.csv", index=False)
    names = {f"{a}{k}": f"{b}{k}_db" for k in (16, 32) for a, b in (("two_ear_", "line"), ("worst_channel_", "max"))}
    return {str(e): {"flat_recordings": [" ".join(r) for r in d[d.flat.astype(bool)][["subject", "session", "video"]].to_numpy()],
                     **{n: {"median": float(d[c].median()), "p95": float(d[c].quantile(.95)), "share_above_3db": float((d[c] > 3).mean())} for n, c in names.items()}}
            for e, d in rows.groupby("experiment")}


def eeg_only(pool, index, with_eog):
    i23 = index[index.experiment < 4]
    same, _ = averaged(pool, signal_grams(i23[i23.eog], "A", "raw", SIGNALS[TWO]))
    every, h = averaged(pool, signal_grams(i23, "A", "raw", SIGNALS[TWO]))
    x, new = with_eog - same, sorted(set(every.index) - set(same.index))
    stats = []
    for r in i23.itertuples():
        y = np.load(STORE / r.path)["n16n32_raw"]
        stats.append((len(y) / 32, 1.4826 * np.median(np.abs((y[:, 2] - y[:, 3]) - np.median(y[:, 2] - y[:, 3])))))
    i23 = i23.assign(seconds=[s[0] for s in stats], amplitude=[s[1] for s in stats])
    i2 = i23[i23.experiment == 2]
    short = i2.seconds / i2.groupby("video").seconds.transform("median")
    return {"with_eog": {**score(with_eog), "recordings": int(i23.eog.sum())}, "same_recordings": {**score(same), "recordings": int(i23.eog.sum())},
            "all_recordings": {**score(every), "recordings": len(i23)}, "with_minus_without": {"mean": float(x.mean()), "ci95": boot(x), "p": float(wilcoxon(x).pvalue)},
            "participants_without_any_eog": {s: float(every[s]) for s in new}, "participants_with_eog_in_all_recordings": score(every.drop(new)),
            "robust_sd_uv": {k: [float(v) for v in d.amplitude.quantile([0, .5, 1])] for k, d in i2.groupby(i2.eog.map({True: "eog", False: "no_eog"}))},
            "length_over_median": {k: [float(d.min()), float(d.max())] for k, d in short.groupby(i2.eog.map({True: "eog", False: "no_eog"}))}}


def shared_videos(pool, index):
    g = signal_grams(index, "A", "eog", SIGNALS[TWO])
    g = {k: d for k, d in g.items() if k[0] == 5 or k in SHARED.values()}
    t = table(g, "attentive")
    d, rep = paired(t, [2, 3]), paired(t, [5])
    out = {"drop_distraction": float(d.mean()), "drop_distraction_ci95": boot(d), "drop_repeat": float(rep.mean()), "drop_repeat_ci95": boot(rep), "n": [len(d), len(rep)],
           "ratio": float(d.mean() / rep.mean()), "p": float(mannwhitneyu(d, rep).pvalue), "per_video": {}}
    for v, (e, w) in SHARED.items():
        a, b = paired(t[(t.experiment == e) & (t.video == w)], [e]), paired(t[(t.experiment == 5) & (t.video == v)], [5])
        out["per_video"][v] = {"distraction": float(a.mean()), "second_attentive": float(b.mean()), "n": [len(a), len(b)]}
    # the experiments saw the three videos in different proportions, so each video also gets equal weight;
    # participants are resampled with all their videos
    w = t.assign(video=[f"{e}-{v}" for e, v in zip(t.experiment, t.video)]).pivot_table(index=["experiment", "subject", "video"], columns="session", values="isc")
    w = (w["ses-01"] - w["ses-02"]).unstack()
    falls, rng = {e: x.dropna(axis=1, how="all") for e, x in w.groupby(level=0)}, np.random.default_rng(1)
    excess = lambda pick: float(np.mean([pick[e][f"{e}-{v}"].mean() - pick[5][f"5-{u}"].mean() for u, (e, v) in SHARED.items()]))  # noqa: E731
    bs = [excess({e: x.iloc[rng.integers(0, len(x), len(x))] for e, x in falls.items()}) for _ in range(5000)]
    out["excess_equal_video_weight"] = {"mean": excess(falls), "ci95": [float(q) for q in np.percentile(bs, [2.5, 97.5])]}
    rng = np.random.default_rng(0)
    label = second_viewings(g, None, rng).groupby("sub").y.first()
    folds = {s: second_viewings(g, s, rng) for s in label.index}
    hit, _ = threshold_accuracy(folds, label)
    perm = lambda s: (lambda lab: mean_ba(threshold_accuracy(folds, lab)[0], lab))(pd.Series(np.random.default_rng(s).permutation(label), label.index))  # noqa: E731
    null = np.array(pool(delayed(perm)(s) for s in range(1000)))
    a, b = (hit[label[hit.index] == k].to_numpy() for k in (0, 1))
    bs = [(rng.choice(a, len(a)).mean() + rng.choice(b, len(b)).mean()) / 2 for _ in range(5000)]
    obs = mean_ba(hit, label)
    return out | {"order_matched": {"ba": obs, "ci95": [float(q) for q in np.percentile(bs, [2.5, 97.5])], "p_permutation": float((1 + (null >= obs).sum()) / 1001), "n_attentive": len(a), "n_distracted": len(b)}}


def main(pool):
    index = recordings()
    used = index[index.eog].reset_index(drop=True)
    old, names = build_cache()
    # the stored signals of pipeline A must be those of the paper
    for r in old.sample(40, random_state=0).itertuples():
        x, y = np.load(CACHE / r.path, mmap_mode="r"), np.load(STORE / r.path.replace(".npy", ".npz"))["n16n32_eog"]
        assert np.abs((x[:, names.index("T7")] - x[:, names.index("T8")]) - (y[:, 2] - y[:, 3])).max() < 1e-2
    flow = index.groupby("experiment").agg(recordings=("eog", "size"), with_eog=("eog", "sum"), participants=("subject", "nunique"))
    flow["participants_kept"] = used.groupby("experiment").subject.nunique()
    out = {"label": "exp64 preprocessing sensitivity", "flow": flow.to_dict("index"), "spectra": spectra(pool, index), "pipelines": {}}
    print(out, flush=True)
    for p in PIPELINES:
        out["pipelines"][p], ba, h = pipeline_results(pool, used, p)
        if p == "A":
            n = h.groupby("y").rec.nunique()
            out["raw_error"] = {"accuracy": float(h.hit.mean()), "n_recordings": int(n.sum()), "attentive": int(n[0]), "distracted": int(n[1]),
                                "attentive_correct": float(h.hit[h.y == 0].mean()), "distracted_correct": float(h.hit[h.y == 1].mean())}
            out["eeg_only"] = eeg_only(pool, index, ba)
            out["shared_videos"] = shared_videos(pool, used)
            print(out["raw_error"], out["eeg_only"], out["shared_videos"], flush=True)
    rio.write_json(ROOT / "results" / "bbbd_preprocessing.json", out)


def nested_runs(pool):
    """The nested choice with its permutation test, as exp63, for each variant."""
    index = recordings()
    i23 = index[index.experiment < 4]
    wide = SIGNALS | {"T7 and T8, release reference": ["T7", "T8"], "six channels, release reference": CHANNELS}
    out = {"label": "exp64 nested choice of signal under other preprocessing", "n_perm": N_PERM}
    for name, d, p, kind, signals in (("A", i23[i23.eog], "A", "eog", SIGNALS), ("B and D", i23[i23.eog], "B", "eog", SIGNALS), ("C", i23[i23.eog], "C", "eog", SIGNALS),
                                      ("EEG only, all recordings", i23, "A", "raw", SIGNALS), ("five candidates", i23[i23.eog], "A", "eog", wide)):
        ids, part, y, Gs = arrays({s: signal_grams(d, p, kind, c) for s, c in signals.items()})
        ba, choice, _ = nested(Gs, part, y, np.ones(len(ids)))
        out[name] = {"ba": float(ba.mean()), "ci95": boot(ba), "n": len(ids), "chosen": {s: int((choice == k).sum()) for k, s in enumerate(signals)}}
        print(name, out[name], flush=True)
        if name != "A":
            null = np.array([r[0] for q in pool(delayed(permuted)(Gs, part, y, len(ids), range(s, s + 25)) for s in range(1, N_PERM + 1, 25)) for r in q])
            out[name] |= {"p_permutation": float((1 + (null >= ba.mean() - 1e-12).sum()) / (N_PERM + 1)), "null_95": float(np.percentile(null, 95))}
            print(name, out[name], flush=True)
        rio.write_json(ROOT / "results" / "bbbd_preprocessing_nested.json", out)


def overlap(_):
    """Could someone have taken part in two experiments? Pairs across experiments compared on demographics and the ASRS answers."""
    asrs, T = [f"q{i}" for i in range(1, 19)], {}
    for e in (2, 3, 4, 5):
        d = DATA / f"experiment{e}"
        T[e] = pd.read_csv(d / "participants.tsv", sep="\t").merge(pd.read_csv(d / "phenotype" / "asrs_questionnaire.tsv", sep="\t"), on="participant_id", how="left")
        T[e]["field"] = T[e].Occupation_field.fillna("").str.lower().str.strip()
    out = {"label": "exp64 possible overlap of participants between experiments", "identical_answers_of": len(asrs)}
    for a, b in combinations(T, 2):
        m = T[a].merge(T[b], how="cross", suffixes=("_a", "_b"))
        same = sum((m[f"{q}_a"] == m[f"{q}_b"]).astype(int) for q in asrs)
        person = (m.Sex_a == m.Sex_b) & ((m.Age_a - m.Age_b).abs() <= 1)
        out[f"{a}-{b}"] = {"pairs": len(m), "same_sex_and_age": int(person.sum()), "also_same_field": int((person & (m.field_a == m.field_b) & (m.field_a != "")).sum()),
                           "most_identical_answers_same_sex_and_age": int(same[person].max()), "all_match": int((person & (m.field_a == m.field_b) & (same == len(asrs))).sum())}
    print(out)
    rio.write_json(ROOT / "results" / "bbbd_overlap.json", out)


if __name__ == "__main__":
    with Parallel(n_jobs=9 if sys.argv[1] == "nested" else 4) as workers:
        if sys.argv[1] == "signals":
            STORE.mkdir(exist_ok=True)
            workers(delayed(prepare)(f, e) for e in (2, 3, 4, 5) for f in sorted((DATA / f"experiment{e}").glob("sub-*/ses-*/eeg/*_eeg.bdf")))
        else:
            {"main": main, "nested": nested_runs, "overlap": overlap}[sys.argv[1]](workers)
