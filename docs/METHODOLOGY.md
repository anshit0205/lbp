# Methodology

## 1. Data preparation
The supplied yield file is read while skipping a leading HTML-style comment if present. Year fields are standardized to integer years. The climate file is reduced to the documented variables and joined by calendar year using an inner join. The expected overlap is 1987–2014 (28 observations).

## 2. Yield consistency check
Reported yield is compared with:
`calculated_yield_kg_ha = Production (Tonnes) * 1000 / Area (Ha)`.
Small differences may occur due to rounding of area, production or published yield. This check is diagnostic, not an instruction to replace the published yield.

## 3. Climate indicators
Climate indicators represent June 1 through December 1 filtering (June–November inclusive) in NASA NEX-GDDP-CMIP6, summarized over the Uttar Pradesh polygon. The supplied export contains:
- `rain_mm`: seasonal precipitation total, based on daily precipitation rate converted by multiplying by 86,400.
- `tmean_c`: mean of daily minimum and maximum temperatures averaged over the season, in Celsius.
- `hot_days_30c`: state-spatial average of the number of days with daily maximum temperature above 30°C.
- `heavy_rain_days_50mm`: state-spatial average of the number of days with daily precipitation above 50 mm.

These are state-level spatial means. As a result, counts may be fractional; they are not literal counts for a single location or the whole state as a single weather station.

## 4. Exploratory analysis
Describe trends, distributions, pairwise correlations and yield-vs-climate plots. Correlation is descriptive and not causal evidence. Examine influential years and collinearity.

## 5. Baselines
The baseline script compares:
- Trend-only: linear regression using year.
- Climate-informed: standardized year and four climate indicators using Ridge regression.

Use expanding-window time-series validation. With only 28 annual observations, all scores have high sampling uncertainty; report fold-wise scores and do not overinterpret small differences. No random shuffle split.

## 6. Future scenarios (v7 integrated workflow)
The current project contains future climate inputs for SSP2-4.5 and SSP5-8.5 and a five-model subset: ACCESS-CM2, ACCESS-ESM1-5, MPI-ESM1-2-LR, MRI-ESM2-0 and NorESM2-MM. The annual climate ensemble has 172 scenario-year rows (86 years per scenario) with five model members per scenario-year. The central climate pathway uses variable-wise ensemble medians; p10/p90 describe cross-model spread, not formal confidence intervals.

The yield integration script (`src/project_multimodel_scenarios.py`) joins these annual climate summaries to the 28-year historical yield/climate overlap and applies trend-only and climate-informed Ridge models. A future-yield projection is conditional on the fitted historical relationship and the specified time trend. The five models are a pragmatic subset, not a full or skill-weighted CMIP6 ensemble. ACCESS-CM2-only scenarios are retained as a sensitivity case.

## 7. Projection cautions
- The historical relationship may not remain stationary.
- Future yield extrapolation beyond the training period is sensitive to time trend.
- Climate-model bias and state aggregation matter.
- No irrigation, soil, cultivar, fertilizer, pest or policy covariates are currently available.
- Scenario pathway names describe forcing pathways, not probability rankings.
