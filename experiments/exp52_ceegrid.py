"""cEEGrid: does one around-ear derivation with a stored group reference show which speaker was attended?

    python experiments/exp52_ceegrid.py

Section 2 of docs/bbbd_upgrade_plan.md. OpenNeuro ds004015 (Holtze et al. 2022): 36 listeners
attended to the left or the right of two simultaneous audiobooks. Only the first ten-minute block
is used, which all heard under the same presentation. The derivation is the mean of the left
electrodes minus the mean of the right ones. A held-out listener is assigned to the group whose
average recording correlates more with theirs; the larger group is subsampled to equal sizes.
"""

import sys
from pathlib import Path

import mne
import numpy as np
import pandas as pd
from joblib import Parallel, delayed

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import boot  # noqa: E402

DATA = ROOT / "Datasets" / "ds004015"
FS, SECONDS, N_DRAWS, N_PERM, N_SHIFT = 32, 600, 20, 5000, 200


def load(sub):
    f = next((DATA / sub / "eeg").glob("*_eeg.set"))
    ev = pd.read_csv(next((DATA / sub / "eeg").glob("*_events.tsv")), sep="\t")
    t0 = float(ev.onset[ev.value == "StartTrigger"].iloc[0])
    raw = mne.io.read_raw_eeglab(f, verbose="error")
    # ten seconds on either side keep the filter edges out of the block
    raw.crop(t0 - 10, t0 + SECONDS + 10).load_data(verbose="error")
    raw.filter(1, 45, verbose="error").resample(FS, verbose="error")
    x = raw.get_data()[:, 10 * FS:(10 + SECONDS) * FS] * 1e6
    # fixed amplitude rule: flat, or more than three times the median channel
    sd = 1.4826 * np.median(np.abs(x - np.median(x, 1, keepdims=True)), 1)
    good = (sd > 0.5) & (sd < 3 * np.median(sd))
    left = np.array([c.startswith("L") for c in raw.ch_names])
    y = x[good & left].mean(0) - x[good & ~left].mean(0)
    y -= y.mean()
    return y / np.linalg.norm(y), int((good & left).sum()), int((good & ~left).sum())


def balanced_accuracy(G, side, seed, C=None):
    """Per-listener share of correct assignments; C holds shifted cross-products for the control."""
    rng = np.random.default_rng(seed)
    C = G if C is None else C
    hit = np.zeros(len(side))
    for i in range(len(side)):
        pools = [np.flatnonzero((side == s) & (np.arange(len(side)) != i)) for s in (0, 1)]
        k = min(map(len, pools))
        for _ in range(N_DRAWS):
            r = []
            for p in pools:
                j = rng.choice(p, k, replace=False)
                r.append(C[i, j].sum() / np.sqrt(G[np.ix_(j, j)].sum()))
            hit[i] += (r[1] > r[0]) == side[i]
    return hit / N_DRAWS


def ba(hit, side):
    return float((hit[side == 0].mean() + hit[side == 1].mean()) / 2)


def main():
    info = pd.read_csv(DATA / "participants.tsv", sep="\t")
    side = (info.attended_ch == "right").to_numpy().astype(int)
    X, nl, nr = zip(*Parallel(n_jobs=4)(delayed(load)(s) for s in info.participant_id))
    X = np.stack(X)
    print("good electrodes left", nl, "right", nr, flush=True)
    G = X @ X.T
    hit = balanced_accuracy(G, side, 0)
    obs = ba(hit, side)

    def permuted(seed):
        s = np.random.default_rng(seed).permutation(side)
        return ba(balanced_accuracy(G, s, seed), s)

    def shifted(seed):
        k = int(np.random.default_rng(seed).integers(10 * FS, X.shape[1] - 10 * FS))
        return ba(balanced_accuracy(G, side, seed, X @ np.roll(X, k, 1).T), side)

    null = np.array(Parallel(n_jobs=-1)(delayed(permuted)(s) for s in range(1, N_PERM + 1)))
    shift = np.array(Parallel(n_jobs=4)(delayed(shifted)(s) for s in range(N_SHIFT)))
    rng = np.random.default_rng(0)
    bs = [np.mean([rng.choice(hit[side == s], (side == s).sum()).mean() for s in (0, 1)]) for _ in range(5000)]

    own, other = [], []
    for i in range(len(side)):
        for s, store in ((side[i], own), (1 - side[i], other)):
            j = np.flatnonzero((side == s) & (np.arange(len(side)) != i))
            store.append(G[i, j].sum() / np.sqrt(G[np.ix_(j, j)].sum()))
    d = np.array(own) - np.array(other)
    out = {"label": "ds004015: attended speaker from one around-ear derivation and a stored group reference",
           "n": len(side), "n_right": int(side.sum()), "good_left": nl, "good_right": nr,
           "ba": obs, "ci95": [float(v) for v in np.percentile(bs, [2.5, 97.5])],
           "p_permutation": float((1 + (null >= obs).sum()) / (N_PERM + 1)), "null_mean": float(null.mean()),
           "null_95": float(np.percentile(null, 95)),
           "shifted_reference": {"mean": float(shift.mean()), "p95": float(np.percentile(shift, 95))},
           "isc_same_group": {"mean": float(np.mean(own)), "ci95": boot(pd.Series(own))},
           "isc_other_group": {"mean": float(np.mean(other)), "ci95": boot(pd.Series(other))},
           "isc_difference": {"mean": float(d.mean()), "ci95": boot(pd.Series(d))},
           "n_perm": N_PERM, "n_shift": N_SHIFT}
    print({k: v for k, v in out.items() if not k.startswith("good")}, flush=True)
    rio.write_json(ROOT / "results" / "ceegrid.json", out)


if __name__ == "__main__":
    main()
