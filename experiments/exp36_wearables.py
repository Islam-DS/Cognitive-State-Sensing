"""The interaction contrast outside EEG: per-subject standardisation on three wearable datasets
(DEVIATIONS.md 23). Post hoc and exploratory.

    python experiments/exp36_wearables.py gate [dataset ...]   # arm without standardisation, feasibility gate
    python experiments/exp36_wearables.py theta [dataset ...]  # standardisation arm and theta, gated datasets only

The gate stage never fits the standardised arm, so theta cannot be seen before the gate decides.
In every outer fold the decoder is chosen from CANDIDATES by an inner cross-validation of the
training part that mirrors the outer protocol; the choice never sees the test data or theta.
"""

import io
import itertools
import json
import pickle
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import arff
from sklearn.base import clone
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score
from sklearn.model_selection import GroupKFold, LeaveOneGroupOut, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import evaluation as ev, results_io as rio  # noqa: E402
from src.interaction import interaction_report  # noqa: E402

DATA = ROOT / "Datasets" / "nonEEG"
R = ROOT / "results"
CACHE = R / "wearables_cache"
SEEDS = range(5)
MIN_SUBJECTS, CEILING = 15, 0.95
DIVERGED = 0.1  # training accuracy this far below the inner score marks a diverged refit
CANDIDATES = [HistGradientBoostingClassifier(max_iter=200, early_stopping=False, learning_rate=lr,
                                             max_leaf_nodes=leaves, random_state=0)
              for lr, leaves in itertools.product((0.05, 0.2), (15, 31))] + \
             [make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=3000)) for c in (0.1, 1.0, 10.0)]
WESAD_RATE, WESAD_WINDOW, WESAD_STEP = 700, 60, 30
WESAD_STATS = (np.mean, np.std, np.min, np.max, lambda v, axis: np.percentile(v, [10, 50, 90], axis=axis))


def load_uci_har():
    base = DATA / "uci_har" / "UCI HAR Dataset"
    parts = []
    for part in ("train", "test"):
        X = np.loadtxt(base / part / f"X_{part}.txt")
        y = np.loadtxt(base / part / f"y_{part}.txt", dtype=int)
        s = np.loadtxt(base / part / f"subject_{part}.txt", dtype=int)
        parts.append((X, y, s))
    X, y, s = (np.concatenate(v) for v in zip(*parts))
    return X, y, s


def load_wisdm():
    frames = []
    for f in sorted((DATA / "wisdm" / "wisdm-dataset" / "arff_files" / "watch" / "accel").glob("*.arff")):
        frames.append(pd.DataFrame(arff.loadarff(io.StringIO(f.read_text().replace('"', "")))[0]))
    df = pd.concat(frames, ignore_index=True)
    labels = df.pop("ACTIVITY").str.decode("ascii")
    subjects = df.pop("class").str.decode("ascii").astype(int)
    return df.to_numpy(float), pd.factorize(labels, sort=True)[0], subjects.to_numpy()


class _NumpyOnly(pickle.Unpickler):
    """The WESAD release is pickled; only the NumPy reconstruction hooks are allowed to load."""
    ALLOWED = {"_reconstruct", "ndarray", "dtype", "scalar"}

    def find_class(self, module, name):
        if module.split(".")[0] == "numpy" and name in self.ALLOWED:
            return super().find_class(module, name)
        raise pickle.UnpicklingError(f"refused {module}.{name}")


def _wesad_features(chest, start, n):
    cols = []
    for key in ("ECG", "EDA", "EMG", "Resp", "Temp", "ACC"):
        seg = np.asarray(chest[key][start:start + n], float).reshape(n, -1)
        if key == "ACC":
            seg = np.c_[seg, np.linalg.norm(seg, axis=1)]
        for stat in WESAD_STATS:
            cols.append(np.atleast_1d(stat(seg, axis=0)).ravel())
    return np.concatenate(cols)


def load_wesad():
    rows, ys, ss = [], [], []
    archive = zipfile.ZipFile(DATA / "WESAD.zip")  # read in place: the extracted release is 17.5 GB
    members = sorted((m for m in archive.namelist() if m.endswith(".pkl")), key=lambda m: int(Path(m).stem[1:]))
    for member in members:
        f = Path(member)
        with archive.open(member) as fh:
            rec = _NumpyOnly(fh, encoding="latin1").load()
        label = np.asarray(rec["label"]).ravel()
        n, step = WESAD_WINDOW * WESAD_RATE, WESAD_STEP * WESAD_RATE
        for start in range(0, len(label) - n + 1, step):
            seg = label[start:start + n]
            if seg[0] in (1, 2, 3) and (seg == seg[0]).all():  # baseline, stress, amusement; one condition only
                rows.append(_wesad_features(rec["signal"]["chest"], start, n))
                ys.append(int(seg[0] == 2))
                ss.append(int(f.stem[1:]))
        print(f"WESAD {f.stem}", flush=True)
    return np.array(rows), np.array(ys), np.array(ss)


LOADERS = {"uci_har": load_uci_har, "wisdm": load_wisdm, "wesad": load_wesad}


def with_all_classes(X, y, s):
    classes = np.unique(y)
    keep = [subj for subj in np.unique(s) if set(np.unique(y[s == subj])) == set(classes)]
    m = np.isin(s, keep)
    return X[m], y[m], s[m]


def zscore_by_subject(X, s):
    Z = np.empty_like(X)
    for subj in np.unique(s):
        m = s == subj
        sd = X[m].std(axis=0)
        Z[m] = (X[m] - X[m].mean(axis=0)) / np.where(sd > 0, sd, 1.0)
    return Z


def outer_splits(rung, y, s, seed):
    idx = np.arange(len(y))
    if rung == "pooled":
        return list(StratifiedKFold(5, shuffle=True, random_state=seed).split(idx, y))
    out = list(LeaveOneGroupOut().split(idx, y, s))
    for train, test in out:
        ev.assert_group_disjoint(s[train], s[test])
    return out


def tuned_fit(X, y, s, rung, seed):
    """Candidate with the best mean inner balanced accuracy, refitted on all of X.

    Gradient boosting at the higher learning rate occasionally diverges on the full refit although
    it did well in the inner folds; a refit whose training accuracy falls below its own inner score
    is treated as diverged and the next candidate is taken. The check uses training data only.
    """
    inner = (StratifiedKFold(3, shuffle=True, random_state=seed).split(X, y) if rung == "pooled"
             else GroupKFold(3).split(X, y, s))
    inner = list(inner)
    scores = [np.mean([balanced_accuracy_score(y[v], clone(c).fit(X[t], y[t]).predict(X[v])) for t, v in inner])
              for c in CANDIDATES]
    for best in np.argsort(scores)[::-1]:
        model = clone(CANDIDATES[best]).fit(X, y)
        if balanced_accuracy_score(y, model.predict(X)) >= scores[best] - DIVERGED:
            return model, int(best)
    return model, int(best)


def per_subject_ba(name, X, y, s, method):
    """Predictions of each (rung, seed) are cached, so an interrupted run resumes where it stopped."""
    rows, chosen = [], []
    CACHE.mkdir(exist_ok=True)
    for rung in ("pooled", "loso"):
        for seed in (SEEDS if rung == "pooled" else [0]):
            cache = CACHE / f"{name}_{method}_{rung}_{seed}.npz"
            if cache.exists():
                c = np.load(cache)
                pred, picks = c["pred"], c["picks"].tolist()
            else:
                pred, picks = np.full(len(y), -1), []
                for train, test in outer_splits(rung, y, s, seed):
                    model, best = tuned_fit(X[train], y[train], s[train], rung, seed)
                    pred[test] = model.predict(X[test])
                    picks.append(best)
                np.savez(cache, pred=pred, picks=np.array(picks))
            chosen += [{"rung": rung, "seed": seed, "candidate": int(b)} for b in picks]
            for subj in np.unique(s):
                m = s == subj
                rows.append({"rung": rung, "method": method, "seed": seed, "subject": int(subj),
                             "ba": balanced_accuracy_score(y[m], pred[m])})
            print(f"  {method} {rung} seed {seed}: mean BA {pd.DataFrame(rows[-len(np.unique(s)):])['ba'].mean():.3f}",
                  flush=True)
    return pd.DataFrame(rows), chosen


def _merge_write(path, name, entry, label):
    """Several datasets may run as separate processes; reread so none overwrites another's entry."""
    out = json.loads(path.read_text()) if path.exists() else {}
    out.update({"label": label, name: entry})
    rio.write_json(path, out)


def gate(names):
    path = R / "wearables_feasibility.json"
    label = "feasibility gate, arm without standardisation only; DEVIATIONS.md 23"
    for name in names:
        loader = LOADERS[name]
        X, y, s = loader()
        n_all = len(np.unique(s))
        X, y, s = with_all_classes(X, y, s)
        info = {"subjects_released": int(n_all), "subjects_with_every_class": int(len(np.unique(s))),
                "windows": int(len(y)), "features": int(X.shape[1]), "classes": int(len(np.unique(y))),
                "chance": 1 / len(np.unique(y))}
        print(name, info, flush=True)
        if info["subjects_with_every_class"] < MIN_SUBJECTS:
            info.update(passed=False, failed="fewer than 15 subjects with every class")
            _merge_write(path, name, info, label)
            continue
        ps, chosen = per_subject_ba(name, X, y, s, "none")
        rio.write_csv(R / f"wearables_{name}_none_per_subject.csv", ps)
        w = ps.groupby(["subject", "rung"])["ba"].mean().unstack()
        loso = ev.bootstrap_ci((w["loso"] - info["chance"]).to_numpy())
        info.update(pooled_mean_ba=float(w["pooled"].mean()), loso_mean_ba=float(w["loso"].mean()),
                    loso_minus_chance=list(loso), candidates_chosen=pd.DataFrame(chosen).groupby("rung")["candidate"]
                    .value_counts().unstack(fill_value=0).to_dict("index"))
        failed = ("LOSO accuracy not above chance" if loso[1] <= 0 else
                  "pooled accuracy at the ceiling" if info["pooled_mean_ba"] >= CEILING else None)
        info.update(passed=failed is None, failed=failed)
        print(name, {k: info[k] for k in ("pooled_mean_ba", "loso_mean_ba", "passed", "failed")}, flush=True)
        _merge_write(path, name, info, label)


def theta(names):
    feas = json.loads((R / "wearables_feasibility.json").read_text())
    path = R / "wearables_theta.json"
    for name in names:
        loader = LOADERS[name]
        if not feas[name]["passed"]:
            continue
        X, y, s = with_all_classes(*loader())
        ps_z, chosen = per_subject_ba(name, zscore_by_subject(X, s), y, s, "z")
        ps = pd.concat([pd.read_csv(R / f"wearables_{name}_none_per_subject.csv"), ps_z])
        rio.write_csv(R / f"wearables_{name}_per_subject.csv", ps)
        w = ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])
        cells = w[[("pooled", "none"), ("pooled", "z"), ("loso", "none"), ("loso", "z")]].to_numpy()
        report = interaction_report(cells)
        theta_i = cells @ np.array([1, -1, -1, 1])
        report["theta"]["perm_p"] = ev.paired_permutation_test(theta_i, np.zeros(len(theta_i)))[1]
        report["mean_ba"] = {f"{r}/{m}": float(w[(r, m)].mean()) for r, m in w.columns}
        report["candidates_chosen_z"] = pd.DataFrame(chosen).groupby("rung")["candidate"].value_counts() \
            .unstack(fill_value=0).to_dict("index")
        print(name, json.dumps({k: report[k] for k in ("theta", "pooled_effect", "subject_disjoint_effect",
                                                       "random_intercept")}, indent=1), flush=True)
        _merge_write(path, name, report, "post hoc, exploratory; DEVIATIONS.md 23")


if __name__ == "__main__":
    {"gate": gate, "theta": theta}[sys.argv[1]](sys.argv[2:] or list(LOADERS))
