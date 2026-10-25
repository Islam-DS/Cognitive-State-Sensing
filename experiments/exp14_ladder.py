"""PREREG.md sections 5-9: the protocol ladder x alignment grid on one dataset.

    python experiments/exp14_ladder.py seed_vig
    python experiments/exp14_ladder.py cao        (only after the project owner's go-ahead)

Features are cached under Datasets/derived/ (untracked); outputs go to results/ through
results_io. SEED-VIG is exploratory-confirmatory; Cao is the confirmatory primary.
"""

import json
import re
import sys
from pathlib import Path

import mne
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import cao_data as cd, evaluation as ev, ladder as ld, results_io as rio  # noqa: E402
from src import seed_vig_data as svd  # noqa: E402

CACHE = ROOT / "Datasets" / "derived"
DELTA = 0.04
BASELINE_SECONDS = 300.0
CONFIG = {  # rungs, block length (s), whether the time-on-task baseline applies
    "seed_vig": dict(rungs=("pooled", "block", "loso", "session"), block_s=120.0, tot=True),
    "cao": dict(rungs=("pooled", "block", "loso", "session"), block_s=300.0, tot=True),
    # added after the freeze (DEVIATIONS.md 2): no block rung (label = run), workload so no
    # time-on-task, and no baseline mask, which PREREG applies to SEED-VIG and Cao only
    "pbci": dict(rungs=("pooled", "loso", "session"), block_s=300.0, tot=False, mask_baseline=False),
    # added before any COG-BCI file was opened (PREREG Addendum B, DEVIATIONS.md 4)
    "cogbci": dict(rungs=("pooled", "loso", "session"), block_s=300.0, tot=False, mask_baseline=False),
}
PBCI = ROOT / "Datasets" / "pBCI2021" / "extracted"
PBCI_LEVELS = {"MATBeasy": 0, "MATBmed": 1, "MATBdiff": 2}


def _windows(data, starts, n, sr):
    return np.stack([data[int(round(s * sr)):int(round(s * sr)) + n] for s in starts])


def build_seed_vig():
    rows, feats = [], {m: [] for m in ld.SIGNAL_METHODS}
    for rec in svd.list_recordings():
        raw, _, sr = svd.load_raw(rec)
        epochs = svd.epoch(ld.bandpass(raw, sr), sr)
        perclos = svd.load_perclos(rec)
        assert len(epochs) == len(perclos)
        time = np.arange(len(epochs)) * svd.EPOCH_SECONDS
        rest = epochs[time + svd.EPOCH_SECONDS <= BASELINE_SECONDS]
        for m, f in ld.session_features(epochs, rest, sr).items():
            feats[m].append(f)
        rows.append(pd.DataFrame({"y": (perclos >= 0.5).astype(int), "subject": svd.subject_id(rec),
                                  "day": rec, "session": rec, "time": time}))
    return pd.concat(rows, ignore_index=True), {m: np.concatenate(v) for m, v in feats.items()}


def build_cao():
    keep = set(json.loads((ROOT / "results" / "cao_inclusion.json").read_text())["primary_subjects"])
    rows, feats = [], {m: [] for m in ld.SIGNAL_METHODS}
    for rec in cd.list_recordings():
        subject, day = cd.subject_and_day(rec)
        if subject not in keep:
            continue
        data, _, sr = cd.load_eeg(rec)
        data = ld.bandpass(data, sr)
        n = int(round(cd.EPOCH_SECONDS * sr))
        # epochs end at deviation onset; every labelled trial is used, scoring masks the baseline
        trials = cd.trial_table(*cd.read_events(rec))
        trials["label"] = cd.label_trials(trials)
        trials = trials[trials["label"].notna() & (trials["onset"] >= cd.EPOCH_SECONDS)]
        epochs = _windows(data, trials["onset"].to_numpy() - cd.EPOCH_SECONDS, n, sr)
        rest = _windows(data, np.arange(0, BASELINE_SECONDS - cd.EPOCH_SECONDS + 1e-9, cd.EPOCH_SECONDS), n, sr)
        for m, f in ld.session_features(epochs, rest, sr).items():
            feats[m].append(f)
        rows.append(pd.DataFrame({"y": trials["label"].astype(int).to_numpy(), "subject": subject,
                                  "day": day, "session": rec, "time": trials["onset"].to_numpy()}))
    return pd.concat(rows, ignore_index=True), {m: np.concatenate(v) for m, v in feats.items()}


def _pbci_epochs(path):
    """(n_epochs, n_times, n_channels) in uV, channel names, sample rate. The release stores
    EEGLAB fields as top-level variables and is already epoched (2 s), band-passed (1-40 Hz)
    and average-referenced, so no further filtering is applied (DEVIATIONS.md 2)."""
    m = loadmat(path, squeeze_me=True, struct_as_record=False,
                variable_names=["data", "chanlocs", "srate"])
    return (np.asarray(m["data"], np.float64).transpose(2, 1, 0),
            [str(c.labels) for c in m["chanlocs"]], float(m["srate"]))


def build_pbci():
    rows, feats, channels = [], {m: [] for m in ld.SIGNAL_METHODS}, None
    for subject in range(1, 16):
        for session in (1, 2):
            folder = PBCI / f"P{subject:02d}" / f"S{session}" / "eeg"
            stem = f"alldata_sbj{subject:02d}_sess{session}"
            parts, labels, times = [], [], []
            for level, y in PBCI_LEVELS.items():
                ep, ch, sr = _pbci_epochs(folder / f"{stem}_{level}.set")
                channels = channels or ch
                assert ch == channels, f"{stem}_{level}: channel list differs"
                parts.append(ep), labels.append(np.full(len(ep), y)), times.append(np.arange(len(ep)) * 2.0)
            rest, ch, sr = _pbci_epochs(folder / f"{stem}_RS.set")
            assert ch == channels
            epochs = np.concatenate(parts)
            for m, f in ld.session_features(epochs, rest, sr).items():
                feats[m].append(f)
            rows.append(pd.DataFrame({"y": np.concatenate(labels), "subject": subject,
                                      "day": f"S{session}", "session": f"{subject}_{session}",
                                      "time": np.concatenate(times)}))
    return pd.concat(rows, ignore_index=True), {m: np.concatenate(v) for m, v in feats.items()}


COGBCI_X = ROOT / "Datasets" / "COG-BCI" / "extracted"
COGBCI_LEVELS = {"easy": 0, "med": 1, "diff": 2}
COGBCI_ROLES = {"easy": r"MATB_?easy", "med": r"MATB_?med", "diff": r"MATB_?diff", "rest": r"RS_?Beg.*EO"}
COGBCI_DROP = {"ECG", "CZ"}  # Cz is absent for participants 1-9 (dataset documentation)


def cogbci_eeg(names) -> list[str]:
    """Drop Cz and the ECG channel, which the files name "ECG1" (DEVIATIONS.md 6)."""
    return sorted(n for n in names if n not in COGBCI_DROP and not n.startswith("ECG"))


def cogbci_files() -> dict:
    """{(subject, session): {role: .set path}} from the extracted tree. Each role must match
    exactly one file per session or the session is left out (and counted by the caller)."""
    found = {}
    for path in COGBCI_X.rglob("*.set"):
        sub = re.search(r"sub-(\d+)", str(path), re.I)
        ses = re.search(r"ses-S?(\d+)", str(path), re.I)
        if not (sub and ses):
            continue
        key = (int(sub.group(1)), int(ses.group(1)))
        for role, pat in COGBCI_ROLES.items():
            if re.search(pat, path.stem, re.I):
                found.setdefault(key, {}).setdefault(role, []).append(path)
    return {k: {r: v[0] for r, v in roles.items() if len(v) == 1} for k, roles in found.items()}


def cogbci_included(files: dict) -> list[int]:
    """Subjects with all three MATB runs (and the start-of-session rest) in all three sessions."""
    subjects = sorted({s for s, _ in files})
    need = set(COGBCI_ROLES)
    return [s for s in subjects if all(need <= set(files.get((s, k), {})) for k in (1, 2, 3))]


def _cogbci_raw(path):
    raw = mne.io.read_raw_eeglab(path, preload=True, verbose=False)
    return raw.get_data().T * 1e6, [c.upper() for c in raw.ch_names], float(raw.info["sfreq"])


def _cogbci_channels(files, subjects):
    common = None
    for s in subjects:
        for k in (1, 2, 3):
            names = set(c.upper() for c in mne.io.read_raw_eeglab(files[(s, k)]["easy"], preload=False, verbose=False).ch_names)
            common = names if common is None else common & names
    return cogbci_eeg(common)


def _two_second_epochs(data, sr):
    n = int(round(2.0 * sr))
    k = len(data) // n
    return data[:k * n].reshape(k, n, data.shape[1])


def build_cogbci():
    files = cogbci_files()
    subjects = cogbci_included(files)
    channels = _cogbci_channels(files, subjects)
    rows, feats = [], {m: [] for m in ld.SIGNAL_METHODS}
    for s in subjects:
        for k in (1, 2, 3):
            parts, labels, times = [], [], []
            for level, y in COGBCI_LEVELS.items():
                data, names, sr = _cogbci_raw(files[(s, k)][level])
                data = ld.bandpass(data[:, [names.index(c) for c in channels]], sr)
                ep = _two_second_epochs(data, sr)
                parts.append(ep), labels.append(np.full(len(ep), y)), times.append(np.arange(len(ep)) * 2.0)
            rest, names, sr = _cogbci_raw(files[(s, k)]["rest"])
            rest = _two_second_epochs(ld.bandpass(rest[:, [names.index(c) for c in channels]], sr), sr)
            for m, f in ld.session_features(np.concatenate(parts), rest, sr).items():
                feats[m].append(f)
            rows.append(pd.DataFrame({"y": np.concatenate(labels), "subject": s, "day": f"S{k}",
                                      "session": f"{s}_S{k}", "time": np.concatenate(times)}))
    return pd.concat(rows, ignore_index=True), {m: np.concatenate(v) for m, v in feats.items()}


BUILDERS = {"seed_vig": build_seed_vig, "cao": build_cao, "pbci": build_pbci, "cogbci": build_cogbci}


def load(dataset):
    path = CACHE / f"{dataset}_ladder.npz"
    if path.exists():
        z = np.load(path, allow_pickle=True)
        return pd.DataFrame(z["meta"].item()), {m: z[m] for m in ld.SIGNAL_METHODS}
    d, X = BUILDERS[dataset]()
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(path, meta=np.array(d.to_dict("list"), dtype=object), **X)
    return d, X


def run_grid(dataset):
    cfg = CONFIG[dataset]
    d, X = load(dataset)
    d["block"] = d["session"].astype(str) + "_" + (d["time"] // cfg["block_s"]).astype(int).astype(str)
    X["z"] = ld.zscore_by_session(X["none"], d["session"].to_numpy())
    scored = (d["time"] >= BASELINE_SECONDS).to_numpy() if cfg.get("mask_baseline", True)         else np.ones(len(d), bool)
    y = d["y"].to_numpy()
    per_subject, group = [], []

    def record(rung, seed, method, pred, mask):
        ba = ld.subject_ba(d, pred, mask)
        per_subject.append(pd.DataFrame({"rung": rung, "seed": seed, "method": method,
                                         "subject": ba.index, "ba": ba.to_numpy()}))
        group.append(dict(rung=rung, seed=seed, method=method, group_ba=ld.group_ba(d, pred, mask)))

    for rung in cfg["rungs"]:
        for seed in (ld.SEEDS if rung in ("pooled", "block") else [0]):
            sp = list(ld.splits(rung, d, seed))
            print(f"{dataset} {rung} seed {seed}: {len(sp)} splits", flush=True)
            near = ld.near_training(d, sp) if rung == "block" else None
            for method in ld.METHODS:
                pred = ld.oof_predict(X[method], y, sp)
                record(rung, seed, method, pred, scored)
                if near is not None:
                    record(rung, seed, method + "_far", pred, scored & ~near)
            if cfg["tot"]:
                record(rung, seed, "time_on_task", ld.oof_predict(d[["time"]].to_numpy(), y, sp), scored)
            record(rung, seed, "subject_prior", ld.prior_predict(d, sp), scored)
            if near is not None:
                group.append(dict(rung=rung, seed=seed, method="fraction_near", group_ba=float(near[scored].mean())))

    ps = pd.concat(per_subject, ignore_index=True)
    rio.write_csv(ROOT / "results" / f"ladder_{dataset}_per_subject.csv", ps)
    rio.write_csv(ROOT / "results" / f"ladder_{dataset}_group.csv", pd.DataFrame(group))
    return ps, pd.DataFrame(group)


def theta(wide, method, upper="pooled", lower="loso"):
    """theta_i = gap(none) - gap(method), gap = upper rung minus lower rung."""
    return (wide[(upper, "none")] - wide[(lower, "none")]) - (wide[(upper, method)] - wide[(lower, method)])


def mixed_theta(wide, method, upper="pooled"):
    long = pd.DataFrame([dict(subject=s, protocol=p, method=m, ba=wide.loc[s, (p, m)])
                         for s in wide.index for p in (upper, "loso") for m in ("none", method)])
    long["protocol"] = pd.Categorical(long["protocol"], ["loso", upper])
    long["method"] = pd.Categorical(long["method"], ["none", method])
    fit = smf.mixedlm("ba ~ protocol * method", long, groups=long["subject"]).fit(reml=True)
    term = f"protocol[T.{upper}]:method[T.{method}]"
    lo, hi = fit.conf_int().loc[term]
    return {"theta": -fit.params[term], "ci95": [-hi, -lo]}


def describe(values):
    values = values.dropna()
    mean, lo, hi = ev.bootstrap_ci(values.to_numpy())
    _, p = ev.paired_permutation_test(values.to_numpy(), np.zeros(len(values)))
    return {"n": int(len(values)), "mean": mean, "ci95": [lo, hi], "perm_p": p}


def summarise(dataset, ps, group):
    wide = ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"])
    seed_sd = ps[ps["rung"].isin(["pooled", "block"])].groupby(["rung", "method", "seed"])["ba"].mean() \
        .groupby(["rung", "method"]).std().to_dict()
    complete = wide[[(r, m) for r in ("pooled", "block", "loso") for m in ld.METHODS]].dropna().index
    w = wide.loc[complete]
    out = {"dataset": dataset, "n_subjects": int(len(w)),
           "mean_ba": {f"{r}/{m}": float(wide[(r, m)].mean()) for r, m in wide.columns},
           "group_ba": {f"{r}/{m}": float(v) for (r, m), v in
                        group.groupby(["rung", "method"])["group_ba"].mean().items()},
           "seed_sd_of_mean_ba": {f"{r}/{m}": float(v) for (r, m), v in seed_sd.items()},
           "theta": {}, "identity_rung_S3": {}}
    for method in ("ea", "ra", "z", "ea_rest"):
        t = describe(theta(w, method))
        t["decision_row"] = ld.decision_row(*t["ci95"], DELTA, t["n"])
        t["mixed_model"] = mixed_theta(w, method)
        t["mixed_model"]["decision_row"] = ld.decision_row(*t["mixed_model"]["ci95"], DELTA, t["n"])
        out["theta"][method] = t
        out["identity_rung_S3"][method] = describe(theta(w, method, upper="block"))
    ident_none = (w[("block", "none")] - w[("loso", "none")]).mean()
    out["identity_rung_S3"]["ea_fraction_of_identity_rung"] = float(
        theta(w, "ea", upper="block").mean() / ident_none) if ident_none else None
    out["components_none"] = {
        "adjacency_pooled_minus_block": describe(w[("pooled", "none")] - w[("block", "none")]),
        "identity_block_minus_loso": describe(w[("block", "none")] - w[("loso", "none")]),
        "gap_pooled_minus_loso": describe(w[("pooled", "none")] - w[("loso", "none")])}
    if ("loso", "time_on_task") in wide.columns:
        out["S6_eeg_minus_time_on_task_loso"] = describe(w[("loso", "none")] - wide.loc[complete, ("loso", "time_on_task")])
    if "session" in wide.columns.get_level_values(0):
        sess = wide[[c for c in wide.columns if c[0] in ("session", "loso") and c[1] in ("none", "ea")]].dropna()
        out["session_rung_per_subject"] = {str(s): {f"{r}/{m}": float(v) for (r, m), v in row.items()}
                                           for s, row in sess.iterrows()}
    out["block_boundary"] = {
        "fraction_scored_block_test_epochs_within_90s_of_training": out["group_ba"].get("block/fraction_near"),
        **{f"{m}_all_vs_far": [float(w[("block", m)].mean()), float(wide.loc[complete, ("block", m + "_far")].mean())]
           for m in ("none", "ea")}}
    if dataset == "seed_vig":
        out["overlap_with_legacy"] = overlap_seed_vig(w)
    rio.write_json(ROOT / "results" / f"ladder_{dataset}_summary.json", out)
    return out


def overlap_seed_vig(w):
    """Method none against the legacy runs (early_stopping auto and False, no band-pass,
    one fold assignment, no scoring mask), per subject where legacy has per-subject files."""
    res = {}
    for tag, path in (("auto", "seed_vig_partition_gap_per_subject.csv"),
                      ("es_false", "seed_vig_partition_gap_per_subject_es_false.csv")):
        old = pd.read_csv(ROOT / "results" / path).set_index("subject")
        for rung, col in (("loso", "loso_balanced_accuracy"), ("pooled", "pooled_balanced_accuracy")):
            new = w[(rung, "none")]
            common = new.index.intersection(old.index)
            diff = new[common] - old.loc[common, col]
            res[f"{rung}_vs_{tag}"] = {"legacy_mean": float(old.loc[common, col].mean()),
                                       "new_mean": float(new[common].mean()),
                                       "mean_diff": float(diff.mean()), "max_abs_diff": float(diff.abs().max()),
                                       "per_subject_r": float(np.corrcoef(new[common], old.loc[common, col])[0, 1])}
    legacy_block = json.loads((ROOT / "results" / "exp07_block_split_summary.json").read_text())["seed_vig"]
    res["block_vs_auto_mean_only"] = {"legacy_mean": legacy_block["pooled_block"]["mean"],
                                      "new_mean": float(w[("block", "none")].mean())}
    return res


if __name__ == "__main__":
    name = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == "summary":
        ps = pd.read_csv(ROOT / "results" / f"ladder_{name}_per_subject.csv")
        group = pd.read_csv(ROOT / "results" / f"ladder_{name}_group.csv")
    else:
        ps, group = run_grid(name)
    if name not in ("pbci", "cogbci"):  # summarised by exp15 / exp18 (DEVIATIONS.md 2, 4)
        print(json.dumps(summarise(name, ps, group)["theta"], indent=1))
