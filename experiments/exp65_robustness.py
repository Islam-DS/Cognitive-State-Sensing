"""Complete choice of signals for the fall of ISC, participants in two experiments, muscle activity, bands, influence.

    python experiments/exp65_robustness.py

Section 12 of docs/bbbd_upgrade_plan.md, exploratory. Uses the signals stored by exp64 and the raw recordings of
Experiments 2 and 3.
"""

import mne
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.signal import welch
from scipy.stats import mannwhitneyu, rankdata, spearmanr, wilcoxon
from sklearn.linear_model import LogisticRegression

from exp39_bbbd_full import DATA, SR, boot
from exp43_bbbd_corrca import CACHE, build_cache
from exp45_bbbd_reference import paired
from exp47_bbbd_foldwise import ROOT, fold_hits, grams, table
from exp62_selection import SIGNALS, excess
from exp63_nested_permutation import arrays, nested
from exp64_preprocessing import CHANNELS, STORE, TWO, recordings, score, signal_grams
from src import results_io as rio

N_DRAWS, N_PERM, NO_PENALTY = 100, 10000, 1e6
BANDS = {"1-4 Hz": (1, 4), "4-8 Hz": (4, 8), "8-13 Hz": (8, 13)}
SINGLE = {"T7 and T8 averaged": ["T7", "T8"], "six channels averaged": CHANNELS}
ASRS = [f"q{i}" for i in range(1, 19)]


def averaged(pool, g, **kw):
    """As in exp64, for participants with recordings of both conditions; also the hit rates per participant, video and condition."""
    h = pd.concat(pool(delayed(fold_hits)(g, rng=np.random.default_rng(s), **kw) for s in range(N_DRAWS)))
    cell = h.groupby(["sub", "video", "y"]).hit.mean()
    c = h.groupby(["sub", "y"]).hit.mean().unstack()
    return c.dropna().mean(axis=1), cell


def complete_selection(index):
    """Largest standardised difference between the two falls of ISC over every ear signal that was ever computed."""
    old, _ = build_cache()
    falls = {s: table(signal_grams(index, "A", "eog", c), "attentive") for s, c in (SIGNALS | SINGLE).items()}
    falls["64 channels averaged"] = table(grams(old[old.experiment.isin([2, 3, 5])], lambda r: np.load(CACHE / r.path, mmap_mode="r")), "attentive")
    drop = pd.DataFrame({s: pd.concat([paired(t, [2, 3]), paired(t, [5])]) for s, t in falls.items()})
    dis = ~drop.index.str.startswith("e5")
    ranks, rng = rankdata(drop.to_numpy(), axis=0), np.random.default_rng(0)
    obs = excess(ranks, dis)
    null = np.abs([excess(ranks, rng.permutation(dis)) for _ in range(N_PERM)])
    p = {k: float((1 + (null[:, :k].max(1) >= np.abs(obs[:k]).max() - 1e-12).sum()) / (N_PERM + 1)) for k in (3, 5, 6)}
    return {"signals": {s: {"drop_distraction": float(drop.loc[dis, s].mean()), "drop_repetition": float(drop.loc[~dis, s].mean()), "z": float(z),
                            "p_raw": float(mannwhitneyu(drop.loc[dis, s], drop.loc[~dis, s]).pvalue)} for s, z in zip(drop, obs)},
            "p_adjusted_three": p[3], "p_adjusted_five": p[5], "p_adjusted_six": p[6], "n_perm": N_PERM}


def pairs_across():
    """Every pair of Experiments 2 and 3 with the same sex and an age within one year."""
    T = {}
    for e in (2, 3):
        d = DATA / f"experiment{e}"
        T[e] = pd.read_csv(d / "participants.tsv", sep="\t").merge(pd.read_csv(d / "phenotype" / "asrs_questionnaire.tsv", sep="\t"), on="participant_id", how="left")
        T[e]["id"], T[e]["field"] = f"e{e}-" + T[e].participant_id, T[e].Occupation_field.fillna("").str.lower().str.strip()
    m = T[2].merge(T[3], how="cross", suffixes=("_a", "_b"))
    m = m[(m.Sex_a == m.Sex_b) & ((m.Age_a - m.Age_b).abs() <= 1)]
    m["identical"] = sum((m[f"{q}_a"] == m[f"{q}_b"]).astype(int) for q in ASRS)
    m["missing"] = sum((m[f"{q}_a"].isna() | m[f"{q}_b"].isna()).astype(int) for q in ASRS)
    m["field"] = np.where((m.field_a == "") | (m.field_b == ""), "not given", np.where(m.field_a == m.field_b, "yes", "no"))
    m["age_difference"] = (m.Age_a - m.Age_b).abs()
    return m.sort_values(["identical", "field"], ascending=[False, False])[["id_a", "id_b", "age_difference", "field", "identical", "missing"]]


def two_experiments(pool, index, g, main):
    m = pairs_across()
    drop = {}
    for a, b in zip(m.id_a, m.id_b):
        drop.setdefault(a, []).append(b)
        drop.setdefault(b, []).append(a)
    own, _ = averaged(pool, g, within=True)
    removed, _ = averaged(pool, g, drop=drop)
    free = {k: score(averaged(pool, g, C=NO_PENALTY, **kw)[0]) for k, kw in (("all", {}), ("own_experiment_only", {"within": True}), ("matched_participants_removed", {"drop": drop}))}
    ba, two = [], 0
    for e in (2, 3):
        ids, part, y, Gs = arrays({s: signal_grams(index[index.experiment == e], "A", "eog", c) for s, c in SIGNALS.items()})
        a, choice, _ = nested(Gs, part, y, np.ones(len(ids)))
        ba.append(pd.Series(a, ids))
        two += int((choice == list(SIGNALS).index(TWO)).sum())
    ba = pd.concat(ba)
    return {"without_penalty": free, "pairs": len(m), "strongest": m.head(10).to_dict("records"), "own_experiment_only": score(own),
            "own_experiment_by_experiment": {e: score(own[own.index.str.startswith(f"e{e}")]) for e in "23"},
            "paired_change": {"mean": float((own - main).mean()), "ci95": boot(own - main)},
            "nested_own_experiment": {**score(ba), "chosen_two_ears": two},
            "matched_participants_removed": {**score(removed), "median_removed": float(np.median([len(drop.get(s, [])) for s in main.index])), "max_removed": max(map(len, drop.values()))}}


def noise(r):
    """Robust standard deviation (1 to 45 Hz) of T7-T8, T7 and T8, and 30 to 45 Hz power of T7-T8, from the raw recording."""
    s, ses, task = r.path[3:-4].split("_")[:3]
    f = DATA / f"experiment{r.experiment}" / s / ses / "eeg" / f"{r.path[3:-4]}.bdf"
    x = mne.io.read_raw_bdf(f, preload=True, verbose=False).pick(["T7", "T8"]).reorder_channels(["T7", "T8"])
    x = x.filter(1.0, 45.0, verbose=False).get_data() * 1e6
    x = np.vstack([x[0] - x[1], x])
    sd = 1.4826 * np.median(np.abs(x - np.median(x, axis=1, keepdims=True)), axis=1)
    with np.load(STORE / r.path) as z:
        P, hz = z["spectrum"], np.arange(0, SR / 2 + 0.25, 0.25)
    return {"amplitude": sd[0], "amplitude_t7": sd[1], "amplitude_t8": sd[2], "high": P[(hz >= 30) & (hz <= 45)].sum() * 0.25}


def alone(d, x):
    """Balanced accuracy per participant when one measure replaces ISC, centred per video, participant left out."""
    out = {}
    for s in d.subject.unique():
        tr, te = d[d.subject != s], d[d.subject == s]
        mu = tr.groupby(["experiment", "video"])[x].mean()
        c = lambda q: (q[x] - mu.loc[list(zip(q.experiment, q.video))].to_numpy()).to_numpy()[:, None]  # noqa: E731
        hit = LogisticRegression().fit(c(tr), tr.y).predict(c(te)) == te.y.to_numpy()
        out[s] = pd.Series(hit).groupby(te.y.to_numpy()).mean().mean()
    return pd.Series(out)


def muscle(pool, index, g):
    d = index.reset_index(drop=True)
    d = d.join(pd.DataFrame(pool(delayed(noise)(r) for r in d.itertuples()))).assign(y=lambda q: (q.session == "ses-02").astype(int))
    measures = ["amplitude", "amplitude_t7", "amplitude_t8", "high"]
    raw = d.groupby("y")[measures].quantile([.05, .5, .95])
    d[measures] = np.log(d[measures])
    fall = paired(table(g, "attentive"), [2, 3])
    out = {"measures": {}, "excluded": {}}
    for m in measures:
        w = d.pivot_table(index=["subject", "video"], columns="y", values=m).dropna()
        x = (w[1] - w[0]).groupby("subject").mean()
        rho = spearmanr(x, fall.loc[x.index])
        a = alone(d, m)
        out["measures"][m] = {"attentive_p5_p50_p95": raw[m][0].tolist(), "distracted_p5_p50_p95": raw[m][1].tolist(), "ratio": float(np.exp(x.mean())),
                              "ratio_ci95": [float(np.exp(v)) for v in boot(x)], "p": float(wilcoxon(x).pvalue), "accuracy_alone": score(a),
                              "rho_with_fall": float(rho.statistic), "rho_p": float(rho.pvalue)}
    by = d.groupby("experiment")
    centre = by[["amplitude", "high"]].transform("median")
    z = (d[["amplitude", "high"]] - centre) / (1.4826 * (d[["amplitude", "high"]] - centre).abs().groupby(d.experiment).transform("median"))
    rules = {"three_robust_sd": (z > 3).any(axis=1), "highest_tenth": (by[["amplitude", "high"]].rank(pct=True) > .9).any(axis=1)}
    for name, bad in rules.items():
        keep = signal_grams(d[~bad], "A", "eog", SIGNALS[TWO])
        ba, _ = averaged(pool, keep)
        f = paired(table(keep, "attentive"), [2, 3])
        out["excluded"][name] = {"recordings_out": int(bad.sum()), "attentive_out": int((bad & (d.y == 0)).sum()), "distracted_out": int((bad & (d.y == 1)).sum()),
                                 "accuracy": score(ba), "fall": float(f.mean()), "fall_ci95": boot(f)}
    return out


def band_grams(index, lo, hi):
    def load(r):
        with np.load(STORE / r.path) as z:
            x = z["n16n32_eog"]
        return mne.filter.filter_data((x[:, 2] - x[:, 3]).astype(np.float64), 32, lo, hi, verbose=False)[:, None]
    return grams(index, load)


def influence(ba, cell):
    n = len(ba)
    one = (ba.sum() - ba) / (n - 1)
    videos = cell.index.get_level_values("video")
    without = {v: float(cell[videos != v].groupby(["sub", "y"]).mean().groupby("sub").mean().mean()) for v in videos.unique()}
    single = cell.groupby(["video", "y"]).mean().groupby("video").mean()
    return {"participant_left_out": [float(one.min()), float(one.max())], "video_left_out": [min(without.values()), max(without.values())],
            "per_video": single.to_dict(), "without_best_five": float(ba.sort_values().iloc[:-5].mean()), "share_above_half": float((ba > .5).mean()), "share_below_half": float((ba < .5).mean())}


if __name__ == "__main__":
    index = recordings()
    used = index[index.eog & (index.experiment != 4)].reset_index(drop=True)
    i23 = used[used.experiment < 4]
    out = {"label": "exp65 robustness", "n_draws": N_DRAWS, "selection": complete_selection(used)}
    print(out, flush=True)
    with Parallel(n_jobs=8) as pool:
        g = signal_grams(i23, "A", "eog", SIGNALS[TWO])
        ba, cell = averaged(pool, g)
        out["main"], out["influence"] = score(ba), influence(ba, cell)
        print(out["main"], out["influence"], flush=True)
        out["two_experiments"] = two_experiments(pool, i23, g, ba)
        print(out["two_experiments"], flush=True)
        out["muscle"] = muscle(pool, i23, g)
        print(out["muscle"], flush=True)
        out["bands"] = {}
        for name, (lo, hi) in BANDS.items():
            b = band_grams(i23, lo, hi)
            f = paired(table(b, "attentive"), [2, 3])
            out["bands"][name] = {"accuracy": score(averaged(pool, b)[0]), "accuracy_without_penalty": score(averaged(pool, b, C=NO_PENALTY)[0]), "fall": float(f.mean()), "fall_ci95": boot(f), "share_positive": float((f > 0).mean())}
        print(out["bands"], flush=True)
    rio.write_json(ROOT / "results" / "bbbd_robustness.json", out)
