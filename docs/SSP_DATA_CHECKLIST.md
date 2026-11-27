# SSP Data Acquisition Checklist

- [ ] Select SSP model(s) and scenario(s); preserve model identity.
- [ ] Confirm India region is available at national level for each selected variable.
- [ ] Prefer rice-yield pathway; otherwise use crop-productivity index only as an explicitly labelled proxy.
- [ ] Record source variable name, model, scenario, region, units, year range, version and URL.
- [ ] Verify the common baseline year exists in UP yield, India yield and SSP pathway.
- [ ] Obtain historical India rice yield from a consistent official source.
- [ ] Check historical UP/India overlap (>=15 annual observations required by script).
- [ ] Inspect transferability elasticity before/after clipping and test alternate historical windows.
- [ ] Review whether the SSP pathway already includes climate, technology, fertilizer, irrigation, adaptation or trade effects.
- [ ] Keep SSP-anchored benchmark separate from climate-only model unless non-overlapping effects can be isolated.
- [ ] Run script and inspect `ssp_benchmark_audit.json`.
- [ ] Update results tables/figures and report only after inputs pass checks.
