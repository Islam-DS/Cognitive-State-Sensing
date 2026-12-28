"""BBBD: sensitivity of the two-ear accuracy to which training participant is left out of the
held-out participant's reference.

    python experiments/exp48_bbbd_omission.py

In exp47 the held-out participant's reference leaves out one training participant, drawn at
random separately for each recording (that is, for each video), so that test and training
references have the same size. The training features, the centring and the threshold of a fold
do not depend on that draw; only the held-out participant's ISC does. Here the draw is varied:
A. 100 further seeds of the same per-recording draw;
B. every possible omission, with the same training participant left out of every video of the
   fold, giving each held-out participant's accuracy for each omitted participant;
C. no omission, the held-out reference one participant larger than the training references.
D. the accuracy averaged over draws: each participant's balanced accuracy averaged over 100
   seeded draws, for the two-ear derivation and 64-channel CorrCA. These are the figures the
   paper reports, so that no single draw is chosen.
"""

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import boot  # noqa: E402
from exp43_bbbd_corrca import CACHE, build_cache  # noqa: E402
from exp47_bbbd_foldwise import corrca_groups, fold_ba, grams, isc  # noqa: E402

warnings.filterwarnings("ignore", "Mean of empty slice")


def per_omission(groups):
    """For each held-out participant A and each training participant B, A's balanced accuracy
    when B is left out of A's reference in every video."""
    exp_of = {o: d["exp"] for d in groups.values() for o in d["orig"]}
    rows = []
    for t in sorted(exp_of):
        tr_x, tr_y, test = [], [], []
        for g, d in groups.items():
            held = d["orig"] == t
            r = isc(d["G"], _train_only(d, t), np.nanmean)[0]
            y = (d["ses"] == "ses-02").astype(int)
            ok = ~np.isnan(r)
            mu = r[ok & ~held].mean()
            tr_x.append(r[ok & ~held] - mu)
            tr_y.append(y[ok & ~held])
            if held.any():
                test.append((d, mu))
        clf = LogisticRegression().fit(np.concatenate(tr_x)[:, None], np.concatenate(tr_y))
        others = sorted(o for o in exp_of if o != t and exp_of[o] == exp_of[t])
        for b in others:
            x, y = [], []
            for d, mu in test:
                M = _train_only(d, t)
                M[:, d["orig"] == b] = False
                i = np.flatnonzero(d["orig"] == t)
                r = isc(d["G"], M, np.nanmean)[0][i]
                x += list(r - mu)
                y += list((d["ses"][i] == "ses-02").astype(int))
            x, y = np.array(x), np.array(y)
            ok = ~np.isnan(x)
            hit = clf.predict(x[ok, None]) == y[ok]
            rows.append({"held_out": t, "omitted": b,
                         "ba": pd.Series(hit).groupby(y[ok]).mean().mean()})
    return pd.DataFrame(rows)


def _train_only(d, t):
    """Membership with the held-out participant excluded but no extra omission; the training
    rows of this matrix are the exp47 training features, the held-out rows are replaced later."""
    M = d["orig"][:, None] != d["orig"][None, :]
    ref = "ses-01" if (d["ses"] == "ses-01").any() else d["ses"][0]
    return M & (d["ses"] == ref)[None, :] & (d["orig"] != t)[None, :]


def main():
    index, names = build_cache()
    i7, i8 = names.index("T7"), names.index("T8")
    i23 = index[index.experiment.isin([2, 3])]
    g23 = grams(i23, lambda r: (lambda x: x[:, i7] - x[:, i8])(np.load(CACHE / r.path, mmap_mode="r")))
    out = {"label": "BBBD two-ear accuracy against the choice of omitted reference participant"}

    draws = pd.concat([fold_ba(g23, rng=np.random.default_rng(s)) for s in range(100)], axis=1)
    seeds = draws.mean().to_numpy()
    ba = draws.mean(1)
    out["two_ear_averaged"] = {"isc_loso_ba": float(ba.mean()), "ba_ci95": boot(ba), "n": int(len(ba)),
                               "per_subject": {str(k): float(v) for k, v in ba.items()}}
    cc = corrca_groups(i23)
    ba_cc = pd.concat([fold_ba(cc, agg=np.sum, within=True, rng=np.random.default_rng(s)) for s in range(100)], axis=1).mean(1)
    out["corrca_averaged"] = {"isc_loso_ba": float(ba_cc.mean()), "ba_ci95": boot(ba_cc), "n": int(len(ba_cc))}
    print("averaged", out["two_ear_averaged"], out["corrca_averaged"], flush=True)
    out["random_seeds"] = {"n": 100, "mean_ba": float(seeds.mean()), "sd": float(seeds.std(ddof=1)),
                           "min": float(seeds.min()), "max": float(seeds.max())}
    print("seeds", out["random_seeds"], flush=True)

    om = per_omission(g23)
    # per held-out participant: accuracy at the least and most favourable omission; averaging
    # over omitted participants instead would mix in the difference between experiments
    per = om.groupby("held_out").ba.agg(["min", "max"])
    spread = per["max"] - per["min"]
    out["all_omissions"] = {"n_pairs": int(len(om)), "mean_ba": float(om.ba.mean()),
                            "mean_of_worst": float(per["min"].mean()), "mean_of_best": float(per["max"].mean()),
                            "share_participants_unchanged": float((spread == 0).mean()),
                            "median_within_participant_range": float(spread.median())}
    print("all omissions", out["all_omissions"], flush=True)

    # no omission: the held-out reference keeps every training participant
    exp_of = {o: d["exp"] for d in g23.values() for o in d["orig"]}
    hits = []
    for t in sorted(exp_of):
        tr_x, tr_y, te = [], [], []
        for d in g23.values():
            held = d["orig"] == t
            r = isc(d["G"], _train_only(d, t), np.nanmean)[0]
            y = (d["ses"] == "ses-02").astype(int)
            ok = ~np.isnan(r)
            mu = r[ok & ~held].mean()
            tr_x.append(r[ok & ~held] - mu)
            tr_y.append(y[ok & ~held])
            te.append(pd.DataFrame({"x": r[ok & held] - mu, "y": y[ok & held]}))
        clf = LogisticRegression().fit(np.concatenate(tr_x)[:, None], np.concatenate(tr_y))
        te = pd.concat(te)
        hit = clf.predict(te[["x"]].to_numpy()) == te.y.to_numpy()
        hits.append(pd.Series(hit).groupby(te.y.to_numpy()).mean().mean())
    out["no_omission"] = {"mean_ba": float(np.mean(hits))}
    print("no omission", out["no_omission"], flush=True)
    rio.write_json(ROOT / "results" / "bbbd_omission.json", out)


if __name__ == "__main__":
    main()
