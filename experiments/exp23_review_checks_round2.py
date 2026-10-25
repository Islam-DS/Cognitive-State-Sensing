"""Checks raised by the second internal review round (DEVIATIONS.md 9). Post hoc and
exploratory: nothing here changes a preregistered estimate, row or claim.

    python experiments/exp23_review_checks_round2.py

1. Cao: a steering movement inside an epoch's 3-s window, i.e. any interval from a response
   onset (253) to the following response offset (254) that overlaps the window. Drowsy trials follow
   long reaction times, so the previous trial's response may fall inside the next window more
   often for drowsy epochs, giving the decoder a motor and ocular cue tied to the label. The
   fraction is reported per class, and theta for EA and S6 are re-estimated with those epochs
   removed from training and scoring.
2. COG-BCI: the MATB run order of each session, from the release's notebook.mat. A repeated
   order would let the held-out-session rung learn a participant's drift-to-label mapping.
   The cross-session component (C4) and its EA change (C5) are re-estimated on the
   participants whose MATB order never repeats across their three sessions.
"""

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import exp14_ladder as ex  # noqa: E402
from src import cao_data as cd, ladder as ld, results_io as rio  # noqa: E402

RESPONSE_OFFSET = "254"  # end of the steering response (Cao et al. 2019)
MATB_CODES = (6, 7, 8)  # notebook task numbers for MATB easy, medium, difficult (Hinss et al. 2023)


def response_in_window(d):
    """True where a steering movement (response onset 253 to response offset 254) overlaps
    [onset - 3 s, onset), in the cached epoch order. Response onsets alone never fall in the
    window, because the next deviation follows a response by more than 3 s, but the offset
    often does."""
    keep = set(json.loads((ROOT / "results" / "cao_inclusion.json").read_text())["primary_subjects"])
    flags = []
    for rec in cd.list_recordings():
        subject, _ = cd.subject_and_day(rec)
        if subject not in keep:
            continue
        onsets, codes = cd.read_events(rec)
        codes_arr = np.array(codes)
        starts, ends = onsets[codes_arr == cd.RESPONSE], onsets[codes_arr == RESPONSE_OFFSET]
        ends = np.array([ends[ends >= s].min() if (ends >= s).any() else s for s in starts])
        trials = cd.trial_table(onsets, codes)
        trials["label"] = cd.label_trials(trials)
        trials = trials[trials["label"].notna() & (trials["onset"] >= cd.EPOCH_SECONDS)]
        cached = d.loc[d["session"] == rec, "time"].to_numpy()
        assert np.allclose(cached, trials["onset"].to_numpy()), rec
        flags.append([bool(((starts < t) & (ends >= t - cd.EPOCH_SECONDS)).any()) for t in cached])
    flags = np.concatenate(flags)
    assert len(flags) == len(d)
    return flags


def cao_response_check():
    d, X = ex.load("cao")
    flagged = response_in_window(d)
    scored = (d["time"] >= ex.BASELINE_SECONDS).to_numpy()
    by_class = {int(c): float(flagged[scored & (d["y"] == c).to_numpy()].mean()) for c in (0, 1)}
    keep = ~flagged
    dk = d[keep].reset_index(drop=True)
    yk, sk = dk["y"].to_numpy(), scored[keep]
    rows = []
    for rung in ("pooled", "loso"):
        for seed in (ld.SEEDS if rung == "pooled" else [0]):
            sp = list(ld.splits(rung, dk, seed))
            for method in ("none", "ea"):
                ba = ld.subject_ba(dk, ld.oof_predict(X[method][keep], yk, sp), sk)
                rows.append(pd.DataFrame({"rung": rung, "method": method, "subject": ba.index, "ba": ba.values}))
            if rung == "loso":
                ba = ld.subject_ba(dk, ld.oof_predict(dk[["time"]].to_numpy(), yk, sp), sk)
                rows.append(pd.DataFrame({"rung": rung, "method": "time_on_task", "subject": ba.index, "ba": ba.values}))
        print(f"cao response check {rung}", flush=True)
    w = pd.concat(rows).groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"]).dropna()
    t = ex.describe(ex.theta(w, "ea"))
    t["decision_row_if_read_as_primary"] = ld.decision_row(*t["ci95"], ex.DELTA, t["n"])
    return {"fraction_scored_with_response_in_window": {"alert": by_class[0], "drowsy": by_class[1],
                                                       "all": float(flagged[scored].mean())},
            "n_epochs_removed": int(flagged.sum()), "n_epochs_kept": int(keep.sum()),
            "theta_ea_without_flagged": t,
            "S6_without_flagged": ex.describe(w[("loso", "none")] - w[("loso", "time_on_task")]),
            "mean_ba": {f"{r}/{m}": float(w[(r, m)].mean()) for r, m in w.columns}}


def cogbci_order_check():
    nb = loadmat(ROOT / "Datasets" / "COG-BCI" / "notebook.mat", squeeze_me=True, struct_as_record=False)["notebook"]
    orders = {s: [tuple(int(c) for c in getattr(getattr(nb, f"SBJ_{s}"), f"SESS_{k}").Order if c in MATB_CODES)
                  for k in (1, 2, 3)] for s in range(1, 30)}
    repeats = {s: sum(a == b for a, b in itertools.combinations(o, 2)) for s, o in orders.items()}
    never = [s for s, r in repeats.items() if r == 0]
    ps = pd.read_csv(ROOT / "results" / "ladder_cogbci_per_subject.csv")
    wide = ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])
    w = wide.loc[wide.index.intersection(never)]
    return {"identical_session_pairs": int(sum(repeats.values())), "session_pairs": 3 * len(orders),
            "chance_rate": 1 / 6, "participants_with_a_repeat": int(sum(r > 0 for r in repeats.values())),
            "never_repeat": never,
            "C4_never_repeat": ex.describe(w[("session", "none")] - w[("loso", "none")]),
            "C5_never_repeat": ex.describe(ex.theta(w, "ea", upper="session")),
            "orders": {str(s): o for s, o in orders.items()}}


if __name__ == "__main__":
    out = {"label": "post hoc, exploratory; second internal review round (DEVIATIONS.md 9)",
           "cogbci_run_order": cogbci_order_check(), "cao_response_in_window": cao_response_check()}
    rio.write_json(ROOT / "results" / "review_checks_round2.json", out)
    print(json.dumps({k: v for k, v in out.items() if k != "cogbci_run_order"}, indent=1, default=str)[:4000])
    print(json.dumps({k: v for k, v in out["cogbci_run_order"].items() if k != "orders"}, indent=1))
