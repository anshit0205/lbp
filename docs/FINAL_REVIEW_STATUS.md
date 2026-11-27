# Final documentation review — v7 integrated package

## Status
The ZIP has been inspected for file integrity, expected output tables, scripts, figures, and documentation. The archive opens, and the expected v7 climate-ensemble and yield-scenario artifacts are present.

## Current project facts to report consistently
- Rice yield: 39 annual observations, 1987–2025.
- Historical climate/yield overlap: 28 annual observations, 1987–2014.
- Future climate: SSP2-4.5 and SSP5-8.5, 2015–2100 (86 years per scenario).
- Future climate subset: ACCESS-CM2, ACCESS-ESM1-5, MPI-ESM1-2-LR, MRI-ESM2-0, NorESM2-MM. This is a pragmatic subset, not a complete or skill-weighted CMIP6 ensemble.
- Historical yield validation: trend-only MAE 156.75 kg/ha and RMSE 182.32 kg/ha; climate-plus-trend MAE 177.76 kg/ha and RMSE 214.74 kg/ha. Climate indicators did not improve average validation performance.
- Future yield estimates are conditional scenarios, not validated forecasts or causal estimates.
- Cross-model climate p10/p90 values are descriptive model spread, not confidence intervals; variable-wise medians may not correspond to a single physical model member.
- Fertilizer-per-hectare data are all-agriculture context, not rice-specific application or a causal predictor. India-wide IAM cereal yields are context only, not UP rice projections.
- The ACCESS-CM2 vs ERA5-Land temperature comparison is a reference comparison, not direct ground truth; no arbitrary temperature bias correction was applied.

## Rice-yield source attribution — updated 2026-10-29
The rice-yield provider and source page are now cited: ICAR–Indian Institute of Rice Research (ICAR-IIRR), [Rice APY Dashboard](https://icar-iirr.org/Rice_APY_Dashboard/), “Area, Production & Yield Analytics.” The dashboard exposes state and district data and includes Uttar Pradesh. The exact export date, filters used to create the existing local file, dataset version and reuse licence are not embedded in the CSV. These remain metadata caveats; for strict reproducibility, compare against a fresh export and record any applicable reuse terms.

## Documentation versioning
The original `docs/FINAL_REPORT.md` began as a single-model report. Its v7 version note directs readers to the v7 addendum and integration guide for updated multi-model results. Older single-model figures/tables remain in the archive for comparison/sensitivity and must not be mistaken for the primary v7 multi-model results.
