"""Dataset registry and column dictionary for the Data Explorer."""
from __future__ import annotations

from . import data as D

COL = {
    "State": ("Uttar Pradesh label", "—"), "Year": ("Calendar/crop year", "year"), "year": ("Calendar year", "year"),
    "Area (Ha)": ("Rice area", "ha"), "Production (Tonnes)": ("Rice production", "tonnes"),
    "Yield (Kg/ha)": ("Reported rice yield (primary outcome)", "kg/ha"),
    "rain_mm": ("June–Nov seasonal precipitation total, state spatial mean", "mm"),
    "tmean_c": ("June–Nov mean of daily (Tmin+Tmax)/2, state spatial mean", "°C"),
    "hot_days_30c": ("Mean number of days with Tmax > 30 °C (spatial mean; fractional)", "days"),
    "heavy_rain_days_50mm": ("Mean number of days with precipitation > 50 mm/day (spatial mean)", "days"),
    "model": ("Climate model (or IAM) identifier", "—"), "scenario": ("Climate experiment / IAM scenario label", "—"),
    "calculated_yield_kg_ha": ("Production × 1000 / Area (consistency check)", "kg/ha"),
    "yield_consistency_error_kg_ha": ("Reported − calculated yield", "kg/ha"),
    "n_models": ("Models contributing to the ensemble row", "count"),
    "trend_only_yield_kg_ha": ("v7 Ridge on time trend only (fit 1987–2014)", "kg/ha"),
    "climate_plus_trend_yield_kg_ha": ("v7 Ridge on trend + 4 climate indicators (ensemble-median inputs)", "kg/ha"),
    "climate_prediction_below_zero": ("Flag: climate model predicts negative yield", "bool"),
    "iam_model": ("Integrated assessment model supplying the pathway", "—"), "iam_scenario": ("IAM scenario name", "—"),
    "iam_relative_index_2024_1": ("India cereal-yield pathway relative to 2024 (log-linear interpolation)", "index"),
    "base_level_2023_2025_kg_ha": ("Observed UP rice yield mean 2023–25 (anchor)", "kg/ha"),
    "tech_anchored_yield_eta0.50_kg_ha": ("Anchor × index^0.50 (headline lower)", "kg/ha"),
    "tech_anchored_yield_eta0.75_kg_ha": ("Anchor × index^0.75 (headline mid)", "kg/ha"),
    "tech_anchored_yield_eta1.00_kg_ha": ("Anchor × index^1.00 (headline upper)", "kg/ha"),
    "climate_ratio_unvalidated": ("Climate-informed / trend-only ratio rebased to 2015–25 mean (UNVALIDATED)", "ratio"),
    "tech_plus_climate_eta0.75_unvalidated_kg_ha": ("eta 0.75 headline × climate ratio (UNVALIDATED)", "kg/ha"),
    "fertilizer_sensitivity_factor_not_in_headline": ("Bounded fertilizer factor (growth cap, elasticity 0.10); not in headline", "factor"),
    "v7_trend_only_kg_ha": ("Copy of v7 trend-only yield", "kg/ha"), "v7_climate_informed_kg_ha": ("Copy of v7 climate-informed yield", "kg/ha"),
    "value": ("IAM value", "see unit"), "unit": ("Unit of `value`", "—"), "variable": ("IAM variable", "—"),
    "agricultural_year": ("Fiscal/agricultural year label", "—"), "fertilizer_consumption_kg_per_ha": ("All-crop N+P+K use per hectare", "kg/ha"),
    "observed_kg_ha": ("Observed UP rice yield", "kg/ha"), "trend_only_kg_ha": ("Trend-only prediction (not refitted)", "kg/ha"),
    "extended_yield_kg_ha": ("LEGACY: climate yield × analyst multiplier", "kg/ha"),
    "agriculture_adjustment_factor": ("LEGACY: Tech × Fert^0.10 × NUE^0.15", "factor"),
    "technology_productivity_index_2025_1": ("LEGACY: assumed technology index (2025 = 1)", "index"),
    "fertilizer_intensity_index_2025_1": ("LEGACY: assumed fertilizer-intensity index (2025 = 1)", "index"),
    "nutrient_use_efficiency_index_2025_1": ("LEGACY: assumed nutrient-use-efficiency index (2025 = 1)", "index"),
    "climate_model_yield_kg_ha": ("LEGACY: single-model (ACCESS-CM2) climate-informed yield", "kg/ha"),
    "assumption_case": ("LEGACY: low/base/high assumption bound", "—"),
}
for v in ("rain_mm", "tmean_c", "hot_days_30c", "heavy_rain_days_50mm"):
    for s, d in (("median", "ensemble median"), ("p10", "10th percentile across 5 models"), ("p90", "90th percentile across 5 models"),
                 ("min", "minimum across models"), ("max", "maximum across models")):
        COL[f"{v}_{s}"] = (f"{COL[v][0]} — {d}", COL[v][1])
    COL[f"{v}_p10"] = (f"{COL[v][0]} — 10th percentile across 5 models (descriptive spread, not a CI)", COL[v][1])
    COL[f"{v}_p90"] = (f"{COL[v][0]} — 90th percentile across 5 models (descriptive spread, not a CI)", COL[v][1])

# key -> (label, loader, kind tag, description)
REGISTRY = {
    "yield_obs": ("Observed rice area, production, yield (1987–2025)", D.yield_obs, "OBSERVED", "ICAR-IIRR Rice APY Dashboard, Uttar Pradesh, as saved in the project."),
    "hist_merged": ("Historical merged analysis sample (1987–2014)", D.hist_merged, "OBSERVED yield + MODELLED climate", "Inner join of observed yield and ACCESS-CM2 historical climate (28 rows)."),
    "hist_climate": ("Historical climate, ACCESS-CM2 (1987–2014)", D.hist_climate, "MODELLED", "NASA NEX-GDDP-CMIP6 historical run, June–Nov, UP polygon mean. Not weather observations."),
    "clim_long": ("Future climate, five CMIP6 models (2015–2100)", D.clim_long, "MODELLED", "One row per model × SSP × year."),
    "clim_ens": ("Future climate ensemble summary (2015–2100)", D.clim_ens, "MODELLED", "Median, p10, p90, min, max across five models."),
    "yield_v7": ("v7 conditional yield scenarios (2015–2100)", D.yield_v7, "SIMULATED", "Ridge trend-only and climate-informed outputs. Exploratory; failed validation tests."),
    "v8_annual": ("v8 SSP-anchored yield scenarios (2025–2100)", D.v8_annual, "SIMULATED", "Anchored to observed 2023–25 yield and India IAM cereal-yield pathways."),
    "iam_yield": ("India IAM cereal-yield pathways (2020–2100)", D.iam_yield, "EXTERNAL PROXY", "IIASA ScenarioMIP explorer; aggregate cereals, not rice."),
    "fert_ha": ("UP fertilizer N+P+K per hectare (1990-91 → 2018-19)", D.fert_ha, "OBSERVED (transcribed)", "All-crop proxy; transcribed from RBI/DESagri screenshots; 2019-20 missing."),
    "fert_total": ("UP total fertilizer nutrients (2022-23 → 2024-25)", D.fert_total, "OBSERVED (transcribed)", "Thousand tonnes, all agriculture; different measure from kg/ha."),
    "backtest": ("Hold-out backtest 2015–2025", D.backtest, "OBSERVED vs SIMULATED", "Fitted v7 models not refitted, compared with observed 2015–25 yields."),
    "legacy_annual": ("LEGACY analyst-multiplier scenarios (ACCESS-CM2)", D.legacy_annual, "SIMULATED (legacy)", "Superseded by v8; double-counting risk. Kept for transparency."),
    "legacy_sens": ("LEGACY low/base/high assumption cases", D.legacy_sens, "SIMULATED (legacy)", "Scenario bounds, not confidence intervals."),
}
