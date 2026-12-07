# 12 Visual QC (all pages)

Rendered every page of each deliverable to PNG and inspected the contact sheets.

| deliverable | renderer | pages | checks | result |
|---|---|---|---|---|
| jas/manuscript/ione_jas.pdf | pdfLaTeX | 15 (limit 15) | JAS order: title page → abstract → keywords → main text → acknowledgments → disclosure → funding → data availability → references → Tables 1–3 each on its own page → Figures 1–3 each on its own page → figure-caption list; equations render; no overfull text outside margins; table columns visible | pass |
| jas/manuscript/ione_jas.docx | LibreOffice headless → PDF | 16 | same order; 3 tables fitted to text width (7–9 pt), each starting a new page; 3 figures, each on a new page; caption list on final page; 46 native OMML equations; references numbered in order of first citation | pass (page count differs from LaTeX because of Word font metrics; the LaTeX PDF is the length reference) |
| jas/manuscript/S1_software_manual.pdf | pdfLaTeX | 4 | all functions shown on a synthetic example (L1→L3 ladder, CLI, JSON schema, refusal states, ratio path); code blocks within margins | pass |
| jas/manuscript/ione_jas_figures.pptx | python-pptx | 3 slides | one editable English slide per figure | pass |

Issues found and fixed during QC: DOCX tables overflowing the page (fixed by fitting to text width); status labels with math symbols rendered as "¿0" in DOCX (replaced by "supported neg./pos."); tables/figures not starting new pages in DOCX (page-break-before added); figure captions moved to an end list per JAS order.

Figure/table citation order: Table 1 (Setting), Table 2 and Figure 1 (RECOVERY), Table 3, Figures 2–3 (simulation) — every item is cited in the text before its position, sequentially.
