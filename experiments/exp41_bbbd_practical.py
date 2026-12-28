"""BBBD: what an earable ISC monitor needs in practice, and how it compares with a trained decoder.

    python experiments/exp41_bbbd_practical.py

All analyses use the local bipolar derivations of exp40. The primary derivation is
T7-TP7 with T8-TP8, and the cross-head T7-T8 is also reported.

A. New-student attention classification from ISC alone. File ISC is centred on the video
   mean of the training subjects, and a one-feature logistic threshold is fitted on those
   subjects. It is then applied to the held-out subject (leave-one-subject-out; Experiments
   2 and 3). The trained decoder is the project's gradient-boosted tree on 4 s log band
   power of the same derivations, under the same split, with pooled five-fold CV alongside.
B. Reference group size. ISC is recomputed against k randomly drawn co-viewers, with ten
   draws, for k in 1, 2, 5, 10 and 20.
C. Window length. ISC is computed in non-overlapping windows of 30, 60 and 120 s, and the
   attention classifier of A is evaluated window by window.
D. Repeated viewing. In Experiment 5 both viewings were attentive, so the change in ISC from
   the first to the second viewing estimates the repeat effect. That is the order confound
   in the attentive-versus-distracted contrast.
"""

import sys
from pathlib import Path

import mne
import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu, spearmanr, wilcoxon
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import LeaveOneGroupOut, StratifiedGroupKFold

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import evaluation as ev, features, results_io as rio  # noqa: E402
from exp39_bbbd_full import DATA, SR, EPOCH_S, TESTED, boot, eog_path, load, quiz  # noqa: E402

FS = 32
DERIV = {"primary_T7TP7_T8TP8": [("T7", "TP7"), ("T8", "TP8")], "crosshead_T7T8": [("T7", "T8")]}
PAIRS = [p for v in DERIV.values() for p in v]
COLS = {k: [PAIRS.index(p) for p in v] for k, v in DERIV.items()}
rng = np.random.default_rng(0)


def corr(a, b):
    a, b = a - a.mean(0), b - b.mean(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        return ((a * b).sum(0) / np.sqrt((a**2).sum(0) * (b**2).sum(0))).mean()


def isc_rows(signals, ci, k=None, win=None):
    """ISC per file, or per window, against all co-viewers or k random ones."""
    cells, rows = {}, []
    for key in signals:
        cells.setdefault((key[0], key[2], key[3]), []).append(key)
    for (e, ses, task), keys in cells.items():
        L = min(len(signals[q]) for q in keys)
        X = np.stack([signals[q][:L][:, ci] for q in keys])
        total = X.sum(0)
        for i, q in enumerate(keys):
            if k is None:
                ref = (total - X[i]) / (len(keys) - 1)
            else:
                others = [j for j in range(len(keys)) if j != i]
                ref = X[rng.choice(others, min(k, len(others)), replace=False)].mean(0)
            n = 1 if win is None else L // (win * FS)
            step = L if win is None else win * FS
            for w in range(n):
                s = slice(w * step, (w + 1) * step)
                rows.append({"experiment": e, "subject": f"e{e}-{q[1]}", "session": ses, "video": task,
                             "window": w, "isc": float(corr(X[i][s], ref[s]))})
    return pd.DataFrame(rows).dropna()


def isc_loso(df):
    """Attentive-versus-distracted from ISC, threshold fitted on other subjects only."""
    df = df[df.experiment.isin([2, 3])].copy()
    df["y"] = (df.session == "ses-02").astype(int)
    p = np.full(len(df), np.nan)
    for tr, te in LeaveOneGroupOut().split(df, groups=df.subject):
        a, b = df.iloc[tr], df.iloc[te]
        mu = a.groupby(["experiment", "video"]).isc.mean()
        xa = (a.isc - mu.loc[list(zip(a.experiment, a.video))].to_numpy()).to_numpy()[:, None]
        xb = (b.isc - mu.reindex(list(zip(b.experiment, b.video))).to_numpy()).to_numpy()[:, None]
        p[te] = LogisticRegression().fit(xa, a.y).predict(xb)
    df["hit"] = p == df.y
    ba = df.groupby(["subject", "y"]).hit.mean().groupby("subject").mean()
    return {"mean_ba": float(ba.mean()), "ci95": boot(ba), "n": int(len(ba))}


def memory_rho(df):
    t = pd.concat([df[(df.experiment == e) & (df.session == s)].merge(
        quiz(e).assign(subject=lambda q: f"e{e}-" + q.subject), on=["subject", "video"]) for e, s in TESTED.items()])
    cell = t.groupby(["experiment", "video"])
    t["isc_c"], t["acc_c"] = t.isc - cell.isc.transform("mean"), t.acc - cell.acc.transform("mean")
    s = t.groupby("subject")[["isc_c", "acc_c"]].mean()
    r = spearmanr(s.isc_c, s.acc_c)
    return {"rho_subject": float(r.statistic), "p": float(r.pvalue), "n": int(len(s))}


def decode(rows, cols):
    X = np.concatenate([r["X"][:, cols] for r in rows])
    y = np.concatenate([np.full(len(r["X"]), r["y"]) for r in rows])
    g = np.concatenate([np.full(len(r["X"]), r["subject"]) for r in rows])
    fid = np.concatenate([np.full(len(r["X"]), r["file"]) for r in rows])
    res = {}
    for arm, cv in (("pooled", StratifiedGroupKFold(5, shuffle=True, random_state=0).split(X, y, fid)),
                    ("loso", LeaveOneGroupOut().split(X, y, g))):
        p = np.full(len(y), np.nan)
        for tr, te in cv:
            p[te] = ev.gbt().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
        u = pd.DataFrame({"s": g, "f": fid, "y": y, "p": p}).groupby(["s", "f"]).mean().reset_index()
        u["hit"] = (u.p > 0.5) == u.y
        ba = u.groupby(["s", "y"]).hit.mean().groupby("s").mean()
        res[arm] = {"mean_ba": float(ba.mean()), "ci95": boot(ba), "n": int(len(ba)),
                    "per_subject": {str(k): float(v) for k, v in ba.items()}}
    return res


def main():
    signals, rows = {}, []
    for e in (2, 3, 4, 5):
        files = [f for f in sorted((DATA / f"experiment{e}").glob("sub-*/ses-*/eeg/*_eeg.bdf")) if eog_path(f).exists()]
        for f in files:
            sub, ses, task = f.stem.split("_")[:3]
            names, x = load(f)
            idx = {c: i for i, c in enumerate(names)}
            bip = np.column_stack([x[:, idx[a]] - x[:, idx[b]] for a, b in PAIRS])
            if e in (2, 3):
                n = len(bip) // (SR * EPOCH_S)
                ep = bip[: n * SR * EPOCH_S].reshape(n, SR * EPOCH_S, -1).astype(np.float32)
                rows.append({"subject": f"e{e}-{sub}", "y": int(ses == "ses-02"), "file": f"e{e}-{f.stem}",
                             "X": features.band_power(ep, SR)})
            signals[(e, sub, ses, task)] = mne.filter.resample(bip, down=SR // FS, axis=0).astype(np.float32)
        print(f"experiment {e}: {len(files)} files", flush=True)

    out = {"label": "BBBD practical analyses on bipolar ear-adjacent derivations"}
    for name, ci in COLS.items():
        r = {}
        full = isc_rows(signals, ci)
        r["isc_loso_attention"] = isc_loso(full)
        r["decoder_attention"] = decode(rows, np.concatenate([np.arange(c * 5, c * 5 + 5) for c in ci]))
        r["reference_size"] = {}
        for k in (1, 2, 5, 10, 20):
            draws = [isc_rows(signals, ci, k=k) for _ in range(10)]
            r["reference_size"][k] = {"isc_loso_ba": float(np.mean([isc_loso(d)["mean_ba"] for d in draws])),
                                      "memory_rho": float(np.mean([memory_rho(d)["rho_subject"] for d in draws]))}
        r["window"] = {}
        for w in (30, 60, 120):
            r["window"][w] = isc_loso(isc_rows(signals, ci, win=w))
        # repeat effect in Experiment 5, both viewings attentive, against the distraction
        # contrast of Experiments 2 and 3 measured on the same derivation
        e5 = full[full.experiment == 5].pivot_table(index="subject", columns="session", values="isc")
        rep = (e5["ses-01"] - e5["ses-02"]).dropna()
        e23 = full[full.experiment.isin([2, 3])].pivot_table(index="subject", columns="session", values="isc")
        dis = (e23["ses-01"] - e23["ses-02"]).dropna()
        r["repeat_viewing"] = {"first_minus_second_exp5": float(rep.mean()), "ci95": boot(rep), "n": int(len(rep)),
                               "wilcoxon_p": float(wilcoxon(rep).pvalue),
                               "attentive_minus_distracted_exp23": float(dis.mean()), "ci95_exp23": boot(dis),
                               "excess_p_mannwhitney": float(mannwhitneyu(dis, rep).pvalue)}
        out[name] = r
        print(name, r, flush=True)
    rio.write_json(ROOT / "results" / "bbbd_practical.json", out)


if __name__ == "__main__":
    main()
