"""Subject identity probe: is subject identity recoverable from the same band-power
features used for the vigilance model, ignoring PERCLOS entirely?

This tests the mechanism the RQ1 write-up asserts rather than assumes it: that pooled
splitting lets a model key on stable, subject-specific spectral signatures. Evaluation is
a stratified within-subject split (every subject contributes epochs to both train and
test) rather than leave-one-subject-out, because the question is whether identity is
recoverable at all, not whether it generalises to a person the model has never seen, by
definition a held-out subject's own label cannot be predicted under LOSO.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import accuracy_score, balanced_accuracy_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import evaluation as ev, results_io as rio, seed_vig_data as svd, seed_vig_dataset
from src.features import BANDS

RESULTS_DIR = ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

TEST_SIZE = 0.2
CHANNELS = svd.load_raw(svd.list_recordings()[0])[1]  # channel order, from the data itself
N_BANDS = len(BANDS)


model_factory = ev.gbt


def fit_eval(X, y, train_idx, test_idx):
    model = model_factory()
    model.fit(X[train_idx], y[train_idx])
    pred = model.predict(X[test_idx])
    return {
        "accuracy": float(accuracy_score(y[test_idx], pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y[test_idx], pred)),
    }


def main():
    print("building SEED-VIG feature matrix (identity target, PERCLOS unused)...")
    X, _, subject_id, _ = seed_vig_dataset.build()

    idx = np.arange(len(subject_id))
    train_idx, test_idx = train_test_split(
        idx, test_size=TEST_SIZE, stratify=subject_id, random_state=0
    )

    n_subjects_present = len(np.unique(subject_id))
    uniform_chance = 1.0 / n_subjects_present
    majority_class_baseline = ev.chance_level(subject_id[test_idx])
    # AUDIT.md P10: these are two different quantities. uniform_chance (1/21) is the
    # correct reference for balanced accuracy, which is what this project reports as its
    # primary metric everywhere else. majority_class_baseline is the raw-accuracy
    # reference (largest subject's share of the test split): previously the only value
    # stored, and previously mislabelled as "21-way chance" against a balanced-accuracy
    # headline number in the manuscript text and Figure 2. Both are now reported, neither
    # is called "chance" without saying which one.
    print(f"uniform 21-way chance (1/21): {uniform_chance:.4f}")
    print(f"majority-class baseline (largest subject's share of the test split): "
          f"{majority_class_baseline:.4f}")

    full = fit_eval(X, subject_id, train_idx, test_idx)
    print(f"full 85-feature model: accuracy={full['accuracy']:.4f} "
          f"balanced_accuracy={full['balanced_accuracy']:.4f} vs uniform chance="
          f"{uniform_chance:.4f} vs majority-class baseline={majority_class_baseline:.4f}")

    print("per-channel breakdown (5 band-power features per channel)...")
    per_channel = {}
    for c, ch_name in enumerate(CHANNELS):
        cols = slice(c * N_BANDS, (c + 1) * N_BANDS)
        result = fit_eval(X[:, cols], subject_id, train_idx, test_idx)
        per_channel[ch_name] = result
        print(f"  {ch_name}: accuracy={result['accuracy']:.4f}")

    print("per-band breakdown (17 channels, one band each)...")
    per_band = {}
    for b, band_name in enumerate(BANDS):
        cols = [c * N_BANDS + b for c in range(len(CHANNELS))]
        result = fit_eval(X[:, cols], subject_id, train_idx, test_idx)
        per_band[band_name] = result
        print(f"  {band_name}: accuracy={result['accuracy']:.4f}")

    summary = {
        "n_epochs": int(X.shape[0]),
        "n_subjects": int(len(np.unique(subject_id))),
        "test_size": TEST_SIZE,
        "uniform_chance_21way": uniform_chance,
        "majority_class_baseline_21way": majority_class_baseline,
        "full_feature_model": full,
        "per_channel": per_channel,
        "per_band": per_band,
        "model": {"type": "HistGradientBoostingClassifier", **ev.GBT_PARAMS, "random_state": 0},
    }
    json_path = RESULTS_DIR / "seed_vig_identity_probe_summary.json"
    rio.write_json(json_path, summary)
    print(f"wrote {json_path}")

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    channels_sorted = sorted(CHANNELS, key=lambda c: per_channel[c]["accuracy"], reverse=True)
    ax = axes[0]
    ax.barh(
        channels_sorted,
        [per_channel[c]["accuracy"] for c in channels_sorted],
        color=["tab:red" if c in ("FT7", "FT8", "T7", "T8", "TP7", "TP8") else "tab:grey"
               for c in channels_sorted],
    )
    ax.axvline(majority_class_baseline, color="black", linestyle="--", linewidth=1,
               label="majority-class baseline (accuracy)")
    ax.set_xlabel("Subject-identity accuracy (5 features, one channel)")
    ax.set_title("Per-channel identity accuracy\n(red = ear-adjacent)")
    ax.legend(loc="lower right", fontsize=8)

    ax = axes[1]
    band_names = list(BANDS)
    ax.bar(band_names, [per_band[b]["accuracy"] for b in band_names], color="tab:blue")
    ax.axhline(majority_class_baseline, color="black", linestyle="--", linewidth=1,
               label="majority-class baseline (accuracy)")
    ax.set_ylabel("Subject-identity accuracy (17 features, one band)")
    ax.set_title("Per-band identity accuracy")
    ax.legend(loc="lower right", fontsize=8)

    fig.suptitle(f"SEED-VIG subject-identity probe: full-feature accuracy {full['accuracy']:.3f} "
                 f"vs. majority-class baseline {majority_class_baseline:.3f} "
                 f"(uniform 1/21 chance = {uniform_chance:.3f})")
    fig.tight_layout()
    plot_path = RESULTS_DIR / "seed_vig_identity_probe_plot.png"
    rio.save_figure(fig, plot_path, dpi=150)
    print(f"wrote {plot_path}")


if __name__ == "__main__":
    main()
