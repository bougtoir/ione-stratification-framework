# IONE – JAS final readiness (2026-12-09)

**Decision: scientifically READY for author review; formatting HOLD (template, reference style, file types unverified); NOT SUBMITTED, NOT MERGED, NOT RELEASED.**

Version lock: author ZIP `IONE_JAS_submission_05b7048.zip` (PR #19 head 05b7048, manuscript PDF sha256 fc327b52…). The last-mile commit on the same branch changes only text, bibliography and typesetting; every number, table and figure is byte-identical.

## Corrections made (concrete errors only)
| Error | Fix |
|---|---|
| References 12 and 14 printed without authors | authors added (Stoye 2009; Romano & Shaikh 2010) |
| Acronyms lower-cased in references (Isis-2, covid-19, path, numpy, scipy, python); CLOPPER/PEARSON upper case | case protected / normalised |
| Manuscript said Python ≥ 3.9; package requires ≥ 3.10 | corrected |
| "pre-registered simulation" (protocol was committed in the repository, not registered) | "pre-specified" |
| "Supplementary file 04/07" pointed to package files that are not journal supplements | replaced by repository paths; S1 remains the only supplement |
| Type 3 bitmap fonts in manuscript and S1 | T1 encoding removed; 0 Type 3 fonts |
| Two S1 output lines ran off the page | wrapped |
| ORCID missing | 0000-0001-7261-9062 on title page and cover letter |
| Earlier Research Square preprint not disclosed | disclosed in cover letter (doi:10.21203/rs.3.rs-9271445/v1, Apr 2026, "IONE: Incoherence-Oriented Neutralisation and Extraction…", a different method and problem; checked via Crossref metadata) |
| Package docs 05/08 still said 60 tests / Python 3.9 | 66 tests, Python 3.10–3.12 |

## Statistical and content integrity (checked, no change needed)
- Estimand: crude stratum risk difference \(\theta\) (treatment − control) in the trial population; \(\theta<0\) = lower event risk with treatment.
- IDENTIFICATION_ONLY: identified set with observed proportions treated as exact; no sampling uncertainty; not inferential.
- INFERENTIALLY_SUPPORTED: the 95% Bonferroni–Clopper–Pearson projection set excludes \(\delta\); conditional on randomization, the item model and this construction; not a treatment recommendation (Discussion; S1 §11).
- Conservatism reported as the main limitation: L3 correct-sign rate 0.044 (projection) vs 0.186 (Newcombe); not presented as better discrimination.
- 112 scenarios × 1000 replicates; MCSE reported; K = 3 scenarios; transport failure (coverage 0.008/0.000) and broken randomization reported as negative results.
- RECOVERY: L1–SUB deliberate ablations, L3 published counts; ISIS-2 odds reductions treated as subgroup information; REACT serious adverse events used only as a post-randomization refusal case.
- Figures 1–3 and Tables 1–3 cited in order; references in first-appearance order; abstract, Results and cover letter consistent with `generated/numbers.json`.

## Who can use it, and for what
| Reader | What they can do after reading |
|---|---|
| Applied statistician auditing published subgroup tables | enter the published counts (JSON or Python), get the identified set and a finite-sample confidence set with status labels, and see when a crude subgroup difference or a point-count bound is being over-read |
| Trial reporting investigator | see which single additional table (e.g. event counts in the other strata) would make a subgroup statement possible, as in RECOVERY L2 → SUB |
| Evidence-synthesis analyst | screen extracted subgroup tables for contradictions (INFEASIBLE), post-randomization strata (UNSUPPORTED) and ratio summaries that support a sign only |

Out of scope: IPD methods, adjusted or model-based contrasts, continuous or time-to-event outcomes, transport to other populations, unmeasured effect modification, utilities and treatment recommendations, patient-level CATE.

## Honest assessment
Methodological novelty is limited: the software packages standard linear-fractional programming and a conservative Bonferroni projection. Its value is a tested, table-native and traceable interface with explicit refusals. The confidence sets are wide and rarely decisive. Editorial acceptance is uncertain.

## Minimal author actions before submission
1. Read the current JAS Instructions for Authors and resolve the three HOLD items (template, reference style, file types); restyle only if required.
2. Confirm the affiliation wording, e-mail, and the preprint-disclosure paragraph in the cover letter.
3. Decide whether to merge PR #19 (merge plan in PR19_REVIEW_AND_MERGE_PLAN.md).
4. Submit through the JAS system yourself.
