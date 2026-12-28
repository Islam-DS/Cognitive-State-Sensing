"""BBBD controls: does repetition alone trigger the attention classifier, and does the threshold
carry over to a video it was not fitted on?

    python experiments/exp51_bbbd_controls.py

Sections 3 (order) and 4 (new videos) of docs/bbbd_upgrade_plan.md, both on the two-ear derivation.

Order. The distracted viewing was always the second. The classifier fitted on Experiments 2 and
3 is applied unchanged to Experiment 5, where both viewings were attentive. ISC is centred on the
video mean of the other participants of Experiment 5, as in the main analysis. A classifier that
responds to repetition would call second viewings distracted more often than first ones.

New videos. The main analysis leaves out the participant. Here the threshold is also fitted
without the test video. The reference and the centring for the test video still come from other
viewers of it, because the method requires them.
"""

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import boot  # noqa: E402
from exp43_bbbd_corrca import CACHE, build_cache  # noqa: E402
from exp47_bbbd_foldwise import grams, isc, members, subset  # noqa: E402

warnings.filterwarnings("ignore", "Mean of empty slice")
N_DRAWS = 100


def rows(groups, test, rng):
    """ISC of every recording with references that exclude `test`, centred on the video mean of the others."""
    out = []
    for (e, v), d in groups.items():
        r = isc(d["G"], members(d["orig"], d["ses"], "attentive", test if (d["orig"] == test).any() else None, None, rng), np.nanmean)[0]
        held = d["orig"] == test
        out.append(pd.DataFrame({"video": f"e{e}-{v}", "sub": d["orig"], "y": (d["ses"] == "ses-02").astype(int),
                                 "x": r - np.nanmean(r[~held])}))
    return pd.concat(out).dropna()


def new_video(g23, seed):
    rng, hits = np.random.default_rng(seed), []
    for t in sorted({s for d in g23.values() for s in d["orig"]}):
        z = rows(g23, t, rng)
        for v in z.video[z["sub"] == t].unique():
            tr, te = z[(z["sub"] != t) & (z.video != v)], z[(z["sub"] == t) & (z.video == v)]
            clf = LogisticRegression().fit(tr[["x"]].to_numpy(), tr.y)
            hits.append(te.assign(hit=clf.predict(te[["x"]].to_numpy()) == te.y))
    h = pd.concat(hits)
    return h.groupby(["sub", "y"]).hit.mean().groupby("sub").mean()


def repetition(g23, g5, seed):
    rng = np.random.default_rng(seed)
    fit = rows(g23, None, rng)
    clf = LogisticRegression().fit(fit[["x"]].to_numpy(), fit.y)
    called = []
    for t in sorted({s for d in g5.values() for s in d["orig"]}):
        z = rows(g5, t, rng)
        z = z[z["sub"] == t]
        called.append(z.assign(called=clf.predict(z[["x"]].to_numpy())))
    return pd.concat(called).groupby(["sub", "y"]).called.mean().unstack().dropna()


def main():
    index, names = build_cache()
    i7, i8 = names.index("T7"), names.index("T8")
    g = grams(index[index.experiment.isin([2, 3, 5])],
              lambda r: (lambda x: x[:, i7] - x[:, i8])(np.load(CACHE / r.path, mmap_mode="r")))
    g23, g5 = subset(g, [2, 3]), subset(g, [5])
    out = {"label": "BBBD controls on the two-ear derivation", "n_draws": N_DRAWS}

    ba = pd.concat([new_video(g23, s) for s in range(N_DRAWS // 10)], axis=1).mean(1)
    out["new_participant_and_video"] = {"ba": float(ba.mean()), "ci95": boot(ba), "n": int(len(ba)), "n_draws": N_DRAWS // 10}
    print("new participant and video", out["new_participant_and_video"], flush=True)

    c = [repetition(g23, g5, s) for s in range(N_DRAWS)]
    first, second = (pd.concat([x[k] for x in c], axis=1).mean(1) for k in (0, 1))
    d = second - first
    out["repetition"] = {"called_distracted_first": float(first.mean()), "called_distracted_second": float(second.mean()),
                         "difference": float(d.mean()), "ci95": boot(d), "p": float(wilcoxon(d).pvalue),
                         "ba_first_vs_second": float(.5 + d.mean() / 2), "n": int(len(d))}
    print("repetition", out["repetition"], flush=True)
    rio.write_json(ROOT / "results" / "bbbd_controls.json", out)


if __name__ == "__main__":
    main()
