"""Experiment 4: does the partition gap survive a model that can use spatial and temporal
structure (Part A), and does channel reduction look different through it (Part B)?

Design settled under Rule 3 (see docs/decisions.md): fixed, unsearched EEGNet
hyperparameters; per-channel normalisation from training-fold statistics only; a
subject-grouped validation carve-out inside every LOSO fold and an epoch-level one inside
every pooled fold, each asserted disjoint from its own training and test sets
(src/eegnet_train.py); ten seeds for Part A, five for Part B; the pooled arm run as
stratified five-fold CV, matching the fold count (if not, until now, the actual practice;
Experiment 1's pooled arm was a single 80/20 split) so its precision is comparable to LOSO's
21-subject spread rather than resting on one draw.

This is a long-running job (the honest compute estimate was ~30 hours typical, ~90 hours
worst case) so every completed run is written to a checkpoint
file immediately and skipped on restart. Kill and re-run this script freely; it resumes.
"""

import gc
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import eegnet_data, eegnet_train as et

RESULTS_DIR = ROOT / "results"
CHECKPOINT_PATH = RESULTS_DIR / "exp04_checkpoint.jsonl"
PERCLOS_CUTOFF = 0.5
SEEDS_A = list(range(10))
SEEDS_B = list(range(5))
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

MONTAGES_B = {
    "ear_6": ["FT7", "FT8", "T7", "T8", "TP7", "TP8"],
    "ear_4": ["T7", "T8", "TP7", "TP8"],
    "ear_2": ["T7", "T8"],
    "nonear_6": ["CP1", "CP2", "PO3", "PO4", "O1", "O2"],
    "nonear_4": ["PO3", "PO4", "O1", "O2"],
    "nonear_2": ["O1", "O2"],
}


def load_completed_keys() -> set:
    if not CHECKPOINT_PATH.exists():
        return set()
    keys = set()
    with open(CHECKPOINT_PATH) as fh:
        for line in fh:
            if line.strip():
                keys.add(json.loads(line)["run_id"])
    return keys


def append_result(record: dict) -> None:
    with open(CHECKPOINT_PATH, "a") as fh:
        fh.write(json.dumps(record) + "\n")


def cleanup():
    gc.collect()
    if DEVICE == "cuda":
        torch.cuda.empty_cache()


def train_and_predict(Xtr, ytr, Xv, yv, Xte, n_chans, seed, max_retries=2):
    """A single transient CUDA OOM (observed once during the smoke test on this 6GB GPU)
    should not take down an unattended multi-hour job. Retry after clearing the cache;
    anything else propagates, since that would indicate a real bug, not memory pressure."""
    for attempt in range(max_retries + 1):
        try:
            model, tl, vl, stop_ep = et.fit_eegnet(Xtr, ytr, Xv, yv, n_chans=n_chans, seed=seed, device=DEVICE)
            preds, probs = et.predict(model, Xte, DEVICE)
            del model
            return tl, vl, stop_ep, preds, probs
        except RuntimeError as e:
            if "out of memory" not in str(e).lower() or attempt == max_retries:
                raise
            print(f"    OOM (attempt {attempt + 1}/{max_retries + 1}), clearing cache and retrying...")
            cleanup()
            time.sleep(5)


def run_loso_task(run_id, X, y, groups, seed, part, montage):
    for test_subject in sorted(set(groups.tolist())):
        rid = f"{run_id}|subj{test_subject}"
        if rid in DONE:
            continue
        train_idx, val_idx, test_idx = et.loso_fold_indices(groups, test_subject, seed)
        Xtr, Xv, Xte = et.normalize(X[train_idx], X[val_idx], X[test_idx])
        t0 = time.time()
        tl, vl, stop_ep, preds, probs = train_and_predict(
            Xtr, y[train_idx], Xv, y[val_idx], Xte, n_chans=X.shape[1], seed=seed
        )
        elapsed = time.time() - t0
        record = {
            "run_id": rid, "part": part, "arm": "loso", "montage": montage, "seed": seed,
            "test_subject": int(test_subject), "stopping_epoch": stop_ep,
            "train_losses": tl, "val_losses": vl,
            "y_true": y[test_idx].tolist(), "y_pred": preds.tolist(), "y_prob": probs.tolist(),
            "elapsed_s": elapsed,
        }
        append_result(record)
        DONE.add(rid)
        cleanup()
        print(f"  {rid}: stop_ep={stop_ep} elapsed={elapsed:.0f}s")


def run_pooled_task(run_id, X, y, groups, seed, part, montage):
    for fold_id, train_idx, val_idx, test_idx in et.pooled_cv_folds(y, seed):
        rid = f"{run_id}|fold{fold_id}"
        if rid in DONE:
            continue
        Xtr, Xv, Xte = et.normalize(X[train_idx], X[val_idx], X[test_idx])
        t0 = time.time()
        tl, vl, stop_ep, preds, probs = train_and_predict(
            Xtr, y[train_idx], Xv, y[val_idx], Xte, n_chans=X.shape[1], seed=seed
        )
        elapsed = time.time() - t0
        record = {
            "run_id": rid, "part": part, "arm": "pooled", "montage": montage, "seed": seed,
            "fold": fold_id, "stopping_epoch": stop_ep,
            "train_losses": tl, "val_losses": vl,
            "test_idx": test_idx.tolist(), "groups_test": groups[test_idx].tolist(),
            "y_true": y[test_idx].tolist(), "y_pred": preds.tolist(), "y_prob": probs.tolist(),
            "elapsed_s": elapsed,
        }
        append_result(record)
        DONE.add(rid)
        cleanup()
        print(f"  {rid}: stop_ep={stop_ep} elapsed={elapsed:.0f}s")


DONE: set = set()


def main():
    global DONE
    DONE = load_completed_keys()
    print(f"device: {DEVICE}, {len(DONE)} runs already completed")

    print("building filtered 17-channel raw epochs...")
    X17, perclos, groups, channels = eegnet_data.build_raw_epochs()
    y = (perclos >= PERCLOS_CUTOFF).astype(np.int64)
    channel_index = {ch: i for i, ch in enumerate(channels)}

    print("=== Part A: 17-channel LOSO, 10 seeds ===")
    for seed in SEEDS_A:
        run_loso_task(f"partA_loso|17ch|seed{seed}", X17, y, groups, seed, "A", "17ch")

    print("=== Part A: 17-channel pooled, stratified 5-fold, 10 seeds ===")
    for seed in SEEDS_A:
        run_pooled_task(f"partA_pooled|17ch|seed{seed}", X17, y, groups, seed, "A", "17ch")

    print("=== Part B: 6 montages, LOSO, 5 seeds ===")
    for montage_name, chans in MONTAGES_B.items():
        cols = [channel_index[c] for c in chans]
        Xsub = X17[:, cols, :]
        for seed in SEEDS_B:
            run_loso_task(f"partB_loso|{montage_name}|seed{seed}", Xsub, y, groups, seed, "B", montage_name)

    print("all Experiment 4 runs complete.")


if __name__ == "__main__":
    main()
