"""COG-BCI replication, as fixed in PREREG.md Addendum B (outside the Holm family of 7).

    python experiments/exp18_cogbci_replication.py extract    # needed members only
    python experiments/exp18_cogbci_replication.py preflight  # B2 structure + B5 overlap
    python experiments/exp18_cogbci_replication.py run        # the frozen ladder, unchanged
    python experiments/exp18_cogbci_replication.py summary    # sets (a) and (b)

The stages run in this order. The preflight reads resting-state and file-listing information
only, and its output is recorded before any MATB label is read.
"""

import json
import re
import sys
import zipfile
from pathlib import Path

import mne
import numpy as np
import pandas as pd
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

from src import ladder as ld, results_io as rio  # noqa: E402
import exp14_ladder as ex  # noqa: E402

COGBCI = ROOT / "Datasets" / "COG-BCI"
PBCI_ZIPS = ROOT / "Datasets" / "pBCI2021"
NEEDED = re.compile("|".join(ex.COGBCI_ROLES.values()), re.I)
CEILING = 0.95


def extract():
    for z in sorted(COGBCI.glob("sub-*.zip")):
        with zipfile.ZipFile(z) as zf:
            for name in zf.namelist():
                stem = Path(name).stem
                if Path(name).suffix.lower() in (".set", ".fdt") and NEEDED.search(stem):
                    zf.extract(name, ex.COGBCI_X)
    print("extracted to", ex.COGBCI_X)


def _log_variance(data, names, channels):
    data = data[:, [names.index(c) for c in channels]]
    return np.log(np.var(data - data.mean(axis=0), axis=0))


def _pbci_rsraw(subject, session):
    with zipfile.ZipFile(PBCI_ZIPS / f"P{subject:02d}.zip") as zf:
        member = f"P{subject:02d}/S{session}/eeg/alldata_sbj{subject:02d}_sess{session}_RSraw.set"
        target = Path(zf.extract(member, PBCI_ZIPS / "extracted_rsraw"))
    m = loadmat(target, squeeze_me=True, struct_as_record=False, variable_names=["data", "chanlocs"])
    data = np.asarray(m["data"], np.float64)
    data = data.reshape(data.shape[0], -1).T  # continuous or epoched, as (n_samples, n_channels)
    return data, [str(c.labels).upper() for c in m["chanlocs"]]


def preflight():
    files = ex.cogbci_files()
    included = ex.cogbci_included(files)
    structure_ok = all(set(ex.COGBCI_LEVELS) <= set(files[(s, k)]) for s in included for k in (1, 2, 3))

    pairs = {}
    for k in (1, 2):
        cog = {s: ex._cogbci_raw(files[(s, k)]["rest"]) for s in sorted({s for s, kk in files if kk == k})
               if "rest" in files.get((s, k), {})}
        pb = {p: _pbci_rsraw(p, k) for p in range(1, 16)}
        common = ex.cogbci_eeg(set.intersection(*[set(n) for _, n, _ in cog.values()],
                                                *[set(n) for _, n in pb.values()]))
        cv = {s: _log_variance(d, n, common) for s, (d, n, _) in cog.items()}
        pv = {p: _log_variance(d, n, common) for p, (d, n) in pb.items()}
        dist = pd.DataFrame({s: {p: float(np.linalg.norm(pv[p] - cv[s])) for p in pv} for s in cv})
        pairs[k] = {p: int(dist.loc[p].idxmin()) for p in dist.index
                    if dist[dist.loc[p].idxmin()].idxmin() == p}  # mutual nearest neighbour
    confirmed = {p: s for p, s in pairs[1].items() if pairs[2].get(p) == s}
    if len(confirmed) == 15:
        independent = [s for s in included if s not in confirmed.values()]
    else:  # Addendum B5: conservative fallback
        independent = [s for s in included if s >= 16 and s not in confirmed.values()]
    out = {"included_subjects": included, "n_included": len(included),
           "structure_all_three_conditions_every_session": structure_ok,
           "pbci_to_cogbci_confirmed": {str(p): s for p, s in confirmed.items()},
           "n_confirmed": len(confirmed), "fallback_used": len(confirmed) != 15,
           "independent_subjects": independent, "n_independent": len(independent)}
    rio.write_json(ROOT / "results" / "cogbci_preflight.json", out)
    print(json.dumps(out, indent=1))


def summarise_set(wide, subjects, label):
    w = wide.loc[wide.index.intersection(subjects)]
    out = {"set": label, "n": int(len(w))}
    c4 = ex.describe(w[("session", "none")] - w[("loso", "none")])
    c4["inside_pm_0.04"] = bool(-ex.DELTA < c4["ci95"][0] and c4["ci95"][1] < ex.DELTA)
    out["C4_session_minus_loso"] = c4
    c5 = ex.describe(ex.theta(w, "ea", upper="session"))
    c5["decision_row"] = ld.decision_row(*c5["ci95"], ex.DELTA, c5["n"])
    c5["mixed_model"] = ex.mixed_theta(w, "ea", upper="session")
    out["C5_theta_ea_session"] = c5
    for method, key in (("ea", "C1_theta_ea_pooled"), ("ea_rest", "C2_theta_ea_rest_pooled")):
        t = ex.describe(ex.theta(w, method))
        t["decision_row"] = ld.decision_row(*t["ci95"], ex.DELTA, t["n"])
        t["mixed_model"] = ex.mixed_theta(w, method)
        out[key] = t
    out["mean_pooled_none"] = float(w[("pooled", "none")].mean())
    out["pooled_near_ceiling"] = out["mean_pooled_none"] >= CEILING
    out["mean_ba"] = {f"{r}/{m}": float(w[(r, m)].mean()) for r, m in w.columns}
    out["label"] = "replication, unadjusted, outside the preregistered family (Addendum B)"
    return out


def summary():
    pre = json.loads((ROOT / "results" / "cogbci_preflight.json").read_text())
    ps = pd.read_csv(ROOT / "results" / "ladder_cogbci_per_subject.csv")
    wide = ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])
    cols = [(r, m) for r in ("pooled", "session", "loso") for m in ("none", "ea", "ea_rest")]
    wide = wide.loc[wide[cols].dropna().index]
    out = {"a_all": summarise_set(wide, pre["included_subjects"], "(a) all included"),
           "b_independent": summarise_set(wide, pre["independent_subjects"], "(b) not in pBCI 2021"),
           "structure_ok": pre["structure_all_three_conditions_every_session"]}
    if not out["structure_ok"]:
        for s in ("a_all", "b_independent"):
            out[s]["C1_theta_ea_pooled"] = out[s]["C2_theta_ea_rest_pooled"] = "not estimated: B2 condition failed"
    rio.write_json(ROOT / "results" / "cogbci_replication_summary.json", out)
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage == "run":
        ex.run_grid("cogbci")
    else:
        {"extract": extract, "preflight": preflight, "summary": summary}[stage]()
