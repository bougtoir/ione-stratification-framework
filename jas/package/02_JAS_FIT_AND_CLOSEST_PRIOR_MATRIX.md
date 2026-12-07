# 02 JAS fit and closest-prior matrix

## Official JAS requirements — verification status
| item | status (2026-12-07 UTC) |
|---|---|
| Aims & Scope, Instructions for Authors (tandfonline.com/journals/cjas20; …journalInformation?journalCode=cjas20&show=instructions) | **NOT VERIFIED**: HTTP 403 / Cloudflare human-verification for curl, a text proxy and the session browser; Internet Archive offline. The challenge was not bypassed. |
| Generic T&F author-services pages | archived in data/raw (generic only, not JAS-specific) |
| Article types and page limits | **UNVERIFIED** values from the task prompt: Application Note ≤ 15 manuscript pages, requiring an innovative application with convincing findings; Original Research typically ≤ 20 pages |
| OA route | hybrid journal; subscription (non-APC) route intended per author decision; not verified on the live page |
| Template / reference style | not verified; the manuscript uses a neutral single-column LaTeX article with numbered references, to be converted once the live instructions are available |

Consequence: every format decision below is provisional; the final decision (final_decision.md) is conditional on verifying these items.

## Article-type assessment
- *Application Note*: requires an innovative application with convincing findings. The applications (RECOVERY, ISIS-2) are
  reanalyses of well-known trials; the findings are modest (one stratum certified, others ambiguous). Not a strong Application Note.
- *Original Research*: the method-and-validation contribution — a general exact LP formulation for arbitrary aggregate reporting
  patterns with a finite-sample-valid projection confidence set, systematic ADEMP evaluation and refusal semantics — is a credible,
  if incremental, applied-statistics methods paper. **Provisional choice: Original Research**, ≤ 20 pages.

## Closest prior work (DOIs verified via Crossref: jas/bib/crossref_verified.json)
| # | reference | input | assumptions | output | sampling uncertainty | code | IONE increment |
|---|---|---|---|---|---|---|---|
| 1 | Duarte et al. 2023, JASA, 10.1080/01621459.2023.2216909 (autobounds) | discrete causal graph + observed (marginal) distributions | user-specified DAG, discrete variables | sharp bounds via polynomial programming | addressed in the paper for estimated distributions (not re-evaluated here) | Python (autobounds) | narrower scope but published-table-native input schema (counts with denominators), randomized-trial items, exact LP, finite-sample CP projection, refusal states, trial-reporting levels; autobounds is more general — IONE does not claim to supersede it |
| 2 | Sachs et al. 2023, JCGS, 10.1080/10618600.2022.2071905 (causaloptim) | DAG + response-function LP | discrete DAG | symbolic tight bounds | not built into the symbolic bounds | R (causaloptim) | as above: aggregate-table items and inference layer |
| 3 | Balke & Pearl 1997, JASA, 10.1080/01621459.1997.10474074 (bpbounds) | IV joint/conditional distributions | randomized instrument | ACE bounds | none in original | R/Stata bpbounds | different problem (non-compliance) |
| 4 | Horowitz & Manski 2000, JASA, 10.1080/01621459.2000.10473902 | RCT microdata with missing covariates/outcomes | randomization | ATE bounds | not central | — | aggregate tables, stratum-specific RD, inference |
| 5 | Cross & Manski 2002, Econometrica, 10.1111/1468-0262.00279 | aggregate marginal distributions | none / added restrictions | long-regression identified sets | not central | — | binary trial setting, LP computation, inference, software |
| 6 | Moon 2026, Econometric Reviews, 10.1080/07474938.2025.2604682 | aggregate marginals | nonparametric | partial ID of individual-level parameters | estimation discussed | — | RCT reporting patterns; clinical tool |
| 7 | Imbens & Manski 2004, Econometrica, 10.1111/j.1468-0262.2004.00555.x; Stoye 2009, 10.3982/ECTA7347 | estimated bounds | regularity (asymptotic normal bound estimators) | CI for the parameter | asymptotic | — | IONE's set is finite-sample and needs no regularity, at the cost of conservatism; tighter IM/Stoye-type intervals are future work |
| 8 | Chernozhukov, Hong & Tamer 2007, 10.1111/j.1468-0262.2007.00794.x; Romano & Shaikh 2010, 10.3982/ECTA6706 | moment (in)equalities | asymptotic | confidence regions for identified sets | asymptotic / subsampling | — | IONE uses exact binomial projection; simpler, valid at small n and zero counts, more conservative |
| 9 | Kline & Tamer 2016, QE, 10.3982/QE399 | set-identified models | Bayesian | posterior for identified set | Bayesian | — | frequentist, no prior |
| 10 | Newcombe 1998, Stat Med, 10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I; Clopper & Pearson 1934 | two binomial counts | independence | CI for RD | yes | many | only when counts are published or reconstructable; IONE detects reconstructability and otherwise gives sets |
| 11 | King 1997 (ecological inference) | aggregate 2×2 tables | tomography bounds + model | bounds/estimates | model-based | R ei | randomized-trial structure, no ecological model |
| 12 | Ding, Feller & Miratrix 2016, JRSSB, 10.1111/rssb.12124 | RCT microdata | randomization | tests for effect variation | randomization inference | — | IONE needs only published tables |
| 13 | Viechtbauer 2010, JSS, 10.18637/jss.v036.i03 (metafor) | effect estimates + SE | meta-analytic models | pooled estimates | yes | R | different estimand; IONE does not synthesise |
| 14 | Wang et al. 2007 NEJM; Sun et al. 2010 BMJ; Kent et al. 2020 (PATH) | reporting / credibility guidance | — | criteria | — | — | IONE gives a computable statement of what a given report supports |

## "What can IONE now do that a reasonable practitioner cannot do as easily and safely with existing R/Python packages?"
Honest answer: nothing that is mathematically out of reach — a skilled analyst could write the same LP in `scipy`/`lpSolve`, or encode
the problem in autobounds. IONE's contribution is (i) an input schema that matches how trial tables are actually reported (stratum sizes,
events, conditional risks, totals, any stratum unions), (ii) an exact linear-fractional formulation with independent closed-form
and enumeration checks, (iii) a finite-sample-valid uncertainty layer that is clearly separated from identification, (iv) automatic
detection of exact reconstruction so that the cheaper valid interval is used, (v) explicit refusal states, and (vi) a locked
simulation quantifying coverage, conservatism and informativeness. Much of the computation is a wrapper around standard LP and
Clopper–Pearson routines; the claimed value is safe, reproducible use, not new mathematics.
