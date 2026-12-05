"""BBBD: a reference that a deployed system could build, EOG ablation, dependence-aware inference.

    python experiments/exp45_bbbd_reference.py

A. Reference. In exp40-43 each recording's ISC was taken against co-viewers in the same
   condition, which uses the condition of the recording being classified. Here every
   recording, attentive or distracted, is compared with one reference: the mean of the other
   students' first, attentive viewing of the same video. A deployed system has exactly this
   (earlier attentive viewers), and the label of the recording being scored is never used.
   Sensitivity: an unlabelled reference, all other students' recordings of the video in
   either condition. The quiz analysis is unchanged, because every viewing that preceded a
   quiz was attentive, so its reference carries no label.
B. EOG ablation. The two-ear derivation without EOG regression, as an earbud records it.
C. Dependence. ISC values share reference members, so inference is repeated with a cluster
   bootstrap that resamples students within experiment and rebuilds every reference, and with
   permutation tests: condition labels swapped within student with references rebuilt, and
   quiz scores permuted among students within experiment.
D. 64-channel CorrCA with the attentive reference, filters fitted as in exp43.
E. Co-viewer number, window length and time course with the attentive reference.
"""

import sys
from pathlib import Path

import mne
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import LeaveOneGroupOut

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import DATA, SR, TESTED, boot, quiz  # noqa: E402
from exp43_bbbd_corrca import CACHE, build_cache, cell_covariances, fold_filters  # noqa: E402

FS, REF_SES, N_BOOT, N_PERM = 32, "ses-01", 1000, 1000
rng = np.random.default_rng(0)


def signals(index, names, eog=True):
    """Two-ear T7-T8 at 32 Hz per recording, with EOG regressed (from the exp43 cache) or without."""
    if eog:
        i7, i8 = names.index("T7"), names.index("T8")
        out = {}
        for r in index.itertuples():
            x = np.load(CACHE / r.path, mmap_mode="r")
            out[(r.experiment, r.subject, r.session, r.video)] = np.asarray(x[:, i7] - x[:, i8])
        return out
    path = CACHE / "t7t8_noeog.npz"
    if not path.exists():
        arrs = {}
        for r in index.itertuples():
            stem = r.path.split("_", 1)[1][:-4]
            sub, ses = stem.split("_")[:2]
            raw = mne.io.read_raw_bdf(DATA / f"experiment{r.experiment}" / sub / ses / "eeg" / f"{stem}.bdf",
                                      preload=True, verbose=False).pick(["T7", "T8"])
            raw.filter(1.0, 45.0, verbose=False)
            raw.notch_filter([16.0, 32.0], verbose=False)
            x = raw.get_data().T * 1e6
            arrs[r.path[:-4]] = mne.filter.resample(x[:, 0] - x[:, 1], down=SR // FS).astype(np.float32)
        np.savez(path, **arrs)
    d = np.load(path)
    return {(r.experiment, r.subject, r.session, r.video): d[r.path[:-4]] for r in index.itertuples()}


def corr(a, b):
    a, b = a - a.mean(), b - b.mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


def isc_table(sig, rule="attentive", win=None, step=None, k=None, relabel=None):
    """ISC of every recording against the reference `rule` builds. Bootstrap copies carry a
    '#n' suffix; no reference ever contains a recording of the same original student."""
    groups, rows = {}, []
    for q in sig:
        groups.setdefault((q[0], q[3]), []).append(q)
    for (e, task), keys in groups.items():
        L = min(len(sig[q]) for q in keys)
        X = np.stack([sig[q][:L] for q in keys]).astype(np.float64)
        ses = np.array([q[2] for q in keys])
        if relabel:
            flip = np.array([q[0] in (2, 3) and q[1] in relabel for q in keys])
            ses = np.where(flip, np.where(ses == "ses-01", "ses-02", "ses-01"), ses)
        orig = np.array([q[1].split("#")[0] for q in keys])
        ref_ses = REF_SES if (ses == REF_SES).any() else ses[0]
        w_len = L if win is None else win * FS
        starts = range(0, L - w_len + 1, w_len if step is None else step * FS)
        for i, q in enumerate(keys):
            pool = orig != orig[i]
            if rule == "attentive":
                pool &= ses == ref_ses
            elif rule == "condition":
                pool &= ses == ses[i]
            idx = np.flatnonzero(pool)
            if k is not None:
                idx = rng.choice(idx, min(k, len(idx)), replace=False)
            ref = X[idx].mean(0)
            for w, s0 in enumerate(starts):
                rows.append({"experiment": e, "subject": q[1], "session": ses[i], "video": task, "window": w,
                             "t_mid_s": (s0 + w_len / 2) / FS, "isc": corr(X[i, s0:s0 + w_len], ref[s0:s0 + w_len])})
    return pd.DataFrame(rows).dropna()


def loso_ba(df):
    """Per-student balanced accuracy of the one-feature ISC threshold, leave-one-student-out."""
    df = df[df.experiment.isin([2, 3])].copy()
    df["y"] = (df.session == "ses-02").astype(int)
    p = np.full(len(df), np.nan)
    for tr, te in LeaveOneGroupOut().split(df, groups=df.subject.str.split("#").str[0]):
        a, b = df.iloc[tr], df.iloc[te]
        mu = a.groupby(["experiment", "video"]).isc.mean()
        xa = (a.isc - mu.loc[list(zip(a.experiment, a.video))].to_numpy()).to_numpy()[:, None]
        xb = (b.isc - mu.reindex(list(zip(b.experiment, b.video))).to_numpy()).to_numpy()[:, None]
        p[te] = LogisticRegression().fit(xa, a.y).predict(xb)
    df["hit"] = p == df.y
    return df.groupby(["subject", "y"]).hit.mean().groupby("subject").mean()


def paired(df, exps):
    w = df[df.experiment.isin(exps)].pivot_table(index="subject", columns="session", values="isc")
    return (w["ses-01"] - w["ses-02"]).dropna()


def quiz_points(df):
    t = []
    for e, s in TESTED.items():
        d = df[(df.experiment == e) & (df.session == s)].assign(orig=lambda d: d.subject.str.split("#").str[0])
        t.append(d.merge(quiz(e).assign(orig=lambda q: f"e{e}-" + q.subject).drop(columns="subject"), on=["orig", "video"]))
    t = pd.concat(t)
    cell = t.groupby(["experiment", "video"])
    t["isc_c"], t["acc_c"] = t.isc - cell.isc.transform("mean"), t.acc - cell.acc.transform("mean")
    return t.groupby(["experiment", "subject"])[["isc_c", "acc_c"]].mean().reset_index()


def summary(sig):
    att, cond = isc_table(sig, "attentive"), isc_table(sig, "condition")
    d, rep, ba, q = paired(att, [2, 3]), paired(att, [5]), loso_ba(att), quiz_points(cond)
    r = spearmanr(q.isc_c, q.acc_c)
    return {"attention_diff": float(d.mean()), "diff_ci95": boot(d), "diff_wilcoxon_p": float(wilcoxon(d).pvalue),
            "share_positive": float((d > 0).mean()), "n_attention": int(len(d)),
            "isc_loso_ba": float(ba.mean()), "ba_ci95": boot(ba), "repeat_drop": float(rep.mean()),
            "repeat_ci95": boot(rep), "ratio": float(d.mean() / rep.mean()),
            "quiz_rho": float(r.statistic), "quiz_p": float(r.pvalue), "n_quiz": int(len(q))}, att, cond


def dependence(sig, cond, obs):
    """Cluster bootstrap with rebuilt references, and permutation tests that respect the design."""
    by_sub = {}
    for q in sig:
        by_sub.setdefault((q[0], q[1]), []).append(q)
    subs = {e: sorted(s for e2, s in by_sub if e2 == e) for e in (2, 3, 4, 5)}
    stats = []
    for b in range(N_BOOT):
        bs = {}
        for e, s_all in subs.items():
            for c, s in enumerate(rng.choice(s_all, len(s_all))):
                bs.update({(e, f"{s}#{c}", q[2], q[3]): sig[q] for q in by_sub[(e, s)]})
        att = isc_table({k: v for k, v in bs.items() if k[0] in (2, 3, 5)}, "attentive")
        q = quiz_points(isc_table({k: v for k, v in bs.items() if k[2] == TESTED[k[0]]}, "condition"))
        d, rep = paired(att, [2, 3]), paired(att, [5])
        stats.append([d.mean(), loso_ba(att).mean(), rep.mean(), d.mean() / rep.mean(),
                      spearmanr(q.isc_c, q.acc_c).statistic])
        if b % 100 == 0:
            print(f"bootstrap {b}", flush=True)
    ci = np.percentile(np.array(stats), [2.5, 97.5], axis=0).T
    out = {f"{k}_ci95_cluster": [float(x) for x in c] for k, c in zip(("diff", "ba", "repeat", "ratio", "rho"), ci)}

    e23 = {k: v for k, v in sig.items() if k[0] in (2, 3)}
    ids = sorted({q[1] for q in e23})
    perm = []
    for _ in range(N_PERM):
        swap = {s: True for s in ids if rng.random() < 0.5}
        perm.append(paired(isc_table(e23, "attentive", relabel=swap), [2, 3]).mean())
    out["diff_p_permutation"] = float((1 + np.sum(np.abs(perm) >= abs(obs["attention_diff"]))) / (N_PERM + 1))
    q = quiz_points(cond)
    null = []
    for _ in range(10000):
        shuffled = q.groupby("experiment").acc_c.transform(lambda a: rng.permutation(a.to_numpy()))
        null.append(spearmanr(q.isc_c, shuffled).statistic)
    out["rho_p_permutation"] = float((1 + np.sum(np.abs(null) >= abs(obs["quiz_rho"]))) / 10001)
    return out


def corrca_attentive(index):
    """64-channel CorrCA ISC against the attentive reference, filters fitted without the student."""
    idx = index[index.experiment.isin([2, 3])]
    cov, cells = cell_covariances(idx)
    filters = {}
    for e, j, W in fold_filters(idx, cov, cells):
        filters.setdefault(e, {})[j] = W
    rows = []
    for (e, task), d in idx.groupby(["experiment", "video"]):
        X = [np.load(CACHE / p, mmap_mode="r") for p in d.path]
        L = min(len(x) for x in X)
        X = np.stack([np.asarray(x[:L], dtype=np.float64) for x in X])
        X -= X.mean(1, keepdims=True)
        att = (d.session == REF_SES).to_numpy()
        subj, A = d.subject.to_numpy(), X[att].sum(0)
        own = dict(zip(subj[att], np.flatnonzero(att)))
        for i in range(len(X)):
            R = A - X[own[subj[i]]] if subj[i] in own else A
            Cii, CiR, CRR = X[i].T @ X[i], X[i].T @ R, R.T @ R
            for j, W in filters[e].items():
                num = np.einsum("dk,de,ek->k", W, CiR, W)
                den = np.sqrt(np.einsum("dk,de,ek->k", W, Cii, W) * np.einsum("dk,de,ek->k", W, CRR, W))
                rows.append({"fold": j, "experiment": e, "subject": subj[i], "session": d.session.iloc[i],
                             "video": task, "isc": float((num / den).sum())})
    f = pd.DataFrame(rows)
    own_rows = f[f.fold == f.subject]
    d = paired(own_rows, [2, 3])
    ba = {}
    for j, g in f.groupby("fold"):
        g = g.assign(y=(g.session == "ses-02").astype(int))
        tr, te = g[g.subject != j], g[g.subject == j]
        mu = tr.groupby(["experiment", "video"]).isc.mean()
        xa = (tr.isc - mu.loc[list(zip(tr.experiment, tr.video))].to_numpy()).to_numpy()[:, None]
        xb = (te.isc - mu.reindex(list(zip(te.experiment, te.video))).to_numpy()).to_numpy()[:, None]
        hit = LogisticRegression().fit(xa, tr.y).predict(xb) == te.y.to_numpy()
        ba[j] = pd.Series(hit).groupby(te.y.to_numpy()).mean().mean()
    ba = pd.Series(ba)
    return {"attention_diff": float(d.mean()), "diff_ci95": boot(d), "share_positive": float((d > 0).mean()),
            "diff_wilcoxon_p": float(wilcoxon(d).pvalue), "isc_loso_ba": float(ba.mean()), "ba_ci95": boot(ba),
            "n": int(len(ba))}


def participants(index, cond):
    tested = quiz_points(cond)
    out = {"n_attention": int(index[index.experiment.isin([2, 3])].subject.nunique()), "n_quiz": int(len(tested))}
    occ, ages = [], []
    for e in (2, 3, 4, 5):
        p = pd.read_csv(DATA / f"experiment{e}" / "participants.tsv", sep="\t")
        p = p[(f"e{e}-" + p.participant_id).isin(index.subject)]
        occ += list(p.Occupation.fillna("").str.lower().str.contains("student"))
        ages += list(p.Age)
        used, quizzed = set(index[(index.experiment == e)].subject), set(tested[tested.experiment == e].subject)
        out[f"exp{e}"] = {"eeg": len(used), "quiz": len(quizzed), "eeg_without_quiz": sorted(used - quizzed)}
    out.update({"share_student": float(np.mean(occ)), "age_min": int(np.min(ages)), "age_max": int(np.max(ages))})
    return out


def main():
    index, names = build_cache()
    sig = signals(index, names)
    out = {"label": "BBBD two-ear ISC against an attentive reference; EOG ablation; dependence-aware inference"}
    out["eog"], att, cond = summary(sig)
    print("eog", out["eog"], flush=True)
    unl = isc_table(sig, "unlabelled")
    ba_unl = loso_ba(unl)
    out["unlabelled_reference"] = {"attention_diff": float(paired(unl, [2, 3]).mean()),
                                   "isc_loso_ba": float(ba_unl.mean()), "ba_ci95": boot(ba_unl)}
    old = loso_ba(isc_table(sig, "condition"))
    out["condition_reference_ba"] = float(old.mean())
    out["participants"] = participants(index, cond)
    out["no_eog"], _, _ = summary(signals(index, names, eog=False))
    print("no eog", out["no_eog"], flush=True)

    out["reference_size"] = {}
    for k in (1, 2, 5, 10, 20):
        ba = pd.concat([loso_ba(isc_table(sig, "attentive", k=k)) for _ in range(10)], axis=1).mean(1)
        out["reference_size"][k] = {"mean_ba": float(ba.mean()), "ci95": boot(ba)}
    out["window"] = {}
    for w in (30, 60, 120):
        ba = loso_ba(isc_table(sig, "attentive", win=w))
        out["window"][w] = {"mean_ba": float(ba.mean()), "ci95": boot(ba)}
    print("practical", out["reference_size"], out["window"], flush=True)

    e23 = {k: v for k, v in sig.items() if k[0] in (2, 3)}
    tc = isc_table(e23, "attentive", win=30, step=5)
    tc.groupby(["experiment", "video", "session", "t_mid_s"]).isc.agg(
        isc_mean="mean", isc_sem="sem", n="size").reset_index().to_csv(ROOT / "results" / "bbbd_isc_timecourse_attref.csv", index=False)

    out["corrca_attentive"] = corrca_attentive(index)
    print("corrca", out["corrca_attentive"], flush=True)
    out["dependence"] = dependence(sig, cond, out["eog"])
    print("dependence", out["dependence"], flush=True)
    rio.write_json(ROOT / "results" / "bbbd_reference.json", out)


if __name__ == "__main__":
    main()
