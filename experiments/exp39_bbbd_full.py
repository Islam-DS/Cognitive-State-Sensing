"""BBBD Experiments 2-5: inter-subject correlation, attention and quiz performance.

    python experiments/exp39_bbbd_full.py

The analysis plan was fixed after the Experiment 2 pilot (exp38) and before Experiments
3-5 were loaded. Preprocessing is identical in every experiment: 1-45 Hz band-pass, notch
at 16 and 32 Hz (the GSR artefact seen in Experiments 4 and 5), least-squares regression
of all six EOG channels, and resampling to 32 Hz for ISC. Recordings without an EOG file
are left out.

Primary test. Quiz accuracy against ISC, both centred within experiment and video so that
video difficulty and between-experiment differences cannot drive the association. The
inferential unit is the subject: each subject's mean centred ISC and mean centred accuracy,
Spearman across all subjects, at the ear-adjacent T7/T8 pair. The ISC of the session that
was followed by the quiz is used (ses-01 in Experiments 2 and 3, ses-02 in 4 and 5).
Secondary: the same at six ear-adjacent channels and at all 64, row-level correlations,
per-experiment estimates, attentive minus distracted ISC (Experiments 2 and 3, paired by
subject), and attentive-versus-distracted decoding under pooled and leave-one-subject-out
evaluation.
"""

import os
import sys
from pathlib import Path

import mne
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon
from sklearn.model_selection import LeaveOneGroupOut, StratifiedGroupKFold

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src import evaluation as ev, features, results_io as rio  # noqa: E402

# BBBD from https://doi.org/10.15387/fcp_indi.retro.bbbd; set BBBD_DATA if stored elsewhere
DATA = Path(os.environ.get("BBBD_DATA", r"D:\Datasets\BBBD"))
SR, EPOCH_S = 128, 4
MONTAGES = {"ear2": ["T7", "T8"], "ear6": ["FT7", "FT8", "T7", "T8", "TP7", "TP8"], "full64": None}
TESTED = {2: "ses-01", 3: "ses-01", 4: "ses-02", 5: "ses-02"}
rng = np.random.default_rng(0)


def eog_path(f):
    return f.parent.parent / "beh" / f.name.replace("_eeg.bdf", "_recording-eog_physio.tsv.gz")


def load(f):
    raw = mne.io.read_raw_bdf(f, preload=True, verbose=False)
    raw.filter(1.0, 45.0, verbose=False)
    raw.notch_filter([16.0, 32.0], verbose=False)
    x = raw.get_data().T * 1e6
    # least squares on all six electrodes spans any bipolar derivation, which matters
    # because the electrode numbering differs between participants
    eog = pd.read_csv(eog_path(f), sep="\t", header=None).to_numpy()
    n = min(len(x), len(eog))
    eog = mne.filter.filter_data(eog[:n].T.astype(np.float64), SR, 1.0, 45.0, verbose=False).T
    eog = np.column_stack([eog, np.ones(n)])
    x = x[:n] - eog @ np.linalg.lstsq(eog, x[:n], rcond=None)[0]
    return raw.ch_names, x


def quiz(e):
    q = pd.read_csv(DATA / f"experiment{e}" / "phenotype" / "stimuli_questionnaire_scores.tsv", sep="\t")
    stim = q.get("stim_no", q.get("stimulus_no"))
    if e == 2:
        acc = q.memory_score / q.total_memory_questions
    elif e == 3:
        acc = q.score / q.total_questions
    else:
        acc = q.total_correct / q.total_questions
    return pd.DataFrame({"subject": q.participant_id, "video": stim.map(lambda k: f"task-stim{k:02d}"), "acc": acc})


def boot(x, n=5000):
    x = np.asarray(x)
    m = rng.choice(x, (n, len(x))).mean(1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def isc_table(signals, ci):
    rows, cells = [], {}
    for k in signals:
        cells.setdefault(k[1:], []).append(k)
    for (ses, task), keys in cells.items():
        L = min(len(signals[k]) for k in keys)
        X = np.stack([signals[k][:L, ci] for k in keys])
        total = X.sum(0)
        for k, a in zip(keys, X):
            ref = (total - a) / (len(keys) - 1)
            a, ref = a - a.mean(0), ref - ref.mean(0)
            r = (a * ref).sum(0) / np.sqrt((a**2).sum(0) * (ref**2).sum(0))
            rows.append({"subject": k[0], "session": ses, "video": task, "isc": float(r.mean())})
    return pd.DataFrame(rows)


def decode(rows, cols):
    X = np.concatenate([r["X"][:, cols] for r in rows])
    y = np.concatenate([np.full(len(r["X"]), r["y"]) for r in rows])
    g = np.concatenate([np.full(len(r["X"]), r["subject"]) for r in rows])
    fid = np.concatenate([np.full(len(r["X"]), r["file"]) for r in rows])
    res = {}
    # pooled folds group by file, so no recording is split, which is generous to LOSO
    for arm, cv in (("pooled", StratifiedGroupKFold(5, shuffle=True, random_state=0).split(X, y, fid)),
                    ("loso", LeaveOneGroupOut().split(X, y, g))):
        p = np.full(len(y), np.nan)
        for tr, te in cv:
            p[te] = ev.gbt().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
        u = pd.DataFrame({"s": g, "f": fid, "y": y, "p": p}).groupby(["s", "f"]).mean().reset_index()
        u["hit"] = (u.p > 0.5) == u.y
        ba = u.groupby(["s", "y"]).hit.mean().groupby("s").mean()
        res[arm] = {"mean_ba": float(ba.mean()), "ci95": boot(ba), "n": int(len(ba))}
    return res


def main():
    isc_all, rows, left_out, names = {m: [] for m in MONTAGES}, [], {}, None
    for e in (2, 3, 4, 5):
        files = sorted((DATA / f"experiment{e}").glob("sub-*/ses-*/eeg/*_eeg.bdf"))
        left_out[e] = [f.stem for f in files if not eog_path(f).exists()]
        files = [f for f in files if eog_path(f).exists()]
        print(f"experiment {e}: {len(files)} files, {len(left_out[e])} without EOG left out", flush=True)
        signals = {}
        for f in files:
            sub, ses, task = f.stem.split("_")[:3]
            ch, x = load(f)
            assert names is None or ch == names, f"channel order differs in {f.name}"
            names = ch
            if e in (2, 3):
                n = len(x) // (SR * EPOCH_S)
                ep = x[: n * SR * EPOCH_S].reshape(n, SR * EPOCH_S, -1).astype(np.float32)
                rows.append({"subject": f"e{e}-{sub}", "y": int(ses == "ses-02"), "file": f"e{e}-{f.stem}",
                             "X": features.band_power(ep, SR)})
            # ISC is carried by slow stimulus-locked activity; 32 Hz keeps every file in memory
            signals[(sub, ses, task)] = mne.filter.resample(x, down=SR // 32, axis=0).astype(np.float32)
        idx = {c: i for i, c in enumerate(names)}
        for m, chans in MONTAGES.items():
            ci = list(range(len(names))) if chans is None else [idx[c] for c in chans]
            t = isc_table(signals, ci)
            t["experiment"] = e
            isc_all[m].append(t)
        del signals

    out = {"label": "BBBD experiments 2-5, plan fixed after the experiment 2 pilot", "left_out_no_eog": left_out,
           "memory": {}, "attention_isc": {}, "attention_decoding": {}}
    for m, chans in MONTAGES.items():
        isc = pd.concat(isc_all[m])
        isc.to_csv(ROOT / "results" / f"bbbd_isc_{m}.csv", index=False)
        tested = pd.concat([isc[(isc.experiment == e) & (isc.session == s)].merge(quiz(e), on=["subject", "video"])
                            for e, s in TESTED.items()])
        cell = tested.groupby(["experiment", "video"])
        tested["isc_c"] = tested.isc - cell.isc.transform("mean")
        tested["acc_c"] = tested.acc - cell.acc.transform("mean")
        subj = tested.groupby(["experiment", "subject"])[["isc_c", "acc_c"]].mean()
        rho_s, rho_r = spearmanr(subj.isc_c, subj.acc_c), spearmanr(tested.isc_c, tested.acc_c)
        per_exp = {int(e): {"rho_subject": float(spearmanr(s.isc_c, s.acc_c).statistic), "n": int(len(s))}
                   for e, s in subj.groupby(level=0)}
        out["memory"][m] = {"rho_subject": float(rho_s.statistic), "p_subject": float(rho_s.pvalue),
                            "n_subjects": int(len(subj)), "rho_rows": float(rho_r.statistic),
                            "p_rows": float(rho_r.pvalue), "n_rows": int(len(tested)), "per_experiment": per_exp}
        print(m, "memory", out["memory"][m], flush=True)

        att = isc[isc.experiment.isin([2, 3])]
        w = att.pivot_table(index=["experiment", "subject"], columns="session", values="isc")
        d = (w["ses-01"] - w["ses-02"]).dropna()
        out["attention_isc"][m] = {"attentive_minus_distracted": float(d.mean()), "ci95": boot(d),
                                   "wilcoxon_p": float(wilcoxon(d).pvalue), "n": int(len(d)),
                                   "share_positive": float((d > 0).mean())}
        print(m, "attention isc", out["attention_isc"][m], flush=True)

        ci = range(len(names)) if chans is None else [idx[c] for c in chans]
        cols = np.concatenate([np.arange(i * 5, i * 5 + 5) for i in ci])
        out["attention_decoding"][m] = decode(rows, cols)
        print(m, "attention decoding", out["attention_decoding"][m], flush=True)
    rio.write_json(ROOT / "results" / "bbbd_full.json", out)


if __name__ == "__main__":
    main()
