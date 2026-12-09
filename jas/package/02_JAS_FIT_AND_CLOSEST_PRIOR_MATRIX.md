# 02 JAS fit and closest-prior matrix

## Official JAS requirements — verification status
| item | evidence | status (2026-12-09) |
|---|---|---|
| Live Aims & Scope / Instructions for Authors pages (tandfonline.com, journalCode=cjas20) | HTTP 403 / Cloudflare human verification for curl and the session browser; not bypassed | live page **not archived** |
| Application Note categories: (1) General Application, (2) **Software paper** | user-provided screenshots of the official instructions, jas/evidence/jas_instructions/IMG_8159–8162.png (ledger with SHA-256) | **verified from screenshots** |
| Software paper content: introduction with current data challenges; methodology background; application of the software to the data challenges; simulation studies for similarly structured data; conclusion/discussion; online supplement = detailed software manual showing all functionalities on an example data set besides the paper's data | same | verified from screenshots |
| Manuscript order: title page; abstract; keywords; main text (introduction, materials and methods, results, discussion); acknowledgments; declaration of interest; references; appendices; tables with captions on individual pages; figures; figure captions as a list | same | verified from screenshots |
| Length ≤ 15 pages; unstructured abstract of 200 words; 3–6 keywords | same | verified from screenshots |
| Publishing model and APC: hybrid (Open Select); the standard non-OA route has no APC | author's check of the official Aims & Scope and publishing policy (author message, 2026-12-09); not archived in this package | **confirmed by the author**; non-APC route intended |
| Article types and length: Application Note ≤ 15 manuscript pages; Original Research normally ≤ 20; statistical-software papers (e.g. Python) eligible as Application Notes when they meet the stated contribution conditions | author's check (2026-12-09) and screenshots | **confirmed by the author** |
| Prescribed template, reference style and submission file format (Instructions for Authors detail) | not available | **not verified — check before submission**; no template conformance is claimed; the manuscript uses a generic LaTeX article layout and the DOCX |

## Article-type decision
**Application Note — Software paper.** IONE is a software contribution: a table-native input schema, an exact LP engine for any item pattern and K ≥ 2 strata, a separate finite-sample layer, refusal states, and validation. The required structure (data challenges → method background → application → simulation → manual) matches the work directly: RECOVERY and ISIS-2 are the data challenges, the locked ADEMP study is the simulation for similarly structured data, and S1_software_manual.pdf shows all functions on a separate synthetic age-stratified example. The previous provisional choice (Original Research) is withdrawn: the core partial-identification layer is classical and the finite-sample procedure is conservative, so the defensible claim is safe, reproducible software rather than a new method.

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
