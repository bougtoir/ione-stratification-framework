# Reproducibility (final)

## Test count history
| Commit | Date (UTC) | Tests | Note |
|---|---|---|---|
| first audit | 2026-12-07 | 60 | `05_CODE_TEST_AUDIT…` original line |
| ff80403 | 2026-12-07 | 61 | historical clean clone, `11_PUBLIC_MAIN_CLEAN_CLONE_REPRODUCTION.md` |
| 4a3194c | 2026-12-07 | 63 | after review round 1 |
| d824026 and later (incl. 05b7048) | 2026-12-07 onward | **66** | after review round 2; current figure |

## Checks for the last-mile build
| Check | Result |
|---|---|
| Fresh `git clone` of PR head 05b7048, `pip install -e .[test,manuscript]`, `pytest -q` | 66 passed |
| `pytest -q` on the last-mile working tree | 66 passed |
| `python jas/real/real_data.py` | `jas/results/*` byte-identical to committed files |
| `python jas/manuscript/build_assets.py jas/results/sim` | `generated/` numbers, tables and figures byte-identical |
| Full 1000-replicate simulation | not rerun: `ione/` and `jas/simulation/` unchanged since 05b7048, where a full rerun matched all 1,440,000 rows (`lo`, `hi`, `status`) of the committed results |
| Fresh clone of the last-mile commit | see the PR conversation / ZIP README for the post-push check |

## What changed in the last-mile commit (no numerical result changed)
- `ione_jas.tex`: ORCID; Python ≥ 3.10 (matches `pyproject.toml`); "pre-specified" instead of "pre-registered" (the protocol was committed in the repository, not registered externally); repository paths instead of "Supplementary file 04/07"; T1 font encoding removed (Type 3 fonts); ragged-right title.
- `make_bib.py` → `ione_jas.bib`: missing authors of Stoye (2009) and Romano & Shaikh (2010); capitalisation protection.
- `build_manual.py`: long output lines wrapped; T1 removed.
- `cover_letter.md`: ORCID; disclosure of the earlier IONE preprint.
- `reproduce.sh`: also builds S1, DOCX and PPTX.
- Package docs 05 and 08: test count and Python version.

## Reproduce
```
pip install -e .[test,manuscript]
bash jas/reproduce.sh           # ~50 min, 1000 replicates
REPS=50 bash jas/reproduce.sh   # quick check
```
Environment of record: Python 3.10.12, NumPy 2.2.6, SciPy 1.15.3, TeX Live (pdflatex), pandoc, LibreOffice for DOCX rendering.
