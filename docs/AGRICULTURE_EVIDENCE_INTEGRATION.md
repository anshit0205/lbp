# Agriculture evidence integration (v5)

## What was added

1. `data/raw/agriculture/up_fertilizer_per_hectare.csv`: Uttar Pradesh per-hectare N+P+K consumption series transcribed from the user's RBI/DESagri screenshots. **Correction applied:** 170.1 kg/ha is assigned to 2018–19; 2019–20 remains missing because a verified value was not supplied.
2. `data/raw/agriculture/up_fertilizer_total_consumption_2022_2025.csv`: UP total nutrient consumption for 2022–23, 2023–24 and 2024–25 from Table 3.15, in thousand tonnes. This is a separate measure and is not merged with kg/ha.
3. `data/external/ssp/india_ssp_cereal_yield_long.csv`: downloaded IIASA Scenario Explorer India `Yield|Cropland|Cereals` values, reshaped to long form. These are **aggregate cereal yields, not rice yields**.
4. `data/external/ssp/india_ssp_cereal_production_long.csv`: total cereal production is stored separately and never treated as yield.
5. Evidence summaries, validation JSON and two diagnostic figures under `outputs/`.

## Fertilizer series: interpretation and quality control

The per-hectare values represent aggregate state fertilizer nutrient consumption across agriculture. They are not rice-specific application rates and do not identify a causal fertilizer effect on rice yield. The source transcription contains a sharp change from 180.1 kg/ha in 2012–13 to 138.4 in 2013–14; verify the original table's row/column alignment and source vintage before fitting a trend. The 2018–19 value 170.1 is included per the user's correction. 2019–20 is explicitly missing; no interpolation was performed.

The newer total-consumption table has units of thousand tonnes and should not be compared directly to kg/ha. Do not calculate per-hectare values without a matching area denominator and a documented definition of the area covered.

## SSP pathway interpretation

The available downloaded variable is `Yield|Cropland|Cereals`, region India, in `t DM/ha/yr`. It is not rice-specific. These data may be shown as a broad agricultural productivity benchmark or used in sensitivity analysis, but must not be relabelled as UP rice yield. The separate `Agricultural Production|Crops|Cereals` series is production, not yield, and cannot be substituted for it. Scenario Explorer data should be accompanied by model, scenario, variable, unit, version and download date; prerelease data should be independently checked before publication.

## Recommended model architecture

Keep three tracks separate:

- **Track A — Historical/trend baseline:** extrapolation from UP rice yields, clearly labelled as a statistical trend, not an agricultural forecast.
- **Track B — Climate-conditioned scenario:** current ACCESS-CM2 SSP2-4.5 and SSP5-8.5 indicators with yield response estimated from the short 1987–2014 overlap. Current expanding-window validation showed climate + trend performed worse than trend-only; treat this track as exploratory and do not use it as the headline forecast.
- **Track C — Productivity benchmark:** India cereal-yield SSP pathways as a *proxy only*, normalized to a base year and transferred to UP only after the historical transferability method is documented. Do not multiply Track C by Track A or B: that would likely double-count productivity or trend effects.

Fertilizer should remain a contextual/sensitivity variable unless a rice-specific UP series or defensible causal response coefficient is obtained. Do not add an arbitrary fertilizer growth multiplier to a cereal-yield pathway that already embeds technology and input changes.

## Official source references to verify

- RBI Handbook of Statistics on Indian States: https://www.rbi.org.in/Scripts/AnnualPublications.aspx?head=Handbook%20of%20Statistics%20on%20Indian%20States
- DESagri state-wise rice yield: https://desagri.gov.in/document-report/4-1-5-state-wise-yield-of-rice/
- DESagri state-wise estimated fertilizer consumption per hectare: https://desagri.gov.in/document-report/14-4b-state-wise-estimated-consumption-of-fertilizer-per-hectare/
- IIASA SSP database: https://iiasa.ac.at/models-tools-data/ssp
- ScenarioMIP-CMIP7 prerelease explorer used for the downloaded cereal series: https://scenariomip.apps.ece.iiasa.ac.at/explorer

## Before final publication

- Verify the per-hectare table's original row/column values, especially 2013–14 and the 2017–19 entries, against a source PDF/XLS and record edition/page/table.
- Add a documented download date and exact explorer filters for SSP exports.
- Seek a rice-specific India SSP yield pathway if one becomes available. Until then, call the national pathway a cereal productivity proxy.
- Retain all missing values and uncertainty flags. Do not silently interpolate, extrapolate fertilizer, or treat model scenarios as probabilities.
