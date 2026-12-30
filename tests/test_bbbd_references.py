"""No reference may contain the held-out participant or the viewer's own recordings.

    python tests/test_bbbd_references.py

Checks the reference builder shared by exp47, exp48, exp51, exp54 and exp57 on random designs, and that the
around-ear assignment of exp61 respects its source-study rule. Also checks that the nested choice of signal (exp63)
does not change for a participant whose own EEG and labels are replaced.
"""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
from exp47_bbbd_foldwise import fold_hits, members  # noqa: E402
from exp61_revision import assign  # noqa: E402
from exp63_nested_permutation import nested  # noqa: E402

rng = np.random.default_rng(0)
for _ in range(200):
    n = int(rng.integers(6, 30))
    orig, ses = np.repeat([f"s{i}" for i in range(n)], 2), np.tile(["ses-01", "ses-02"], n)
    keep = np.sort(rng.choice(2 * n, int(1.8 * n), replace=False))
    orig, ses = orig[keep], ses[keep]
    t = rng.choice(orig)
    M = members(orig, ses, "attentive", t, None, rng)
    assert not M[:, orig == t].any(), "held-out participant used in a reference"
    assert not (M & (orig[:, None] == orig[None, :])).any(), "own recording used in a reference"
    assert not M[:, ses == "ses-02"].any(), "distracted recording used in the attentive reference"

# listeners of study B carry only noise of their own, so references limited to study A must ignore changes in study B
side, study = np.tile([0, 1], 10), np.repeat(["A", "B"], 10)
X = rng.standard_normal((20, 400)) + side[:, None] * np.sin(np.arange(400))
Y = X.copy()
Y[1:10] = rng.standard_normal((9, 400))
hits = [assign([z @ z.T], np.zeros((20, 1), int), side, study, "other", 0) for z in (X, Y)]
assert hits[0][0] == hits[1][0], "a listener's own study entered the references"
# the signal chosen for a test participant must not depend on that participant's EEG or labels
n, t = 14, 5
part, y = (np.repeat(np.arange(n), 2),) * 2, (np.tile([0, 1], n),) * 2


def gram(z):
    z = z - z.mean(-1, keepdims=True)
    return np.einsum("cnt,cmt->cnm", z, z)


for _ in range(5):
    shared = rng.standard_normal((2, 200))
    Z = [[0.5 * shared[v] * (1 - y[v])[:, None] + rng.standard_normal((c, 2 * n, 200)) for v in range(2)] for c in (2, 2, 1)]
    before = nested([tuple(map(gram, z)) for z in Z], part, y, np.ones(n))[1]
    for z in Z:
        for v in range(2):
            z[v][:, part[v] == t] = 5 * rng.standard_normal((z[v].shape[0], 2, 200))
    swapped = tuple(np.where(p == t, 1 - k, k) for p, k in zip(part, y))
    assert nested([tuple(map(gram, z)) for z in Z], part, swapped, np.ones(n))[1][t] == before[t], "the test participant changed the choice of signal"
# with training limited to the own experiment, or with a participant dropped, the other recordings must not matter
def experiment(e, seed):
    z = np.random.default_rng(seed).standard_normal((1, 16, 300)) + np.tile([1.0, 0.3], 8)[None, :, None] * np.sin(np.arange(300) / 7)
    return {"exp": e, "orig": np.repeat([f"e{e}-{i}" for i in range(8)], 2), "sub": np.repeat([f"e{e}-{i}" for i in range(8)], 2), "ses": np.tile(["ses-01", "ses-02"], 8), "G": gram(z)[None]}


np.seterr(invalid="ignore")  # a video whose viewers are all dropped has no mean
a, b = ({(2, "v"): experiment(2, 1), (3, "w"): experiment(3, s)} for s in (2, 3))
for kw in ({"within": True}, {"drop": {f"e2-{i}": [f"e3-{j}" for j in range(8)] for i in range(8)}}):
    x, z = (h[h["sub"].str.startswith("e2")].reset_index(drop=True) for h in (fold_hits(q, **kw) for q in (a, b)))
    assert x.equals(z), "another experiment entered the training data"
print("references exclude the held-out participant, own recordings and, where stated, the own study; the choice of signal ignores the test participant")
