# 08 Software comparison and usage

## Install
    pip install -e .[test]        # Python >= 3.10; numpy, scipy
    python -m pytest -q

## Python API
    from ione.inference import spec_from_dict, audit_table
    import json
    spec = spec_from_dict(json.load(open("examples/recovery_noO2_L3.json")))
    report = audit_table(spec, alpha=0.05)
    report["identification_only"]   # sample identified set; no sampling uncertainty
    report["uncertainty_aware"]     # projection confidence set, level 0.95

Lower level: `identification_bounds(spec)`, `projection_confidence_set(spec, alpha, randomized=True, reconstruct=True)`,
`population_identified_set(spec, values)`, `ratio_sign(reduction_pct, sd_pct)`, `spec_from_counts(sizes, events, report, target)`.

## CLI
    ione infer --json examples/recovery_noO2_L2.json
    ione infer --json examples/recovery_noO2_L3.json --alpha 0.05
    ione audit --study recovery                         # legacy fixed-count audit (kept for compatibility)

## Input schema
`docs/table_spec.schema.json`: strata, per-arm n, target strata, stratifier timing, items (`size`, `events`, `risk`) on any union of
strata. Each item must be a published count; the `source` field records table/page.

## Output (traceable)
Both outputs with status, bounds and level; reconstructed target counts if any; every item with its Clopper–Pearson interval at
α/m; the list of uncertainty layers that are not addressed.

## Comparison with general tools
| task | IONE | autobounds (Python) | causaloptim (R) | hand-coded LP |
|---|---|---|---|---|
| input = published trial table items | native schema | requires DAG + distribution encoding | requires DAG | manual |
| exact LP for stratum RD | yes (Charnes–Cooper) | polynomial programming (more general) | symbolic | manual |
| finite-sample sampling layer | Bonferroni–CP projection | see paper | no | manual |
| reconstruction detection | yes | n/a | n/a | manual |
| refusal states | UNSUPPORTED / INFEASIBLE / SOLVER_FAILURE | — | — | manual |
| non-binary outcomes, continuous covariates, IV, missing data | no | yes (discrete) | yes (discrete) | — |
