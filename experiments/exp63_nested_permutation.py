"""Permutation test of the accuracy that repeats the choice of the ear signal.

    python experiments/exp63_nested_permutation.py

Section 9 of docs/bbbd_upgrade_plan.md. exp47 permutes the conditions with the two-ear signal fixed; here
the nested choice of exp62 is part of what is permuted. A reference is a sum of recordings, so leaving
participants out of it only subtracts entries of the Gram matrix. That gives the ISC of every recording for
every pair of an outer and an inner test participant without rebuilding any reference.
"""

import sys
from pathlib import Path

import numpy as np
from joblib import Parallel, delayed
from numba import njit
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
import exp47_bbbd_foldwise as exp47  # noqa: E402
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import boot  # noqa: E402
from exp43_bbbd_corrca import CACHE, build_cache  # noqa: E402
from exp45_bbbd_reference import REF_SES  # noqa: E402
from exp62_selection import SIGNALS, without  # noqa: E402

N_PERM = 10000


@njit(cache=True)
def correlation(G, A, Q, i, out):
    """ISC of recording i with the attentive recordings except those in `out` (-1 for none), mean over channels."""
    total, n = 0.0, 0
    for c in range(G.shape[0]):
        num, den = A[c, i], Q[c]
        for a in out:
            if a >= 0:
                num -= G[c, i, a]
                den -= 2 * A[c, a]
                for b in out:
                    if b >= 0:
                        den += G[c, a, b]
        d = G[c, i, i] * den
        if d > 0:
            total += num / np.sqrt(d)
            n += 1
    return total / n if n else np.nan


@njit(cache=True)
def threshold(x, y, n):
    """Weight and intercept of scikit-learn's default logistic regression (L2, C = 1), by Newton steps."""
    w = b = 0.0
    for _ in range(50):
        gw, gb, hww, hwb, hbb = w, 0.0, 1.0, 0.0, 0.0
        for k in range(n):
            p = 1 / (1 + np.exp(-(w * x[k] + b)))
            r, v = p - y[k], p * (1 - p)
            gw += r * x[k]
            gb += r
            hww += v * x[k] * x[k]
            hwb += v * x[k]
            hbb += v
        det = hww * hbb - hwb * hwb
        dw, db = (hbb * gw - hwb * gb) / det, (hww * gb - hwb * gw) / det
        w, b = w - dw, b - db
        if abs(dw) + abs(db) < 1e-10:
            break
    return w, b


@njit(cache=True)
def accuracy(Gs, part, y, n_part, outer, first_only):
    """Balanced accuracy of each participant with participant `outer` (-1 for none) absent from the data.
    The held-out viewer's reference omits one more viewer: each in turn, or only the first."""
    V = len(Gs)
    refs, As, Qs = [], [], []
    for v in range(V):
        G, ref = Gs[v], np.full(n_part + 1, -1)
        for i in range(len(part[v])):
            if y[v][i] == 0:
                ref[part[v][i]] = i
        A, Q = np.zeros(G.shape[:2]), np.zeros(G.shape[0])
        for c in range(G.shape[0]):
            for j in ref:
                if j >= 0:
                    for i in range(G.shape[1]):
                        A[c, i] += G[c, i, j]
            for j in ref:
                if j >= 0:
                    Q[c] += A[c, j]
        refs.append(ref)
        As.append(A)
        Qs.append(Q)
    size = 0
    for v in range(V):
        size += len(part[v])
    x, lab, mu, ba = np.empty(size), np.empty(size), np.empty(V), np.full(n_part, np.nan)
    out3, out4 = np.empty(3, np.int64), np.empty(4, np.int64)
    for t in range(n_part):
        if t == outer:
            continue
        n = 0
        for v in range(V):
            ref, start, s = refs[v], n, 0.0
            for i in range(len(part[v])):
                p = part[v][i]
                if p == t or p == outer:
                    continue
                out3[0], out3[1], out3[2] = ref[p], ref[t], ref[outer]
                r = correlation(Gs[v], As[v], Qs[v], i, out3)
                if not np.isnan(r):
                    x[n], lab[n] = r, y[v][i]
                    s += r
                    n += 1
            mu[v] = s / (n - start)
            x[start:n] -= mu[v]
        w, b = threshold(x, lab, n)
        hit, count = np.zeros(2), np.zeros(2)
        for v in range(V):
            ref = refs[v]
            for i in range(len(part[v])):
                if part[v][i] != t:
                    continue
                h, m = 0, 0
                for j in range(len(part[v])):
                    p = part[v][j]
                    if y[v][j] == 1 or p == t or p == outer:
                        continue
                    out4[0], out4[1], out4[2], out4[3] = ref[t], ref[outer], j, -1
                    r = correlation(Gs[v], As[v], Qs[v], i, out4)
                    if not np.isnan(r):
                        h += (w * (r - mu[v]) + b > 0) == (y[v][i] == 1)
                        m += 1
                    if first_only:
                        break
                if m:
                    hit[y[v][i]] += h / m
                    count[y[v][i]] += 1
        s, m = 0.0, 0
        for k in range(2):
            if count[k]:
                s += hit[k] / count[k]
                m += 1
        ba[t] = s / m
    return ba


def load():
    """Gram matrices per signal and video (channels, n, n), participant numbers and conditions."""
    index, names = build_cache()
    index = index[index.experiment.isin([2, 3])]
    groups = {}
    for s, pairs in SIGNALS.items():
        i, j = ([names.index(p[k]) for p in pairs] for k in (0, 1))
        groups[s] = exp47.grams(index, lambda r: (lambda x: x[:, i] - x[:, j])(np.load(CACHE / r.path, mmap_mode="r")))
    return groups


def arrays(groups):
    first = next(iter(groups.values()))
    ids = sorted({o for d in first.values() for o in d["orig"]})
    part = tuple(np.array([ids.index(o) for o in d["orig"]]) for d in first.values())
    y = tuple((d["ses"] != REF_SES).astype(np.int64) for d in first.values())
    for p, c in zip(part, y):
        assert len(set(zip(p, c))) == len(p) and set(c) == {0, 1}
    return ids, part, y, [tuple(np.ascontiguousarray(d["G"][0]) for d in g.values()) for g in groups.values()]


def nested(Gs, part, y, n):
    """Accuracy of each participant under the signal chosen from the others, and the signal chosen."""
    inner = np.array([[np.nanmean(accuracy(G, part, y, n, t, False)) for t in range(n)] for G in Gs])
    outer = np.array([accuracy(G, part, y, n, -1, False) for G in Gs])
    choice = inner.argmax(0)
    return outer[choice, np.arange(n)], choice, outer


def permuted(Gs, part, y, n, seeds):
    out = []
    for s in seeds:
        swap = np.random.default_rng(s).random(n) < 0.5
        ba, choice, outer = nested(Gs, part, tuple(np.where(swap[p], 1 - c, c) for p, c in zip(part, y)), n)
        out.append([ba.mean(), *outer.mean(1), *np.bincount(choice, minlength=3)])
    return out


class First:
    """Stands in for the random generator of fold_ba and always takes the first viewer."""
    def choice(self, a, *_, **__):
        return a[0]


def check(groups, ids, part, y, Gs):
    """The fast accuracies equal those of exp47, with and without an absent participant, in true and swapped labels.
    scikit-learn's default tolerance stops short of the optimum when the labels are swapped, so it is tightened here."""
    exp47.LogisticRegression = lambda: LogisticRegression(tol=1e-10, max_iter=10000)
    worst = 0.0
    for seed in (None, 1, 2):
        swap = np.zeros(len(ids), bool) if seed is None else np.random.default_rng(seed).random(len(ids)) < 0.5
        c = tuple(np.where(swap[p], 1 - k, k) for p, k in zip(part, y))
        for (s, g), G in zip(groups.items(), Gs):
            f = {k: {**d, "ses": np.where(v == 1, "ses-02", REF_SES)} for (k, d), v in zip(g.items(), c)}
            for t in (-1, 0, 30):
                slow = exp47.fold_ba(f if t < 0 else without(f, ids[t]), rng=First())
                fast = accuracy(G, part, c, len(ids), t, True)
                worst = max(worst, np.abs(slow.to_numpy() - fast[[ids.index(i) for i in slow.index]]).max())
    return float(worst)


def main():
    groups = load()
    ids, part, y, Gs = arrays(groups)
    worst = check(groups, ids, part, y, Gs)
    print("largest difference from exp47", worst, flush=True)
    assert worst < 1e-12
    ba, choice, outer = nested(Gs, part, y, len(ids))
    names = list(groups)
    out = {"label": "exp63 permutation test of the nested choice of signal", "n": len(ids), "n_perm": N_PERM,
           "nested": {"ba": float(ba.mean()), "ci95": boot(ba), "chosen": {s: int((choice == k).sum()) for k, s in enumerate(names)}},
           "fixed": {s: float(outer[k].mean()) for k, s in enumerate(names)}}
    print(out, flush=True)
    if "--time" in sys.argv:
        import time
        t0 = time.time()
        permuted(Gs, part, y, len(ids), range(1, 6))
        return print("seconds per permutation", (time.time() - t0) / 5)
    null = np.array(sum(Parallel(n_jobs=8, verbose=1)(delayed(permuted)(Gs, part, y, len(ids), range(s, s + 25))
                                                      for s in range(1, N_PERM + 1, 25)), []))
    p = lambda x, obs: float((1 + (x >= obs - 1e-12).sum()) / (N_PERM + 1))  # noqa: E731
    out["nested"] |= {"p_permutation": p(null[:, 0], ba.mean()), "null_mean": float(null[:, 0].mean()),
                      "null_95": float(np.percentile(null[:, 0], 95)), "null_max": float(null[:, 0].max()),
                      "null_share_chosen": dict(zip(names, map(float, null[:, 4:].mean(0) / len(ids))))}
    out["p_fixed"] = {s: p(null[:, 1 + k], outer[k].mean()) for k, s in enumerate(names)}
    print(out, flush=True)
    rio.write_json(ROOT / "results" / "bbbd_nested_permutation.json", out)


if __name__ == "__main__":
    main()
