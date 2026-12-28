"""Ear-SAAD: is the two-ear signal of the BBBD analysis present in electrodes in and around the ear?

    python experiments/exp50_ear_saad.py

Section 1 of docs/bbbd_upgrade_plan.md. Fifteen listeners attended to the same six ten-minute
lecture excerpts while scalp, around-ear and in-ear EEG were recorded together (Geirnaert et al.
2025, Zenodo 16536441; authors' preprocessed release, 1-9 Hz at 20 Hz). There is no distracted
condition, so attention detection cannot be tested here.

Each derivation is the mean of the left electrodes minus the mean of the right ones, so the
recording reference cancels. Samples the authors rejected are NaN and are left out pairwise.
"""

import sys
from pathlib import Path

import numpy as np
import scipy.io as sio
from scipy.stats import wilcoxon

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import boot  # noqa: E402

DATA = ROOT / "Datasets" / "Ear-SAAD" / "preprocessedData"
FS, MINUTES, N_PERM, N_SHIFT = 20, 9, 10000, 1000
SIDES = {"scalp T7-T8": (["T7"], ["T8"]),
         "in-ear": ([f"EL{c}" for c in "ABCEIT"], [f"ER{c}" for c in "ABCEIT"]),
         "around-ear": ([f"cEL{i}" for i in range(1, 10)], [f"cER{i}" for i in range(1, 11)])}
rng = np.random.default_rng(0)


def corr(a, b):
    ok = ~np.isnan(a) & ~np.isnan(b)
    # a fifth of the excerpt is the least that is treated as a measurement
    if ok.sum() < 0.2 * len(a):
        return np.nan
    return np.corrcoef(a[ok], b[ok])[0, 1]


def nanmean(x, axis):
    n = (~np.isnan(x)).sum(axis)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n > 0, np.nansum(x, axis) / n, np.nan)


def load():
    """Signals as (derivation, participant, excerpt, time); excerpts are identified by the attended envelope."""
    L = FS * 60 * MINUTES
    templates, X = [], np.full((len(SIDES), 15, 6, L), np.nan)
    for s in range(15):
        d = sio.loadmat(DATA / f"dataSubject{s + 1}.mat", squeeze_me=True)
        ch = list(d["channels"])
        for eeg, env, att in zip(d["eegTrials"], d["envelopes"], d["attSpeaker"]):
            e = env[:L, int(att) - 1]
            r = [np.corrcoef(e, t)[0, 1] for t in templates]
            if not r or max(r) < 0.5:
                templates.append(e)
                r = [np.corrcoef(e, t)[0, 1] for t in templates]
            k = int(np.argmax(r))
            assert np.isnan(X[:, s, k]).all(), f"excerpt {k} twice for participant {s + 1}"
            for i, (left, right) in enumerate(SIDES.values()):
                y = (nanmean(eeg[:L][:, [ch.index(c) for c in left]], 1)
                     - nanmean(eeg[:L][:, [ch.index(c) for c in right]], 1))
                X[i, s, k] = (y - np.nanmean(y)) / np.nanstd(y) if not np.isnan(y).all() else np.nan
    assert len(templates) == 6, f"{len(templates)} attended excerpts found"
    return X


def matches(X):
    """C[s, k, m]: participant s listening to excerpt k against the mean of the others on excerpt m."""
    C = np.full((15, 6, 6), np.nan)
    for s in range(15):
        ref = nanmean(np.delete(X, s, 0), 0)
        for k in range(6):
            C[s, k] = [corr(X[s, k], ref[m]) for m in range(6)]
    return C


def main():
    X = load()
    out = {"label": "Ear-SAAD: excerpt matching and ISC per derivation", "n_participants": 15, "minutes": MINUTES, "chance": 1 / 6}
    for i, name in enumerate(SIDES):
        C = matches(X[i])
        valid = ~np.isnan(C).any(2)
        best = np.where(valid, np.nanargmax(np.where(valid[..., None], C, 0), 2), -1)
        used = np.flatnonzero(valid.any(1))
        acc = np.array([(best[s] == np.arange(6))[valid[s]].mean() for s in used])
        null = np.empty(N_PERM)
        for p in range(N_PERM):
            # which excerpt a recording belongs to is permuted within the participant
            null[p] = np.mean([(best[s] == rng.permutation(6))[valid[s]].mean() for s in used])
        isc = np.array([np.nanmean(np.diagonal(C[s])) for s in used])
        shifted = np.empty(N_SHIFT)
        refs = [nanmean(np.delete(X[i], s, 0), 0) for s in range(15)]
        for p in range(N_SHIFT):
            h = rng.integers(FS * 30, X.shape[-1] - FS * 30)
            shifted[p] = np.mean([np.nanmean([corr(X[i, s, k], np.roll(refs[s][k], h)) for k in range(6) if valid[s, k]]) for s in used])
        out[name] = {"n": int(len(used)), "recordings": int(valid.sum()), "rejected_samples": float(np.isnan(X[i]).mean()),
                     "matching_accuracy": float(acc.mean()), "ci95": boot(acc),
                     "p_permutation": float((1 + (null >= acc.mean()).sum()) / (N_PERM + 1)),
                     "isc": float(isc.mean()), "isc_ci95": boot(isc),
                     "isc_p_shift": float((1 + (shifted >= isc.mean()).sum()) / (N_SHIFT + 1)),
                     "per_participant": {int(s) + 1: [float(a), float(r)] for s, a, r in zip(used, acc, isc)}}
        print(name, {k: v for k, v in out[name].items() if k != "per_participant"}, flush=True)
    for i, name in list(enumerate(SIDES))[1:]:
        r = np.array([np.nanmean([corr(X[0, s, k], X[i, s, k]) for k in range(6)]) for s in range(15)])
        r = r[~np.isnan(r)]
        out[name]["r_with_scalp"] = {"mean": float(r.mean()), "ci95": boot(r), "min": float(r.min()), "max": float(r.max()),
                                     "n": int(len(r)), "p": float(wilcoxon(r).pvalue)}
        print(name, "with T7-T8", out[name]["r_with_scalp"], flush=True)
    rio.write_json(ROOT / "results" / "ear_saad.json", out)


if __name__ == "__main__":
    main()
