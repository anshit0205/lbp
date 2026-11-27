# Multi-model yield integration (v7)

## Inputs
- `outputs/tables/multimodel_climate/multimodel_climate_ensemble_annual.csv` (five-model medians and marginal p10/p90 spreads)
- `data/processed/historical_merged.csv` (28-year yield/climate overlap)

## Run
From the project root:

```bash
python src/project_multimodel_scenarios.py
```

## Outputs
- `outputs/tables/multimodel_yield/annual_multimodel_yield_scenarios.csv`
- `outputs/tables/multimodel_yield/decadal_multimodel_yield_summary.csv`
- `outputs/tables/multimodel_yield/historical_validation_metrics.json`
- `outputs/tables/multimodel_yield/multimodel_yield_validation_report.json`
- `outputs/figures/multimodel_yield/multimodel_temperature_ensemble.png`
- `outputs/figures/multimodel_yield/multimodel_conditional_yield_scenarios.png`

## Interpretation guardrails
The main climate pathway uses the median across five selected CMIP6 models. Its p10/p90 bands are descriptive model spread, not formal confidence intervals. The yield model is trained on only 28 annual overlapping observations. It previously underperformed the trend-only benchmark in expanding-window validation; metrics are recomputed by the script. Treat the climate-informed yield estimates as exploratory conditional scenarios, not validated forecasts or causal estimates. Do not apply arbitrary bias corrections. ACCESS-CM2 can remain a sensitivity case.

The five-model sample is not a full CMIP6 ensemble and the model selection is pragmatic, not a formal skill-weighted selection. Future work can extend model coverage and compare against an observed gridded/reanalysis baseline, but should not delay transparent reporting of current limits.
