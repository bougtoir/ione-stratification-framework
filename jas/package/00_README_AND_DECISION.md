# 00 README and decision — IONE (Identifiability-Oriented Navigation of Evidence) for the Journal of Applied Statistics

**Decision: FINALIZED FOR AUTHOR REVIEW, NOT SUBMITTED.** The last automated review (commit 1b32e7a) raised no new finding. Article type: Application Note — Software paper (author-supplied evidence: screenshots of the official instructions and the author's written confirmation; the live page could not be archived because of Cloudflare). Submission, merge to main and release need explicit author approval. Last-mile readiness check (2026-12-09): `final/FINAL_READINESS.md`; formatting remains on HOLD (`final/JAS_GUIDELINES_EVIDENCE_MATRIX.md`).

## Contents
| file | content |
|---|---|
| 01_SOURCE_MANIFEST_AND_REJECTION_RESPONSE_MATRIX.md | sources, AJS criticisms → design responses |
| 02_JAS_FIT_AND_CLOSEST_PRIOR_MATRIX.md | JAS requirements (evidence status) and ≥8 closest prior methods |
| 03_ESTIMAND_AND_INFERENCE_SPEC.md | estimand, information levels, identified set, projection confidence set, refusals, non-claims |
| ../protocol/04_SIMULATION_PROTOCOL_LOCKED.md | ADEMP protocol (committed before the full run) |
| 05_CODE_TEST_AUDIT_AND_INDEPENDENT_REFERENCE.md | code/test audit and independent oracles (66 tests) |
| ../results/sim/06_FULL_SIMULATION_RESULTS.csv | 112 cells × 1000 replicates with MCSE |
| ../results/07_REAL_AGGREGATE_DATA_LEDGER.csv | real aggregate data with source locations |
| 08_SOFTWARE_COMPARISON_AND_USAGE.md | API, CLI, schema, comparison |
| 09_CLAIM_EVIDENCE_MATRIX.csv | every manuscript claim → evidence |
| 10_ADVERSARIAL_REVIEWS_AND_RESOLUTION.md | reviewer-perspective critique and resolutions |
| 11_PUBLIC_MAIN_CLEAN_CLONE_REPRODUCTION.md | clean-clone regeneration from GitHub |
| 12_VISUAL_QC_ALL_PAGES.md | page-by-page QC |
| MANIFEST_SHA256.txt | hashes of all deliverables |

## Deliverables
jas/manuscript/ione_jas.pdf (15 pages), ione_jas.docx (editable, native equations), ione_jas_figures.pptx, S1_software_manual.pdf (supplement), cover_letter.md.

## Main residual risks
1. The finite-sample projection set is very conservative (it rarely declares a sign); reported as the main limitation.
2. The partial-identification layer is classical; the contribution is software, which is why the Software paper category is used.
3. APC/OA (hybrid Open Select; no APC on the standard non-OA route), the 15-page Application Note limit and article-type eligibility are confirmed by the author (2026-12-09). The prescribed template, reference style and submission file format are **not verified** and remain a pre-submission check; no template conformance is claimed.
4. The public main branch does not contain the earlier AJS work (force-pushed); this PR is based on the AJS branch.
