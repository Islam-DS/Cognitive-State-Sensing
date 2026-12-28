"""Around-ear result by source study, and paired differences between two-ear ISC and every comparator.

    python experiments/exp61_revision.py

Section 7 of docs/bbbd_upgrade_plan.md, exploratory. ds004015 pools listeners of two studies, so the
attended speaker is also decoded with references from the other study only, and from the same study only.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import wilcoxon

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import boot  # noqa: E402
from exp43_bbbd_corrca import build_cache  # noqa: E402
from exp47_bbbd_foldwise import fold_ba  # noqa: E402
from exp48_bbbd_omission import corrca_groups  # noqa: E402
from exp57_followup import DATA, load_blocks  # noqa: E402

N_DRAWS, N_PERM = 20, 5000
BLOCKS = ROOT / "Datasets" / "derived" / "ds004015_blocks.npy"


def assign(G, chosen, side, study, source, seed):
    """Share of draws in which each listener is assigned to the attended side; `source` limits the references."""
    rng, everyone = np.random.default_rng(seed), np.arange(len(side))
    hit = np.zeros(len(side))
    for i in everyone:
        allowed = everyone != i
        if source != "all":
            allowed &= (study == study[i]) if source == "same" else (study != study[i])
        r = np.zeros((N_DRAWS, 2))
        for b in chosen[i]:
            pools = [np.flatnonzero(allowed & (side == s) & ~np.isnan(np.diagonal(G[b]))) for s in (0, 1)]
            k = min(map(len, pools))
            if k == 0:
                continue  # a relabelling can leave one side of a small group without listeners
            for s, pool in enumerate(pools):
                # k random members of the pool per draw, one draw per row
                j = pool[np.argsort(rng.random((N_DRAWS, len(pool))), 1)[:, :k]]
                r[:, s] += G[b][i, j].sum(1) / np.sqrt(G[b][j[:, :, None], j[:, None, :]].sum((1, 2)))
        hit[i] = ((r[:, 1] > r[:, 0]) == side[i]).mean()
    return hit


def ba(hit, side):
    return float((hit[side == 0].mean() + hit[side == 1].mean()) / 2)


def scores(hit, side, study):
    return {"all": ba(hit, side), **{s: ba(hit[study == s], side[study == s]) for s in np.unique(study)}}


def permuted(G, chosen, side, study, source, seeds):
    out = []
    for seed in seeds:
        rng, s = np.random.default_rng(seed), side.copy()
        for g in np.unique(study):
            s[study == g] = rng.permutation(side[study == g])
        out.append(scores(assign(G, chosen, s, study, source, seed), s, study))
    return out


def by_study(pool):
    info = pd.read_csv(DATA / "participants.tsv", sep="\t")
    side, study = (info.attended_ch == "right").to_numpy().astype(int), info.orig_study.to_numpy()
    blocks = info[["first_bl", "second_bl", "third_bl"]].to_numpy() - 1
    if not BLOCKS.exists():
        BLOCKS.parent.mkdir(exist_ok=True)
        np.save(BLOCKS, np.stack(pool(delayed(load_blocks)(s) for s in info.participant_id)))
    X = np.load(BLOCKS)
    G, rng = [X[:, b] @ X[:, b].T for b in range(5)], np.random.default_rng(0)
    out = {"listeners": {s: {"left": int(((study == s) & (side == 0)).sum()), "right": int(((study == s) & (side == 1)).sum())}
                         for s in np.unique(study)}}
    for minutes, chosen in (("10", blocks[:, :1]), ("30", blocks)):
        for source in ("all", "other", "same"):
            hit = assign(G, chosen, side, study, source, 0)
            null = pd.DataFrame(sum(pool(delayed(permuted)(G, chosen, side, study, source, range(s, s + 100)) for s in range(1, N_PERM, 100)), []))
            res = {}
            for g, v in scores(hit, side, study).items():
                m = np.ones(len(side), bool) if g == "all" else study == g
                bs = [np.mean([rng.choice(h, len(h)).mean() for h in (hit[m & (side == 0)], hit[m & (side == 1)])]) for _ in range(5000)]
                res[g] = {"ba": v, "ci95": [float(q) for q in np.percentile(bs, [2.5, 97.5])],
                          "p_permutation": float((1 + (null[g] >= v - 1e-12).sum()) / (N_PERM + 1)), "n": int(m.sum())}
            out[f"{minutes}_min_references_{source}"] = res
            print(minutes, source, res, flush=True)
    return out


def paired():
    def js(name):
        return json.loads((ROOT / "results" / f"{name}.json").read_text())
    ear = pd.Series(js("bbbd_omission")["two_ear_averaged"]["per_subject"])
    index = build_cache()[0]
    other = {"trees": js("bbbd_practical")["crosshead_T7T8"]["decoder_attention"]["loso"]["per_subject"],
             "eegnet": js("bbbd_eegnet")["loso"]["per_subject"], "eegnet_tuned": js("bbbd_tuned_eegnet")["per_subject"],
             "riemann": js("bbbd_tuned_riemann")["per_subject"],
             "corrca": fold_ba(corrca_groups(index[index.experiment.isin([2, 3])]), agg=np.sum, within=True)}
    out = {}
    for name, d in other.items():
        x = (ear - pd.Series(d)).dropna()
        out[name] = {"mean": float(x.mean()), "ci95": boot(x), "p": float(wilcoxon(x).pvalue), "n": len(x)}
    # on the recordings that also have gaze, from exp54, which reports the opposite sign
    for name, key in (("eyes", "eyes_minus_ear"), ("eyes_and_ear", "both_minus_ear")):
        d = js("bbbd_eyes")[key]
        out[name] = {"mean": -d["mean"], "ci95": [-d["ci95"][1], -d["ci95"][0]], "p": d["p"], "n": js("bbbd_eyes")["n"]}
    return out


if __name__ == "__main__":
    out = {"label": "Around-ear result by source study; paired differences from two-ear ISC", "paired": paired()}
    print(out["paired"], flush=True)
    with Parallel(n_jobs=8) as pool:
        out["ds004015"] = by_study(pool)
    rio.write_json(ROOT / "results" / "bbbd_revision.json", out)
