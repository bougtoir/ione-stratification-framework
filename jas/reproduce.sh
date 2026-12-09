#!/usr/bin/env bash
# Full reproduction: tests, real-data audits, simulation (~50 min on 2 cores), assets, manuscript.
set -euo pipefail
cd "$(dirname "$0")/.."
python -m pytest -q
python jas/real/real_data.py
python jas/simulation/run_sim.py --reps "${REPS:-1000}" --out jas/results/sim
python jas/simulation/summarise.py jas/results/sim
python jas/manuscript/make_bib.py
python jas/manuscript/build_assets.py jas/results/sim
(cd jas/manuscript && latexmk -pdf -interaction=nonstopmode ione_jas.tex \
  && python build_manual.py && latexmk -pdf -interaction=nonstopmode S1_software_manual.tex \
  && python build_docx.py && python build_pptx.py)
sha256sum jas/results/07_REAL_AGGREGATE_DATA_LEDGER.csv jas/results/real_analyses.csv \
  jas/results/sim/06_FULL_SIMULATION_RESULTS.csv jas/results/sim/performance_summary.csv
