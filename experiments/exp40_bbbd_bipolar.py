"""BBBD: does the ear-adjacent ISC effect survive local bipolar derivations?

    python experiments/exp40_bbbd_bipolar.py

In exp39 the ear-adjacent channels were taken against the recording reference. That
reference can carry activity from distant sites into T7/T8. An earbud measures only a
local potential difference, so here each derivation is the difference of two neighbouring
ear-adjacent electrodes. The reference cancels in every one of them. Preprocessing, ISC
and the tests are exactly those of exp39.

Primary, fixed before running: the two unilateral pairs T7-TP7 and T8-TP8, with ISC
averaged over the two derivations. Secondary: FT7-TP7 with FT8-TP8, and the cross-head
T7-T8.
"""

import sys
from pathlib import Path

import mne
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from src import results_io as rio  # noqa: E402
from exp39_bbbd_full import DATA, SR, TESTED, boot, eog_path, isc_table, load, quiz  # noqa: E402

PAIRS = {"unilateral_T7TP7_T8TP8": [("T7", "TP7"), ("T8", "TP8")],
         "unilateral_FT7TP7_FT8TP8": [("FT7", "TP7"), ("FT8", "TP8")],
         "crosshead_T7T8": [("T7", "T8")]}
PAIR_LIST = [p for pairs in PAIRS.values() for p in pairs]


def main():
    tables = []
    for e in (2, 3, 4, 5):
        files = [f for f in sorted((DATA / f"experiment{e}").glob("sub-*/ses-*/eeg/*_eeg.bdf")) if eog_path(f).exists()]
        signals = {}
        for f in files:
            sub, ses, task = f.stem.split("_")[:3]
            names, x = load(f)
            idx = {c: i for i, c in enumerate(names)}
            bip = np.column_stack([x[:, idx[a]] - x[:, idx[b]] for a, b in PAIR_LIST])
            signals[(sub, ses, task)] = mne.filter.resample(bip, down=SR // 32, axis=0).astype(np.float32)
        print(f"experiment {e}: {len(files)} files", flush=True)
        for name, pairs in PAIRS.items():
            t = isc_table(signals, [PAIR_LIST.index(p) for p in pairs])
            t["experiment"], t["montage"] = e, name
            tables.append(t)
    isc_all = pd.concat(tables)
    isc_all.to_csv(ROOT / "results" / "bbbd_isc_bipolar.csv", index=False)

    out = {"label": "BBBD bipolar ear-adjacent derivations, primary fixed before running", "memory": {}, "attention_isc": {}}
    for name in PAIRS:
        isc = isc_all[isc_all.montage == name]
        tested = pd.concat([isc[(isc.experiment == e) & (isc.session == s)].merge(quiz(e), on=["subject", "video"])
                            for e, s in TESTED.items()])
        cell = tested.groupby(["experiment", "video"])
        tested["isc_c"] = tested.isc - cell.isc.transform("mean")
        tested["acc_c"] = tested.acc - cell.acc.transform("mean")
        subj = tested.groupby(["experiment", "subject"])[["isc_c", "acc_c"]].mean()
        rho_s, rho_r = spearmanr(subj.isc_c, subj.acc_c), spearmanr(tested.isc_c, tested.acc_c)
        out["memory"][name] = {"rho_subject": float(rho_s.statistic), "p_subject": float(rho_s.pvalue),
                               "n_subjects": int(len(subj)), "rho_rows": float(rho_r.statistic), "p_rows": float(rho_r.pvalue),
                               "per_experiment": {int(e): float(spearmanr(s.isc_c, s.acc_c).statistic)
                                                  for e, s in subj.groupby(level=0)},
                               "mean_isc_tested": float(tested.isc.mean())}
        att = isc[isc.experiment.isin([2, 3])]
        w = att.pivot_table(index=["experiment", "subject"], columns="session", values="isc")
        d = (w["ses-01"] - w["ses-02"]).dropna()
        out["attention_isc"][name] = {"attentive_minus_distracted": float(d.mean()), "ci95": boot(d),
                                      "wilcoxon_p": float(wilcoxon(d).pvalue), "n": int(len(d)),
                                      "share_positive": float((d > 0).mean())}
        print(name, out["memory"][name], out["attention_isc"][name], flush=True)
    rio.write_json(ROOT / "results" / "bbbd_bipolar.json", out)


if __name__ == "__main__":
    main()
