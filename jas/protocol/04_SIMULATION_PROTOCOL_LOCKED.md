# 04 Simulation protocol (ADEMP) — LOCKED before any full-run performance result was inspected

Locked: 2026-12-07 (UTC), committed together with `jas/simulation/run_sim.py`; the
commit SHA of this file is the lock. Only a 20-replicate smoke run of 5 cells
(to check runtime and output format) preceded the lock; no performance metric
was computed from it. Any later change is listed in a dated deviation log at
the end of this file.

## A — Aims
1. Check the finite-sample coverage of the IONE uncertainty-aware output
   (`IONE_UA`, projection of Bonferroni–Clopper–Pearson item intervals with
   exact-reconstruction shortcut) for the target-stratum risk difference
   theta and for the population identified set.
2. Show what the identification-only output (`IONE_ID`) does and does not
   provide (it is not an inferential procedure; its "coverage" is reported
   only to quantify the danger of reading it as one).
3. Compare, on the same estimand and information set, with the naive crude
   published-subgroup RD (Wald), the Newcombe hybrid-score interval, and the
   projection without the reconstruction shortcut (`PROJ_RAW`).
4. Quantify informativeness (width, sign declarations), abstention, solver
   failure and runtime across information levels L2, PART, SUB, L3.
5. Report behaviour under misspecification (transport failure; broken
   randomization).

## D — Data-generating mechanisms
Two-arm trial, binary outcome, K baseline strata, target stratum = last.
Full factorial main block (96 cells):
- K in {2, 3}; allocation treatment:control in {1:1, 2:1}; total N in {300, 3000};
- target prevalence in {0.10, 0.40} (other strata share the rest equally);
- control risk in target stratum b in {0.05, 0.25}; non-target control risks
  2b (K=2) or 1.5b, 2.5b (K=3), capped at 0.9;
- effect: null (RR 1 everywhere); homogeneous (RR 0.75 everywhere);
  reversal (RR 0.7 in non-target strata, RR 1.3 in target stratum).
Misspecification blocks (K=2, 1:1; N x prevalence x b = 8 cells each):
- transport: hidden binary modifier W in the target stratum (W=1: RR 1.5,
  W=0: RR 0.6); trial has P(W=1)=0.2, target patient population 0.8;
  estimand = theta in the target patient population.
- nonrandom: control arm over-represents the target stratum (1.5 x prevalence),
  homogeneous effect; estimand = trial-population theta (treatment-arm q).
Sampling: per arm, stratum sizes ~ Multinomial(n_a, q_a); events ~ Binomial per stratum.
Replicates R = 1000 per cell; seed 20261207 + cell index; all levels and
methods are applied to the same simulated table (paired comparison).

## E — Estimands
theta = P(Y=1 | X=T, A=1) - P(Y=1 | X=T, A=0) (trial population; target
population in the transport block). Population identified set at each
information level: computed from exact population item values
(`population_identified_set`). Sign convention: Y is an adverse event;
theta < 0 = lower event risk under treatment.

## Information levels
- L2: per-arm totals and per-arm stratum sizes.
- PART (K=3): L2 + per-arm events of one non-target stratum.
- SUB: L2 + per-arm events in all non-target strata (target counts follow by subtraction).
- L3: per-arm target-stratum sizes and events.
(L1 — totals only — gives the trivial set [-1, 1] analytically and is not simulated.)

## M — Methods
IONE_ID (plug-in identified set), IONE_UA (alpha = 0.05), PROJ_RAW (SUB, L3),
WALD and NEWCOMBE on the (published or reconstructed) target counts (SUB, L3).

## P — Performance measures (per cell x level x method, with MCSE)
- coverage of theta: P(lo <= theta <= hi); MCSE sqrt(c(1-c)/R);
- coverage of the population identified set (lo <= ID_lo and hi >= ID_hi);
- false sign declaration: declared NEG when theta >= 0 or POS when theta <= 0;
- correct sign declaration (power) when theta != 0;
- mean width (MCSE = sd/sqrt(R)); proportion of informative sets (width < 2 and finite);
- abstention / INFEASIBLE / SOLVER_FAILURE rates;
- mean runtime per call; scaling summarised by K.
Pre-specified expectations (not targets): IONE_UA coverage >= 0.95 in all
main-block cells; IONE_ID coverage of theta well below nominal whenever the
set is a point; Wald undercoverage for small rare-event cells; misspecified
blocks may undercover for every method. All cells are reported; none are dropped.

## Deviation log
(none at lock)
- 2026-12-07: the lock commit c5440e3 omitted the already-written working-tree
  version of `ione/inference.py` (reconstruction shortcut, `population_identified_set`)
  that the full run imports; it was committed immediately afterwards without
  modification. No design element of this protocol changed.
