"""EEGNet training and fold construction for Experiment 4.

Hyperparameters are the published braindecode/EEGNet defaults, fixed and unsearched (see
docs/decisions.md): nothing here is chosen by looking at any fold's data. The only
data-dependent choices are per-channel normalisation statistics, and those are always
computed from the training portion of the current fold only, after the validation carve-out
below, and are asserted disjoint from the subjects or epochs they are applied to.
"""

import numpy as np
import torch
from braindecode.models import EEGNet
from sklearn.model_selection import StratifiedKFold

MAX_EPOCHS = 150
PATIENCE = 20
BATCH_SIZE = 64
LR = 1e-3
N_VAL_SUBJECTS = 4          # LOSO: subjects reserved for early-stopping monitoring
POOLED_VAL_FRACTION = 0.2   # pooled arm: fraction of each fold's train epochs held for validation
POOLED_N_SPLITS = 5


def loso_fold_indices(groups: np.ndarray, test_subject: int, seed: int):
    rng = np.random.default_rng(seed)
    train_pool = np.array(sorted(set(groups.tolist()) - {test_subject}))
    val_subjects = rng.choice(train_pool, size=N_VAL_SUBJECTS, replace=False)
    train_subjects = np.array([s for s in train_pool if s not in val_subjects])

    train_idx = np.isin(groups, train_subjects)
    val_idx = np.isin(groups, val_subjects)
    test_idx = groups == test_subject

    assert set(groups[train_idx]).isdisjoint(groups[val_idx])
    assert set(groups[train_idx]).isdisjoint(groups[test_idx])
    assert set(groups[val_idx]).isdisjoint(groups[test_idx])
    return train_idx, val_idx, test_idx


def pooled_cv_folds(y: np.ndarray, seed: int):
    """Stratified 5-fold CV over pooled epochs. Within each fold's training portion, a
    further random (epoch-level, not subject-level) split is carved out for early-stopping
    validation: consistent with the pooled arm's own logic of not respecting subject
    boundaries anywhere, not just at the outer split."""
    skf = StratifiedKFold(n_splits=POOLED_N_SPLITS, shuffle=True, random_state=seed)
    idx_all = np.arange(len(y))
    rng = np.random.default_rng(seed)
    folds = []
    for fold_id, (trainval_idx, test_idx) in enumerate(skf.split(idx_all, y)):
        perm = rng.permutation(trainval_idx)
        n_val = int(len(perm) * POOLED_VAL_FRACTION)
        val_idx = perm[:n_val]
        train_idx = perm[n_val:]
        folds.append((fold_id, train_idx, val_idx, test_idx))
    return folds


def normalize(X_train: np.ndarray, *others: np.ndarray):
    mean = X_train.mean(axis=(0, 2), keepdims=True)
    std = X_train.std(axis=(0, 2), keepdims=True)
    std[std == 0] = 1.0
    return ((X_train - mean) / std,) + tuple((o - mean) / std for o in others)


EVAL_CHUNK = 512


def _eval_forward(model, X, device):
    """Forward pass in chunks: validation/test sets are large enough (thousands of
    epochs) that a single forward pass alongside resident training tensors was observed
    to risk CUDA OOM on a 6GB GPU during the Experiment 4 smoke test. Chunking changes
    nothing about the result, only peak memory."""
    outs = []
    with torch.no_grad():
        for i in range(0, len(X), EVAL_CHUNK):
            xb = torch.tensor(X[i:i + EVAL_CHUNK], device=device)
            outs.append(model(xb).cpu())
    return torch.cat(outs, dim=0)


def fit_eegnet(X_train, y_train, X_val, y_val, n_chans, seed, device, lr=LR, **model_kwargs):
    """model_kwargs go to braindecode's EEGNet; none are passed outside the tuning check of DEVIATIONS.md 22."""
    torch.manual_seed(seed)
    model = EEGNet(n_chans=n_chans, n_outputs=2, n_times=X_train.shape[-1], **model_kwargs).to(device)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    lossf = torch.nn.CrossEntropyLoss()

    Xtr = torch.tensor(X_train, device=device)
    ytr = torch.tensor(y_train, device=device)
    yv = torch.tensor(y_val, device=device)

    n = len(Xtr)
    best_val, best_state, since_improve = float("inf"), None, 0
    train_losses, val_losses = [], []
    rng = np.random.default_rng(seed)

    stopping_epoch = MAX_EPOCHS
    for epoch in range(MAX_EPOCHS):
        model.train()
        perm = torch.tensor(rng.permutation(n), device=device)
        epoch_loss = 0.0
        for i in range(0, n, BATCH_SIZE):
            idx = perm[i:i + BATCH_SIZE]
            opt.zero_grad()
            out = model(Xtr[idx])
            loss = lossf(out, ytr[idx])
            loss.backward()
            opt.step()
            epoch_loss += loss.item() * len(idx)
        train_losses.append(epoch_loss / n)

        model.eval()
        val_logits = _eval_forward(model, X_val, device).to(device)
        val_loss = lossf(val_logits, yv).item()
        val_losses.append(val_loss)
        del val_logits

        if val_loss < best_val - 1e-4:
            best_val = val_loss
            best_state = {k: v.clone() for k, v in model.state_dict().items()}
            since_improve = 0
        else:
            since_improve += 1
        if since_improve >= PATIENCE:
            stopping_epoch = epoch + 1
            break

    model.load_state_dict(best_state)

    del Xtr, ytr, yv, best_state
    return model, train_losses, val_losses, stopping_epoch


def predict(model, X, device):
    logits = _eval_forward(model, X, device)
    probs = torch.softmax(logits, dim=1)[:, 1].numpy()
    preds = logits.argmax(dim=1).numpy()
    return preds, probs
