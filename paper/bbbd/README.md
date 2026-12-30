# Attention Is What We Share: manuscript folder

`main.tex` and `supplement.tex` are the sources, `main.pdf` and `supplement.pdf` the compiled papers.
`numbers.tex`, `tables/` and `figures/` are generated and must not be edited by hand.

| Part of the paper | Scripts in `experiments/` | Results in `results/` |
|---|---|---|
| BBBD attention, viewing order, quiz | exp39, exp40, exp41, exp45 to exp48, exp51, exp57 | `bbbd_full`, `bbbd_bipolar`, `bbbd_practical`, `bbbd_reference`, `bbbd_reference_montages`, `bbbd_foldwise`, `bbbd_omission`, `bbbd_controls`, `bbbd_followup` |
| Choice of the ear signal | exp62, exp63 | `bbbd_selection`, `bbbd_nested_permutation` |
| Recording flow, notch filters, EEG only, shared videos, ordinary accuracy | exp64 | `bbbd_preprocessing`, `bbbd_preprocessing_nested`, `bbbd_spectra`, `bbbd_overlap` |
| Participants in two experiments, muscle activity, frequency bands, influence, all ear signals for the fall of ISC | exp65 | `bbbd_robustness`, `bbbd_overlap` |
| Weights, scale and penalty of the threshold | exp66 | `bbbd_threshold` |
| Table of all tests | exp42, `bbbd_statistics.py` | `tables/tests.tex`, `docs/bbbd_statistical_audit.md` |
| CorrCA | exp43, exp48 | `bbbd_corrca`, `bbbd_omission` |
| EEGNet, Riemannian decoder | exp44, exp53 | `bbbd_eegnet`, `bbbd_tuned_eegnet`, `bbbd_tuned_riemann` |
| Eye tracking | exp54 | `bbbd_eyes` |
| Around-ear speaker, ds004015 | exp52, exp57, exp61, exp62 | `ceegrid`, `bbbd_followup`, `bbbd_revision`, `bbbd_omnidirectional` |
| Ear-SAAD | exp50 | `ear_saad` |
| Live lectures, headband, tuned ear classifier | exp55, exp56, exp58, exp59 | `live_lectures`, `edugage`, `edugage_delay`, `bbbd_tuned_isc` |
| SEED-VIG, STEW | exp05, exp14, exp49 | `stew_partition_gap_summary`, `ladder_seed_vig_summary`, `seed_vig_ear_ladder` |
| Paired differences | exp61 | `bbbd_revision` |
| Numbers, tables, figures | exp60, exp42, `bbbd_figures.py` | `numbers.tex`, `tables/`, `figures/` |

## Rebuild the paper from the stored results

No raw data are needed.

    pip install -r requirements.txt
    python experiments/exp42_bbbd_paper.py
    cd paper/bbbd
    pdflatex main && bibtex main && pdflatex main && pdflatex main
    pdflatex supplement && bibtex supplement && pdflatex supplement && pdflatex supplement

## Checks

    python tests/check_numbers_bbbd.py      # no number typed by hand, macros up to date
    python tests/ledger_bbbd.py             # every major number against its result file
    python tests/test_bbbd_references.py    # no leakage into the references
    python tests/test_citations.py          # every citation has a verified source

## Rerun the analyses

Run the scripts in the order given in the main `README.md`. Data: BBBD (doi 10.15387/fcp_indi.retro.bbbd, folder set by
`BBBD_DATA`; the gaze files are its released derivatives), OpenNeuro ds004015, Ear-SAAD (Zenodo record 16536441), live
lectures (OSF ywztx) and EduGage (figshare) are open and go under `Datasets/`. SEED-VIG and STEW must be requested from their publishers and cannot be
redistributed, so those two results can be recomputed only by readers who have obtained the data. EEGNet
training on a GPU is not bit-reproducible; its mean accuracy moved by .003 between runs.
