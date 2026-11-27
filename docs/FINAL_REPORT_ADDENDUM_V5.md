# Final report addendum — evidence integration v5

## Executive conclusion

This project combines historical Uttar Pradesh rice yield observations, a single ACCESS-CM2 historical/future climate pathway pair, and exploratory yield-response modelling. The historical UP yield series contains 39 annual observations from 1987–2025; the historical climate overlap covers only 1987–2014 (28 years). The climate-informed model did not outperform a trend-only benchmark under the previously run expanding-window validation (trend-only MAE 156.7 kg/ha, RMSE 182.3 kg/ha; climate + trend MAE 177.8 kg/ha, RMSE 214.7 kg/ha). Therefore, climate-conditioned yield outputs should be presented as exploratory conditional scenarios, not validated forecasts.

The v5 evidence integration adds official-source-derived agricultural context without overstating what it measures. The corrected per-hectare fertilizer series rises from 88.7 kg/ha in 1990–91 to 170.1 kg/ha in 2018–19 (+91.8% across endpoints), but it is a state-level all-crop aggregate, not rice-specific fertilizer use. 2019–20 is left missing. The abrupt drop from 180.1 in 2012–13 to 138.4 in 2013–14 is flagged for source verification and should not be smoothed away. A separate total-consumption table is provided for 2022–23 to 2024–25 in thousand tonnes; it must not be conflated with per-hectare intensity.

The downloaded IIASA ScenarioMIP–CMIP7 prerelease variable is `Yield|Cropland|Cereals` for India, in t DM/ha/yr, not rice yield. Four model/scenario pathways were captured. From 2020 to 2100, the two WITCH SSP2 pathways rise by approximately 89.3% (Low) and 94.4% (Medium); WITCH High–SSP5 rises by 116.6%; REMIND-MAgPIE Medium–SSP3 rises by 148.6%. These percentages describe modelled aggregate cereal-yield pathways only. They are not UP rice-yield growth rates, and the scenario labels should not be interpreted as isolated causal effects of climate or fertilizer.

## Interpretation for decision-makers

1. **Historical trend is the current predictive benchmark.** It is not a guarantee that yield will continue to rise at the same rate; structural breaks, input constraints, groundwater stress, heat exposure, pests, policy, and technology may change the trajectory.
2. **Climate risk remains plausible but not yet well identified by this model.** A 28-year overlap and one climate model are insufficient to robustly isolate nonlinear heat, rainfall extremes, irrigation, and adaptation effects. The validation result argues against using the current climate-conditioned curve as a point forecast.
3. **Agricultural productivity assumptions matter materially.** National IAM cereal-yield pathways show large differences across model/scenario combinations. They are useful as contextual bounds for productivity change, but they cannot be directly assigned to UP rice.
4. **Fertilizer data are contextual evidence.** They support documenting changes in the broader agricultural input environment, but they do not measure rice-specific application or identify a causal yield response.
5. **Do not combine tracks multiplicatively without decomposition.** The trend-only curve, climate-conditioned curve, and national cereal-productivity benchmark should remain separate. Adding an independent fertilizer growth multiplier to an IAM yield pathway may double-count technological/input progress already embedded in that pathway.

## Recommended reporting tables and figures

Keep the original project tables and figures, and add:

- `outputs/tables/agriculture_evidence/fertilizer_per_hectare_summary.json`
- `outputs/tables/agriculture_evidence/india_ssp_cereal_yield_summary.csv`
- `outputs/tables/agriculture_evidence/evidence_validation.json`
- `outputs/figures/agriculture_evidence/up_fertilizer_per_hectare.png`
- `outputs/figures/agriculture_evidence/india_ssp_cereal_yield_index.png`

Use the existing yield projection tables as conditional scenario outputs. Avoid calling them forecasts unless the model is revalidated and the climate response improves out-of-sample performance.

## Remaining evidence gaps (must be disclosed)

- A rice-specific SSP yield pathway for India or Uttar Pradesh was not found in the downloaded explorer export. The cereal-yield variable is a proxy only.
- A continuous UP rice-specific fertilizer-use series is unavailable in the assembled evidence.
- The 2013–14 fertilizer value and source edition/year alignment need verification against the original table, not just a screenshot transcription.
- Historical and future climate use one GCM (ACCESS-CM2); multi-model spread and bias/skill assessment are needed before making strong climate-risk claims.
- Future yield outputs are sensitive to the chosen trend specification and climate-response coefficients; scenario uncertainty should be shown rather than hidden.

## Publication-ready wording

“Results are conditional scenario experiments rather than probabilistic forecasts. The climate-conditioned specification did not improve expanding-window predictive accuracy over a trend-only benchmark in the available 1987–2014 climate overlap. India-wide IAM cereal-yield pathways are reported only as broad productivity context and are not interpreted as rice-specific or state-specific projections. Fertilizer consumption is an all-crop state aggregate and is not used as a direct rice input-response variable.”
