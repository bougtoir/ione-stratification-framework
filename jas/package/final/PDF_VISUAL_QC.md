# PDF visual QC (last-mile build, 2026-12-09)

Every page was rendered at 200 dpi (`pdftoppm -r 200`) and inspected. Fonts checked with `pdffonts`, figure files with `pdfimages -list`.

## Fonts and figures

| File | Pages | Type 3 fonts before | after | Note |
|---|---|---|---|---|
| ione_jas.pdf | 15 | 4 (bitmap EC fonts from `\usepackage[T1]{fontenc}` without cm-super) | **0** | T1 removed; all fonts embedded Type 1 |
| S1_software_manual.pdf | 4 | 6 (same cause) | **0** | same fix |
| generated/fig_*.pdf (3) | — | 0 | 0 | vector, 0 raster images |

## Manuscript (ione_jas.pdf)

| Page | Content | Check |
|---|---|---|
| 1 | article type, title, author, affiliation, ORCID, corresponding e-mail, software URL | title now ragged-right (previous 7 pt overfull removed); ORCID added |
| 2 | abstract (188 words), keywords (6), Introduction | repository path breaks inside margin |
| 3 | Introduction end; 2.1–2.3, Eqs (1)–(2) | equations within margins; Eq. (2) number on its own line (acceptable) |
| 4 | 2.3 end, 2.4–2.6, 3.1 start | `jas/protocol/...` path wraps correctly (previously 212 pt overfull after edit, fixed with `\url`) |
| 5 | 3.1 end, 3.2, 3.3 | numbers match `generated/numbers.json` |
| 6 | Discussion, statements, references 1–3 | — |
| 7 | references 4–17 | refs 12 and 14 previously had no authors (Crossref records empty); now Stoye; Romano & Shaikh. Clopper/Pearson no longer upper case; COVID-19, ISIS-2, PATH, NumPy, SciPy, Python case protected |
| 8 | references 18–27 | — |
| 9 | Table 1 | one table per page |
| 10 | Table 2 (RECOVERY) | fits |
| 11 | Table 3 (simulation) | 25 pt wider than text block, still inside the page margin; unchanged from previous build |
| 12–14 | Figures 1–3 | vector; labels legible; no caption on figure pages (captions listed on p. 15) |
| 15 | figure captions | — |

Negative numbers in tables and text use a hyphen rather than a typographic minus (cosmetic; unchanged).

## Supplement (S1_software_manual.pdf)

| Page | Check |
|---|---|
| 1 | installation, input schema, synthetic example, information levels, JSON start |
| 2 | JSON report |
| 3 | two output lines previously ran off the right margin (target union; `ratio_sign`); now wrapped |
| 4 | interpretation rules |

## DOCX

`ione_jas.docx` rendered with LibreOffice: 16 pages (Word/LibreOffice layout differs from the LaTeX PDF; the 15-page count refers to the PDF). Native OMML equations; ORCID on the title block; tables and figures after the references as in the PDF.
