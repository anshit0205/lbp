
from pathlib import Path
import pandas as pd
import numpy as np

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge

ROOT = Path(__file__).resolve().parents[1]

HIST_FILE = ROOT / "data/processed/historical_merged.csv"
PROJ_DIR = ROOT / "data/projections"
OUT_DIR = ROOT / "outputs/tables"
OUT_FIG = ROOT / "outputs/figures"

OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_FIG.mkdir(parents=True, exist_ok=True)

# Load historical merged data
hist = pd.read_csv(HIST_FILE).sort_values("Year").reset_index(drop=True)

target = "Yield (Kg/ha)"
climate_features = [
    "rain_mm",
    "tmean_c",
    "hot_days_30c",
    "heavy_rain_days_50mm",
]

hist["time_index"] = hist["Year"] - hist["Year"].min()

# Fit models on the complete historical overlap.
# These are scenario models, not independently validated forecasts.
trend_model = make_pipeline(
    StandardScaler(),
    Ridge(alpha=1.0)
)

climate_model = make_pipeline(
    StandardScaler(),
    Ridge(alpha=10.0)
)

trend_model.fit(hist[["time_index"]], hist[target])
climate_model.fit(hist[["time_index"] + climate_features], hist[target])

all_projections = []

for scenario in ["ssp245", "ssp585"]:
    matches = list(PROJ_DIR.glob(f"*{scenario}*.csv"))

    if len(matches) != 1:
        raise FileNotFoundError(
            f"Expected exactly one CSV for {scenario}; found: {matches}"
        )

    future = pd.read_csv(matches[0])

    required = {
        "year", "rain_mm", "tmean_c",
        "hot_days_30c", "heavy_rain_days_50mm",
        "model", "scenario"
    }

    missing = required - set(future.columns)
    if missing:
        raise ValueError(f"{matches[0].name} missing columns: {missing}")

    future["year"] = pd.to_numeric(future["year"], errors="raise").astype(int)
    future["scenario"] = future["scenario"].astype(str)

    if future["year"].duplicated().any():
        raise ValueError(f"Duplicate years in {matches[0].name}")

    if set(future["scenario"]) != {scenario}:
        raise ValueError(f"Scenario label mismatch in {matches[0].name}")

    future["time_index"] = future["year"] - hist["Year"].min()

    # Predict both reference and climate-informed trajectories
    future["trend_only_yield_kg_ha"] = trend_model.predict(
        future[["time_index"]]
    )

    future["climate_model_yield_kg_ha"] = climate_model.predict(
        future[["time_index"] + climate_features]
    )

    # Do not silently truncate implausible values; flag them for review.
    future["climate_prediction_below_zero"] = (
        future["climate_model_yield_kg_ha"] < 0
    )

    future["scenario"] = scenario
    all_projections.append(future)

projections = pd.concat(all_projections, ignore_index=True)

annual_path = OUT_DIR / "annual_yield_scenario_projections.csv"
projections.to_csv(annual_path, index=False)

# Summarize by standard decades
periods = {
    "2030s": (2030, 2039),
    "2050s": (2050, 2059),
    "2080s": (2080, 2089),
}

summaries = []

for scenario, group in projections.groupby("scenario"):
    for period, (start, end) in periods.items():
        subset = group[group["year"].between(start, end)]

        if len(subset) != end - start + 1:
            raise ValueError(
                f"{scenario} {period}: expected 10 years, got {len(subset)}"
            )

        summaries.append({
            "scenario": scenario,
            "period": period,
            "start_year": start,
            "end_year": end,
            "mean_rain_mm": subset["rain_mm"].mean(),
            "mean_tmean_c": subset["tmean_c"].mean(),
            "mean_hot_days_30c": subset["hot_days_30c"].mean(),
            "mean_heavy_rain_days_50mm": (
                subset["heavy_rain_days_50mm"].mean()
            ),
            "mean_trend_only_yield_kg_ha": (
                subset["trend_only_yield_kg_ha"].mean()
            ),
            "mean_climate_model_yield_kg_ha": (
                subset["climate_model_yield_kg_ha"].mean()
            ),
            "negative_climate_predictions": int(
                subset["climate_prediction_below_zero"].sum()
            ),
            "climate_model": ", ".join(
                sorted(subset["model"].astype(str).unique())
            ),
        })

summary = pd.DataFrame(summaries)

summary_path = OUT_DIR / "decadal_yield_scenario_summary.csv"
summary.to_csv(summary_path, index=False)

print("\nDECADAL SCENARIO SUMMARY")
print(summary.round(2).to_string(index=False))

print(f"\nAnnual results saved to: {annual_path}")
print(f"Decadal summary saved to: {summary_path}")
print("\nInterpretation: conditional statistical scenarios, not official forecasts.")
