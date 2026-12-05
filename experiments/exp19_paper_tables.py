"""LaTeX tables for the manuscript, computed from results files only (scored-epoch counts are taken
from the feature caches when present and recorded in results/), so
that no number in a table is typed by hand.

    python experiments/exp19_paper_tables.py
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

from src import evaluation as ev, ladder as ld, results_io as rio  # noqa: E402
import exp14_ladder as ex  # noqa: E402
import exp17_section10  # noqa: E402,F401  registers the STEW and CL-Drive configurations

OUT = ROOT / "paper" / "v2" / "tables"
COGBCI_B = list(range(16, 30))  # Addendum B fallback set; independence unverified
DATASETS = [  # name, label in table, status, rungs in ladder order, subject subset (None = all)
    ("cao", "Cao 2019", "conf.", ("pooled", "block", "session", "loso"), None),
    ("pbci", "pBCI 2021", r"conf.\ (Dev.~2)", ("pooled", "session", "loso"), None),
    ("cogbci", "COG-BCI (a)", "replication", ("pooled", "session", "loso"), None),
    ("cogbci", r"COG-BCI (b)$^\ddagger$", "replication", ("pooled", "session", "loso"), COGBCI_B),
    ("seed_vig", "SEED-VIG", "expl.-conf.", ("pooled", "block", "session", "loso"), None),
    ("stew_lohi", "STEW lo/hi", "expl.-conf.", ("pooled", "loso"), None),
    ("stew_rating", "STEW rating", "expl.-conf.", ("pooled", "loso"), None),
    ("cl_drive", "CL-Drive", "expl.-conf.", ("pooled", "loso"), None),
]
SCORED = ROOT / "results" / "scored_epochs_per_subject.csv"
RUNG = {"pooled": "pooled", "block": "red. adj.", "session": "held-out day", "loso": "LOSO"}
SESSION_DATASETS = {"pbci", "cogbci"}  # recorded a week apart, so the rung is a held-out session
MIN_N_FOR_CI = 5  # a bootstrap over fewer subjects gives an interval with no meaning
METHOD = {"none": "none", "ea": "EA", "ea_rest": "EA-rest", "ra": "RA", "z": "z",
          "time_on_task": "time on task$^\\dagger$", "subject_prior": "subject prior$^\\dagger$"}


def scored_epochs():
    """Scored epochs per subject and dataset. Counted from the feature caches when they exist and
    recorded in results/, so that the tables can be rebuilt from results/ alone."""
    names = list(dict.fromkeys(d[0] for d in DATASETS))
    if all((ex.CACHE / f"{name}_ladder.npz").exists() for name in names):
        counts = []
        for name in names:
            d, _ = ex.load(name)
            mask = (d["time"] >= ex.BASELINE_SECONDS) if ex.CONFIG[name].get("mask_baseline", True) else pd.Series(True, d.index)
            n = d[mask.to_numpy()].groupby("subject").size()
            counts.append(pd.DataFrame({"dataset": name, "subject": n.index, "n_scored": n.to_numpy()}))
        rio.write_csv(SCORED, pd.concat(counts, ignore_index=True))
    s = pd.read_csv(SCORED)
    return {name: g.set_index("subject")["n_scored"] for name, g in s.groupby("dataset")}


def master_rows():
    rows = []
    scored = scored_epochs()
    for name, label, status, rungs, subset in DATASETS:
        ps = pd.read_csv(ROOT / "results" / f"ladder_{name}_per_subject.csv")
        if subset is not None:
            ps = ps[ps["subject"].isin(subset)]
        scored_per_subject = scored[name]
        seed_mean = ps.groupby(["rung", "method", "subject"])["ba"].mean()
        for rung in rungs:
            for method in METHOD:
                if (rung, method) not in seed_mean.index.droplevel(2):
                    continue
                if method == "ea_rest" and name in exp17_section10.NOT_APPLICABLE_DATASETS:
                    continue  # no unscored segment exists, so EA-rest is not defined
                ba = seed_mean.loc[(rung, method)].dropna()
                mean, lo, hi = ev.bootstrap_ci(ba.to_numpy())
                rows.append(dict(dataset=label, status=status, protocol="held-out session" if rung == "session" and name in SESSION_DATASETS else RUNG[rung], method=METHOD[method],
                                 mean=mean, lo=lo, hi=hi, n_subjects=len(ba),
                                 n_epochs=int(scored_per_subject.reindex(ba.index).sum())))
    return pd.DataFrame(rows)


def _cell(r):
    if r is None:
        return ""
    est = f"{r['mean']:.3f}".replace("0.", ".", 1)
    if r["n_subjects"] < MIN_N_FOR_CI:
        return est
    lo, hi = (f"{v:.3f}".replace("0.", ".", 1) for v in (r["lo"], r["hi"]))
    return f"{est} [{lo}, {hi}]"

# Per-subject chance level, 1/k for the k classes in each subject's scored epochs (see the caption).
CHANCE = {"Cao 2019": ".5", "SEED-VIG": ".5", "STEW lo/hi": ".5", "STEW rating": ".5", "pBCI 2021": ".333",
          "COG-BCI (a)": ".333", r"COG-BCI (b)$^\ddagger$": ".333", "CL-Drive": ".333 or .5"}


def master_tex(df):
    """One row per dataset and method, one column per protocol. Subject and epoch counts are the
    same for every method within a dataset and protocol (asserted), so they go in the dataset line."""
    lines = [r"{\footnotesize\setlength{\tabcolsep}{2.5pt}", r"\begin{longtable}{lllll}",
             r"\caption{Per-subject balanced accuracy for every dataset, protocol and method: mean over subjects of "
             r"seed-averaged BA, with 95\% subject-bootstrap CI (none for fewer than five subjects). The held-out column "
             r"is the held-out day on Cao and SEED-VIG and the held-out session on the MATB data. $^\dagger$Non-EEG "
             r"baseline. Per-subject BA averages recall over the classes present in that subject's scored epochs, so its "
             r"chance level is $1/k$ for $k$ classes: .5 for Cao, SEED-VIG and both STEW framings (every STEW participant "
             r"has two classes), .333 for the MATB data, and .333 or .5 on CL-Drive (14 participants with three classes, "
             r"4 with two). COG-BCI (a) partly shares participants with pBCI 2021. $^\ddagger$Independent of pBCI 2021 "
             r"only under an unverified assumption.}\label{tab:master}\\",
             r"\toprule Method & Pooled & Reduced adjacency & Held-out day or session & LOSO \\ \midrule \endfirsthead",
             r"\toprule Method & Pooled & Reduced adjacency & Held-out day or session & LOSO \\ \midrule \endhead"]
    for dataset, g in df.groupby("dataset", sort=False):
        groups = {}  # protocols sharing the same subject and epoch counts are listed together
        for protocol, gp in g.groupby("protocol", sort=False):
            assert gp["n_subjects"].nunique() == 1 and gp["n_epochs"].nunique() == 1, (dataset, protocol)
            groups.setdefault((gp["n_subjects"].iloc[0], gp["n_epochs"].iloc[0]), []).append(protocol)
        counts = [(", ".join(ps) + ": " if len(groups) > 1 else "") + f"$n = {n}$, {e} epochs"
                  for (n, e), ps in groups.items()]
        status = g["status"].iloc[0]
        lines.append(r"\addlinespace" + f"\n\\multicolumn{{5}}{{l}}{{\\textbf{{{dataset}}} ({status}; chance {CHANCE[dataset]}): "
                     + "; ".join(counts) + r"} \\")
        for method, gm in g.groupby("method", sort=False):
            by = {r["protocol"]: r for _, r in gm.iterrows()}
            held = by.get("held-out day")
            held = by.get("held-out session") if held is None else held
            cells = [_cell(by.get("pooled")), _cell(by.get("red. adj.")), _cell(held), _cell(by.get("LOSO"))]
            lines.append(f"{method} & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{longtable}}"]
    return "\n".join(lines) + "\n"


# a Holm rejection whose direction or size contradicts the preregistered prediction (PREREG section 8)
DECISION_NOTE = {"S3_identity_rung_reduction_ea_cao": "reject$^{a}$", "S7_theta_ea_rest_cao": "reject$^{b}$"}


def wide(text):
    """Let a manuscript widen a table into its margin by defining the macros widetablestart and
    widetableend (the MDPI layout does); elsewhere the hooks expand to nothing."""
    text = text.replace(r"\setlength{\tabcolsep}", r"\ifdefined\widetablestart\widetablestart\fi\setlength{\tabcolsep}", 1)
    return text.replace(r"\end{tabular}\end{table}", r"\end{tabular}\ifdefined\widetableend\widetableend\fi\end{table}")


def secondary_tex():
    s = json.loads((ROOT / "results" / "secondary_family.json").read_text())
    # test, estimand, data and the preregistered prediction (PREREG section 8)
    names = {"S7_theta_ea_rest_cao": r"S7 & $\theta$, EA-rest & Cao & $> 0$",
             "S1_theta_ra_cao": r"S1 & $\theta$, RA & Cao & $> 0$",
             "S2_theta_z_cao": r"S2 & $\theta$, z & Cao & $> 0$",
             "S3_identity_rung_reduction_ea_cao": r"S3 & red.\ adj.\ $-$ LOSO, $\Delta$ by EA & Cao & fraction $\geq$ .5",
             "S4_session_minus_loso_pbci": r"S4 & held-out session $-$ LOSO & pBCI & $> 0$",
             "S5_theta_ea_session_pbci": r"S5 & S4, $\Delta$ by EA & pBCI & $> 0$",
             "S6_eeg_minus_time_on_task_loso_cao": r"S6 & EEG $-$ time on task & Cao & $> 0$"}
    lines = [r"\begin{table}[htbp]\centering\small",
             r"\caption{Secondary family: preregistered predictions and outcomes, Holm-adjusted over seven tests "
             r"(PREREG Addendum A; S4 and S5 were moved from COG-BCI to pBCI 2021 by that addendum). Estimates in balanced "
             r"accuracy; 95\% subject-bootstrap CIs; permutation $p$. $\Delta$ by EA: the reduction under EA, so a negative "
             r"value is an increase. $^{a}$Rejected in the direction opposite to the predicted reduction; the fraction removed "
             r"is negative and its CI lies wholly below the preregistered .25 bound. $^{b}$Rejected, but negative: opposite "
             r"to the prediction. S2 and S5 have intervals inside $\pm$0.04, a descriptive reading, since no equivalence "
             r"decision was preregistered for the secondary tests.}\label{tab:secondary}",
             r"\setlength{\tabcolsep}{3pt}\begin{tabular}{llllrlrrl}\toprule",
             r"Test & Estimand & Data & Prediction & Est. & 95\% CI & $p$ & Holm $p$ & Decision \\ \midrule"]
    for k, label in names.items():
        t = s[k]
        # an estimate that rounds to zero at three decimals is shown to four, as in the text
        est = f"{t['mean']:+.4f}" if abs(t["mean"]) < 0.0005 else f"{t['mean']:+.3f}"
        lines.append(f"{label} & {est} & [{t['ci95'][0]:+.3f}, {t['ci95'][1]:+.3f}] & "
                     f"{fmt_p(t['perm_p'])} & {fmt_p(t['holm_p'])} & {DECISION_NOTE.get(k, 'reject' if t['holm_reject_at_05'] else 'retain')} \\\\")
    lines += [r"\bottomrule\end{tabular}\end{table}"]
    return wide("\n".join(lines) + "\n")


def fmt_p(p):
    # a 10,000-resample permutation test cannot resolve p below 1e-4
    return "$<$.0001" if p < 1e-4 else f"{p:.4f}"


def replication_rows():
    """One row per estimand and dataset, never pooled, read from the three result files."""
    cao = json.loads((ROOT / "results" / "ladder_cao_summary.json").read_text())["theta"]
    sec = json.loads((ROOT / "results" / "secondary_family.json").read_text())
    cog = json.loads((ROOT / "results" / "cogbci_replication_summary.json").read_text())
    def mm(t):
        """Mixed-model decision row; derived from its interval with the same rule when not stored."""
        m = t.get("mixed_model")
        if not m:
            return "--"
        return m.get("decision_row") or ld.decision_row(*m["ci95"], ex.DELTA, t["n"])
    rows = [
        (r"$\theta$ EA", "Cao (primary)", cao["ea"], "perm.", mm(cao["ea"])),
        (r"$\theta$ EA-rest", "Cao (S7)", sec["S7_theta_ea_rest_cao"], "Holm", mm(cao["ea_rest"])),
        ("held-out session $-$ LOSO", "pBCI (S4)", sec["S4_session_minus_loso_pbci"], "Holm", "--"),
        (r"$\theta$ EA, session rung", "pBCI (S5)", sec["S5_theta_ea_session_pbci"], "Holm", "--"),
    ]
    for key, label in (("a_all", "COG-BCI (a)"), ("b_independent", r"COG-BCI (b)$^\ddagger$")):
        o = cog[key]
        rows += [(r"$\theta$ EA", label, o["C1_theta_ea_pooled"], "unadj.", mm(o["C1_theta_ea_pooled"])),
                 (r"$\theta$ EA-rest", label, o["C2_theta_ea_rest_pooled"], "unadj.", mm(o["C2_theta_ea_rest_pooled"])),
                 ("held-out session $-$ LOSO", label, o["C4_session_minus_loso"], "unadj.", "--"),
                 (r"$\theta$ EA, session rung", label, o["C5_theta_ea_session"], "unadj.", mm(o["C5_theta_ea_session"]))]
    return rows


def replication_tex():
    lines = [r"\begin{table}[htbp]\centering\small",
             r"\caption{Preregistered estimates by dataset, never pooled. Rows from the decision table on the 95\% "
             r"subject-bootstrap CI ($\delta = 0.04$); MM, the mixed-model row; ``--'', not defined for that estimand. "
             r"$p$: permutation (primary), Holm-adjusted (secondary family) or unadjusted (COG-BCI replication). "
             r"Holm, not the row, decides the secondary tests; their rows, in parentheses, are shown for comparison only, "
             r"and no equivalence decision was preregistered for them. "
             r"COG-BCI (a) partly shares participants with pBCI 2021; $^\ddagger$independent of it only under an "
             r"unverified assumption.}\label{tab:replication}",
             r"\setlength{\tabcolsep}{3pt}\begin{tabular}{llrlrlcc}\toprule",
             r"Estimand & Data & Est. & 95\% CI & $p$ & $p$ type & Row & MM \\ \midrule",
             r"\multicolumn{8}{l}{\emph{Preregistered family: primary (permutation $p$) and secondary tests (Holm $p$)}} \\"]
    previous = None
    for estimand, data, t, ptype, mmrow in replication_rows():
        if ptype == "unadj." and previous != "unadj.":
            lines.append(r"\midrule \multicolumn{8}{l}{\emph{COG-BCI replication (Addendum B, outside the family): "
                         r"unadjusted $p$}} \\")
        p = t.get("holm_p", t["perm_p"]) if ptype == "Holm" else t["perm_p"]
        row = t.get("decision_row", "--") if not estimand.startswith("held-out") else "--"
        if ptype == "Holm" and row != "--":
            row = f"({row})"  # Holm decides the secondary tests; the row is for comparison only
        est = f"{t['mean']:+.4f}" if abs(t["mean"]) < 0.0005 else f"{t['mean']:+.3f}"
        lines.append(f"{estimand} & {data} & {est} & [{t['ci95'][0]:+.3f}, {t['ci95'][1]:+.3f}] & "
                     f"{fmt_p(p)} & {ptype} & {row} & {mmrow} \\\\")
        previous = ptype
    lines += [r"\bottomrule\end{tabular}\end{table}"]
    return wide("\n".join(lines) + "\n")


def protocol_effects_tex():
    """EA's pooled and LOSO effects, each with its own paired interval (post hoc, DEVIATIONS.md 8)."""
    eff = json.loads((ROOT / "results" / "review_checks.json").read_text())["protocol_effects"]
    labels = {"cao": "Cao", "seed_vig": "SEED-VIG", "pbci": "pBCI 2021", "cogbci_a": "COG-BCI (a)",
              "cogbci_b": r"COG-BCI (b)$^\ddagger$"}
    lines = [r"\begin{table}[htbp]\centering\small",
             r"\caption{Post hoc: the alignment method's effect on pooled and on LOSO balanced accuracy, each as "
             r"a paired per-subject difference (method minus none) with its own 95\% subject-bootstrap CI. "
             r"$\theta$ is the LOSO effect minus the pooled effect. Not part of any preregistered test; "
             r"no multiplicity adjustment. $^\ddagger$Independent of pBCI 2021 only under an unverified "
             r"assumption.}\label{tab:effects}",
             r"\setlength{\tabcolsep}{3pt}\begin{tabular}{llrrlrl}\toprule",
             r"Data & Method & $n$ & Pooled effect & 95\% CI & LOSO effect & 95\% CI \\ \midrule"]
    for key, label in labels.items():
        for method, mlabel in (("ea", "EA"), ("ea_rest", "EA-rest")):
            e = eff[key][method]
            po, lo = e["pooled_effect"], e["loso_effect"]
            lines.append(f"{label} & {mlabel} & {e['n']} & {po['mean']:+.3f} & [{po['ci95'][0]:+.3f}, {po['ci95'][1]:+.3f}] & "
                         f"{lo['mean']:+.3f} & [{lo['ci95'][0]:+.3f}, {lo['ci95'][1]:+.3f}] \\\\")
    lines += [r"\bottomrule\end{tabular}\end{table}"]
    return "\n".join(lines) + "\n"


def section10_tex():
    """PREREG section 10 results (exploratory-confirmatory, Holm within each dataset), from
    results/section10_summary.json and results/rq2_seed_vig.json."""
    s = json.loads((ROOT / "results" / "section10_summary.json").read_text())
    rq2 = json.loads((ROOT / "results" / "rq2_seed_vig.json").read_text())
    rows = [("SEED-VIG", r"$\theta$ EA", s["seed_vig"]["theta_ea"]), ("SEED-VIG", r"$\theta$ RA", s["seed_vig"]["theta_ra"]),
            ("SEED-VIG", r"$\theta$ z", s["seed_vig"]["theta_z"]), ("SEED-VIG", r"$\theta$ EA-rest", s["seed_vig"]["theta_ea_rest"]),
            ("SEED-VIG", r"EEG $-$ time on task, LOSO", s["seed_vig"]["eeg_minus_time_on_task_loso"]),
            ("CL-Drive", r"$\theta$ EA", s["cl_drive"]["theta_ea"]), ("CL-Drive", r"$\theta$ RA", s["cl_drive"]["theta_ra"]),
            ("CL-Drive", r"$\theta$ z", s["cl_drive"]["theta_z"])]
    for framing, label in (("lohi", "lo/hi"), ("rating", "rating")):
        for m, ml in (("ea", "EA"), ("ra", "RA"), ("z", "z")):
            rows.append((f"STEW {label}", f"LOSO effect, {ml}", s["stew"][f"{framing}_loso_{m}_minus_none"]))
    lines = [r"\begin{table}[htbp]\centering\small",
             r"\caption{Preregistered analyses of PREREG section 10, exploratory-confirmatory: these datasets were "
             r"analysed before the preregistration. Holm is applied within each dataset (SEED-VIG 5, CL-Drive 3, "
             r"STEW 6), not across them; families as fixed in Deviation 5. On STEW the preregistration specified only LOSO effects, "
             r"on a premise of an exact pooled ceiling that does not hold here; they "
             r"(method minus none) carry no decision row; the preregistration names EA's effect "
             r"only, and the RA and z rows were added with the Holm families (Deviation 5). Rows for $\theta$ are read with "
             r"the primary decision table, for comparison only; Holm decides. RQ2 is the ear-adjacent montage against the full montage "
             r"on SEED-VIG under LOSO, read against $\delta = 0.03$.}\label{tab:section10}",
             r"\setlength{\tabcolsep}{3pt}\begin{tabular}{llrrlrll}\toprule",
             r"Data & Estimand & $n$ & Est. & 95\% CI & $p$ & Holm $p$ & Row \\ \midrule"]
    for data, estimand, t in rows:
        lines.append(f"{data} & {estimand} & {t['n']} & {t['mean']:+.3f} & [{t['ci95'][0]:+.3f}, {t['ci95'][1]:+.3f}] & "
                     f"{fmt_p(t['perm_p'])} & {fmt_p(t['holm_p_within_dataset'])} & {'--' if ('time on task' in estimand or estimand.startswith('LOSO effect')) else '(' + t.get('decision_row', '--') + ')'} \\\\")
    lines.append(f"SEED-VIG & RQ2, ear-adjacent $-$ full & {rq2['n']} & {rq2['mean']:+.3f} & "
                 f"[{rq2['ci95'][0]:+.3f}, {rq2['ci95'][1]:+.3f}] & {fmt_p(rq2['perm_p'])} & -- & ({rq2['decision_row']}) \\\\")
    lines += [r"\bottomrule\end{tabular}\end{table}"]
    return wide("\n".join(lines) + "\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = master_rows()
    rio.write_csv(ROOT / "results" / "paper_master_summary.csv", df)
    for fname, text in (("master_summary.tex", master_tex(df)), ("secondary_family.tex", secondary_tex()),
                        ("replication.tex", replication_tex()), ("protocol_effects.tex", protocol_effects_tex()), ("section10.tex", section10_tex())):
        with rio.atomic_open(OUT / fname, "w", encoding="utf-8") as fh:
            fh.write(text)
    print(df.to_string())


if __name__ == "__main__":
    main()
