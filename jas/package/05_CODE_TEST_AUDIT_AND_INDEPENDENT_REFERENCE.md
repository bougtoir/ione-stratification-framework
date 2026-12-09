# 05 Code, test audit and independent reference

## Code under audit
`ione/inference.py` (new, v0.3.0), `ione/cli.py` (`infer` sub-command), `jas/simulation/run_sim.py`, `jas/real/real_data.py`.
Legacy modules (`ione/aggregate.py` etc.) are unchanged; their tests still pass (backward compatibility).

## Independent references used as oracles (tests/test_inference.py)
| test | oracle | independence |
|---|---|---|
| test_identification_matches_closed_form | closed forms max(0,E-ΣU n)/n_t, min(n_t,E)/n_t for complete sizes and partial event reports | analytic, no LP |
| test_identification_matches_integer_enumeration | brute-force enumeration of all integer event allocations in small tables | combinatorial, no LP |
| test_l3_point_identified_crude_rd | observed crude RD | arithmetic |
| test_projection_l3_only_equals_bonferroni_cp_difference | Bonferroni(α/2) Clopper–Pearson difference from scipy.stats.beta | separate code path |
| test_projection_contains_identified_set | containment property of eq. (2) | property test |
| test_randomization_restriction_never_widens | adding constraints cannot widen the set | property test |
| test_zero_events_and_boundary | 0/n and n/n items | boundary |
| test_inconsistent_report_is_infeasible | contradictory items → INFEASIBLE | refusal |
| test_post_treatment_stratifier_unsupported | stratifier_timing=post_randomization → UNSUPPORTED | refusal |
| test_ratio_sign_only | sign from ratio interval; RD magnitude UNSUPPORTED | refusal |
| test_k4_target_union_of_strata | K=4, target = union of strata, closed form | generalisation |
| test_cli_infer_json | CLI end-to-end JSON | interface |

Result at commit 05b7048 (2026-12-09): `python -m pytest -q` → 66 passed (Python 3.10.12, NumPy 2.2.6, SciPy 1.15.3). CI matrix (.github/workflows/tests.yml): 3.10, 3.11, 3.12 (3.9 dropped: unavailable on GitHub ubuntu-26.04 runners). Earlier counts (60 at the first audit, 61 at ff80403, 63 at 4a3194c) predate the review-round regression tests.

## Semantics audited
1. *Identification-only output* uses the observed item proportions as if they were population values (plug-in identified set). It is
   **not** a confidence statement and the simulation shows that reading it as one gives false sign declarations.
2. *Population identified set* (`population_identified_set`) uses true item values; used only in simulation to evaluate identified-set coverage.
3. *Projection set* contains the population identified set on the event that all m item intervals cover (probability ≥ 1-α by Bonferroni).
   Randomization is imposed as equality of stratum distributions across arms; in the sample-level identification step it is not
   imposed (sample stratum shares differ by chance).
4. *Reconstruction shortcut*: if the identification step gives zero-width target counts for both arms (L3, SUB), the target counts are exact
   integers and the two-item Bonferroni–CP difference is used (m = 2). Its validity follows from the same argument with the two target items.
5. *Solver*: HiGHS through scipy.optimize.linprog; any status other than 0 → SOLVER_FAILURE and no sign statement.
6. *Numerical tolerance*: reconstruction tolerance 1e-7 on proportions; items are checked for integer counts ≤ denominators.

## Known limitations of the code
- Binary outcome, two arms, single categorical stratifier (joint cells for several).
- Bonferroni projection is conservative; no tighter calibration is implemented.
- Ratio inputs: normal approximation on the published percentage scale, no multiplicity adjustment.
