"""Exploratory climate + agricultural-development scenario extension.

IMPORTANT: Agricultural pathways here are transparent sensitivity assumptions,
not official SSP projections and not coefficients estimated from UP rice data.
The fertilizer baseline is a state-wide all-crop intensity proxy, not rice-specific
fertilizer application. The model should be interpreted as conditional scenario
analysis, not a validated forecast.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TABLE_DIR = ROOT / "outputs" / "tables"
TABLE_DIR.mkdir(parents=True, exist_ok=True)
INPUT = TABLE_DIR / "annual_yield_scenario_projections.csv"
if not INPUT.exists():
    raise FileNotFoundError(f"Run src/project_scenarios.py first; missing {INPUT}")

base = pd.read_csv(INPUT)
# Remove Earth Engine export metadata from the modelling outputs where present.
required = {"year", "scenario", "rain_mm", "tmean_c", "hot_days_30c",
            "heavy_rain_days_50mm", "climate_model_yield_kg_ha"}
missing = required - set(base.columns)
if missing:
    raise ValueError(f"Missing required columns: {sorted(missing)}")

# Base pathways are deliberately moderate, capped assumptions. They are not
# asserted to be empirically observed or prescribed by SSPs.
PATHWAYS = {
    "ssp245": {
        "technology_growth_pct_y": 0.40,
        "fertilizer_intensity_growth_pct_y_to_2050": 0.10,
        "fertilizer_intensity_cap_pct": 5.0,
        "nutrient_efficiency_growth_pct_y": 0.30,
        "nutrient_efficiency_cap_pct": 20.0,
    },
    "ssp585": {
        "technology_growth_pct_y": 0.60,
        "fertilizer_intensity_growth_pct_y_to_2050": 0.30,
        "fertilizer_intensity_cap_pct": 10.0,
        "nutrient_efficiency_growth_pct_y": 0.50,
        "nutrient_efficiency_cap_pct": 30.0,
    },
}

# Illustrative elasticities translate input/efficiency indices into yield effects.
# They are assumptions for sensitivity analysis, NOT fitted coefficients.
FERTILIZER_YIELD_ELASTICITY = 0.10
NUE_YIELD_ELASTICITY = 0.15
BASE_YEAR = 2025
FERTILIZER_GROWTH_END_YEAR = 2050

rows = []
for _, r in base.iterrows():
    year = int(r["year"])
    scenario = str(r["scenario"]).lower()
    if scenario not in PATHWAYS:
        continue
    p = PATHWAYS[scenario]
    years_after_base = max(year - BASE_YEAR, 0)
    fertilizer_years = max(min(year, FERTILIZER_GROWTH_END_YEAR) - BASE_YEAR, 0)

    tech_index = (1 + p["technology_growth_pct_y"] / 100) ** years_after_base
    fertilizer_intensity_index = (1 + p["fertilizer_intensity_growth_pct_y_to_2050"] / 100) ** fertilizer_years
    fertilizer_intensity_index = min(
        fertilizer_intensity_index, 1 + p["fertilizer_intensity_cap_pct"] / 100
    )
    nutrient_efficiency_index = (1 + p["nutrient_efficiency_growth_pct_y"] / 100) ** years_after_base
    nutrient_efficiency_index = min(
        nutrient_efficiency_index, 1 + p["nutrient_efficiency_cap_pct"] / 100
    )

    # A power-law response avoids assuming fertilizer has a one-for-one yield
    # effect. The small elasticities are explicitly hypothetical and testable.
    fertilizer_yield_factor = fertilizer_intensity_index ** FERTILIZER_YIELD_ELASTICITY
    nutrient_efficiency_yield_factor = nutrient_efficiency_index ** NUE_YIELD_ELASTICITY
    ag_factor = tech_index * fertilizer_yield_factor * nutrient_efficiency_yield_factor
    climate_yield = float(r["climate_model_yield_kg_ha"])

    row = r.to_dict()
    row.update({
        "agriculture_pathway": f"{scenario}_illustrative_base",
        "technology_productivity_index_2025_1": tech_index,
        "fertilizer_intensity_index_2025_1": fertilizer_intensity_index,
        "nutrient_use_efficiency_index_2025_1": nutrient_efficiency_index,
        "technology_growth_assumption_pct_y": p["technology_growth_pct_y"],
        "fertilizer_intensity_growth_assumption_pct_y_to_2050": p["fertilizer_intensity_growth_pct_y_to_2050"],
        "fertilizer_yield_elasticity_assumption": FERTILIZER_YIELD_ELASTICITY,
        "nutrient_efficiency_yield_elasticity_assumption": NUE_YIELD_ELASTICITY,
        "agriculture_adjustment_factor": ag_factor,
        "extended_yield_kg_ha": climate_yield * ag_factor,
        "extended_yield_change_vs_climate_only_pct": (ag_factor - 1) * 100,
        "agriculture_assumptions_are_empirical": False,
    })
    rows.append(row)

out = pd.DataFrame(rows).sort_values(["scenario", "year"])
out_path = TABLE_DIR / "annual_extended_agriculture_scenarios.csv"
out.to_csv(out_path, index=False)

periods = {"2030s": (2030, 2039), "2050s": (2050, 2059), "2080s": (2080, 2089)}
summary_rows = []
for (scenario, pathway), group in out.groupby(["scenario", "agriculture_pathway"]):
    for period, (start, end) in periods.items():
        sub = group[group.year.between(start, end)]
        if len(sub) != 10:
            continue
        summary_rows.append({
            "scenario": scenario, "agriculture_pathway": pathway,
            "period": period, "start_year": start, "end_year": end,
            "mean_rain_mm": sub.rain_mm.mean(),
            "mean_tmean_c": sub.tmean_c.mean(),
            "mean_hot_days_30c": sub.hot_days_30c.mean(),
            "mean_heavy_rain_days_50mm": sub.heavy_rain_days_50mm.mean(),
            "mean_climate_only_yield_kg_ha": sub.climate_model_yield_kg_ha.mean(),
            "mean_extended_yield_kg_ha": sub.extended_yield_kg_ha.mean(),
            "mean_agriculture_adjustment_pct": sub.extended_yield_change_vs_climate_only_pct.mean(),
            "interpretation": "illustrative sensitivity scenario; not validated forecast",
        })
summary = pd.DataFrame(summary_rows)
summary_path = TABLE_DIR / "decadal_extended_agriculture_summary.csv"
summary.to_csv(summary_path, index=False)

# Sensitivity envelope: lower and upper productivity assumptions around the base.
# Only technology growth and elasticities vary; these are scenario bounds, not CIs.
sens_rows = []
for _, r in out.iterrows():
    for label, multiplier in [("low_assumption", 0.5), ("base_assumption", 1.0), ("high_assumption", 1.5)]:
        # Recalculate using bounded changes in technology and input-response effects.
        y = int(r.year)
        yrs = max(y - BASE_YEAR, 0)
        tech_growth = float(r.technology_growth_assumption_pct_y) * multiplier
        tech = (1 + tech_growth / 100) ** yrs
        fert_factor = float(r.fertilizer_intensity_index_2025_1) ** (FERTILIZER_YIELD_ELASTICITY * multiplier)
        nue_factor = float(r.nutrient_use_efficiency_index_2025_1) ** (NUE_YIELD_ELASTICITY * multiplier)
        ag = tech * fert_factor * nue_factor
        sens_rows.append({
            "year": y, "scenario": r.scenario, "assumption_case": label,
            "climate_only_yield_kg_ha": r.climate_model_yield_kg_ha,
            "extended_yield_kg_ha": r.climate_model_yield_kg_ha * ag,
            "agriculture_adjustment_pct": (ag - 1) * 100,
            "not_a_statistical_confidence_interval": True,
        })
sens = pd.DataFrame(sens_rows)
sens_path = TABLE_DIR / "agriculture_assumption_sensitivity.csv"
sens.to_csv(sens_path, index=False)

print("Saved:", out_path)
print("Saved:", summary_path)
print("Saved:", sens_path)
print("All agricultural pathway assumptions are illustrative; see docs/AGRICULTURAL_SCENARIOS.md")
