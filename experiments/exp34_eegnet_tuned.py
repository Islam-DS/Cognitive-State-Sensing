"""EEGNet on the primary dataset with its hyperparameters chosen inside each training fold
(DEVIATIONS.md 22). Post hoc and exploratory: nothing here changes a preregistered estimate.

    python experiments/exp34_eegnet_tuned.py

Inputs, splits, early stopping and scoring are those of exp32. For every outer fold each grid
configuration is trained on the fold's fitting portion, and the one with the highest balanced
accuracy on the fold's validation portion (a random 20% of training epochs when pooled, four
training subjects under LOSO) predicts the test epochs. The test subject or test epochs never
inform the choice. Every finished fold is appended to a checkpoint, so an interrupted run resumes.
"""

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import balanced_accuracy_score

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import exp14_ladder as ex  # noqa: E402
import exp29_decoders_mechanisms as dm  # noqa: E402
import exp32_eegnet_cao as e32  # noqa: E402
from src import eegnet_train as et, ladder as ld, results_io as rio  # noqa: E402

GRID = [{"lr": lr, "drop_prob": p, "F1": f1, "D": 2, "F2": 2 * f1}
        for lr, p, f1 in itertools.product((1e-3, 3e-4), (0.25, 0.5), (8, 16))]
CACHE = ROOT / "Datasets" / "derived" / "cao_eegnet_epochs.npz"
CHECKPOINT = ROOT / "results" / "eegnet_tuned_cao_checkpoint.jsonl"


def fold_indices(train, groups, seed, loso_subject):
    if loso_subject is None:
        perm = np.random.default_rng(seed).permutation(train)
        n_val = int(len(perm) * e32.POOLED_VAL_FRACTION)
        return perm[n_val:], perm[:n_val]
    fit_mask, val_mask, _ = et.loso_fold_indices(groups, loso_subject, seed)
    fit, val = np.flatnonzero(fit_mask), np.flatnonzero(val_mask)
    assert loso_subject not in set(groups[fit]) | set(groups[val])
    return fit, val


def tuned_fold(X, y, train, test, seed, groups, device, loso_subject):
    fit, val = fold_indices(train, groups, seed, loso_subject)
    assert not set(fit) & set(test) and not set(val) & set(test)
    Xf, Xv, Xt = et.normalize(X[fit], X[val], X[test])
    best = None
    val_ba = []
    for k, cfg in enumerate(GRID):
        params = {key: v for key, v in cfg.items() if key != "lr"}
        model, _, _, stop = et.fit_eegnet(Xf, y[fit], Xv, y[val], X.shape[1], seed, device, lr=cfg["lr"], **params)
        score = balanced_accuracy_score(y[val], et.predict(model, Xv, device)[0])
        val_ba.append(float(score))
        if best is None or score > best[0]:
            best = (score, k, et.predict(model, Xt, device)[0], stop)
        del model
        torch.cuda.empty_cache()
    return {"config": best[1], "stop": int(best[3]), "val_ba": val_ba, "pred": best[2].astype(int).tolist()}


def main():
    torch.backends.cudnn.deterministic, torch.backends.cudnn.benchmark = True, False
    device = "cuda" if torch.cuda.is_available() else "cpu"
    if not CACHE.exists():
        np.savez(CACHE, **e32.epochs_by_method())
    epochs = dict(np.load(CACHE))
    d, _ = ex.load("cao")
    assert all(len(v) == len(d) for v in epochs.values())
    y, groups = d["y"].to_numpy().astype(np.int64), d["subject"].to_numpy()
    scored = (d["time"] >= ex.BASELINE_SECONDS).to_numpy()
    done = {}
    if CHECKPOINT.exists():
        for line in CHECKPOINT.read_text().splitlines():
            r = json.loads(line)
            done[(r["rung"], r["seed"], r["method"], r["fold"])] = r
    rows = []
    for rung in ("pooled", "loso"):
        for seed in (ld.SEEDS if rung == "pooled" else [0]):
            sp = list(ld.splits(rung, d, seed))
            for method, X in epochs.items():
                pred = np.full(len(y), np.nan)
                for fold, (train, test) in enumerate(sp):
                    key = (rung, seed, method, fold)
                    if key not in done:
                        subject = groups[test][0] if rung == "loso" else None
                        r = tuned_fold(X, y, train, test, seed, groups, device, subject)
                        r.update(rung=rung, seed=seed, method=method, fold=fold)
                        with CHECKPOINT.open("a") as f:
                            f.write(json.dumps(r) + "\n")
                        done[key] = r
                        print(f"{rung} seed {seed} {method} fold {fold}: config {r['config']}", flush=True)
                    pred[test] = done[key]["pred"]
                ba = ld.subject_ba(d, pred, scored)
                rows.append(pd.DataFrame({"rung": rung, "method": method, "seed": seed,
                                          "subject": ba.index, "ba": ba.values}))
    ps = pd.concat(rows)
    w = ps.groupby(["subject", "rung", "method"])["ba"].mean().unstack(["rung", "method"]).dropna()
    out = dm.summary(w, "ea")
    loso_none = ex.describe(w[("loso", "none")] - 0.5)
    informative = loso_none["ci95"][0] > 0
    out["reading"] = dm.decoder_reading(out["theta"]) if informative else "uninformative: LOSO accuracy without alignment not above chance"
    chosen = pd.DataFrame([{"rung": r["rung"], "method": r["method"], "config": r["config"]} for r in done.values()])
    stops = [r["stop"] for r in done.values()]
    out.update({"label": "post hoc, exploratory; DEVIATIONS.md 22", "device": device, "grid": GRID,
                "loso_none_minus_chance": loso_none, "informative": bool(informative),
                "config_counts": {f"{r}/{m}": g["config"].value_counts().sort_index().to_dict()
                                  for (r, m), g in chosen.groupby(["rung", "method"])},
                "stopping_epoch": {"median": float(np.median(stops)), "min": int(min(stops)), "max": int(max(stops))},
                "per_subject": {f"{r}/{m}": w[(r, m)].round(6).to_dict() for r, m in w.columns}})
    rio.write_json(ROOT / "results" / "eegnet_tuned_cao.json", out)
    print(json.dumps({k: out[k] for k in ("theta", "pooled_effect", "loso_effect", "mean_ba", "reading")}, indent=1, default=str))


if __name__ == "__main__":
    main()
