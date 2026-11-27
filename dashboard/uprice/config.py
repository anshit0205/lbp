"""Paths, constants and palette. No Streamlit calls here."""
from __future__ import annotations

import os
from pathlib import Path

REQUIRED_MARKER = Path("outputs/tables/ssp_anchored_v8/annual_ssp_anchored_scenarios_v8.csv")


def find_project_root() -> Path:
    """Locate the research project root without hard-coded paths.

    Order: env var UP_RICE_PROJECT_ROOT -> walk up from this file until a directory
    containing the v8 output table is found.
    """
    env = os.environ.get("UP_RICE_PROJECT_ROOT")
    if env:
        p = Path(env).expanduser().resolve()
        if (p / REQUIRED_MARKER).exists():
            return p
        raise FileNotFoundError(f"UP_RICE_PROJECT_ROOT={p} does not contain {REQUIRED_MARKER}")
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / REQUIRED_MARKER).exists():
            return parent
    raise FileNotFoundError(
        "Could not locate the research project root (a folder containing "
        f"'{REQUIRED_MARKER}'). Place the dashboard folder inside the project, "
        "or set the UP_RICE_PROJECT_ROOT environment variable."
    )


# Relative paths inside the project root (single source of truth)
FILES = {
    "yield_obs": "data/raw/crop_yield/rice_yield_uttar_pradesh.csv",
    "hist_merged": "data/processed/historical_merged.csv",
    "hist_climate": "data/raw/climate/historical_climate_access_cm2.csv",
    "clim_long": "outputs/tables/multimodel_climate/multimodel_climate_long.csv",
    "clim_ens": "outputs/tables/multimodel_climate/multimodel_climate_ensemble_annual.csv",
    "clim_decadal": "outputs/tables/multimodel_climate/multimodel_climate_decadal_summary.csv",
    "yield_v7": "outputs/tables/multimodel_yield/annual_multimodel_yield_scenarios.csv",
    "metrics_v7": "outputs/tables/multimodel_yield/historical_validation_metrics.json",
    "v8_annual": "outputs/tables/ssp_anchored_v8/annual_ssp_anchored_scenarios_v8.csv",
    "v8_compare": "outputs/tables/ssp_anchored_v8/approach_comparison_2050_2085_2100.csv",
    "v8_audit": "outputs/tables/ssp_anchored_v8/ssp_anchored_v8_audit.json",
    "iam_yield": "data/external/ssp/india_ssp_cereal_yield_long.csv",
    "fert_ha": "data/raw/agriculture/up_fertilizer_per_hectare.csv",
    "fert_total": "data/raw/agriculture/up_fertilizer_total_consumption_2022_2025.csv",
    "backtest": "outputs/tables/backtest/backtest_2015_2025_annual.csv",
    "backtest_metrics": "outputs/tables/backtest/backtest_2015_2025_metrics.json",
    "legacy_annual": "outputs/tables/annual_extended_agriculture_scenarios.csv",
    "legacy_sens": "outputs/tables/agriculture_assumption_sensitivity.csv",
}

# ---- domain constants -------------------------------------------------------------
TARGET = "Yield (Kg/ha)"
CLIMATE_VARS = ["rain_mm", "tmean_c", "hot_days_30c", "heavy_rain_days_50mm"]
CLIMATE_LABELS = {
    "tmean_c": ("Mean temperature", "°C"),
    "rain_mm": ("Seasonal rainfall", "mm"),
    "hot_days_30c": ("Hot days (Tmax > 30 °C)", "days"),
    "heavy_rain_days_50mm": ("Heavy-rain days (> 50 mm/day)", "days"),
}
SCEN_LABEL = {"ssp245": "SSP2-4.5", "ssp585": "SSP5-8.5"}
SCEN_COLOR = {"ssp245": "#257de0", "ssp585": "#f47230"}
MODELS = ["ACCESS-CM2", "ACCESS-ESM1-5", "MPI-ESM1-2-LR", "MRI-ESM2-0", "NorESM2-MM"]
MODEL_COLOR = {"ACCESS-CM2": "#257de0", "ACCESS-ESM1-5": "#f47230", "MPI-ESM1-2-LR": "#00a07f",
               "MRI-ESM2-0": "#6a4ce2", "NorESM2-MM": "#ee7fac"}
HIST_END, PROJ_START = 2014, 2015
V8_START = 2025
ETAS = [0.50, 0.75, 1.00]
BASELINES = {
    "Observed mean 1987–2014 (model-training period)": ("mean", 1987, 2014),
    "Observed mean 2023–2025 (v8 anchor)": ("mean", 2023, 2025),
    "Observed 2025 (latest)": ("mean", 2025, 2025),
}

# ---- visual identity ---------------------------------------------------------------
INK = "#1c2b27"
MUTED = "#5f6f6a"
GRID = "#e3e8e4"
OBS = "#1c2b27"        # observed data: dark ink
MODELLED_HIST = "#8a9a94"
ACCENT = "#1b6b5a"
