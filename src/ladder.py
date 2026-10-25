"""Protocol ladder x alignment grid, as fixed in PREREG.md sections 5-7.

Every rung and method sees the same epochs, features, model and scoring mask; only the split
and the alignment step differ. Predictions are kept out of fold so that per-subject BA,
group-level BA and the baselines are all computed from the same predictions.
"""

import mne
import numpy as np
import pandas as pd
from pyriemann.estimation import Covariances
from pyriemann.utils.mean import mean_riemann
from sklearn.covariance import LedoitWolf
from sklearn.metrics import balanced_accuracy_score
from sklearn.model_selection import LeaveOneGroupOut, StratifiedGroupKFold, StratifiedKFold

from src import evaluation as ev, features

L_FREQ, H_FREQ = 1.0, 45.0
SEEDS = range(5)
SIGNAL_METHODS = ("none", "ea", "ea_rest", "ra")
METHODS = SIGNAL_METHODS + ("z",)
NEAR_SECONDS = 90.0


def bandpass(data: np.ndarray, sample_rate: float) -> np.ndarray:
    """data (n_samples, n_channels), filtered as one continuous recording before epoching."""
    return mne.filter.filter_data(data.T.astype(np.float64), sample_rate, L_FREQ, H_FREQ,
                                  verbose=False).T


def _inv_sqrt(R: np.ndarray) -> np.ndarray:
    w, V = np.linalg.eigh(R)
    return (V / np.sqrt(w)) @ V.T


def _ea_reference(epochs: np.ndarray) -> np.ndarray:
    return LedoitWolf().fit(epochs.reshape(-1, epochs.shape[-1])).covariance_


def _ra_reference(epochs: np.ndarray) -> np.ndarray:
    covs = Covariances(estimator="lwf").fit_transform(epochs.transpose(0, 2, 1))
    return mean_riemann(covs)


def session_features(epochs: np.ndarray, rest: np.ndarray, sample_rate: float) -> dict:
    """Band-power features of one session's epochs under each signal-level method. epochs and
    rest are (n, n_times, n_channels); rest is the label-blind EA-rest reference segment."""
    refs = {"ea": _ea_reference(epochs), "ea_rest": _ea_reference(rest), "ra": _ra_reference(epochs)}
    out = {"none": features.band_power(epochs, sample_rate)}
    for name, R in refs.items():
        out[name] = features.band_power(epochs @ _inv_sqrt(R), sample_rate)
    return out


def zscore_by_session(X: np.ndarray, sessions: np.ndarray) -> np.ndarray:
    Z = np.empty_like(X)
    for s in np.unique(sessions):
        m = sessions == s
        Z[m] = (X[m] - X[m].mean(axis=0)) / X[m].std(axis=0)
    return Z


def splits(rung: str, d: pd.DataFrame, seed: int = 0):
    """(train, test) index pairs. d has columns y, subject, day, block."""
    idx, y = np.arange(len(d)), d["y"].to_numpy()
    if rung == "pooled":
        yield from StratifiedKFold(5, shuffle=True, random_state=seed).split(idx, y)
    elif rung == "block":
        yield from StratifiedGroupKFold(5, shuffle=True, random_state=seed).split(idx, y, d["block"])
    elif rung == "loso":
        for train, test in LeaveOneGroupOut().split(idx, y, d["subject"]):
            ev.assert_group_disjoint(d["subject"].to_numpy()[train], d["subject"].to_numpy()[test])
            yield train, test
    elif rung == "session":
        multi = d.groupby("subject")["day"].nunique()
        for s in multi[multi >= 2].index:
            for day in d.loc[d["subject"] == s, "day"].unique():
                test = ((d["subject"] == s) & (d["day"] == day)).to_numpy()
                yield idx[~test], idx[test]
    else:
        raise ValueError(rung)


def oof_predict(X: np.ndarray, y: np.ndarray, split_list) -> np.ndarray:
    pred = np.full(len(y), np.nan)
    for train, test in split_list:
        pred[test] = ev.gbt().fit(X[train], y[train]).predict(X[test])
    return pred


def prior_predict(d: pd.DataFrame, split_list) -> np.ndarray:
    """Majority class of the same subject's training epochs, else of all training epochs."""
    pred = np.full(len(d), np.nan)
    y, subj = d["y"].to_numpy(), d["subject"].to_numpy()
    for train, test in split_list:
        overall = pd.Series(y[train]).mode()[0]
        by_subject = pd.Series(y[train]).groupby(subj[train]).agg(lambda v: v.mode()[0])
        pred[test] = pd.Series(subj[test]).map(by_subject).fillna(overall).to_numpy()
    return pred


def near_training(d: pd.DataFrame, split_list) -> np.ndarray:
    """True for a test epoch with a training epoch of the same recording within NEAR_SECONDS.
    Keyed by recording, not day: same-date recordings each start at time 0."""
    near = np.zeros(len(d), bool)
    t, key = d["time"].to_numpy(), d["session"].astype(str).to_numpy()
    for train, test in split_list:
        train_times = pd.Series(t[train]).groupby(key[train]).apply(np.sort)
        for k in np.unique(key[test]):
            tt = test[key[test] == k]
            if k not in train_times.index:
                continue
            ref = train_times[k]
            pos = np.clip(np.searchsorted(ref, t[tt]), 1, len(ref) - 1)
            gap = np.minimum(np.abs(t[tt] - ref[pos - 1]), np.abs(t[tt] - ref[pos]))
            near[tt] = gap <= NEAR_SECONDS
    return near


def subject_ba(d: pd.DataFrame, pred: np.ndarray, mask: np.ndarray) -> pd.Series:
    """Per-subject BA over scored, predicted epochs; NaN where a subject lacks a class."""
    keep = mask & ~np.isnan(pred)
    out = {}
    for s, g in d[keep].assign(pred=pred[keep]).groupby("subject"):
        out[s] = balanced_accuracy_score(g["y"], g["pred"]) if g["y"].nunique() > 1 else np.nan
    return pd.Series(out, dtype=float)


def group_ba(d: pd.DataFrame, pred: np.ndarray, mask: np.ndarray) -> float:
    keep = mask & ~np.isnan(pred)
    return float(balanced_accuracy_score(d["y"][keep], pred[keep]))


def decision_row(lo: float, hi: float, delta: float, n: int) -> str:
    """PREREG section 2 table, rows checked in order. Below 15 subjects only A and D are
    available and everything else reads as E."""
    if lo > 0 and hi >= delta:
        return "A"
    if hi < 0:
        return "D"
    if n < 15:
        return "E"
    if lo > 0:
        return "B"
    if -delta < lo and hi < delta:
        return "C"
    return "E"
