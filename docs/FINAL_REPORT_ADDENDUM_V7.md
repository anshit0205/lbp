# Final report addendum — multi-model climate integration (v7)

## Multi-model climate data
Five CMIP6 models were evaluated: ACCESS-CM2, ACCESS-ESM1-5, MPI-ESM1-2-LR, MRI-ESM2-0 and NorESM2-MM, under SSP2-4.5 and SSP5-8.5. The annual ensemble file contains 172 scenario-year records (86 years per scenario), with five model members per year. The central climate pathway uses the median for each indicator; p10 and p90 summarize model spread and are not formal confidence intervals.

## Yield scenarios and validation
The multi-model climate medians are combined with the existing historical UP rice-yield/climate overlap to generate a trend-only reference and a climate-informed conditional pathway. Expanding-window time-series validation is recomputed and saved in `outputs/tables/multimodel_yield/historical_validation_metrics.json`. Because only 28 years overlap and previous climate-informed validation was worse than trend-only validation, the climate-informed projections are exploratory conditional scenarios, not reliable point forecasts.

## Agricultural inputs and productivity
The fertilizer-intensity series is an all-agriculture state-level proxy, not rice-specific application; it is not used as a causal yield predictor. The India-wide IAM cereal-yield series is retained as context only and is not treated as a rice-yield projection. The model does not add a separate arbitrary technology multiplier on top of climate-informed yields.

## Limitations
- The five climate models are a pragmatic subset, not a complete CMIP6 ensemble or formal skill-weighted ensemble.
- Model-spread quantiles do not include all sources of uncertainty.
- Marginal medians of rainfall, temperature and event counts may not correspond to one physically realized model member.
- The historical overlap is short, and climate variables did not improve historical out-of-sample prediction in prior validation.
- Scenario outputs are conditional and should not be interpreted as official forecasts or causal estimates.
