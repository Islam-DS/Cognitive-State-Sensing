"""BBBD: the attentive reference of exp45 applied to the other montages in the paper's tables.

    python experiments/exp46_bbbd_reference_montages.py

Single-ear pairs (T7-TP7 and T8-TP8, ISC averaged over the two), the 64-channel average of
single-channel ISC, and 64-channel CorrCA, each against the mean of the other students' first,
attentive viewing. Also the Mann-Whitney comparison of the distraction and repeat-viewing
drops for the two-ear derivation, so that every test in the paper uses the same reference.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu, spearmanr, wilcoxon

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import boot  # noqa: E402
from exp43_bbbd_corrca import CACHE, build_cache  # noqa: E402
from exp45_bbbd_reference import corrca_attentive, isc_table, loso_ba, paired, quiz_points  # noqa: E402


def channel_signals(index, names, pairs):
    """One 32 Hz signal per recording and derivation, from the average-referenced exp43 cache."""
    out = {p: {} for p in pairs}
    for r in index.itertuples():
        x = np.load(CACHE / r.path, mmap_mode="r")
        for p in pairs:
            a = x[:, names.index(p[0])]
            out[p][(r.experiment, r.subject, r.session, r.video)] = np.asarray(a if p[1] is None else a - x[:, names.index(p[1])])
    return out


def full_average(index):
    """64-channel average of single-channel ISC, one video at a time to stay within memory."""
    rows = {"attentive": [], "condition": []}
    for (e, task), d in index.groupby(["experiment", "video"]):
        X = [np.load(CACHE / p, mmap_mode="r") for p in d.path]
        L = min(len(x) for x in X)
        X = np.stack([np.asarray(x[:L]) for x in X])
        X -= X.mean(1, keepdims=True)
        ses, subj = d.session.to_numpy(), d.subject.to_numpy()
        ref_ses = "ses-01" if (ses == "ses-01").any() else ses[0]
        for i in range(len(X)):
            for rule, pool in (("attentive", (subj != subj[i]) & (ses == ref_ses)),
                               ("condition", (subj != subj[i]) & (ses == ses[i]))):
                ref = X[pool].mean(0)
                ref -= ref.mean(0)
                with np.errstate(invalid="ignore", divide="ignore"):
                    r = (X[i] * ref).sum(0) / np.sqrt((X[i] ** 2).sum(0) * (ref ** 2).sum(0))
                rows[rule].append({"experiment": e, "subject": subj[i], "session": ses[i], "video": task,
                                   "window": 0, "isc": float(np.nanmean(r))})
    return {k: pd.DataFrame(v).dropna() for k, v in rows.items()}


def results(att, cond):
    d, ba, q = paired(att, [2, 3]), loso_ba(att), quiz_points(cond)
    r = spearmanr(q.isc_c, q.acc_c)
    return {"attention_diff": float(d.mean()), "diff_ci95": boot(d), "diff_wilcoxon_p": float(wilcoxon(d).pvalue),
            "share_positive": float((d > 0).mean()), "isc_loso_ba": float(ba.mean()), "ba_ci95": boot(ba),
            "quiz_rho": float(r.statistic), "quiz_p": float(r.pvalue),
            "quiz_rho_per_experiment": {str(e): float(spearmanr(g.isc_c, g.acc_c).statistic) for e, g in q.groupby("experiment")}}


def montage(sigs):
    """Attention and quiz results with ISC averaged over the derivations of one montage."""
    keys = ["experiment", "subject", "session", "video", "window"]
    att = pd.concat([isc_table(s, "attentive") for s in sigs]).groupby(keys).isc.mean().reset_index()
    cond = pd.concat([isc_table(s, "condition") for s in sigs]).groupby(keys).isc.mean().reset_index()
    return results(att, cond), att


def main():
    index, names = build_cache()
    index = index[index.experiment.isin([2, 3, 4, 5])]
    out = {"label": "BBBD montages against the attentive reference of exp45"}
    one = channel_signals(index, names, [("T7", "TP7"), ("T8", "TP8")])
    out["one_ear"], _ = montage(list(one.values()))
    print("one ear", out["one_ear"], flush=True)
    two = channel_signals(index, names, [("T7", "T8")])
    _, att = montage(list(two.values()))
    dis, rep = paired(att, [2, 3]), paired(att, [5])
    out["two_ear_repeat_mannwhitney_p"] = float(mannwhitneyu(dis, rep).pvalue)
    t = full_average(index)
    out["full64_average"] = results(t["attentive"], t["condition"])
    print("64 average", out["full64_average"], flush=True)
    out["corrca"] = corrca_attentive(index)
    print("corrca", out["corrca"], flush=True)
    rio.write_json(ROOT / "results" / "bbbd_reference_montages.json", out)


if __name__ == "__main__":
    main()
