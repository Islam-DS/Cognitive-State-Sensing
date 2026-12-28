"""BBBD: does the two-ear signal add anything to eye tracking?

    python experiments/exp54_bbbd_eyes.py

Section 3 of docs/bbbd_upgrade_plan.md. ISC of gaze position (mean over horizontal and vertical)
and of T7-T8, on the recordings of Experiments 2 and 3 that have both, each against the attentive
reference rebuilt inside every leave-one-participant-out fold as in exp47. Three classifiers share
the folds: gaze alone, ear alone, and both. Features are standardised on the training rows because
the two ISCs differ in scale.
"""

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.signal import resample_poly
from scipy.stats import wilcoxon
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import DATA, boot  # noqa: E402
from exp43_bbbd_corrca import CACHE, build_cache  # noqa: E402
from exp47_bbbd_foldwise import grams, isc, members  # noqa: E402

warnings.filterwarnings("ignore", "Mean of empty slice")
SETS = {"eyes": ["eyes"], "ear": ["ear"], "both": ["eyes", "ear"]}
N_DRAWS = 100


def gaze(r):
    """Horizontal and vertical gaze at 32 Hz; the files share the 128 Hz clock of the EEG."""
    f = DATA / "gaze" / f"e{r.experiment}" / f"{r.path.split('_', 1)[1].replace('_eeg.npy', '')}_desc-gaze_visualangle_eyetrack.tsv.gz"
    if not f.exists():
        return None
    x = pd.read_csv(f, sep="\t", header=None, usecols=[0, 1]).interpolate(limit_direction="both").to_numpy()
    if np.isnan(x).any() or (x.std(0) == 0).any():
        return None
    return resample_poly(x - x.mean(0), 1, 4, axis=0)


def draw(gr, seed):
    """Per-participant balanced accuracy of the three classifiers for one draw of reference members."""
    rng, hits = np.random.default_rng(seed), []
    for t in sorted({s for d in gr["ear"].values() for s in d["orig"]}):
        rows = []
        for g, d in gr["ear"].items():
            held = d["orig"] == t
            M = members(d["orig"], d["ses"], "attentive", t if held.any() else None, None, rng)
            f = {k: isc(gr[k][g]["G"], M, np.nanmean)[0] for k in gr}
            rows.append(pd.DataFrame({k: v - np.nanmean(v[~held]) for k, v in f.items()}
                                     | {"y": (d["ses"] == "ses-02").astype(int), "held": held}))
        z = pd.concat(rows).dropna()
        tr, te = z[~z.held], z[z.held]
        h = {"sub": t, "y": te.y}
        for name, cols in SETS.items():
            clf = make_pipeline(StandardScaler(), LogisticRegression()).fit(tr[cols].to_numpy(), tr.y)
            h[name] = clf.predict(te[cols].to_numpy()) == te.y
        hits.append(pd.DataFrame(h))
    return pd.concat(hits).groupby(["sub", "y"]).mean().groupby("sub").mean()


def main():
    index, names = build_cache()
    i7, i8 = names.index("T7"), names.index("T8")
    d = index[index.experiment.isin([2, 3])].reset_index(drop=True)
    eyes = Parallel(n_jobs=3)(delayed(gaze)(r) for r in d.itertuples())
    ear = [(lambda x: np.asarray(x[:, i7] - x[:, i8]))(np.load(CACHE / p, mmap_mode="r")) for p in d.path]
    gap = [abs(len(a) - len(b)) / 32 for a, b in zip(eyes, ear) if a is not None]
    print("recordings", len(d), "with gaze", len(gap), "length difference s: median", np.median(gap), "max", max(gap), flush=True)
    keep = [i for i, e in enumerate(eyes) if e is not None and abs(len(e) - len(ear[i])) < 2 * 32]
    k = d.iloc[keep]
    gr = {n: grams(k.assign(i=keep), lambda r: x[r.i]) for n, x in (("eyes", eyes), ("ear", ear))}
    res = Parallel(n_jobs=3)(delayed(draw)(gr, s) for s in range(N_DRAWS))
    ba = sum(res) / N_DRAWS
    out = {"label": "BBBD attention from gaze ISC, two-ear ISC and both, shared recordings", "n_recordings": len(keep),
           "n_recordings_without_gaze": len(d) - len(keep), "n": int(len(ba)), "n_draws": N_DRAWS}
    for name in SETS:
        out[name] = {"ba": float(ba[name].mean()), "ci95": boot(ba[name])}
    for a, b in (("both", "eyes"), ("both", "ear"), ("eyes", "ear")):
        x = ba[a] - ba[b]
        out[f"{a}_minus_{b}"] = {"mean": float(x.mean()), "ci95": boot(x), "p": float(wilcoxon(x).pvalue)}
    print(out, flush=True)
    rio.write_json(ROOT / "results" / "bbbd_eyes.json", out)


if __name__ == "__main__":
    main()
