"""BBBD: 64-channel correlated component analysis as the full-cap benchmark, and ISC over time.

    python experiments/exp43_bbbd_corrca.py

The ear-level results are compared with the method of the prior work on this dataset
(Madsen and Parra 2025): correlated component analysis (CorrCA) over all 64 channels, ISC
summed over the first three components. Here the projection is fitted without the student it
is applied to (leave-one-student-out within each experiment), so the benchmark is evaluated
the same way as the ear-level ISC. Rw is shrunk towards its mean eigenvalue with a fixed
gamma of 0.5, set before running and not tuned.

Everything is computed from covariance matrices, so no fold ever holds the raw signals:
for each video cell, C_ii and C_iS (S the sum over students) per recording and C_SS.

Also written: two-ear (T7-T8) ISC in 30 s windows stepped by 5 s for every video of
Experiments 2 and 3, attentive and distracted, for the time-course figure; and 4 s epochs of
the bipolar derivations at 128 Hz for the EEGNet comparison (exp44).
"""

import sys
from pathlib import Path

import mne
import numpy as np
import pandas as pd
from scipy.linalg import eigh
from scipy.stats import spearmanr, wilcoxon
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import DATA, SR, EPOCH_S, TESTED, boot, eog_path, load, quiz  # noqa: E402

FS, GAMMA, K = 32, 0.5, 3
CACHE = DATA / "cache"
PAIRS = [("T7", "T8"), ("T7", "TP7"), ("T8", "TP8")]
WIN, STEP = 30 * FS, 5 * FS


def build_cache():
    """64-channel average-referenced signals at 32 Hz, one file per recording, and bipolar epochs at 128 Hz."""
    CACHE.mkdir(exist_ok=True)
    index, epochs = [], []
    for e in (2, 3, 4, 5):
        for f in sorted((DATA / f"experiment{e}").glob("sub-*/ses-*/eeg/*_eeg.bdf")):
            if not eog_path(f).exists():
                continue
            sub, ses, task = f.stem.split("_")[:3]
            out = CACHE / f"e{e}_{f.stem}.npy"
            index.append({"experiment": e, "subject": f"e{e}-{sub}", "session": ses, "video": task, "path": out.name})
            if out.exists() and (e not in (2, 3) or (CACHE / "epochs.npz").exists()):
                continue
            names, x = load(f)
            idx = {c: i for i, c in enumerate(names)}
            if e in (2, 3):
                bip = np.column_stack([x[:, idx[a]] - x[:, idx[b]] for a, b in PAIRS])
                n = len(bip) // (SR * EPOCH_S)
                ep = bip[: n * SR * EPOCH_S].reshape(n, SR * EPOCH_S, -1).transpose(0, 2, 1).astype(np.float32)
                epochs.append((f"e{e}-{sub}", int(ses == "ses-02"), f"e{e}-{f.stem}", ep))
            x = x - x.mean(1, keepdims=True)
            np.save(out, mne.filter.resample(x, down=SR // FS, axis=0).astype(np.float32))
        print(f"experiment {e} cached", flush=True)
    if epochs:
        np.savez(CACHE / "epochs.npz", X=np.concatenate([q[3] for q in epochs]),
                 subject=np.concatenate([np.full(len(q[3]), q[0]) for q in epochs]),
                 y=np.concatenate([np.full(len(q[3]), q[1]) for q in epochs]),
                 recording=np.concatenate([np.full(len(q[3]), q[2]) for q in epochs]), channels=["-".join(p) for p in PAIRS])
    names = load(next((DATA / "experiment2").glob("sub-*/ses-*/eeg/*_eeg.bdf")))[0]
    return pd.DataFrame(index), names


def cell_covariances(index):
    """Per recording C_ii and C_iS, per cell C_SS and the between-student sum B = C_SS - sum C_ii."""
    cov, cells = {}, {}
    for (e, ses, task), d in index.groupby(["experiment", "session", "video"]):
        X = [np.load(CACHE / p, mmap_mode="r") for p in d.path]
        L = min(len(x) for x in X)
        X = np.stack([np.asarray(x[:L], dtype=np.float64) for x in X])
        X -= X.mean(1, keepdims=True)
        S = X.sum(0)
        Css = S.T @ S
        Cii = np.einsum("nti,ntj->nij", X, X)
        CiS = np.einsum("nti,tj->nij", X, S)
        cells[(e, ses, task)] = {"Css": Css, "B": Css - Cii.sum(0), "subjects": list(d.subject)}
        for k, s in enumerate(d.subject):
            cov[(e, s, ses, task)] = (Cii[k], CiS[k])
    return cov, cells


def corrca_isc(W, Cii, CiS, Css):
    """ISC of one recording with its leave-one-out reference, summed over components."""
    Cim = CiS - Cii
    Cmm = Css - CiS - CiS.T + Cii
    num = np.einsum("dk,de,ek->k", W, Cim, W)
    den = np.sqrt(np.einsum("dk,de,ek->k", W, Cii, W) * np.einsum("dk,de,ek->k", W, Cmm, W))
    return float((num / den).sum())


def fold_filters(index, cov, cells):
    """CorrCA filters for each experiment and held-out student, fitted on the other students only."""
    for e, de in index.groupby("experiment"):
        ecells = {k: v for k, v in cells.items() if k[0] == e}
        Rw_all = sum(cov[(e, s, k[1], k[2])][0] for k, v in ecells.items() for s in v["subjects"])
        Rb_all = sum(v["B"] for v in ecells.values())
        for j in sorted(de.subject.unique()):
            Rw, Rb = Rw_all.copy(), Rb_all.copy()
            for k, v in ecells.items():
                if j in v["subjects"]:
                    Cjj, CjS = cov[(e, j, k[1], k[2])]
                    Rw -= Cjj
                    Rb -= CjS + CjS.T - 2 * Cjj
            D = len(Rw)
            Rw = (1 - GAMMA) * Rw + GAMMA * np.trace(Rw) / D * np.eye(D)
            vals, vecs = eigh((Rb + Rb.T) / 2, Rw)
            yield e, j, vecs[:, np.argsort(vals)[::-1][:K]]


def loso_corrca(index, cov, cells):
    """ISC of every recording under the projection fitted without each held-out student."""
    rows = []
    for e, j, W in fold_filters(index, cov, cells):
        for r in index[index.experiment == e].itertuples():
            Cii, CiS = cov[(e, r.subject, r.session, r.video)]
            rows.append({"fold": j, "experiment": e, "subject": r.subject, "session": r.session,
                         "video": r.video, "isc": corrca_isc(W, Cii, CiS, cells[(e, r.session, r.video)]["Css"])})
    return pd.DataFrame(rows)


def evaluate(folds):
    own = folds[folds.fold == folds.subject].drop(columns="fold")
    t = pd.concat([own[(own.experiment == e) & (own.session == s)].merge(
        quiz(e).assign(subject=lambda q: f"e{e}-" + q.subject), on=["subject", "video"]) for e, s in TESTED.items()])
    cell = t.groupby(["experiment", "video"])
    t["isc_c"], t["acc_c"] = t.isc - cell.isc.transform("mean"), t.acc - cell.acc.transform("mean")
    s = t.groupby(["experiment", "subject"])[["isc_c", "acc_c"]].mean()
    r = spearmanr(s.isc_c, s.acc_c)
    memory = {"rho_subject": float(r.statistic), "p_subject": float(r.pvalue), "n_subjects": int(len(s)),
              "per_experiment": {str(e): float(spearmanr(g.isc_c, g.acc_c).statistic) for e, g in s.groupby(level=0)}}

    att = own[own.experiment.isin([2, 3])]
    w = att.pivot_table(index="subject", columns="session", values="isc")
    d = (w["ses-01"] - w["ses-02"]).dropna()
    diff = {"attentive_minus_distracted": float(d.mean()), "ci95": boot(d), "wilcoxon_p": float(wilcoxon(d).pvalue),
            "n": int(len(d)), "share_positive": float((d > 0).mean())}

    # each held-out student is classified with the projection and threshold fitted without them
    ba = {}
    for j, f in folds[folds.experiment.isin([2, 3])].groupby("fold"):
        f = f.assign(y=(f.session == "ses-02").astype(int))
        tr, te = f[f.subject != j], f[f.subject == j]
        mu = tr.groupby(["experiment", "video"]).isc.mean()
        xa = (tr.isc - mu.loc[list(zip(tr.experiment, tr.video))].to_numpy()).to_numpy()[:, None]
        xb = (te.isc - mu.reindex(list(zip(te.experiment, te.video))).to_numpy()).to_numpy()[:, None]
        hit = LogisticRegression().fit(xa, tr.y).predict(xb) == te.y.to_numpy()
        ba[j] = pd.Series(hit).groupby(te.y.to_numpy()).mean().mean()
    ba = pd.Series(ba)
    return {"memory": memory, "attention_isc": diff,
            "isc_loso_attention": {"mean_ba": float(ba.mean()), "ci95": boot(ba), "n": int(len(ba))}}


def time_course(index, names):
    ci = (names.index("T7"), names.index("T8"))
    rows = []
    for (e, ses, task), d in index[index.experiment.isin([2, 3])].groupby(["experiment", "session", "video"]):
        X = [np.load(CACHE / p, mmap_mode="r") for p in d.path]
        L = min(len(x) for x in X)
        X = np.stack([np.asarray(x[:L, ci[0]] - x[:L, ci[1]], dtype=np.float64) for x in X])
        ref = (X.sum(0) - X) / (len(X) - 1)
        for w in range(0, L - WIN + 1, STEP):
            a, b = X[:, w:w + WIN], ref[:, w:w + WIN]
            a, b = a - a.mean(1, keepdims=True), b - b.mean(1, keepdims=True)
            r = (a * b).sum(1) / np.sqrt((a**2).sum(1) * (b**2).sum(1))
            rows.append({"experiment": e, "session": ses, "video": task, "t_mid_s": (w + WIN / 2) / FS,
                         "isc_mean": float(r.mean()), "isc_sem": float(r.std(ddof=1) / np.sqrt(len(r))), "n": len(r)})
    return pd.DataFrame(rows)


def main():
    index, names = build_cache()
    cov, cells = cell_covariances(index)
    folds = loso_corrca(index, cov, cells)
    folds.to_csv(ROOT / "results" / "bbbd_corrca_folds.csv.gz", index=False)
    out = {"label": "BBBD 64-channel CorrCA, projection fitted leave-one-student-out", "gamma": GAMMA,
           "n_components": K, **evaluate(folds)}
    print(out, flush=True)
    rio.write_json(ROOT / "results" / "bbbd_corrca.json", out)
    time_course(index, names).to_csv(ROOT / "results" / "bbbd_isc_timecourse.csv", index=False)


if __name__ == "__main__":
    main()
