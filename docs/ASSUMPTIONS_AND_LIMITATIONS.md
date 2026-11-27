# Assumptions, Decisions and Limitations

## Data and measurement assumptions
1. `Yield (Kg/ha)` is the primary outcome as supplied by the source.
2. `Area (Ha)` and `Production (Tonnes)` are retained for context and yield consistency checks.
3. Climate indicators represent June–November; this is a broad seasonal window, not a validated crop-stage calendar for every district.
4. Daily precipitation rate is assumed to be in kg m⁻² s⁻¹; multiplying by 86,400 converts to daily mm equivalent for liquid water.
5. Temperature source bands are in Kelvin and are converted to Celsius by subtracting 273.15.
6. The 30°C maximum-temperature and 50 mm/day precipitation thresholds are diagnostic definitions, not universal agronomic damage thresholds.
7. Spatially averaged day counts can be fractional; they represent a mean over grid cells, not a single station's integer count.

## Statistical assumptions
1. Ridge regression is used as a regularized baseline because the sample is small and predictors may be collinear.
2. The time trend crudely absorbs long-run changes but does not identify technology, irrigation, management or policy separately.
3. Climate coefficients and correlations are associations conditional on the chosen specification, not causal effects.
4. Future scenarios assume the fitted historical relationship remains informative outside the observed sample; this is highly uncertain.
5. Trend-only yield extrapolations depend on extending the 1987–2014 trend far into the future.
6. The validation uses four expanding-window folds with three-year test windows; scores are uncertain due to the small number of observations and test years.

## Results that must be stated transparently
- Trend-only Ridge mean MAE: 156.75 kg/ha; mean RMSE: 182.32 kg/ha.
- Climate-plus-trend Ridge mean MAE: 177.76 kg/ha; mean RMSE: 214.74 kg/ha.
- The climate-informed model did not improve average validation performance in the current test.
- ACCESS-CM2 versus ERA5-Land temperature comparison over 1987–2014: mean bias +1.204°C; MAE 1.299°C; RMSE 1.437°C; correlation −0.106.
- The ERA5-Land comparison is a reference comparison, not direct ground truth; year-by-year correlation alone is not a complete climate-model skill assessment.
- No universal temperature-bias correction has been applied.
- Scenario yield curves are conditional exploratory outputs, not validated forecasts.

## Known limitations
- Only 28 annual observations overlap between yield and climate.
- Historical climate/yield modelling uses ACCESS-CM2. Future scenario analysis uses a pragmatic five-model subset, not a complete or skill-weighted CMIP6 ensemble.
- State-level spatial means hide district-level exposure and yield heterogeneity.
- The model omits irrigation, soil, cultivar, fertilizer, pests, prices, policy, and farm management.
- Exact original source URL/publication/version/licence for the rice-yield data remains undocumented and must be recovered from the source actually used before public release.
- Climate model bias and differences between climate model simulations and reanalysis can affect results.
- Future climate outputs report descriptive p10/p90 cross-model spread; these are not formal confidence intervals and do not capture all uncertainty. Yield outputs do not have calibrated prediction intervals.
- Historical correlation does not establish causation.
- Future yield projections increase under both scenarios in the current fitted models; this should not be interpreted as evidence that warming benefits rice. It may reflect extrapolation and model structure.

## Before public release
- Complete yield-data provenance and licensing information.
- Verify exported climate files and metadata, including units, seasonal window, geometry and scenario identifiers.
- Compare multiple climate models and reference products.
- Assess climatological means, variability and trends, not only annual correlation.
- If bias correction is attempted, use a calibration period and independent validation period.
- Perform sensitivity analysis on trend assumptions and model specifications.
- Check figure captions, units, scenario labels and all output files.


## Additional limitations from the agricultural-development extension

- Uttar Pradesh rice-specific fertilizer-use projections were not available in the project data. The fertilizer variable is a normalized proxy informed by state-level all-crop fertilizer-intensity context; it is not a measured rice application rate.
- Technology growth, nutrient-use-efficiency growth, fertilizer-intensity growth, caps and yield-response elasticities are analyst-specified assumptions, not official SSP values and not coefficients estimated from the 28-observation historical overlap.
- The SSP labels apply to the climate model inputs. Agricultural pathways are paired with those climate scenarios as illustrative narratives, not claimed as official SSP-consistent integrated assessment outputs.
- The multiplier structure is a transparent sensitivity device, not a crop-growth model and not a causal decomposition. Potential double counting between technology and nutrient efficiency cannot be ruled out.
- Low/base/high assumption cases are scenario bounds, not probability distributions or statistical confidence intervals.
- The existing climate-informed yield model performed worse than the trend-only model in expanding-window validation. All extended yield levels inherit that limitation.
- The model does not yet explicitly model irrigation, cultivar heat tolerance, CO2 fertilization, soil properties, pests, disease, labor, prices, policy or adaptation uptake.


## Additional caveats for the evidence-first SSP benchmark

- India-to-Uttar Pradesh scaling is not inherently valid; it is a transferability assumption evaluated using overlapping historical yields.
- The historical transfer parameter is associational, may be unstable across windows, and is clipped to [0, 2] as a disclosed guardrail.
- An SSP national rice-yield pathway may already embed climate, technology, fertilizer, adaptation, trade and other effects. Do not add a second multiplier for those effects unless the source model decomposition supports it.
- A crop productivity index is a proxy and must not be described as rice yield.
- The India-wide IAM cereal-yield series is context only and is not a rice-specific Uttar Pradesh projection. Its source and transferability assumptions should be documented separately from the primary rice-yield model.
