# 11 Clean-clone reproduction (public GitHub repository)

Public `main` (eec5849) does not contain the AJS/JAS work (it was force-pushed back); the reproduction therefore uses the public feature branch that this PR proposes to merge.

| step | command (fresh `git clone https://github.com/bougtoir/ione-stratification-framework.git`, branch `devin/1796602033-ione-jas-reconstruction`, commit ff80403, new venv, `pip install -e .[test,manuscript]`) | result |
|---|---|---|
| tests | `python -m pytest -q` | 61 passed |
| real data | `python jas/real/real_data.py` (reads only data/raw, archived public sources with SHA-256 in ACQUISITION_LEDGER.csv) | outputs byte-identical to committed files |
| simulation summary | `python jas/simulation/summarise.py jas/results/sim` (committed 112 × 1000 replicates) | 06_FULL_SIMULATION_RESULTS.csv and performance_summary.csv byte-identical |
| simulation smoke rerun | `run_sim.py --reps 50` | all performance measures within MCSE of the committed full run (e.g. main L3: IONE_UA mean coverage 0.999, Wald 0.924, Newcombe 0.961) |
| full simulation rerun | `run_sim.py --reps 1000` (seeds 20261207 + cell index) | see "Full rerun" below |
| manuscript assets | `make_bib.py`, `build_assets.py` | numbers.tex, tables and figure PDFs byte-identical (figure metadata dates disabled) |
| manuscript | `latexmk`, `build_manual.py`, `build_docx.py`, `build_pptx.py` | ione_jas.pdf 15 pages, extracted text identical; DOCX text identical; S1 text identical; PPTX text identical (binary files differ only in container timestamps) |

No private dependency, no network access during regeneration, and no hard-coded result values: every number in the manuscript comes from `generated/numbers.tex`, tables from `generated/*.tex`.

Environment: Python 3.10.12, NumPy 2.2.6, SciPy 1.15.3 (HiGHS), pandas 2.3.3, matplotlib 3.10.9, pdfTeX (TeX Live 2022), Pandoc 2.9.2.1 (jas/ENVIRONMENT_LOCK.txt).

## Full rerun
1. Clean clone at ff80403 (the earlier committed run), `python jas/simulation/run_sim.py --reps 1000` (2 processes, 2982 s): every `lo`, `hi` and `status` value of all 1,440,000 rows of `reps.csv.gz` is identical to the committed file after sorting on (cell, rep, level, method); `cells.json` differs only in the wall-clock total. Only the per-call timing column differs.
2. Review fixes after ff80403 (implied stratum sizes from risk denominators; an exact LP feasibility check before inference) were checked for numerical impact: a 50-replicate run at d824026 reproduces every `lo`, `hi` and `status` of the 50-replicate run at ff80403 (72,000 rows), but the extra feasibility LP increases per-call time. The committed simulation results were therefore replaced by a full 1000-replicate run at d824026 (2 processes, 3639 s). Against the earlier committed run, all 1,440,000 `lo`, `hi` and `status` values are identical; only timing changed (mean time per IONE_UA call 7.5 ms -> 9.6 ms in the manuscript). `summarise.py`, `build_assets.py` and the manuscript builders were rerun; the PDF remains 15 pages and the only text change is that timing value.
