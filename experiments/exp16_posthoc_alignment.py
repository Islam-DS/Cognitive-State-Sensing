"""EXPLORATORY, post hoc (not preregistered): what the EA reversal on Cao looks like per
subject. Asked for after the primary result (row D) and S1-S7 were seen.

1. Distribution of the per-subject reversal (theta_i and its two parts) over the 17 subjects.
2. Class-prior and threshold shift: LOSO predictions for methods none and EA are regenerated
   from the cached features (the GBT is deterministic, and per-subject BA is checked against
   the frozen run before anything else is computed). Per subject: predicted drowsy fraction
   against the true fraction, recall of each class, mean P(drowsy).
3. Subject-level drivers: Spearman correlation of the LOSO change (EA minus none) with
   subject properties, each with a bootstrap CI. n = 17; no test is claimed.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

from src import evaluation as ev, ladder as ld, results_io as rio  # noqa: E402
from exp14_ladder import BASELINE_SECONDS, load, theta  # noqa: E402


def loso_proba(X, y, d):
    proba = np.full(len(y), np.nan)
    for train, test in ld.splits("loso", d):
        proba[test] = ev.gbt().fit(X[train], y[train]).predict_proba(X[test])[:, 1]
    return proba


def spearman_ci(x, y, n_boot=10000, seed=0):
    rng = np.random.default_rng(seed)
    x, y = np.asarray(x), np.asarray(y)
    boots = [spearmanr(x[i], y[i])[0] for i in rng.integers(0, len(x), (n_boot, len(x)))]
    return float(spearmanr(x, y)[0]), [float(np.nanpercentile(boots, 2.5)), float(np.nanpercentile(boots, 97.5))]


def main():
    d, X = load("cao")
    y = d["y"].to_numpy()
    scored = (d["time"] >= BASELINE_SECONDS).to_numpy()
    frozen = pd.read_csv(ROOT / "results" / "ladder_cao_per_subject.csv")
    wide = frozen.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])

    rows = {}
    for method in ("none", "ea"):
        p = loso_proba(X[method], y, d)
        pred = (p >= 0.5).astype(float)
        ba = ld.subject_ba(d, pred, scored)
        assert np.allclose(ba.sort_index().to_numpy(), wide[("loso", method)].sort_index().to_numpy(), atol=1e-12), method
        rows[method] = pd.DataFrame({"y": y, "p": p, "pred": pred, "subject": d["subject"]})[scored]

    per = []
    for s, g_none in rows["none"].groupby("subject"):
        g_ea = rows["ea"][rows["ea"]["subject"] == s]
        rec = {"subject": s, "n_scored": len(g_none), "true_drowsy_fraction": g_none["y"].mean(),
               "days": d.loc[d["subject"] == s, "day"].nunique()}
        for m, g in (("none", g_none), ("ea", g_ea)):
            rec[f"pred_drowsy_fraction_{m}"] = g["pred"].mean()
            rec[f"mean_p_drowsy_{m}"] = g["p"].mean()
            rec[f"recall_drowsy_{m}"] = g.loc[g["y"] == 1, "pred"].mean()
            rec[f"recall_alert_{m}"] = 1 - g.loc[g["y"] == 0, "pred"].mean()
        per.append(rec)
    per = pd.DataFrame(per).set_index("subject")
    per["theta_ea"] = theta(wide, "ea").reindex(per.index)
    per["loso_change_ea"] = wide[("loso", "ea")] - wide[("loso", "none")]
    per["pooled_change_ea"] = wide[("pooled", "ea")] - wide[("pooled", "none")]
    per["loso_ba_none"] = wide[("loso", "none")]
    per["prior_error_none"] = (per["pred_drowsy_fraction_none"] - per["true_drowsy_fraction"]).abs()
    per["prior_error_ea"] = (per["pred_drowsy_fraction_ea"] - per["true_drowsy_fraction"]).abs()

    summary = {
        "label": "EXPLORATORY, post hoc; not preregistered",
        "n_subjects": int(len(per)),
        "theta_ea_negative": int((per["theta_ea"] < 0).sum()),
        "loso_change_negative": int((per["loso_change_ea"] < 0).sum()),
        "pooled_change_positive": int((per["pooled_change_ea"] > 0).sum()),
        "quantiles_theta_ea": per["theta_ea"].quantile([0, .25, .5, .75, 1]).round(4).tolist(),
        "quantiles_loso_change_ea": per["loso_change_ea"].quantile([0, .25, .5, .75, 1]).round(4).tolist(),
        "mean_recall_drowsy": [float(per["recall_drowsy_none"].mean()), float(per["recall_drowsy_ea"].mean())],
        "mean_recall_alert": [float(per["recall_alert_none"].mean()), float(per["recall_alert_ea"].mean())],
        "mean_abs_prior_error": [float(per["prior_error_none"].mean()), float(per["prior_error_ea"].mean())],
        "mean_p_drowsy_minus_true_fraction": [
            float((per["mean_p_drowsy_none"] - per["true_drowsy_fraction"]).mean()),
            float((per["mean_p_drowsy_ea"] - per["true_drowsy_fraction"]).mean())],
        "spearman_loso_change_ea_with": {
            c: spearman_ci(per[c], per["loso_change_ea"])
            for c in ("true_drowsy_fraction", "n_scored", "days", "loso_ba_none", "prior_error_ea")},
    }
    rio.write_csv(ROOT / "results" / "posthoc_alignment_cao_per_subject.csv", per.reset_index())
    rio.write_json(ROOT / "results" / "posthoc_alignment_cao.json", summary)
    return per, summary


if __name__ == "__main__":
    per, summary = main()
    import json
    print(json.dumps(summary, indent=1))
    print(per[["n_scored", "true_drowsy_fraction", "pred_drowsy_fraction_none", "pred_drowsy_fraction_ea",
               "recall_drowsy_none", "recall_drowsy_ea", "recall_alert_none", "recall_alert_ea",
               "loso_change_ea", "pooled_change_ea", "theta_ea"]].round(3).to_string())
