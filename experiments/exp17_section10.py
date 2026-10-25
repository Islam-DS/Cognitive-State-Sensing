"""PREREG.md section 10 and RQ2 (exploratory-confirmatory; outside the family of 7).

    python experiments/exp17_section10.py run stew_lohi | stew_rating | cl_drive
    python experiments/exp17_section10.py rq2
    python experiments/exp17_section10.py summary

STEW and CL-Drive go through the frozen ladder (exp14) with the builders below, registered
at import. Details the preregistration left open are logged in DEVIATIONS.md 5.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

from src import cl_drive_data as cld, ladder as ld, results_io as rio, stew_data as sd  # noqa: E402
import exp14_ladder as ex  # noqa: E402

EAR_COLUMNS = slice(0, 30)  # FT7, FT8, T7, T8, TP7, TP8 are the first six channels, 5 bands each
RQ2_DELTA = 0.03
NOT_APPLICABLE = "ea_rest"  # no label-blind rest segment in STEW or CL-Drive
NOT_APPLICABLE_DATASETS = ("stew_lohi", "stew_rating", "cl_drive")


def build_stew(framing):
    ratings = sd.load_ratings()
    rows, feats = [], {m: [] for m in ld.SIGNAL_METHODS}
    for s in sd.list_subjects():
        parts, labels, times = [], [], []
        for k, cond in enumerate(("lo", "hi")):
            ep = sd.epoch(ld.bandpass(sd.load_signal(s, cond), sd.SAMPLE_RATE), 4.0)
            r = ratings[s][k]
            y = k if framing == "lohi" else (0 if r <= 3 else (1 if r <= 6 else 2))
            parts.append(ep), labels.append(np.full(len(ep), y)), times.append(np.arange(len(ep)) * 4.0)
        epochs = np.concatenate(parts)
        # one alignment unit per subject: aligning each recording separately would remove the
        # lo/hi contrast by construction, since each recording carries a single label
        for m, f in ld.session_features(epochs, epochs, sd.SAMPLE_RATE).items():
            feats[m].append(f)
        rows.append(pd.DataFrame({"y": np.concatenate(labels), "subject": s, "day": "S1",
                                  "session": str(s), "time": np.concatenate(times)}))
    return pd.concat(rows, ignore_index=True), {m: np.concatenate(v) for m, v in feats.items()}


def build_cl_drive():
    n = 10 * cld.SAMPLE_RATE
    rows, feats = [], {m: [] for m in ld.SIGNAL_METHODS}
    for pid in cld.list_participants():
        ratings = cld.load_ratings(pid)
        parts, labels, times = [], [], []
        for level in cld.LEVELS:
            values = cld.load_eeg(pid, level)[cld.CHANNELS].to_numpy(float)
            k = min(len(values) // n, 18)
            if k == 0:
                continue
            nan = np.isnan(values)
            # NaN gaps are bridged only so the recording can be filtered; any window that
            # touched a gap is dropped afterwards, as in the legacy pipeline
            filled = pd.DataFrame(values).interpolate(limit_direction="both").to_numpy()
            filt = ld.bandpass(filled, cld.SAMPLE_RATE)
            ep = filt[:k * n].reshape(k, n, len(cld.CHANNELS))
            keep = ~nan[:k * n].reshape(k, n, -1).any(axis=(1, 2))
            r = ratings[f"lvl_{level}"].to_numpy()[:k]
            parts.append(ep[keep]), labels.append(np.where(r <= 3, 0, np.where(r <= 6, 1, 2))[keep])
            times.append((np.arange(k) * 10.0)[keep])
        epochs = np.concatenate(parts)
        for m, f in ld.session_features(epochs, epochs, cld.SAMPLE_RATE).items():
            feats[m].append(f)
        rows.append(pd.DataFrame({"y": np.concatenate(labels), "subject": pid, "day": "S1",
                                  "session": str(pid), "time": np.concatenate(times)}))
    return pd.concat(rows, ignore_index=True), {m: np.concatenate(v) for m, v in feats.items()}


ex.BUILDERS.update({"stew_lohi": lambda: build_stew("lohi"), "stew_rating": lambda: build_stew("rating"),
                    "cl_drive": build_cl_drive})
for name in ("stew_lohi", "stew_rating", "cl_drive"):
    ex.CONFIG[name] = dict(rungs=("pooled", "loso"), block_s=300.0, tot=False, mask_baseline=False)


def rq2():
    d, X = ex.load("seed_vig")
    y = d["y"].to_numpy()
    scored = (d["time"] >= ex.BASELINE_SECONDS).to_numpy()
    sp = list(ld.splits("loso", d))
    full = ld.subject_ba(d, ld.oof_predict(X["none"], y, sp), scored)
    ear = ld.subject_ba(d, ld.oof_predict(X["none"][:, EAR_COLUMNS], y, sp), scored)
    frozen = pd.read_csv(ROOT / "results" / "ladder_seed_vig_per_subject.csv")
    frozen = frozen[(frozen.rung == "loso") & (frozen.method == "none")].set_index("subject")["ba"]
    assert np.allclose(full.sort_index(), frozen.sort_index(), atol=1e-12)
    out = ex.describe(ear - full)
    out["decision_row"] = ld.decision_row(*out["ci95"], RQ2_DELTA, out["n"])
    out.update(delta=RQ2_DELTA, mean_full=float(full.mean()), mean_ear=float(ear.mean()),
               smallest_supported_margin=float(max(abs(out["ci95"][0]), abs(out["ci95"][1]))),
               planned_power_row_c=0.14, label="exploratory-confirmatory, outside the family of 7")
    rio.write_csv(ROOT / "results" / "rq2_seed_vig_per_subject.csv",
                  pd.DataFrame({"subject": full.index, "ba_full17": full.to_numpy(), "ba_ear6": ear.reindex(full.index).to_numpy()}))
    rio.write_json(ROOT / "results" / "rq2_seed_vig.json", out)
    print(json.dumps(out, indent=1))


def _wide(name):
    ps = pd.read_csv(ROOT / "results" / f"ladder_{name}_per_subject.csv")
    return ps, ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])


def _family(tests):
    out = {k: ex.describe(v) for k, v in tests.items()}
    reject, p_holm, _, _ = multipletests([o["perm_p"] for o in out.values()], method="holm")
    for o, r, p in zip(out.values(), reject, p_holm):
        o["holm_p_within_dataset"], o["holm_reject_at_05"] = float(p), bool(r)
        o["decision_row"] = ld.decision_row(*o["ci95"], ex.DELTA, o["n"])
    return out


def summary():
    out = {"label": "exploratory-confirmatory, outside the family of 7; Holm within each dataset"}
    _, w = _wide("seed_vig")
    w = w.loc[w[[(r, m) for r in ("pooled", "block", "loso") for m in ld.METHODS]].dropna().index]
    out["seed_vig"] = _family({**{f"theta_{m}": ex.theta(w, m) for m in ("ea", "ra", "z", "ea_rest")},
                               "eeg_minus_time_on_task_loso": w[("loso", "none")] - w[("loso", "time_on_task")]})
    methods = ("ea", "ra", "z")
    _, w = _wide("cl_drive")
    w = w.loc[w[[(r, m) for r in ("pooled", "loso") for m in ("none",) + methods]].dropna().index]
    out["cl_drive"] = _family({f"theta_{m}": ex.theta(w, m) for m in methods})
    out["cl_drive_mean_ba"] = {f"{r}/{m}": float(w[(r, m)].mean()) for r, m in w.columns if m != NOT_APPLICABLE}
    stew = {}
    for framing in ("lohi", "rating"):
        _, w = _wide(f"stew_{framing}")
        w = w.loc[w[[("loso", m) for m in ("none",) + methods]].dropna().index]
        stew.update({f"{framing}_loso_{m}_minus_none": w[("loso", m)] - w[("loso", "none")] for m in methods})
        out[f"stew_{framing}_mean_ba"] = {f"{r}/{m}": float(w[(r, m)].mean()) for r, m in w.columns if m != NOT_APPLICABLE}
        out[f"stew_{framing}_n"] = int(len(w))
    out["stew"] = _family(stew)
    rio.write_json(ROOT / "results" / "section10_summary.json", out)
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage == "run":
        ex.run_grid(sys.argv[2])
    else:
        {"rq2": rq2, "summary": summary}[stage]()
