#!/usr/bin/env bash
# Regenerates every result, table, figure and quoted number in paper/v2 from the raw data,
# then checks each regenerated file bit for bit against the committed manifest.
#
#   ./reproduce.sh            full re-run from raw data (several hours on a laptop CPU)
#   ./reproduce.sh --outputs  only tables, figures, number macros and checks, from results/
#
# Data. Cao 2019, pBCI 2021 and COG-BCI are fetched and checksum-verified by
# src/fetch_public_data.py. SEED-VIG (by application to the BCMI laboratory), STEW and
# CL-Drive must be placed by hand under Datasets/ as described in docs/dataset_audit.md.
# Environment: Python 3.14.0 with the versions pinned in requirements.txt.
set -euo pipefail
cd "$(dirname "$0")"
export SOURCE_DATE_EPOCH=0 PYTHONHASHSEED=0 MPLBACKEND=Agg
PY=${PYTHON:-python}

REF=$(mktemp)
cp results/MANIFEST.json "$REF"
echo "== environment"; $PY -c "import sys, sklearn, numpy, scipy, pandas, mne, statsmodels, pyriemann; print(sys.version.split()[0], 'sklearn', sklearn.__version__, 'numpy', numpy.__version__, 'scipy', scipy.__version__, 'pandas', pandas.__version__, 'mne', mne.__version__, 'statsmodels', statsmodels.__version__, 'pyriemann', pyriemann.__version__)"

if [ "${1:-}" != "--outputs" ]; then
    if [ -d Datasets/derived ]; then
        echo "Datasets/derived exists: remove it (it holds regenerable feature caches) or use a clean checkout"; exit 1
    fi
    echo "== data: fetch and verify public datasets, extract the members the analysis reads"
    for d in cao2019 pbci2021 cogbci; do $PY src/fetch_public_data.py $d | tail -1; done
    $PY src/fetch_public_data.py extract-pbci
    $PY experiments/exp18_cogbci_replication.py extract

    echo "== label code test, Cao inclusion (PREREG Addendum A.2)"
    $PY tests/test_cao_labels.py
    $PY experiments/exp13_cao_inclusion.py

    echo "== ladder: SEED-VIG, Cao, pBCI 2021; secondary family; post hoc"
    for d in seed_vig cao pbci; do $PY experiments/exp14_ladder.py $d; done
    $PY experiments/exp15_secondary.py > /dev/null
    $PY experiments/exp16_posthoc_alignment.py > /dev/null

    echo "== PREREG section 10: RQ2, CL-Drive, STEW; legacy re-runs"
    $PY experiments/exp17_section10.py rq2 > /dev/null
    for d in cl_drive stew_lohi stew_rating; do $PY experiments/exp17_section10.py run $d; done
    $PY experiments/exp17_section10.py summary > /dev/null
    $PY experiments/exp05_stew_partition_gap.py > /dev/null
    $PY experiments/exp08_cl_drive.py > /dev/null

    echo "== COG-BCI replication (Addendum B)"
    $PY experiments/exp18_cogbci_replication.py preflight > /dev/null
    $PY experiments/exp18_cogbci_replication.py run
    $PY experiments/exp18_cogbci_replication.py summary > /dev/null

    echo "== post hoc checks requested by the internal and pre-submission reviews (DEVIATIONS.md 8 to 13)"
    $PY experiments/exp22_review_checks.py > /dev/null
    $PY experiments/exp23_review_checks_round2.py > /dev/null
    $PY experiments/exp24_causal_filter_cao.py > /dev/null
    $PY experiments/exp25_robust_reference.py > /dev/null
    $PY experiments/exp26_reference_composition.py > /dev/null
    $PY experiments/exp27_balanced_reference.py > /dev/null

    echo "== simulation, further decoders and reference variants (DEVIATIONS.md 15 and 16)"
    $PY experiments/exp28_simulation.py > /dev/null
    $PY experiments/exp29_decoders_mechanisms.py > /dev/null

    # about three and a half hours on one GPU; deterministic on a given machine, but GPU
    # arithmetic can differ across hardware, so its output is not in the bit-for-bit list
    echo "== EEGNet on the primary dataset (DEVIATIONS.md 18)"
    $PY experiments/exp32_eegnet_cao.py > /dev/null
fi

echo "== tables, figures, number macros"
$PY experiments/exp19_paper_tables.py > /dev/null
$PY experiments/exp20_paper_figures.py
$PY experiments/exp21_paper_numbers.py
$PY experiments/exp31_coverage_theory.py > /dev/null
$PY experiments/exp30_mathematics_outputs.py

echo "== checks"
$PY tests/check_numbers.py
$PY tests/test_citations.py
$PY tests/test_mixed_model_identity.py
$PY tests/test_coverage_formula.py

echo "== bit-for-bit comparison with the committed manifest"
OUTPUTS=(
  results/cao_inclusion.json
  results/ladder_seed_vig_per_subject.csv results/ladder_seed_vig_group.csv results/ladder_seed_vig_summary.json
  results/ladder_cao_per_subject.csv results/ladder_cao_group.csv results/ladder_cao_summary.json
  results/ladder_pbci_per_subject.csv results/ladder_pbci_group.csv
  results/secondary_family.json
  results/posthoc_alignment_cao.json results/posthoc_alignment_cao_per_subject.csv
  results/rq2_seed_vig.json results/rq2_seed_vig_per_subject.csv
  results/ladder_cl_drive_per_subject.csv results/ladder_cl_drive_group.csv
  results/ladder_stew_lohi_per_subject.csv results/ladder_stew_lohi_group.csv
  results/ladder_stew_rating_per_subject.csv results/ladder_stew_rating_group.csv
  results/section10_summary.json
  results/stew_partition_gap_summary.json results/stew_partition_gap_per_subject.csv
  results/cl_drive_summary.json results/cl_drive_per_subject.csv
  results/cogbci_preflight.json results/ladder_cogbci_per_subject.csv results/ladder_cogbci_group.csv
  results/cogbci_replication_summary.json results/review_checks.json results/review_checks_round2.json
  results/review_checks_causal_filter.json results/review_checks_robust_reference.json
  results/review_checks_reference_composition.json results/review_checks_balanced_reference.json
  results/simulation_operating_characteristics.json results/decoders_mechanisms_cao.json results/coverage_theory.json
  results/paper_master_summary.csv results/scored_epochs_per_subject.csv
  paper/v2/numbers.tex paper/v2/tables/master_summary.tex paper/v2/tables/secondary_family.tex
  paper/v2/tables/replication.tex paper/v2/tables/protocol_effects.tex paper/v2/tables/section10.tex
  paper/v2/figures/fig1_cao_paired_slopes.pdf paper/v2/figures/fig3_cao_baselines.pdf paper/v2/figures/fig5_replication.pdf
  paper/v2/figures/fig_protocols.pdf paper/v2/figures/fig_effects.pdf paper/v2/figures/fig_overview.pdf
  paper/mathematics/numbers_extra.tex paper/mathematics/tables/simulation.tex
  paper/mathematics/figures/fig_interaction.pdf paper/mathematics/figures/fig_simulation.pdf paper/mathematics/figures/fig_forest.pdf paper/mathematics/figures/fig_coverage.pdf
)
if [ "${1:-}" = "--outputs" ]; then
  OUTPUTS=(results/paper_master_summary.csv results/scored_epochs_per_subject.csv paper/v2/numbers.tex paper/v2/tables/master_summary.tex
           paper/v2/tables/secondary_family.tex paper/v2/tables/replication.tex paper/v2/tables/protocol_effects.tex paper/v2/tables/section10.tex
  paper/v2/figures/fig1_cao_paired_slopes.pdf paper/v2/figures/fig3_cao_baselines.pdf paper/v2/figures/fig5_replication.pdf
  paper/v2/figures/fig_protocols.pdf paper/v2/figures/fig_effects.pdf paper/v2/figures/fig_overview.pdf
  paper/mathematics/numbers_extra.tex paper/mathematics/tables/simulation.tex
  paper/mathematics/figures/fig_interaction.pdf paper/mathematics/figures/fig_simulation.pdf paper/mathematics/figures/fig_forest.pdf
  results/coverage_theory.json paper/mathematics/figures/fig_coverage.pdf)
fi
$PY src/results_io.py compare "$REF" "${OUTPUTS[@]}"

if command -v pdflatex > /dev/null; then
    echo "== manuscript"
    (cd paper/v2 && pdflatex -interaction=nonstopmode main.tex > /dev/null && bibtex main > /dev/null \
        && pdflatex -interaction=nonstopmode main.tex > /dev/null && pdflatex -interaction=nonstopmode main.tex > /dev/null \
        && echo "built paper/v2/main.pdf")
fi
echo "reproduction complete"
