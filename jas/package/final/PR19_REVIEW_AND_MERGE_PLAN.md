# PR #19 review state and merge plan (not executed)

PR: https://github.com/bougtoir/ione-stratification-framework/pull/19 (feature `devin/1796602033-ione-jas-reconstruction` → `main`).
Checked 2026-12-09 (JST).

| Item | Value |
|---|---|
| `main` | `eec5849e1d31e21d800124238f3f71347ca46083` |
| Reviewed feature commit | `05b704883779aca11ca87e8919c0fd771d8df28e` (2026-12-09T11:54:44Z) |
| Devin Review of 05b7048 | completed, **0 findings** |
| CI of 05b7048 | 5/5 passed: pytest 3.10, 3.11, 3.12; Paper Draft; Devin Review |
| Mergeable | yes, no conflicts; `main` is an ancestor of the feature head (fast-forward possible) |
| Last-mile commit | documentation, bibliography and typesetting only (see FINAL_READINESS.md); its own CI/review state is recorded in the PR conversation |

## Earlier review findings reconciled with the current head

| # | Finding | Fix in `ione/inference.py` | Regression test (`tests/test_inference.py`) | State |
|---|---|---|---|---|
| 1 | risk denominators not used as stratum sizes | `_with_implied_sizes` | `test_risk_denominator_used_as_stratum_size` | resolved |
| 2 | contradictory table still returned a sign | `_counts_consistent` checked before inference | `test_inconsistent_report_is_infeasible`, `test_inconsistent_counts_infeasible_for_inference_too` | resolved |
| 3 | identification-only set: continuous vs integer semantics | documented as the continuous relaxation at observed proportions | docstring + `03_ESTIMAND_AND_INFERENCE_SPEC.md` | resolved (clarified) |
| 4 | zero-size target stratum in one arm flagged as contradiction | LP feasibility on proportions | `test_zero_target_in_one_arm_still_gives_confidence_set` | resolved |
| 5 | conflicting risk denominators hidden by deduplication | dedup key `(strata, denominator)` | `test_conflicting_risk_denominators_infeasible` | resolved |
| 6 | risk denominator above arm size raised an exception | returns INFEASIBLE | `test_risk_denominator_above_arm_size_infeasible_not_crash` | resolved |

No inference code changed after 05b7048, so these resolutions carry over unchanged.

## Merge plan (for the author; nothing merged)

1. Confirm the last-mile commit's CI is green and its Devin Review has no new substantive finding.
2. Merge with a merge commit (or fast-forward) so that the 50+ commits stay visible; do **not** squash or force-push.
3. Do not tag or release until the JAS formatting HOLD (JAS_GUIDELINES_EVIDENCE_MATRIX.md) is resolved, if a release is wanted at all.
