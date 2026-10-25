# Euclidean alignment and the pooled versus subject-disjoint gap in EEG vigilance and workload decoding

Code, preregistration and results for the paper "When Pooled Evaluation Hides a Loss: A
Preregistered Case Study of Euclidean Alignment in EEG Vigilance and Workload Decoding".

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
| `docs/` | Project plan, dataset audit, decision record, the log of a full reproduction and the original commit list |

## Reproduction

Python 3.14.0 with the versions pinned in `requirements.txt`.

    ./reproduce.sh --outputs   # tables, figures and quoted numbers from results/, then checks (minutes)
    ./reproduce.sh             # full re-run from raw data (several hours on a laptop CPU)

Each regenerated file is compared bit for bit with `results/MANIFEST.json`. Every number in the
manuscript is a macro in `paper/v2/numbers.tex`, generated from the result files, and
`tests/check_numbers.py` fails if a result is typed by hand.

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
