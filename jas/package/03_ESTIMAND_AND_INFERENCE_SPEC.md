# 03 Estimand and inference specification

## Estimand ledger
| element | specification |
|---|---|
| study population | participants randomized in the published trial (two arms) |
| target population | default = trial population; any different target patient population is *outside* the identified/inferential guarantee (transport uncertainty, reported separately) |
| subgroup | target set T of mutually exclusive baseline strata (one or several cells of one or more pre-randomization categorical stratifiers) |
| arms | A=1 treatment, A=0 control |
| outcome | binary event Y within the trial's follow-up window (e.g., 28-day death) |
| effect scale | risk difference θ = P(Y=1 \| X∈T, A=1) − P(Y=1 \| X∈T, A=0); RR/OR inputs used for sign only |
| sign convention | Y adverse: θ < 0 = lower event risk with treatment (benefit); θ > 0 = harm |
| pretreatment requirement | stratifier must be baseline; post-randomization variables → UNSUPPORTED |
| applicability | crude (unadjusted) stratum-specific RD; not the trial's adjusted estimate |
| uncertainty layers | (i) partial identification from missing items; (ii) finite-sample sampling; (iii) transport/exchangeability; (iv) unmodelled effect modification within T; (v) utility/clinical decision — IONE quantifies (i) and (ii) only |
| target-patient interpretation | a statement about the average RD in stratum T of the trial population; not an individual treatment effect and not a recommendation |

## Model and published items
Per arm a, cell probabilities r[a,s,y]; Σ_{s,y} r[a,s,y]=1. Under randomization q_s = Σ_y r[a,s,y] does not depend on a.
Items: size n_aS ~ Bin(n_a, Σ_{s∈S} q_s); events e_aS ~ Bin(n_a, Σ_{s∈S} r[a,s,1]); risk e_aS | n_aS ~ Bin(n_aS, π_aS).
(Within-arm items are jointly multinomial; the Bonferroni construction is valid under any dependence.)

## Outputs
1. **Identification only** — plug-in sample proportions imposed as equalities, arm-separable (observed arm compositions). Sharp sample
   identified set of the sample stratum RD (verified against closed forms and integer enumeration). Status `IDENTIFICATION_ONLY_{NEGATIVE,POSITIVE,AMBIGUOUS}`. No sampling uncertainty.
2. **Uncertainty aware** — each of m items replaced by an exact Clopper–Pearson interval at level α/m; the confidence set is the projection
   {θ(r): r satisfies all item intervals and randomization}. If every interval covers its population value (probability ≥ 1−α by
   Bonferroni), the set contains the population identified set and hence θ. Finite-sample, conservative; no regularity or
   point-identification condition required; zero counts and boundary probabilities handled exactly.
   *Reconstruction shortcut*: when the report determines the target arm counts exactly (L3, or totals minus all other strata), the
   2-item Bonferroni–Clopper–Pearson difference is used instead (same guarantee, fewer items).
   Status `INFERENTIALLY_SUPPORTED_{NEGATIVE,POSITIVE}` if the set excludes the threshold δ (default 0), else `AMBIGUOUS`.
3. **Refusals** — `UNSUPPORTED` (post-randomization stratifier, no target), `INFEASIBLE` (reported items contradict each other, or no
   population is compatible with all intervals under randomization), `SOLVER_FAILURE` (any non-optimal LP status; abstain).
4. **Ratio summaries** (`ratio_sign`) — published percentage odds/risk reduction ± SD in a stratum: normal-approximation CI on the
   published scale; the sign of RD, RR and OR coincide within a stratum, so only a sign statement transfers; RD magnitude is
   `UNSUPPORTED` without stratum baseline risk. This is a software/data-format limitation, not proof that no information exists.

## Computation
θ is linear-fractional in r (common denominator q_T under randomization); Charnes–Cooper transformation gives two LPs (min, max),
solved by HiGHS (SciPy `linprog`). Size of LP: 4K+1 variables, O(m+K) constraints.

## What is *not* claimed
No individual-level CATE; no treatment recommendation from sign stability; no optimality of the projection set (it is conservative
by construction; simulation quantifies the cost); no coverage under broken randomization or for a different target population.
