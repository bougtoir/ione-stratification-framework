# 01 Source manifest and rejection-response matrix

## Sources used (inspected 2026-12-07 UTC)
| source | role | SHA-256 / identifier |
|---|---|---|
| IONE_JAS_RECONSTRUCTION_DEVIN_PROMPT.txt | task specification | attachment (session) |
| IONE_AJS_MINOR_FIX_FINAL.zip | most recent AJS manuscript/code | ce25cc05…566f |
| IONE_AJS_SUBMISSION_FINAL.zip | AJS package | 49e9b67b…2646 |
| IONE_AJS_ADVERSARIAL_REVIEW_ONLY.zip | AJS adversarial review | 9fa39c58…377c |
| IONE_AJS_VISUAL_QC_FINAL.zip | AJS visual QC | d02a3b50…caad3a |
| IONE_handoff.md (post-JOSS) | history only | b883cb37…f4ab |
| github.com/bougtoir/ione-stratification-framework | code base | branch from c58a37e (AJS final content) |
| data/raw/* | real-data sources | see data/raw/ACQUISITION_LEDGER.csv |

Not available in this session (cited in the prompt but not attached): IONE_AGGREGATE_EVIDENCE_AD0_AD8_DECISION_PACKAGE.zip,
IONE_I0_I4_DECISION_PACKAGE.zip, IONE_JOSS_*_PACKAGE.zip. Their content is represented in the repository history; nothing in the
present package depends on them.

Repository state: public `main` is at eec5849 (an earlier state); the AJS work (PRs #13–#18) is on branch history ending c58a37e
but was removed from `main` by a force-push on 2026-10-14. This reconstruction branches from c58a37e so the AJS code and tests are preserved.

## Rejection-response matrix
| criticism (AJS desk decision / JOSS / JCMDS) | design response | evidence in this package | status |
|---|---|---|---|
| Classical marginal bounds and closed-form 2×2×2 solution; little increment | General linear-fractional program over arbitrary published *item patterns* (sizes, events, conditional risks for any union of strata), K ≥ 2 strata, exact via Charnes–Cooper/HiGHS; closed form retained only as an independent test oracle | `ione/inference.py`; tests `test_identification_matches_closed_form`, `test_identification_matches_integer_enumeration`, `test_k4_target_union_of_strata` | addressed in part — the identification layer is still classical partial identification; the increment is generality + inference + validation, not a new bound |
| Deterministic fixed-count verdicts ignore sampling uncertainty | Projection confidence set from Bonferroni–Clopper–Pearson item intervals with finite-sample coverage ≥ 1−α for θ and for the population identified set; separate status vocabulary (IDENTIFICATION_ONLY_* vs INFERENTIALLY_SUPPORTED_*) | `projection_confidence_set`; spec 03; simulation 04/06 | addressed |
| No simulation under known DGPs | Locked ADEMP protocol, 112 cells × 1000 replicates, MCSE, paired comparisons with Wald, Newcombe and raw projection; misspecification blocks | 04, 06, performance summary | addressed |
| Weak usefulness: RECOVERY L3 = published crude differences; L1/L2 uninformative; ISIS-2 trivial [-1,1] | L1/L2/PART/SUB labelled as deliberate ablations; L3 reported with sampling uncertainty (which *removes* a naive O2 "benefit" verdict under the conservative method); ISIS-2 published odds reductions used via a sign-only path (not "no information"); quantitative showing where partial reporting is and is not informative | `jas/results/real_analyses.csv`; manuscript §5 | addressed honestly; usefulness remains modest for these two trials |
| One held-out subgroup only | All three RECOVERY strata, five information levels, nine ISIS-2 stratum-comparisons, simulation over K∈{2,3} and 4 information levels | real_analyses.csv; 06 | addressed |
| Need broader than binary 2×2×2 | K ≥ 3 strata, unions of strata as target, items on arbitrary stratum unions (covers cells of several categorical stratifiers) | code + tests + K=3 simulation cells | addressed (binary outcome only) |
| JOSS: development history / community practice | Not targeted now; CI, tests, schema, CLI and docs improved | repo | deferred (JOSS reassessment after April 2027) |
| JCMDS C1/W diagnostics had poor performance | Not revived | — | respected |
