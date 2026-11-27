# Outputs Guide

This guide distinguishes the three primary scenario figures from the supporting exploratory figures and machine-readable analysis outputs. Files are stored under `outputs/`.

## Primary scenario figures

| Figure | File | Description | Interpretation |
|---|---|---|---|
| 1 | `figures/future_temperature_scenarios.png` | June–November temperature trajectories under SSP2-4.5 and SSP5-8.5 | Describes the current ACCESS-CM2 scenario inputs, not a multi-model consensus |
| 2 | `figures/conditional_yield_scenarios.png` | Climate-informed conditional yield estimates by year and scenario | Exploratory extrapolation; not a validated forecast |
| 3 | `figures/decadal_yield_comparison.png` | Decadal average yield estimates from trend-only and climate-informed models | Trend-only values are the same across pathways by design |

## Supporting figures

| Figure | File | Description |
|---|---|---|
| 4 | `figures/yield_trend.png` | Historical rice-yield trend in the joined 1987–2014 sample |
| 5 | `figures/trend_rain_mm.png` | Historical seasonal precipitation indicator |
| 6 | `figures/trend_tmean_c.png` | Historical seasonal mean temperature proxy |
| 7 | `figures/trend_hot_days_30c.png` | Historical count of days with maximum temperature above 30°C, spatially averaged |
| 8 | `figures/trend_heavy_rain_days_50mm.png` | Historical count of days with precipitation above 50 mm/day, spatially averaged |
| 9 | `figures/correlation_heatmap.png` | Pearson correlation heatmap for yield and four climate indicators |

## Tables and reports

| File | Format | Contents | Recommended use |
|---|---|---|---|
| `tables/annual_yield_scenario_projections.csv` | CSV | Annual climate indicators and trend-only/climate-informed yield estimates for both pathways | Main annual scenario output |
| `tables/decadal_yield_scenario_summary.csv` | CSV | Decadal climate and yield summaries for the 2030s, 2050s and 2080s | Main summary table |
| `tables/descriptive_statistics.csv` | CSV | Descriptive statistics for numeric fields in the merged dataset | Appendix / data description |
| `tables/correlation_matrix.csv` | CSV | Pairwise Pearson correlations for yield and climate indicators | Supporting descriptive analysis |
| `tables/baseline_model_metrics.json` | JSON | Fold-level and average MAE, RMSE and R² for both models | Model evaluation and audit trail |
| `tables/data_validation_report.json` | JSON | Row counts, year ranges, duplicate-year counts and missing climate values | Data-quality appendix |

## Suggested reporting convention

For a concise report, show the two main projection tables and three primary scenario figures in the results section. Place descriptive statistics, correlation matrix, fold-wise model metrics and validation report in an appendix or reproducibility package. The supporting figures may be included in the main text if they directly support a research question.

Do not omit the underperformance of the climate-informed model when presenting the scenario plots. The figures show model-implied conditional paths, not validated future yields.


## Extended agriculture-development outputs

- `tables/annual_extended_agriculture_scenarios.csv`: annual climate-only estimates plus technology, fertilizer-intensity and nutrient-use-efficiency indices and the adjusted yield scenario.
- `tables/decadal_extended_agriculture_summary.csv`: 2030s, 2050s and 2080s climate and yield summaries for each illustrative agricultural pathway.
- `tables/agriculture_assumption_sensitivity.csv`: low/base/high assumption cases. These are not confidence intervals.
- `figures/extended_agriculture_yield_scenarios.png`: climate-only versus climate-plus-agriculture scenario trajectories.

These outputs are additional to the original climate-only scenario tables and figures. Consult `AGRICULTURAL_SCENARIOS.md` for formulas, assumptions, sources and limitations.


## v7 integrated multi-model outputs

For the current five-model scenario analysis, use:
- `tables/multimodel_climate/multimodel_climate_long.csv` — model × scenario × year climate indicators.
- `tables/multimodel_climate/multimodel_climate_ensemble_annual.csv` — annual ensemble summaries, including median and cross-model spread.
- `tables/multimodel_climate/multimodel_climate_decadal_summary.csv` — decadal climate summary.
- `tables/multimodel_yield/annual_multimodel_yield_scenarios.csv` — annual trend-only and climate-informed conditional yield scenarios.
- `tables/multimodel_yield/decadal_multimodel_yield_summary.csv` — decadal yield summaries.
- `tables/multimodel_yield/multimodel_yield_validation_report.json` and `historical_validation_metrics.json` — validation results and limitations.
- `figures/multimodel_yield/multimodel_temperature_ensemble.png` and `multimodel_conditional_yield_scenarios.png` — integrated v7 figures.

Use the v7 outputs for multi-model claims. Older single-model figures/tables remain for comparison/sensitivity and should be labelled accordingly. Ensemble p10/p90 is model spread, not a confidence interval. Yield curves are conditional exploratory scenarios, not validated forecasts.
