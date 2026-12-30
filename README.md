# Cognitive state sensing from EEG under subject-wise evaluation

This repository holds the code, results and manuscripts of two papers.

1. **"Attention Is What We Share"** (`paper/bbbd/`). Inter-subject correlation from a two-ear EEG
   derivation, computed against a reference of other viewers' attentive viewing, separates
   a first, attentive from a second, distracted viewing of educational video in participants never seen before.
   Every reference is rebuilt inside each leave-one-participant-out fold. Scripts, data and the
   order to run them are under "Ear-adjacent ISC on BBBD" below. The manuscript in this folder is the version
   tagged `bbbd-submission-v12`. `docs/bbbd_reproducibility.md` lists the earlier tags, and `paper/bbbd/CHANGELOG.md` the changes.
2. **"When Pooled Evaluation Hides a Loss: A Preregistered Case Study of Euclidean Alignment in
   EEG Vigilance and Workload Decoding"** (`paper/v2/`), described next.

## Euclidean alignment paper

The study asks whether subject-alignment methods change the gap between pooled and
subject-disjoint accuracy. On a sustained-attention driving dataset, and contrary to the
preregistered prediction, Euclidean alignment widened the gap: subject-disjoint accuracy fell
while pooled accuracy barely moved.

## Layout

| Path | Contents |
|---|---|
| `PREREG.md` | Analysis plan with Addenda A and B, committed before the confirmatory labels were opened |
| `DEVIATIONS.md` | Every change after the pipeline was frozen (tag `pipeline-frozen-v1`), with date and reason |
| `CLAIMS.md` | Each claim the paper may make, the result file behind it, and its limits |
| `src/` | Data loading, filtering, features, alignment, splits and statistics |
| `experiments/` | One script per analysis; each writes to `results/` |
| `results/` | Every result file; `results/MANIFEST.json` holds their SHA-256 |
| `tests/` | Label-rule test, number-consistency check and citation check |
| `paper/v2/` | Manuscript sources; tables, figures and `numbers.tex` are generated |
| `paper/tmlr/` | The same manuscript in the TMLR template |
| `paper/bbbd/` | The ear-level ISC manuscript, with its generated numbers, tables, figures and the responses to review |
| `docs/` | Project plan, dataset audit, decision record, the log of a full reproduction and the original commit list |

## Reproduction

Python 3.14.0 with the versions pinned in `requirements.txt`.

    ./reproduce.sh --outputs   # tables, figures and quoted numbers from results/, then checks (minutes)
    ./reproduce.sh             # full re-run from raw data (several hours on a laptop CPU)

Each regenerated file is compared bit for bit with `results/MANIFEST.json`. Every number in the
manuscript is a macro in `paper/v2/numbers.tex`, generated from the result files, and
`tests/check_numbers.py` fails if a result is typed by hand.

## Ear-adjacent ISC on BBBD

`paper/bbbd/` holds a second manuscript, "Attention Is What We Share". It uses Experiments 2 to 5 of the Brain,
Body, and Behaviour Dataset (https://doi.org/10.15387/fcp_indi.retro.bbbd, CC BY 4.0). Download
the BIDS release and set `BBBD_DATA` to its folder; the default is `D:\Datasets\BBBD`. Run the
scripts in this order:

| Script | Writes | What it does |
|---|---|---|
| `exp39_bbbd_full.py` | `bbbd_full.json` | Preprocessing, ISC against the recording reference, quiz scores, 64-channel band-power decoder |
| `exp40_bbbd_bipolar.py` | `bbbd_bipolar.json`, `bbbd_isc_bipolar.csv` | Ear-level derivations and quiz association |
| `exp41_bbbd_practical.py` | `bbbd_practical.json` | ISC attention classifier and boosted-tree comparator per ear-level derivation |
| `exp43_bbbd_corrca.py` | `bbbd_corrca.json`, cache | 32 Hz cache and CorrCA with filters fitted leave-one-participant-out |
| `exp44_bbbd_eegnet.py` | `bbbd_eegnet.json` | EEGNet, leave-one-participant-out and pooled |
| `exp45_bbbd_reference.py` | `bbbd_reference.json` | Attentive reference, EOG ablation, quiz permutation, time course |
| `exp46_bbbd_reference_montages.py` | `bbbd_reference_montages.json` | Other montages against the same reference |
| `exp47_bbbd_foldwise.py` | `bbbd_foldwise.json` | Every accuracy with references rebuilt inside each fold; cluster bootstrap and full-pipeline permutation |
| `exp48_bbbd_omission.py` | `bbbd_omission.json` | Two-ear and CorrCA accuracy averaged over 100 draws of the omitted reference participant; every omission; no omission |
| `exp49_seed_vig_ear_ladder.py` | `seed_vig_ear_ladder.json` | SEED-VIG ear-adjacent subsets with the same pipeline as the 17-channel result (needs `exp14_ladder.py seed_vig` first) |
| `exp50_ear_saad.py` | `ear_saad.json` | Two-ear signal in in-ear and around-ear electrodes (Ear-SAAD) |
| `exp51_bbbd_controls.py` | `bbbd_controls.json` | Response of the attention classifier to repeated viewing; threshold fitted without the test video |
| `exp52_ceegrid.py` | `ceegrid.json` | Attended speaker from one around-ear derivation (OpenNeuro ds004015) |
| `exp53_bbbd_tuned.py` | `bbbd_tuned_riemann.json`, `bbbd_tuned_eegnet.json` | Tuned trained decoders; run with `riemann` and with `eegnet` |
| `exp54_bbbd_eyes.py` | `bbbd_eyes.json` | Gaze ISC, two-ear ISC and both |
| `exp55_lectures.py` | `live_lectures.json` | Live lectures with mind-wandering probes, exploratory |
| `exp56_edugage.py` | `edugage.json` | Consumer headband with attention ratings, exploratory |
| `exp57_followup.py` | `bbbd_followup.json` | Order-matched attention, around-ear three blocks, comparison with 64-channel methods against a margin |
| `exp58_edugage_delay.py` | `edugage_delay.json` | Consumer headband with one estimated delay per viewer |
| `exp59_tuned_isc.py` | `bbbd_tuned_isc.json` | Tuned ear-level ISC classifier, nested selection |
| `exp61_revision.py` | `bbbd_revision.json` | Around-ear result by source study; paired differences from two-ear ISC |
| `exp62_selection.py` | `bbbd_selection.json`, `bbbd_omnidirectional.json` | Ear signal chosen inside cross-validation; thirty minutes of around-ear EEG without beamforming references; run with `selection` and with `omnidirectional` |
| `exp63_nested_permutation.py` | `bbbd_nested_permutation.json` | Permutation test and cluster bootstrap of the accuracy that repeat the choice of the ear signal |
| `exp64_preprocessing.py` | `bbbd_preprocessing.json`, `bbbd_preprocessing_nested.json`, `bbbd_spectra.csv`, `bbbd_overlap.json` | Notch filters, EEG without eye electrodes, five candidate signals, shared videos; run with `signals` first, then `main`, `nested` and `overlap` |
| `exp65_robustness.py` | `bbbd_robustness.json` | All ear signals for the fall of ISC, participants in two experiments, muscle activity, frequency bands, influence; needs `exp64 signals` |
| `exp66_threshold.py` | `bbbd_threshold.json` | Weights of participants, scale of the scores and penalty of the threshold; needs `exp64 signals` |
| `exp60_bbbd_figure_data.py` | `bbbd_participant_isc.csv`, `bbbd_example_signal.csv` | Participant scores and one signal example for the figures |
| `exp42_bbbd_paper.py` | `paper/bbbd/numbers.tex`, tables, figures | Everything the manuscript quotes; figures are drawn by `bbbd_figures.py` |

`python tests/check_numbers_bbbd.py` checks that the manuscript quotes no number by hand.
`python tests/ledger_bbbd.py` compares its main numbers with the result files and `python tests/test_bbbd_references.py`
tests the references for leakage. `paper/bbbd/README.md` maps each part of the paper to its scripts.
Changes to the analysis after review are recorded in `DEVIATIONS.md` (entries 25 to 43).

## Data

The datasets are not redistributed here. Cao et al. (2019), the 2021 passive-BCI competition data
and COG-BCI are downloaded and checksum-verified by `src/fetch_public_data.py`. SEED-VIG (by
application to the BCMI laboratory), STEW (IEEE DataPort) and CL-Drive (from its authors) are
placed under `Datasets/` as described in `docs/dataset_audit.md`.

## Preregistration record

The plan was not deposited with a third-party registry, so the original commit history is the
record of its timing. That history is listed in `docs/commit_log.txt`, with the hash, date and
message of every commit. The pre-modelling anchor is commit `5bf8c6b`, sign-off is `6455147`,
and the frozen pipeline is tagged `pipeline-frozen-v1` (commit `d915362`).
