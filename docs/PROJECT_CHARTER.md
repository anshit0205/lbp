# Project Charter

## Title
Climate Variability and Rice Yield in Uttar Pradesh: Historical Analysis and Conditional Future Scenarios

## Objective
Build a transparent, reproducible workflow that combines annual state-level rice yield data with seasonal climate indicators, evaluates historical associations, and—after verified future climate inputs are acquired—generates conditional yield scenarios for selected CMIP6 pathways.

## Questions
1. What are the long-run trends in rice area, production and yield?
2. How do June–November precipitation, mean temperature, hot-day counts and heavy-rain-day counts vary over the historical period?
3. Do climate variables improve out-of-sample prediction relative to a trend-only baseline?
4. Under specified climate pathways, what conditional yield trajectories does the fitted model imply, and how sensitive are they to assumptions?

## Geographic and temporal scope
- Geography: Uttar Pradesh, India; state-level aggregate.
- Crop: rice/paddy, as represented by the supplied yield file.
- Yield data: 1987–2025.
- Current climate data: 1987–2014, ACCESS-CM2.
- Current joint historical sample: 1987–2014.
- Future scenario horizon intended: 2015–2100, subject to source coverage and validated model/scenario availability.

## Deliverables
- Validated input data and audit report.
- Historical merged data.
- EDA figures and descriptive statistics.
- Trend-only and climate-informed baseline comparison.
- Future climate scenario dataset after actual export.
- Conditional yield projections and sensitivity analysis after validation.
- Documentation: codebook, assumptions, methods, provenance and limitations.

## Non-goals
- Claiming causal climate effects from a small aggregate time series.
- Presenting illustrative assumptions as official forecasts.
- Replacing a calibrated crop-process model such as DSSAT or APSIM.
- Treating state-average climate indicators as district-level exposures.

## Success criteria
- Every output is reproducible from documented inputs and scripts.
- No placeholder or fabricated values are passed off as observations.
- Train/test split respects time order.
- Future projections are blocked if verified scenario inputs are absent.
- Key assumptions and uncertainty are disclosed.
