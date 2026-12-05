"""Pilot on BBBD Experiment 2: attention and learning from EEG during educational videos.

    python experiments/exp38_bbbd_pilot.py [--eog]

Pilot only, run to decide whether the dataset carries a usable signal before more of it is
downloaded. Two questions, each at three montages (all 64 channels, the six ear-adjacent
channels shared with SEED-VIG, and T7/T8):

A. Attentive versus distracted viewing, decoded from 4 s log band power with the project's
   gradient-boosted tree. A video recording is the unit: epoch probabilities are averaged
   per file and balanced accuracy is computed per subject. Pooled five-fold CV is compared
   with leave-one-subject-out. Condition is confounded with session order (DATASETS audit).
B. Inter-subject correlation (ISC), the training-free measure of Cohen et al. (2018): each
   subject's channel-wise correlation with the mean of the other subjects watching the same
   video, averaged over channels. Tested as attentive minus distracted, paired by subject,
   and against memory-quiz accuracy within videos.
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

DATA = Path(os.environ.get("BBBD_DATA", r"D:\Datasets\BBBD")) / "experiment2"
SR, EPOCH_S = 128, 4
MONTAGES = {"full64": None, "ear6": ["FT7", "FT8", "T7", "T8", "TP7", "TP8"], "ear2": ["T7", "T8"]}
rng = np.random.default_rng(0)


EOG = "--eog" in sys.argv  # regress the six EOG channels out of every EEG channel first


def load(f):
    raw = mne.io.read_raw_bdf(f, preload=True, verbose=False)
    raw.filter(1.0, 45.0, verbose=False)
    x = raw.get_data().T * 1e6
    if EOG:
        # least squares on all six electrodes spans any bipolar derivation, which matters
        # because the electrode numbering differs between participants
        name = f.name.replace("_eeg.bdf", "_recording-eog_physio.tsv.gz")
        eog = pd.read_csv(f.parent.parent / "beh" / name, sep="	", header=None).to_numpy()
        n = min(len(x), len(eog))
        eog = mne.filter.filter_data(eog[:n].T, SR, 1.0, 45.0, verbose=False).T
        eog = np.column_stack([eog, np.ones(n)])
        x = x[:n] - eog @ np.linalg.lstsq(eog, x[:n], rcond=None)[0]
    return raw.ch_names, x.astype(np.float32)


def boot(x, n=5000):
    x = np.asarray(x)
    m = rng.choice(x, (n, len(x))).mean(1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def main():
    files = sorted(DATA.glob("sub-*/ses-*/eeg/*_eeg.bdf"))
    if EOG:
        has = lambda f: (f.parent.parent / "beh" / f.name.replace("_eeg.bdf", "_recording-eog_physio.tsv.gz")).exists()
        print("files without EOG, left out:", [f.stem for f in files if not has(f)], flush=True)
        files = [f for f in files if has(f)]
    rows, signals = [], {}
    for f in files:
        sub, ses, task = f.stem.split("_")[:3]
        names, x = load(f)
        n = len(x) // (SR * EPOCH_S)
        ep = x[: n * SR * EPOCH_S].reshape(n, SR * EPOCH_S, -1)
        rows.append({"subject": sub, "y": int(ses == "ses-02"), "video": task, "file": f.stem,
                     "X": features.band_power(ep, SR)})
        # ISC is driven by slow evoked activity, and 32 Hz keeps all 291 files in memory
        signals[(sub, ses, task)] = mne.filter.resample(x.astype(np.float64), down=SR // 32, axis=0).astype(np.float32)
    idx = {c: i for i, c in enumerate(names)}

    out = {"label": "pilot, exploratory", "n_subjects": len({r["subject"] for r in rows}), "attention": {}, "isc": {}}
    for mont, chans in MONTAGES.items():
        ci = range(len(names)) if chans is None else [idx[c] for c in chans]
        cols = np.concatenate([np.arange(i * 5, i * 5 + 5) for i in ci])
        X = np.concatenate([r["X"][:, cols] for r in rows])
        y = np.concatenate([np.full(len(r["X"]), r["y"]) for r in rows])
        g = np.concatenate([np.full(len(r["X"]), r["subject"]) for r in rows])
        fid = np.concatenate([np.full(len(r["X"]), r["file"]) for r in rows])
        res = {}
        # pooled folds group by file, so no recording is split, which is generous to the pooled arm only slightly
        for arm, cv in (("pooled", StratifiedGroupKFold(5, shuffle=True, random_state=0).split(X, y, fid)),
                        ("loso", LeaveOneGroupOut().split(X, y, g))):
            p = np.full(len(y), np.nan)
            for tr, te in cv:
                p[te] = ev.gbt().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
            u = pd.DataFrame({"s": g, "f": fid, "y": y, "p": p}).groupby(["s", "f"]).mean().reset_index()
            u["hit"] = (u.p > 0.5) == u.y
            ba = u.groupby(["s", "y"]).hit.mean().groupby("s").mean()
            res[arm] = {"mean_ba": float(ba.mean()), "ci95": boot(ba), "per_subject": ba.round(3).to_dict()}
        out["attention"][mont] = res
        print(mont, "attention", {a: (round(v["mean_ba"], 3), np.round(v["ci95"], 3).tolist()) for a, v in res.items()}, flush=True)

        isc = []
        for (sub, ses, task), x in signals.items():
            others = [v[:, ci] for (s2, e2, t2), v in signals.items() if e2 == ses and t2 == task and s2 != sub]
            L = min([len(x)] + [len(o) for o in others])
            ref = np.mean([o[:L] for o in others], axis=0)
            a = x[:L][:, ci]
            r = [np.corrcoef(a[:, k], ref[:, k])[0, 1] for k in range(a.shape[1])]
            isc.append({"subject": sub, "session": ses, "video": task, "isc": float(np.mean(r))})
        isc = pd.DataFrame(isc)
        w = isc.pivot_table(index="subject", columns="session", values="isc")
        d = (w["ses-01"] - w["ses-02"]).dropna()
        quiz = pd.read_csv(DATA / "phenotype" / "stimuli_questionnaire_scores.tsv", sep="\t")
        quiz["video"] = quiz.stim_no.map(lambda k: f"task-stim{k:02d}")
        quiz["memory"] = quiz.memory_score / quiz.total_memory_questions
        m = isc[isc.session == "ses-01"].merge(quiz, left_on=["subject", "video"], right_on=["participant_id", "video"])
        m["isc_c"] = m.isc - m.groupby("video").isc.transform("mean")
        m["mem_c"] = m.memory - m.groupby("video").memory.transform("mean")
        rho = spearmanr(m.isc_c, m.mem_c)
        subj = m.groupby("subject")[["isc", "memory"]].mean()
        rho_s = spearmanr(subj.isc, subj.memory)
        out["isc"][mont] = {"attentive_minus_distracted": float(d.mean()), "ci95": boot(d),
                            "wilcoxon_p": float(wilcoxon(d).pvalue), "n": int(len(d)),
                            "memory_rho_within_video": float(rho.statistic), "p": float(rho.pvalue), "n_rows": int(len(m)),
                            "memory_rho_subject_means": float(rho_s.statistic), "p_subject": float(rho_s.pvalue)}
        print(mont, "isc", {k: round(v, 4) if isinstance(v, float) else v for k, v in out["isc"][mont].items()}, flush=True)
    rio.write_json(ROOT / "results" / ("bbbd_pilot_exp2_eog.json" if EOG else "bbbd_pilot_exp2.json"), out)


if __name__ == "__main__":
    main()
