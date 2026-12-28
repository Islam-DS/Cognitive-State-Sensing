"""No reference may contain the held-out participant or the viewer's own recordings.

    python tests/test_bbbd_references.py

Checks the reference builder shared by exp47, exp48, exp51, exp54 and exp57 on random designs, and that the
around-ear assignment of exp61 respects its source-study rule.
"""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
from exp47_bbbd_foldwise import members  # noqa: E402
from exp61_revision import assign  # noqa: E402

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
print("references exclude the held-out participant, own recordings and, where stated, the own study")
