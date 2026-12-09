# 10 Adversarial reviews and resolution

Reviewer-perspective critique carried out before mechanical checks (five domains; ranked by severity × fix effect × feasibility).

## Highest priority (must be resolved before submission)
| # | domain | critique | resolution |
|---|---|---|---|
| H1 | novelty | "Bounds with incomplete margins are textbook (Manski; Cross–Manski); the LP is routine." | Accepted. Manuscript states the contribution is software (table-native schema, separated uncertainty layer, refusals, validation), submitted as JAS *Software paper* Application Note per official instructions (user-provided screenshots, jas/evidence/jas_instructions). |
| H2 | statistics | "Bonferroni–CP projection is so conservative that it almost never declares a sign (correct sign 0.044 vs Newcombe 0.186 at L3)." | Accepted as main limitation; reported in Results and Discussion with numbers; Newcombe shown as the practical comparator when counts are published; sharper procedures named as future work. Not hidden. |
| H3 | claims | "Identification-only output could be mistaken for evidence." | Different status labels; simulation quantifies the danger (mean coverage 0.012 at L3); CLI prints a warning field. |
| H4 | claims | "RECOVERY oxygen-only: crude CI includes zero while the trial reported RR 0.82 (0.72–0.94); readers may think IONE contradicts the trial." | Text explains the different (adjusted, model-based) question and forbids conflation. |
| H5 | reproducibility | "Numbers hard-coded?" | All analysis numbers via generated/numbers.tex; jas/reproduce.sh; clean-clone check (file 11). |

## High priority
| H6 | statistics | "ISIS-2 sign path ignores multiplicity across 9 comparisons." | Stated explicitly in text; status is per comparison. |
| H7 | data | "REACT source is abstract-level only." | Used only for the refusal case; ledger marks source limitation. |
| H8 | simulation | "PART result might be an artifact of comparing different cell sets." | Fixed: PART vs L2 now compared within K=3 cells only; negative result reported. |
| H9 | statistics | "Transport block: coverage loss is not a flaw of the method." | Text: all methods target the trial population; shown to delimit scope. |

## Medium / optional
| M1 | figures | Figure 2 shows ID points at zero coverage cluttering the scale | kept: it is the key warning. |
| M2 | format | 15 pages is at the limit | verified page count after each build (file 12). |
| O1 | software | No R interface | out of scope; JSON/CLI usable from R via system2. |

Residual risk: editors may consider a conservative finite-sample method of limited practical value; this is the main reason for rejection risk and is reported honestly.
