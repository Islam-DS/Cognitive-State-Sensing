"""Cao et al. 2019 sustained-attention driving data: recordings, days and the reaction-time
labels fixed in PREREG.md section 4 (Cui et al. 2022, p. 3).

Only event markers are used here. The EEG samples are embedded in each .set file, so they are
loaded along with the events and discarded unused. Event codes come from the dataset paper:
251 and 252 mark deviation onset (left, right), 253 response onset.
"""

import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parent.parent / "Datasets" / "Cao2019"
DEVIATION = {"251", "252"}
RESPONSE = "253"
EPOCH_SECONDS = 3.0
GLOBAL_WINDOW_SECONDS = 90.0
BASELINE_SECONDS = 300.0  # first 5 minutes: EA-rest reference, never scored (PREREG 5)
ALERT_FACTOR, DROWSY_FACTOR = 1.5, 2.5
ALERT, DROWSY = 0, 1


def list_recordings() -> list[str]:
    return sorted(p.stem for p in ROOT.glob("s*.set"))


def subject_and_day(recording: str) -> tuple[int, str]:
    """Recordings sharing a date are one day (PREREG 4); the date is in the file name."""
    subject, date = re.match(r"s(\d+)_(\d{6})", recording).groups()
    return int(subject), date


def trial_table(onsets: np.ndarray, codes: np.ndarray) -> pd.DataFrame:
    """One row per deviation: onset (s) and local RT (s), NaN when no response onset
    occurs before the next deviation."""
    codes = np.array([str(c) for c in codes])
    dev_idx = np.flatnonzero(np.isin(codes, list(DEVIATION)))
    rows = []
    for k, i in enumerate(dev_idx):
        stop = dev_idx[k + 1] if k + 1 < len(dev_idx) else len(codes)
        resp = np.flatnonzero(codes[i + 1:stop] == RESPONSE)
        rt = onsets[i + 1 + resp[0]] - onsets[i] if len(resp) else np.nan
        rows.append((onsets[i], rt))
    return pd.DataFrame(rows, columns=["onset", "local_rt"])


def label_trials(trials: pd.DataFrame) -> pd.Series:
    """ALERT, DROWSY, or NaN (excluded), per Cui et al. 2022 as fixed in PREREG 4: global RT
    is the mean local RT of trials whose onset lies in [t - 90 s, t), current trial excluded;
    alert-RT is the 5th percentile of the session's local RTs."""
    onset, rt = trials["onset"].to_numpy(), trials["local_rt"].to_numpy()
    alert_rt = np.nanpercentile(rt, 5)
    labels = np.full(len(trials), np.nan)
    for j in range(len(trials)):
        window = (onset >= onset[j] - GLOBAL_WINDOW_SECONDS) & (onset < onset[j])
        prior = rt[window]
        prior = prior[~np.isnan(prior)]
        if np.isnan(rt[j]) or len(prior) == 0:
            continue
        global_rt = prior.mean()
        if rt[j] < ALERT_FACTOR * alert_rt and global_rt < ALERT_FACTOR * alert_rt:
            labels[j] = ALERT
        elif rt[j] > DROWSY_FACTOR * alert_rt and global_rt > DROWSY_FACTOR * alert_rt:
            labels[j] = DROWSY
    return pd.Series(labels, index=trials.index)


def read_events(recording: str) -> tuple[np.ndarray, list[str]]:
    """Event onsets (s) and codes from EEG.event. The recordings embed the signal in the
    .set file, so the whole struct is loaded; only the events are kept, the rest is dropped
    at once to stay within memory."""
    eeg = loadmat(ROOT / f"{recording}.set", squeeze_me=True, struct_as_record=False,
                  variable_names=["EEG"])["EEG"]
    srate = float(eeg.srate)
    events = np.atleast_1d(eeg.event)
    del eeg
    # EEGLAB latencies are 1-based sample indices
    onsets = np.array([(float(e.latency) - 1) / srate for e in events])
    codes = [str(int(e.type)) if np.isscalar(e.type) and not isinstance(e.type, str)
             else str(e.type).strip() for e in events]
    return onsets, codes


NON_EEG = {"A1", "A2", "VEHICLE POSITION"}  # mastoid references and the lane-position trace


def load_eeg(recording: str) -> tuple[np.ndarray, list[str], float]:
    """(n_samples, 30) float32 in uV (EEGLAB's unit), the 30 EEG channels, sample rate."""
    eeg = loadmat(ROOT / f"{recording}.set", squeeze_me=True, struct_as_record=False,
                  variable_names=["EEG"])["EEG"]
    names = [str(c.labels) for c in eeg.chanlocs]
    keep = [i for i, n in enumerate(names) if n.upper() not in NON_EEG]
    data = np.asarray(eeg.data[keep], dtype=np.float32).T
    return data, [names[i] for i in keep], float(eeg.srate)


def recording_labels(recording: str) -> pd.DataFrame:
    """Labelled, scorable trials of one recording: onset, label. Scorable means the 3-s
    epoch fits and the onset is past the 5-minute baseline."""
    trials = trial_table(*read_events(recording))
    if len(trials) == 0:
        raise RuntimeError(f"{recording}: no deviation events (codes 251/252) found")
    trials["label"] = label_trials(trials)
    scorable = (trials["onset"] >= max(EPOCH_SECONDS, BASELINE_SECONDS)) & trials["label"].notna()
    return trials.loc[scorable, ["onset", "label"]].reset_index(drop=True)
