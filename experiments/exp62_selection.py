"""Selection of the ear signal inside cross-validation, and around-ear references without beamforming.

    python experiments/exp62_selection.py selection
    python experiments/exp62_selection.py omnidirectional

Section 8 of docs/bbbd_upgrade_plan.md, exploratory. The two-ear derivation became the main attention
signal after results had been seen. Here the derivation is chosen for every test participant from the
other participants, and the comparison of distraction with repetition is corrected for that choice.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import boot  # noqa: E402
from exp43_bbbd_corrca import CACHE, build_cache  # noqa: E402
from exp45_bbbd_reference import paired  # noqa: E402
from exp47_bbbd_foldwise import fold_ba, grams, table  # noqa: E402
from exp57_followup import DATA  # noqa: E402
from exp61_revision import BLOCKS, N_PERM, assign, ba, permuted, scores  # noqa: E402

SIGNALS = {"one ear, T7-TP7 and T8-TP8": [("T7", "TP7"), ("T8", "TP8")],
           "one ear, FT7-TP7 and FT8-TP8": [("FT7", "TP7"), ("FT8", "TP8")],
           "two ears, T7-T8": [("T7", "T8")]}
N_DRAWS = 100


def without(groups, t):
    """The same recordings without participant t."""
    out = {}
    for g, d in groups.items():
        k = d["orig"] != t
        out[g] = {**{n: d[n][k] for n in ("orig", "sub", "ses")}, "exp": d["exp"], "G": d["G"][:, :, k][:, :, :, k]}
    return out


def inner(groups, t):
    return t, fold_ba(without(groups, t)).mean()


def excess(ranks, a):
    """Standardised Mann-Whitney statistic per derivation, for the participants marked in `a`."""
    n, m = a.sum(), (~a).sum()
    return (ranks[a].sum(0) - n * (n + m + 1) / 2) / np.sqrt(n * m * (n + m + 1) / 12)


def selection(pool):
    index, names = build_cache()
    acc, inn, drop = {}, {}, {}
    for s, pairs in SIGNALS.items():
        i, j = ([names.index(p[k]) for p in pairs] for k in (0, 1))
        g = grams(index[index.experiment.isin([2, 3, 5])], lambda r: (lambda x: x[:, i] - x[:, j])(np.load(CACHE / r.path, mmap_mode="r")))
        g23 = {k: d for k, d in g.items() if d["exp"] != 5}
        acc[s] = sum(pool(delayed(fold_ba)(g23, rng=np.random.default_rng(q)) for q in range(N_DRAWS))) / N_DRAWS
        inn[s] = pd.Series(dict(pool(delayed(inner)(g23, t) for t in acc[s].index)))
        t = table(g, "attentive")
        drop[s] = pd.concat([paired(t, [2, 3]), paired(t, [5])])
        print(s, "accuracy", acc[s].mean(), flush=True)
    acc, inn, drop = pd.DataFrame(acc), pd.DataFrame(inn), pd.DataFrame(drop)
    distracted = ~drop.index.str.startswith("e5")
    rule_b = pd.Series({t: drop.columns[np.argmax(excess(rankdata(drop[k].to_numpy(), axis=0), distracted[k]))]
                        for t in acc.index for k in [drop.index != t]})
    out = {"fixed": {s: {"ba": float(acc[s].mean()), "ci95": boot(acc[s])} for s in acc}, "n": len(acc)}
    for name, choice in (("inner_accuracy", inn.idxmax(axis=1)), ("excess_over_repetition", rule_b)):
        x = pd.Series({t: acc.loc[t, choice[t]] for t in acc.index})
        out[name] = {"ba": float(x.mean()), "ci95": boot(x), "chosen": choice.value_counts().to_dict()}
    ranks, rng = rankdata(drop.to_numpy(), axis=0), np.random.default_rng(0)
    obs = excess(ranks, distracted)
    null = np.array([np.abs(excess(ranks, rng.permutation(distracted))).max() for _ in range(10000)])
    out["distraction_over_repetition"] = {"z": dict(zip(drop.columns, map(float, obs))), "drop_distraction": drop[distracted].mean().to_dict(),
                                          "drop_repetition": drop[~distracted].mean().to_dict(),
                                          "p_adjusted_for_selection": float((1 + (null >= np.abs(obs).max()).sum()) / 10001)}
    return out


def omnidirectional(pool):
    info = pd.read_csv(DATA / "participants.tsv", sep="\t")
    side, study = (info.attended_ch == "right").to_numpy().astype(int), info.orig_study.to_numpy()
    blocks, X = info[["first_bl", "second_bl", "third_bl"]].to_numpy() - 1, np.load(BLOCKS)
    # con_order gives the presentation of blocks 2 to 5; block 1 and the whole of the first study were omnidirectional
    beam = np.array([[False] + ([c == "B" for c in o] if len(str(o)) == 4 else [False] * 4) for o in info.con_order])
    assert beam.sum() == 2 * (study == "holtze2021").sum() and not np.take_along_axis(beam, blocks, 1).any()
    X[beam] = np.nan
    G = [X[:, b] @ X[:, b].T for b in range(5)]
    out = {"references_per_block": {b + 1: int((~np.isnan(np.diagonal(G[b]))).sum()) for b in range(5)}}
    for source in ("all", "other", "same"):
        hit, rng = assign(G, blocks, side, study, source, 0), np.random.default_rng(0)
        null = pd.DataFrame(sum(pool(delayed(permuted)(G, blocks, side, study, source, range(s, s + 100)) for s in range(1, N_PERM, 100)), []))
        bs = [np.mean([rng.choice(h, len(h)).mean() for h in (hit[side == 0], hit[side == 1])]) for _ in range(5000)]
        out[source] = {"ba": ba(hit, side), "ci95": [float(q) for q in np.percentile(bs, [2.5, 97.5])],
                       "p_permutation": float((1 + (null["all"] >= ba(hit, side) - 1e-12).sum()) / (N_PERM + 1)),
                       "by_study": scores(hit, side, study)}
        print(source, out[source], flush=True)
    return out


if __name__ == "__main__":
    part = sys.argv[1]
    with Parallel(n_jobs=4) as pool:
        out = {"selection": selection, "omnidirectional": omnidirectional}[part](pool)
    print(out)
    rio.write_json(ROOT / "results" / f"bbbd_{part}.json", {"label": f"exp62 {part}", **out})
