# Climate Variability and Rice Yield in Uttar Pradesh
## Historical Analysis and Conditional CMIP6 Scenarios

**Technical research report**  
**Geography:** Uttar Pradesh, India  
**Crop:** Rice/paddy  
**Historical joint sample:** 1987–2014  
**Future scenario horizon:** 2015–2100  
**Historical climate model:** ACCESS-CM2; **future scenario ensemble:** five selected CMIP6 models (see v7 addendum)  
**Scenario pathways:** SSP2-4.5 and SSP5-8.5  
**Status:** Exploratory analysis; not a validated impact forecast


> **Version note (v7 integrated update):** This report began as an ACCESS-CM2 single-model analysis. The current package also contains a five-model future-climate ensemble (ACCESS-CM2, ACCESS-ESM1-5, MPI-ESM1-2-LR, MRI-ESM2-0 and NorESM2-MM) and integrated multi-model yield outputs. Where the older report text below says that future outputs use only ACCESS-CM2, use the single-model scenario tables, or says that multi-model spread is not reported, those statements describe the earlier workflow and are superseded by [`FINAL_REPORT_ADDENDUM_V7.md`](FINAL_REPORT_ADDENDUM_V7.md) and [`MULTIMODEL_YIELD_INTEGRATION_V7.md`](MULTIMODEL_YIELD_INTEGRATION_V7.md). The historical training sample and the model-validation metrics remain unchanged. The exact original rice-yield source URL/version/licence is still unresolved; see [`DATA_PROVENANCE.md`](DATA_PROVENANCE.md).

---

## Executive summary

This project investigates how annual rice yield in Uttar Pradesh relates to broad June–November climate indicators and explores how a fitted statistical relationship behaves under two future climate pathways. The analysis joins state-level rice statistics to seasonal climate summaries from NASA NEX-GDDP-CMIP6, using ACCESS-CM2 for both the historical climate series and future scenario inputs.

The supplied rice-yield data contain 39 annual observations from 1987 to 2025. The historical climate data contain 28 annual observations from 1987 to 2014. The intersection therefore consists of 28 annual observations, which is the sample used for historical climate–yield modelling. The merge has no duplicate years and the four climate indicators have no missing values. Reported yield is also checked against production divided by area, with small differences consistent with published rounding.

Two regularized baselines were compared using expanding-window time-series validation: a trend-only Ridge model and a climate-plus-trend Ridge model. The trend-only baseline achieved mean MAE of **156.75 kg/ha** and mean RMSE of **182.32 kg/ha**. The climate-informed model achieved mean MAE of **177.76 kg/ha** and mean RMSE of **214.74 kg/ha**. In this validation design, adding the four climate indicators did not improve average predictive performance.

A separate historical temperature comparison between ACCESS-CM2 and ERA5-Land for 1987–2014 found mean bias **+1.204°C**, MAE **1.299°C**, RMSE **1.437°C**, and Pearson correlation **−0.106**. These results indicate that the two series differ in average level and do not track year-to-year variations closely. Interpretation requires care because a climate model's historical simulation is not designed to reproduce the exact observed weather sequence, and ERA5-Land is a reanalysis reference rather than direct ground truth. The comparison is a warning and a motivation for broader evaluation, not a complete verdict on the climate model.

Future scenario tables and figures have been generated for SSP2-4.5 and SSP5-8.5. The scenario outputs are conditional extrapolations from a model fitted to only 28 historical observations. The trend-only projections are identical across scenarios by construction, because they depend only on time. The climate-informed projections differ by scenario but should not be interpreted as robust estimates of future agricultural outcomes: the model underperformed the trend-only baseline, uses a five-model climate subset for the v7 integrated scenarios (with ACCESS-CM2-only historical modelling), and excludes important agricultural drivers such as irrigation, soil, cultivar, fertilizer, pests, prices and policy.

**Central conclusion:** the workflow is useful as a transparent exploratory analysis and reproducible scenario exercise. Current evidence does not support a claim that climate indicators improve yield prediction, nor does it support treating the future yield curves as validated forecasts or causal estimates of climate impacts.

## Why Uttar Pradesh was selected

Uttar Pradesh is the defined case-study geography for this project. The practical basis for the selection in the current workflow is the availability of a state-level annual rice-yield series and the ability to pair it with a consistent Uttar Pradesh administrative boundary for extracting climate indicators from the same gridded climate product. This makes it possible to demonstrate a reproducible state-level workflow linking crop outcomes, historical climate conditions, and conditional future climate scenarios.

The choice should not be interpreted as evidence that Uttar Pradesh is statistically representative of all Indian rice-producing regions, nor should the results be generalized automatically to other states. State-level averages can conceal substantial differences in rainfall, temperature, irrigation, soils, crop calendars, and yield across districts. The available project records do not establish a documented original selection rationale beyond the case-study scope and data compatibility described here; any additional motivation, such as policy relevance or comparative importance, should be added only if supported by the project brief or cited sources.

## 1. Research objectives and questions

The project was designed to answer four questions:

1. How do state-level rice area, production and yield vary over the available historical record?
2. How do June–November precipitation, mean temperature, hot-day counts and heavy-rain-day counts vary over time?
3. Do the selected climate variables improve out-of-sample yield prediction relative to a trend-only baseline?
4. What conditional yield trajectories are implied when the historical models are supplied with future climate indicators from SSP2-4.5 and SSP5-8.5?

The fourth question is deliberately framed as conditional scenario analysis. The outputs are not forecasts with calibrated uncertainty intervals, and the modelling design does not identify causal climate effects.

## 2. Data sources and coverage

### 2.1 Rice-yield data

The normalized input is stored at `data/raw/crop_yield/rice_yield_uttar_pradesh.csv`. It contains 39 annual records from 1987 through 2025 and the fields `State`, `Year`, `Area (Ha)`, `Production (Tonnes)` and `Yield (Kg/ha)`.

Source: ICAR–Indian Institute of Rice Research (ICAR-IIRR), [Rice APY Dashboard — Area, Production & Yield Analytics](https://icar-iirr.org/Rice_APY_Dashboard/), accessed 2026-10-29. The dashboard offers state and district data, including Uttar Pradesh. The normalized local file contains 39 annual records (1987–2025). Its original export date, exact filter/export metadata and reuse licence are not preserved in the CSV; see `docs/DATA_PROVENANCE.md`. For strict reproducibility, compare the local series with a fresh dashboard export.

### 2.2 Historical climate data

The historical climate file is stored at `data/raw/climate/historical_climate_access_cm2.csv`. It contains 28 annual records from 1987 through 2014, based on the NASA NEX-GDDP-CMIP6 Earth Engine collection `NASA/GDDP-CMIP6`, model ACCESS-CM2, historical experiment.

The Uttar Pradesh boundary was selected from `FAO/GAUL/2025/level1` using `GAUL0_NAME = India` and `GAUL1_NAME = Uttar Pradesh`. Climate statistics were reduced over the state polygon.

### 2.3 Future climate scenarios

Two files are stored in `data/projections/`:
- `UP_ACCESS-CM2_ssp245_2015_2100.csv`
- `UP_ACCESS-CM2_ssp585_2015_2100.csv`

Each is intended to contain 86 annual records from 2015 through 2100, with four climate indicators plus model and scenario identifiers. These files are the ACCESS-CM2 sensitivity-case inputs; the current primary future climate analysis is the five-model ensemble documented in the v7 addendum.

### 2.4 Temporal overlap

| Dataset | Years | Records |
|---|---:|---:|
| Rice yield | 1987–2025 | 39 |
| Historical climate | 1987–2014 | 28 |
| Joined yield and climate | 1987–2014 | 28 |
| Future scenario input, each pathway | 2015–2100 | 86 |

The model sample is limited by climate-data availability, not by the yield file's full coverage. The yield records from 2015–2025 cannot be used in the climate-informed historical model unless comparable climate observations or a validated historical climate series are added for those years.

## 3. Climate indicator construction

The analysis uses June 1 through December 1 filtering, with the end date exclusive. Thus, the included season is June–November (183 days in a complete daily series). This is a broad seasonal window and may not match the relevant rice calendar uniformly across all districts of Uttar Pradesh.

| Indicator | Construction | Unit and interpretation |
|---|---|---|
| `rain_mm` | Daily precipitation rate multiplied by 86,400 and summed over the season; spatially reduced over Uttar Pradesh | Seasonal precipitation total in mm |
| `tmean_c` | Seasonal average of daily `tasmin` and `tasmax` midpoint, converted from Kelvin to Celsius | Seasonal mean temperature proxy in °C |
| `hot_days_30c` | Count of days with daily maximum temperature above 30°C, then spatially averaged | Spatial mean of annual seasonal day counts |
| `heavy_rain_days_50mm` | Count of days with daily precipitation above 50 mm/day, then spatially averaged | Spatial mean of annual seasonal day counts |

The source data use Kelvin for temperature bands and precipitation rate in kg m⁻² s⁻¹. The temperature conversion subtracts 273.15. For liquid-water precipitation, kg m⁻² is numerically equivalent to mm, so the daily rate is multiplied by 86,400 seconds/day to express daily precipitation in mm before seasonal aggregation.

The two threshold indicators are diagnostic features, not universal agronomic damage thresholds. Their values can be fractional because the number of qualifying days is calculated at each grid cell and then averaged spatially over the state. They are not literal counts recorded at a single weather station.

## 4. Data preparation and quality checks

The workflow standardizes year fields to integer values, validates expected columns, checks duplicate years and missing climate values, and merges yield and climate records using an inner join with one-to-one validation.

Reported yield is checked against:

`calculated_yield_kg_ha = Production (Tonnes) × 1000 / Area (Ha)`

The difference is stored as `yield_consistency_error_kg_ha`. This is a consistency diagnostic; the published yield is retained as the outcome rather than silently replacing it with a recalculated value.

The current data-validation report records:
- 39 yield rows and 28 historical climate rows;
- 28 joined observations spanning 1987–2014;
- zero duplicate years in the yield and climate inputs;
- zero missing values in the four climate indicators.

These checks establish basic file integrity and join consistency. They do not establish that the climate indicators are unbiased, that the chosen season is agronomically optimal, or that the yield source is error-free.

## 5. Exploratory analysis

Exploratory outputs include a yield trend plot, four climate-indicator trend plots, a Pearson correlation matrix, a correlation heatmap and numeric descriptive statistics. The full output inventory is documented in `docs/OUTPUTS_GUIDE.md`.

The historical correlation matrix reports the following correlations with rice yield:

| Variable | Pearson correlation with yield |
|---|---:|
| Seasonal precipitation (`rain_mm`) | −0.184 |
| Seasonal mean temperature (`tmean_c`) | +0.479 |
| Hot days above 30°C (`hot_days_30c`) | +0.056 |
| Heavy-rain days above 50 mm/day (`heavy_rain_days_50mm`) | +0.001 |

These are descriptive pairwise correlations from only 28 annual observations. They should not be interpreted as causal effects. The positive temperature correlation does not mean that warming improves rice yield: trends over time, omitted variables, collinearity and the small sample can produce misleading associations. The heat indicators may also be correlated with other climate features.

## 6. Baseline modelling

### 6.1 Target and predictors

The outcome is reported `Yield (Kg/ha)`.

**Trend-only baseline**
- Predictor: `time_index`, defined as year minus the first observed year (1987).
- Estimator: standardized Ridge regression with `alpha=1.0`.

**Climate-plus-trend model**
- Predictors: `time_index`, `rain_mm`, `tmean_c`, `hot_days_30c`, `heavy_rain_days_50mm`.
- Estimator: standardized Ridge regression with `alpha=10.0`.

Ridge regression regularizes coefficients and is a reasonable simple baseline for a small sample with potentially correlated predictors. It does not eliminate omitted-variable bias or make coefficients causal. Area and production are not included as predictors because they are mechanically linked to yield and could introduce leakage or obscure the relationship being examined.

### 6.2 Time-aware validation design

The model script uses `TimeSeriesSplit` with four expanding training windows and three-year test windows. The training data always precede the test data; observations are not randomly shuffled.

| Fold | Training years | Test years |
|---|---|---|
| 1 | 1987–2002 | 2003–2005 |
| 2 | 1987–2005 | 2006–2008 |
| 3 | 1987–2008 | 2009–2011 |
| 4 | 1987–2011 | 2012–2014 |

Mean absolute error (MAE) summarizes typical absolute error in kg/ha. Root mean squared error (RMSE) penalizes larger errors more heavily. Fold-level scores vary, and each test window contains only three years, so estimates of predictive performance are uncertain.

### 6.3 Validation results

| Model | Mean MAE (kg/ha) | Mean RMSE (kg/ha) |
|---|---:|---:|
| Trend-only Ridge | 156.75 | 182.32 |
| Climate + trend Ridge | 177.76 | 214.74 |

The climate-informed model's mean MAE is about 21.01 kg/ha higher than the trend-only baseline, and its mean RMSE is about 32.42 kg/ha higher. Therefore, the current validation does not show predictive improvement from adding the four climate indicators.

This is not proof that climate has no effect on rice yield. It means the current model, data, features and validation design do not demonstrate improved out-of-sample prediction. A short sample, one state aggregate, climate-model mismatch, omitted agricultural variables and model specification may all contribute.

## 7. Historical climate comparison with ERA5-Land

A supplementary validation compared the ACCESS-CM2 June–November mean temperature with ERA5-Land for each year from 1987 through 2014. The reported summary is:

| Metric | Result |
|---|---:|
| Mean bias (ACCESS-CM2 minus ERA5-Land) | +1.204°C |
| Mean absolute error | 1.299°C |
| Root mean squared error | 1.437°C |
| Pearson correlation | −0.106 |

The positive mean bias indicates that ACCESS-CM2 is warmer on average in this comparison. The low negative correlation indicates weak correspondence in the sequence of annual values. However, year-by-year correlation is not a complete climate-model skill metric: historical GCM simulations are not expected to reproduce the exact observed sequence of weather events. A stronger evaluation should compare long-term distributions, climatological means, interannual variability and trends, using matched periods and spatial/seasonal definitions, and preferably multiple models and observational products.

ERA5-Land is a reanalysis product, not direct ground truth. The comparison should therefore be described as a reference comparison, not a definitive observational validation.

**No universal −1.204°C adjustment has been applied.** A mean offset correction would not repair the weak annual correspondence and could distort future trends. Any bias-correction method should be justified, trained on a calibration period and evaluated on a held-out period.

## 8. Future scenario construction

The future scenario script fits both yield models on all 28 historical overlap years, then applies them to future climate indicators for SSP2-4.5 and SSP5-8.5. This is a conditional scenario exercise rather than independent forecast validation.

For each future year:
- the trend-only model receives the time index;
- the climate-informed model receives the time index and four climate indicators;
- model and scenario identifiers are preserved;
- predictions are retained without silently truncating negative values, and an indicator flags negative climate-informed predictions.

The trend-only model has no scenario-specific climate predictors. Therefore, its projections are identical under SSP2-4.5 and SSP5-8.5 for the same year. This is expected from the model specification, not evidence that the pathways have identical agricultural impacts.

### Decadal summaries

The table below summarizes selected future decades. Rainfall is seasonal total in mm; temperature is seasonal mean in °C; day counts are state-spatial averages. Yield is in kg/ha.

| Scenario | Period | Rain (mm) | Temp (°C) | Hot days | Heavy-rain days | Trend-only yield | Climate-model yield |
|---|---|---:|---:|---:|---:|---:|---:|
| SSP2-4.5 | 2030s | 1178.80 | 29.08 | 154.06 | 1.49 | 2719.01 | 2541.50 |
| SSP2-4.5 | 2050s | 1138.61 | 30.45 | 172.48 | 1.42 | 3147.51 | 2958.95 |
| SSP2-4.5 | 2080s | 1143.53 | 31.67 | 176.15 | 2.22 | 3790.25 | 3494.81 |
| SSP5-8.5 | 2030s | 1061.03 | 29.41 | 155.34 | 1.63 | 2719.01 | 2571.70 |
| SSP5-8.5 | 2050s | 1049.34 | 31.35 | 173.08 | 1.40 | 3147.51 | 3024.13 |
| SSP5-8.5 | 2080s | 1315.33 | 34.22 | 180.43 | 2.69 | 3790.25 | 3655.82 |

These values describe what the fitted models produce when supplied with the current ACCESS-CM2 scenario inputs. They do not establish that yields will rise, that SSP5-8.5 benefits rice, or that the scenario differences are robust. In particular, the climate-informed yield estimates rise in later decades even under substantial warming; given the weak historical validation, this pattern may reflect model structure and extrapolation rather than a credible agronomic response.

The trend-only yield trajectory also rises strongly because its fitted time relationship is extrapolated far beyond the 1987–2014 training window. It should not be presented as a realistic forecast of technological progress without an explicit, defensible trend assumption and sensitivity analysis.

## 9. Main figures and output inventory

### Primary scenario figures
1. **Future temperature scenarios** (`future_temperature_scenarios.png`) — seasonal mean temperature pathways.
2. **Conditional yield scenarios** (`conditional_yield_scenarios.png`) — climate-informed conditional yield trajectories.
3. **Decadal yield comparison** (`decadal_yield_comparison.png`) — trend-only versus climate-informed decadal mean yield.

### Supporting figures
4. `yield_trend.png` — historical yield trajectory over the joined sample.
5. `trend_rain_mm.png` — historical seasonal precipitation.
6. `trend_tmean_c.png` — historical seasonal mean temperature.
7. `trend_hot_days_30c.png` — historical hot-day indicator.
8. `trend_heavy_rain_days_50mm.png` — historical heavy-rain indicator.
9. `correlation_heatmap.png` — pairwise correlations among yield and climate indicators.

### Supporting tables and reports
- `annual_yield_scenario_projections.csv`
- `decadal_yield_scenario_summary.csv`
- `descriptive_statistics.csv`
- `correlation_matrix.csv`
- `baseline_model_metrics.json`
- `data_validation_report.json`

See `docs/OUTPUTS_GUIDE.md` for variable-level descriptions and recommended use.

## 10. Limitations and threats to validity

1. **Small sample:** only 28 annual observations are available for the joint historical model.
2. **Single climate model:** ACCESS-CM2 alone cannot represent the spread of CMIP6 projections.
3. **Historical climate discrepancy:** the comparison with ERA5-Land indicates a positive average temperature offset and weak year-to-year correlation; further evaluation is needed.
4. **State aggregation:** spatial means hide district-level differences, local extremes and crop-calendar variation.
5. **Season definition:** June–November is a broad window, not a validated crop-stage calendar for every rice-growing district.
6. **Omitted agricultural drivers:** irrigation, soil, cultivar, fertilizer, pests, prices, technology, policy and management are not explicitly represented.
7. **Trend extrapolation:** the trend-only model extrapolates a historical relationship far beyond its training period.
8. **Predictive performance:** the climate-informed model underperforms the trend-only baseline in the current validation.
9. **Non-causality:** regression coefficients and pairwise correlations do not identify causal effects.
10. **Uncertainty:** the v7 climate outputs report descriptive cross-model p10/p90 spread, not formal confidence intervals; the yield outputs do not have calibrated prediction intervals.
11. **Source provenance:** the exact original rice-yield source URL, release/version and licence remain to be recorded.
12. **Threshold interpretation:** the 30°C and 50 mm/day thresholds are analytical definitions and should not be treated as universal crop-damage thresholds.

## 11. Recommended next research steps

1. Complete yield-data source provenance and licence documentation.
2. Compare climate climatology, variability and trends against more than one reference dataset, using matched spatial and seasonal definitions.
3. Acquire multiple CMIP6 models for both historical and future pathways; preserve model-specific outputs and summarize ensemble spread.
4. Evaluate bias correction only if justified, using a calibration/validation split and explicit documentation.
5. Add district-level yield and climate data if feasible, with irrigation, soil, crop-calendar and input-use covariates.
6. Test alternative model specifications and simple agronomic features without overfitting the short time series.
7. Conduct sensitivity analysis for trend assumptions and projection horizon.
8. Report uncertainty and keep all outputs labelled as exploratory until validation improves.

## 12. Conclusion

The project establishes a reproducible pipeline for joining annual rice-yield data with state-level seasonal climate indicators, evaluating simple yield baselines, and generating conditional scenario outputs. Data-integrity checks are satisfactory for the supplied files, but scientific validity remains constrained by the short overlap, a single climate model, historical climate discrepancies, missing agricultural covariates and limited predictive performance.

The most defensible finding is that **the climate-informed Ridge model did not improve out-of-sample yield prediction relative to the trend-only baseline in the current test**. The future scenario curves are useful for demonstrating how assumptions and climate inputs propagate through the model, but they should not be interpreted as validated predictions or causal climate-impact estimates.

## References and source notes

- NASA NEX-GDDP-CMIP6, Earth Engine collection ID `NASA/GDDP-CMIP6`. Confirm collection documentation and band metadata at the official Earth Engine Data Catalog before publication.
- FAO Global Administrative Unit Layers (GAUL), 2025 level 1, Earth Engine collection ID `FAO/GAUL/2025/level1`.
- ECMWF ERA5-Land daily aggregated product, Earth Engine collection ID `ECMWF/ERA5_LAND/DAILY_AGGR`.
- Rice-yield source: **add exact original URL/publication, publisher, release/version, retrieval date and licence before public release**.

## Reproducibility note

The code and data files in this repository should be treated as a research workflow snapshot. For a formal release, record the Python and package versions, source file hashes, Earth Engine script version, export parameters, and execution date. Re-run the final audit after any input or code change.


# Extended Agricultural-Development Scenario Analysis

## Motivation

The original scenario model included climate indicators and a time trend but did not explicitly represent future fertilizer use or technological innovation. To address this scope gap, we added a separate agricultural-development module rather than silently changing the original baseline.

## Variables and assumptions

The extension includes three normalized indices: technology-related productivity, fertilizer intensity, and nutrient-use efficiency. Each index is set to 1.0 in 2025. The illustrative SSP2-4.5 pathway assumes 0.40% annual technology-related productivity growth, 0.10% annual fertilizer-intensity growth through 2050 (capped at +5%), and 0.30% annual nutrient-use-efficiency improvement (capped at +20%). The illustrative SSP5-8.5 pathway assumes 0.60%, 0.30% (capped at +10%), and 0.50% (capped at +30%), respectively. Both pathways use assumed response elasticities of 0.10 for fertilizer intensity and 0.15 for nutrient-use efficiency. These parameters are analyst-selected sensitivity assumptions, not official SSP values and not estimates from the historical yield dataset.

The fertilizer index is a proxy informed by published state-level all-crop fertilizer intensity because a consistent Uttar Pradesh rice-specific future fertilizer trajectory was not available. It is not described as an observed rice fertilizer application rate. The technology index aggregates possible changes in improved cultivars, agronomic management, mechanization and extension; these components are not individually measured in the current model.

## Interpretation of the extended results

The extended yield is calculated by multiplying the existing climate-conditioned yield estimate by a combined agricultural-development factor. The resulting estimates answer a conditional question: what would the current climate-conditioned yield trajectory look like under the stated agricultural assumptions? They do not establish causal fertilizer effects or validated future yield levels. The added sensitivity table varies assumptions and is not a statistical confidence interval.

## Implications and remaining limitations

The extension makes the previously implicit agricultural-development assumptions explicit and testable. However, the current climate-informed Ridge model performed worse than the trend-only baseline in expanding-window validation. The extended yield trajectories inherit this weakness. Further work should incorporate measured historical UP fertilizer consumption and rice-specific input data where available, plus irrigation, cultivar adoption, soil, pests and disease, CO2 effects, and multi-model climate projections. Until then, the extension should be presented as an exploratory scenario framework rather than a predictive crop model.

For the complete formula, parameter table, source references, run instructions and recommended wording, see [`AGRICULTURAL_SCENARIOS.md`](AGRICULTURAL_SCENARIOS.md).
