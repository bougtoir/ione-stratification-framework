Dear Editor,

I submit the manuscript "IONE: software for exact identification and finite-sample confidence sets of subgroup risk differences from published randomized-trial tables" for consideration as an Application Note (Software paper) in the Journal of Applied Statistics.

Clinicians usually see published tables of a randomized trial, not individual participant data. When a patient belongs to a subgroup that the tables describe incompletely, it is easy to over-read a crude subgroup difference or a bound computed from point counts. In this paper I separate two questions: what the published margins would imply if they were known exactly (partial identification), and what the finite observed counts actually support (sampling uncertainty).

The software contribution is a single exact formulation for any mixture of published items (stratum sizes, event counts, conditional risks) over any union of K ≥ 2 baseline strata; a finite-sample confidence set obtained by projecting Bonferroni-adjusted Clopper–Pearson intervals through a linear-fractional program; automatic detection of exactly reconstructable subgroup counts; and explicit refusal states. I evaluated the method in a simulation study whose protocol was fixed before the full run, and I report its conservatism as well as its coverage. Reanalyses of RECOVERY and ISIS-2 show which subgroup claims the published tables support, and which single additional table would change the answer. A supplementary software manual demonstrates every function on a separate synthetic example, as the Software paper instructions require.

I do not claim new optimisation methods; the software is a tested, open-source layer (MIT license) over standard linear programming, and all numbers in the manuscript are regenerated from archived public sources by the code in the repository.

An earlier, narrower version of this work, without the sampling-uncertainty layer or the simulation study, was declined by another journal. The present manuscript was rebuilt in response to that decision. It is not under consideration elsewhere. I have no competing interests to declare.

For transparency: in April 2026 I posted a preprint under the same acronym, "IONE: Incoherence-Oriented Neutralisation and Extraction for Detecting Hidden Population Structure in Observational Studies" (Research Square, doi:10.21203/rs.3.rs-9271445/v1). That preprint concerns a different problem (detecting hidden population structure in observational data by simulation of stratification methods) and shares only the acronym, the author and the code repository with the present manuscript; its methods, analyses and results are not used here.

Yours sincerely,

Tatsuki Onishi (ORCID 0000-0001-7261-9062)
Data Science and AI Innovation Research Promotion Center, Shiga University, Hikone, Japan
bougtoir@gmail.com
