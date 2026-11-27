> **Status note (2026-10-28):** The fixed growth rates in this document are a legacy illustrative sensitivity experiment, not the evidence-anchored model. For the preferred workflow, follow [`SSP_DATA_WORKFLOW.md`](SSP_DATA_WORKFLOW.md). Do not present the legacy outputs as official SSP agricultural projections.

# Extended Agricultural Development Scenarios for Uttar Pradesh Rice Yield

## 1. Purpose and scope

This extension adds explicit agricultural-development assumptions to the existing climate-conditioned rice-yield scenarios. It does **not** turn the model into an empirically validated crop-growth model. The output is a transparent scenario experiment intended to show how assumed productivity growth, fertilizer intensity and nutrient-use efficiency could change the conditional yield trajectories.

The climate pathways remain ACCESS-CM2 SSP2-4.5 (`ssp245`) and SSP5-8.5 (`ssp585`). These are climate forcing pathways. They are **not**, by themselves, state-level forecasts of fertilizer use or farm technology. Agricultural pathways in this extension are separately authored assumptions and must not be described as official SSP prescriptions.

## 2. Evidence base and proxy choice

State-specific, crop-specific future fertilizer application and technology adoption trajectories for Uttar Pradesh rice were not available in the project's current data. We therefore do not fabricate an annual historical rice-fertilizer series. Instead:

- The ICAR–National Institute of Agricultural Economics and Policy Research's *Agricultural Development Report 2024* reports fertilizer-use intensity by state and discusses gaps in input efficiency, irrigation, seed access, extension, mechanization and technology adoption. Its state-level fertilizer statistics are useful context, but they are not rice-specific fertilizer application rates.
- The Ministry of Agriculture and Farmers Welfare's Directorate of Economics and Statistics publishes state-wise fertilizer consumption per hectare and state-wise rice yield tables. These should be used to replace the proxy assumptions if a consistent downloadable time series is obtained.
- FAO/IFA note that fertilizer use by crop is difficult to measure and that crop-specific data are scarce; their global fertilizer-use-by-crop dataset is a possible future input, subject to access, geographic resolution and coverage checks.

References:

1. ICAR–NIAP (2025), *Agricultural Development Report 2024: Harnessing Diversity, Technology, and Innovation for a Sustainable Future*. https://niap.res.in/pdf/publication/books/ADR%202024-25.pdf
2. Government of India, Directorate of Economics and Statistics, *State-wise Estimated Consumption of Fertilizer per Hectare*. https://desagri.gov.in/document-report/14-4b-state-wise-estimated-consumption-of-fertilizer-per-hectare/
3. Government of India, Directorate of Economics and Statistics, *State-wise Yield of Rice*. https://desagri.gov.in/document-report/4-1-5-state-wise-yield-of-rice/
4. International Fertilizer Association, *Fertilizer Use by Crop*. https://ifastat.org/fertilizer-reports-analysis/fertilizer-use-by-crop-fubc

A published state-level fertilizer-intensity statistic is an all-crop proxy; it cannot be treated as kilograms of fertilizer applied to rice. The model therefore uses a normalized fertilizer-intensity index, not a claimed physical rice fertilizer rate.

## 3. Variables added

| Variable | Unit / scale | Meaning | Evidence status |
|---|---|---|---|
| `technology_productivity_index_2025_1` | Index, 2025 = 1 | Cumulative assumed contribution of improved cultivars, management, mechanization, extension and related productivity improvements | Assumed pathway, not observed index |
| `fertilizer_intensity_index_2025_1` | Index, 2025 = 1 | Relative change in all-crop fertilizer intensity used as a proxy for future nutrient input intensity | Assumed pathway; not rice-specific |
| `nutrient_use_efficiency_index_2025_1` | Index, 2025 = 1 | Assumed improvement in yield obtained per unit of nutrient input through timing, placement, balanced application and management | Assumed pathway, not measured |
| `fertilizer_yield_elasticity_assumption` | Dimensionless | Assumed responsiveness of yield to fertilizer-intensity index | Sensitivity parameter; not estimated from the 28-row dataset |
| `nutrient_efficiency_yield_elasticity_assumption` | Dimensionless | Assumed responsiveness of yield to nutrient-use-efficiency index | Sensitivity parameter; not estimated |
| `agriculture_adjustment_factor` | Multiplier | Combined assumed agricultural-development factor | Derived from the above assumptions |
| `extended_yield_kg_ha` | kg/ha | Climate-only conditional yield multiplied by agricultural-development factor | Exploratory scenario output |
| `extended_yield_change_vs_climate_only_pct` | Percent | Assumed agricultural contribution relative to climate-only model output | Scenario arithmetic, not causal attribution |

## 4. Base pathway assumptions

All growth rates below are **illustrative scenario parameters selected for sensitivity analysis**, not observed Uttar Pradesh growth rates, official SSP parameters, or estimates from a causal model.

| Parameter | SSP2-4.5 illustrative pathway | SSP5-8.5 illustrative pathway | Interpretation |
|---|---:|---:|---|
| Technology-related productivity growth | 0.40% per year | 0.60% per year | Higher assumed innovation and productivity diffusion in the high-growth pathway |
| Fertilizer intensity growth through 2050 | 0.10% per year | 0.30% per year | Small change in a normalized all-crop proxy; capped at +5% and +10%, respectively |
| Nutrient-use-efficiency index growth | 0.30% per year | 0.50% per year | Assumed improvements in nutrient management; capped at +20% and +30%, respectively |
| Fertilizer response elasticity | 0.10 | 0.10 | Deliberately modest assumed response; not fitted |
| Nutrient-use-efficiency response elasticity | 0.15 | 0.15 | Assumed response; not fitted |
| Index base year | 2025 = 1.0 | 2025 = 1.0 | Agricultural adjustment is applied from the 2025 reference point, not retroactively to historical observations |

These assumptions intentionally avoid a simplistic one-for-one yield increase from fertilizer. The intensity indices are capped to prevent unbounded input escalation. SSP5-8.5 is not inherently a “better agriculture” scenario; its larger assumed technology/input trajectory is a modelling choice to be stress-tested, not a scientific conclusion about that SSP.

## 5. Calculation

Let `Y_climate(t,s)` be the climate-informed yield estimate from the existing Ridge model for year `t` and climate scenario `s`.

Technology index:

`Tech(t) = (1 + g_tech)^max(t - 2025, 0)`

Fertilizer intensity index grows only until 2050 and is capped at the specified pathway maximum. Nutrient-use efficiency grows from 2025 and is capped at its pathway maximum.

Agricultural adjustment:

`A(t,s) = Tech(t,s) × FertilizerIndex(t,s)^0.10 × NUEIndex(t,s)^0.15`

Extended yield:

`Y_extended(t,s) = Y_climate(t,s) × A(t,s)`

The exponents 0.10 and 0.15 are assumed elasticities used for sensitivity analysis. They are not identified from the available 28 historical observations. The multiplier approach is transparent and easy to inspect, but it is not equivalent to estimating separate causal impacts of fertilizer and technology.

## 6. Scenario interpretation

The extension separates two sources of variation:

1. **Climate pathway:** changes in rainfall, seasonal temperature, hot days and heavy-rain indicators from ACCESS-CM2.
2. **Agricultural pathway:** assumed technology, fertilizer-intensity and nutrient-efficiency indices.

The output should be interpreted as: “What would the existing climate-conditioned yield trajectory look like if these stated agricultural-development assumptions also held?” It should not be interpreted as a probability forecast or as a validated prediction of actual future yield.

The model currently does not include observed future irrigation, cultivar replacement, CO₂ fertilization, soil quality, pests/diseases, labor, credit, policy, market incentives or adaptation adoption data. Those processes may change both the direction and magnitude of impacts.

## 7. Sensitivity analysis

The script creates low-, base- and high-assumption cases by scaling the assumed technology growth and input-response elasticities. These are **scenario bounds, not statistical confidence intervals**. If conclusions change substantially across these cases, the report must emphasize that agricultural assumptions dominate the result uncertainty.

## 8. How to run

From the project root:

```bash
python src/project_scenarios.py
python src/extended_agriculture_scenarios.py
```

Outputs:

- `outputs/tables/annual_extended_agriculture_scenarios.csv`
- `outputs/tables/decadal_extended_agriculture_summary.csv`
- `outputs/tables/agriculture_assumption_sensitivity.csv`

## 9. Required reporting language

Recommended: “We extended the climate-conditioned rice-yield model with explicit, literature-informed but analyst-specified agricultural-development pathways. Fertilizer intensity is represented by a normalized state-level proxy because crop-specific Uttar Pradesh rice fertilizer trajectories were unavailable. Technology and nutrient-use-efficiency growth rates and yield-response elasticities are assumptions tested through sensitivity analysis.”

Do not write: “The model uses official SSP-specific Uttar Pradesh fertilizer and technology forecasts,” “fertilizer causally increases yield by the modelled percentage,” or “the extended projections are validated forecasts.”

## 10. Next data improvements

1. Obtain annual UP state-level fertilizer consumption by nutrient (N, P₂O₅, K₂O) from official DES/RBI/FAI tables, and document whether the denominator is net sown area or gross cropped area.
2. Search for crop-specific fertilizer use (rice) for India from FAO/IFA and assess whether it can reasonably be downscaled to UP; do not label a national rate as a UP observation.
3. Add historical irrigation share, rice area, seed/technology adoption or agricultural R&D indicators if a consistent annual series is available.
4. Test alternative agricultural growth assumptions and report the range alongside the climate-only baseline.
5. Revisit model validation before interpreting scenario yield levels. The current climate-informed Ridge model performed worse than the trend-only model under expanding-window validation.
