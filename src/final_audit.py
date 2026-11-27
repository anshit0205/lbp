
from pathlib import Path
import json
import re
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

YIELD_FILE = ROOT / "data/raw/crop_yield/rice_yield_uttar_pradesh.csv"
HIST_CLIMATE_FILE = ROOT / "data/raw/climate/historical_climate_access_cm2.csv"
MERGED_FILE = ROOT / "data/processed/historical_merged.csv"
PROJ_DIR = ROOT / "data/projections"
ANNUAL_FILE = ROOT / "outputs/tables/annual_yield_scenario_projections.csv"
DECADAL_FILE = ROOT / "outputs/tables/decadal_yield_scenario_summary.csv"
METRICS_FILE = ROOT / "outputs/tables/baseline_model_metrics.json"
FIG_DIR = ROOT / "outputs/figures"
EE_SCRIPT = ROOT / "scripts/earth_engine_future_export.py"

issues = []
warnings = []
checks = []

def check(label, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    checks.append((status, label, detail))
    if not condition:
        issues.append(f"{label}: {detail}")

def warn(label, detail):
    warnings.append(f"{label}: {detail}")

def load_csv(path, label):
    if not path.exists():
        check(label, False, f"File not found: {path}")
        return None
    try:
        df = pd.read_csv(path)
        check(label, True, f"{df.shape[0]} rows x {df.shape[1]} columns")
        return df
    except Exception as e:
        check(label, False, f"Could not read CSV: {e}")
        return None

print("=" * 76)
print("UP RICE YIELD & CLIMATE SCENARIOS — FINAL AUDIT")
print("Project:", ROOT)
print("=" * 76)

# ---------------------------------------------------------
# 1. Raw data files and schema
# ---------------------------------------------------------
print("\n[1] RAW DATA")

yield_df = load_csv(YIELD_FILE, "Yield CSV readable")
hist = load_csv(HIST_CLIMATE_FILE, "Historical climate CSV readable")

if yield_df is not None:
    required = {
        "State", "Year", "Area (Ha)",
        "Production (Tonnes)", "Yield (Kg/ha)"
    }
    check(
        "Yield columns present",
        required.issubset(yield_df.columns),
        f"Missing: {sorted(required - set(yield_df.columns))}"
    )

    if "Year" in yield_df:
        years = pd.to_numeric(yield_df["Year"], errors="coerce")
        check(
            "Yield years numeric and complete",
            years.notna().all(),
            f"Invalid years: {int(years.isna().sum())}"
        )
        if years.notna().all():
            check(
                "Yield years unique",
                not years.duplicated().any(),
                f"Duplicate years: {int(years.duplicated().sum())}"
            )
            print("Yield coverage:", int(years.min()), "-", int(years.max()))

    if "State" in yield_df:
        print("States:", yield_df["State"].dropna().unique().tolist())

    numeric_y = ["Area (Ha)", "Production (Tonnes)", "Yield (Kg/ha)"]
    if set(numeric_y).issubset(yield_df.columns):
        for col in numeric_y:
            yield_df[col] = pd.to_numeric(yield_df[col], errors="coerce")
        check(
            "Yield numeric fields non-missing",
            not yield_df[numeric_y].isna().any().any(),
            str(yield_df[numeric_y].isna().sum().to_dict())
        )
        check(
            "Area, production and yield positive",
            (yield_df[numeric_y] > 0).all().all(),
            "Check any zero or negative entries"
        )

        calc = yield_df["Production (Tonnes)"] * 1000 / yield_df["Area (Ha)"]
        err = yield_df["Yield (Kg/ha)"] - calc
        print("Mean absolute yield consistency error (kg/ha):", round(err.abs().mean(), 4))
        print("Maximum absolute yield consistency error (kg/ha):", round(err.abs().max(), 4))
        check(
            "Reported yield consistent with production / area",
            err.abs().max() < 2,
            f"Maximum absolute difference: {err.abs().max():.4f} kg/ha"
        )

if hist is not None:
    required = {
        "year", "rain_mm", "tmean_c",
        "hot_days_30c", "heavy_rain_days_50mm",
        "model", "scenario"
    }
    check(
        "Historical climate columns present",
        required.issubset(hist.columns),
        f"Missing: {sorted(required - set(hist.columns))}"
    )

    if required.issubset(hist.columns):
        hist["year"] = pd.to_numeric(hist["year"], errors="coerce")
        climate_cols = [
            "rain_mm", "tmean_c",
            "hot_days_30c", "heavy_rain_days_50mm"
        ]
        for col in climate_cols:
            hist[col] = pd.to_numeric(hist[col], errors="coerce")

        check("Historical climate years numeric", hist["year"].notna().all())
        check(
            "Historical climate years unique",
            not hist["year"].duplicated().any(),
            f"Duplicate count: {int(hist['year'].duplicated().sum())}"
        )
        check(
            "Historical climate indicators complete",
            not hist[climate_cols].isna().any().any(),
            str(hist[climate_cols].isna().sum().to_dict())
        )
        check(
            "Historical rainfall nonnegative",
            (hist["rain_mm"].dropna() >= 0).all()
        )
        check(
            "Historical indicator counts nonnegative",
            (hist[["hot_days_30c", "heavy_rain_days_50mm"]].dropna() >= 0).all().all()
        )

        print("Historical climate years:", int(hist["year"].min()), "-", int(hist["year"].max()))
        print("Historical climate models:", hist["model"].unique().tolist())
        print("Historical climate scenarios:", hist["scenario"].unique().tolist())
        print("Historical climate summary:")
        print(hist[climate_cols].describe().round(3).to_string())

# ---------------------------------------------------------
# 2. Historical merge
# ---------------------------------------------------------
print("\n[2] HISTORICAL MERGE")

merged = load_csv(MERGED_FILE, "Merged historical CSV readable")

if merged is not None and yield_df is not None and hist is not None:
    check(
        "Merged dataset has expected row count",
        len(merged) == len(set(pd.to_numeric(hist["year"], errors="coerce").dropna().astype(int))
                           & set(pd.to_numeric(yield_df["Year"], errors="coerce").dropna().astype(int))),
        f"Merged rows: {len(merged)}"
    )
    if "Year" in merged:
        print("Merged years:", merged["Year"].min(), "-", merged["Year"].max())
    if "Yield (Kg/ha)" in merged:
        print("Merged yield summary:")
        print(merged["Yield (Kg/ha)"].describe().round(2).to_string())

# ---------------------------------------------------------
# 3. Future climate CSVs
# ---------------------------------------------------------
print("\n[3] FUTURE CLIMATE FILES")

scenario_files = {
    "ssp245": list(PROJ_DIR.glob("*ssp245*.csv")),
    "ssp585": list(PROJ_DIR.glob("*ssp585*.csv")),
}
future_frames = {}

for scenario, paths in scenario_files.items():
    check(
        f"Exactly one {scenario} CSV found",
        len(paths) == 1,
        f"Found: {[p.name for p in paths]}"
    )
    if len(paths) != 1:
        continue

    path = paths[0]
    future = load_csv(path, f"{scenario} CSV readable")
    if future is None:
        continue

    future_frames[scenario] = future
    required = {
        "year", "rain_mm", "tmean_c",
        "hot_days_30c", "heavy_rain_days_50mm",
        "model", "scenario"
    }
    check(
        f"{scenario} required columns present",
        required.issubset(future.columns),
        f"Missing: {sorted(required - set(future.columns))}"
    )
    if not required.issubset(future.columns):
        continue

    future["year"] = pd.to_numeric(future["year"], errors="coerce")
    climate_cols = [
        "rain_mm", "tmean_c",
        "hot_days_30c", "heavy_rain_days_50mm"
    ]
    for col in climate_cols:
        future[col] = pd.to_numeric(future[col], errors="coerce")

    check(
        f"{scenario} year coverage 2015–2100",
        future["year"].notna().all()
        and future["year"].min() == 2015
        and future["year"].max() == 2100
        and len(future) == 86,
        f"Rows={len(future)}, range={future['year'].min()}–{future['year'].max()}"
    )
    check(
        f"{scenario} has unique years",
        not future["year"].duplicated().any()
    )
    check(
        f"{scenario} indicators have no missing values",
        not future[climate_cols].isna().any().any(),
        str(future[climate_cols].isna().sum().to_dict())
    )
    check(
        f"{scenario} label matches filename",
        set(future["scenario"].astype(str)) == {scenario},
        f"Labels: {future['scenario'].unique().tolist()}"
    )
    check(
        f"{scenario} model is ACCESS-CM2",
        set(future["model"].astype(str)) == {"ACCESS-CM2"},
        f"Models: {future['model'].unique().tolist()}"
    )
    check(
        f"{scenario} rainfall nonnegative",
        (future["rain_mm"].dropna() >= 0).all()
    )
    check(
        f"{scenario} indicators nonnegative",
        (future[["hot_days_30c", "heavy_rain_days_50mm"]].dropna() >= 0).all().all()
    )
    check(
        f"{scenario} hot-day counts <= 183",
        (future["hot_days_30c"].dropna() <= 183).all(),
        "June–November has at most 183 days"
    )
    check(
        f"{scenario} heavy-rain counts <= 183",
        (future["heavy_rain_days_50mm"].dropna() <= 183).all()
    )

    print(f"\n{scenario.upper()} climate summary:")
    print(future[climate_cols].describe().round(3).to_string())

# Compare scenario temperatures by period
if len(future_frames) == 2:
    print("\n[4] SCENARIO TEMPERATURE COMPARISON")
    for period, start, end in [
        ("Historical", 1987, 2014),
        ("2030s", 2030, 2039),
        ("2050s", 2050, 2059),
        ("2080s", 2080, 2089),
        ("2090s", 2090, 2099),
    ]:
        if period == "Historical":
            subset = hist
            print(
                period,
                "| mean temp:", round(subset["tmean_c"].mean(), 2),
                "| max annual temp:", round(subset["tmean_c"].max(), 2)
            )
            continue

        vals = {}
        for scenario, df in future_frames.items():
            sub = df[df["year"].between(start, end)]
            vals[scenario] = sub["tmean_c"].mean()

        print(
            period,
            "| SSP245:", round(vals["ssp245"], 2),
            "| SSP585:", round(vals["ssp585"], 2),
            "| Difference:", round(vals["ssp585"] - vals["ssp245"], 2), "°C"
        )

    s245 = future_frames["ssp245"].set_index("year")
    s585 = future_frames["ssp585"].set_index("year")
    temp_diff = s585["tmean_c"] - s245["tmean_c"]
    print(
        "\nYears where SSP585 is cooler than SSP245:",
        int((temp_diff < 0).sum()), "of", len(temp_diff)
    )
    print("Largest SSP585 annual temperature:", round(s585["tmean_c"].max(), 2), "°C")
    print("Year of maximum:", int(s585["tmean_c"].idxmax()))

    if s585["tmean_c"].max() > 36:
        warn(
            "High future seasonal temperature",
            "SSP585 exceeds 36°C. Verify Kelvin-to-Celsius conversion, "
            "seasonal averaging, source band units and geometry before interpretation."
        )

# ---------------------------------------------------------
# 5. Scenario yield projections and decadal summaries
# ---------------------------------------------------------
print("\n[5] YIELD PROJECTIONS")

annual = load_csv(ANNUAL_FILE, "Annual yield projection CSV readable")
decadal = load_csv(DECADAL_FILE, "Decadal summary CSV readable")

if annual is not None:
    required = {
        "year", "scenario", "trend_only_yield_kg_ha",
        "climate_model_yield_kg_ha", "rain_mm", "tmean_c",
        "hot_days_30c", "heavy_rain_days_50mm"
    }
    check(
        "Annual projection columns present",
        required.issubset(annual.columns),
        f"Missing: {sorted(required - set(annual.columns))}"
    )

    if required.issubset(annual.columns):
        print("Annual projection rows:", len(annual))
        print("Projection years:", annual["year"].min(), "-", annual["year"].max())
        print("Projection scenarios:", annual["scenario"].unique().tolist())

        for scenario in ["ssp245", "ssp585"]:
            sub = annual[annual["scenario"] == scenario]
            check(
                f"{scenario} has 86 annual projections",
                len(sub) == 86 and sub["year"].nunique() == 86,
                f"Rows={len(sub)}, unique years={sub['year'].nunique()}"
            )

        # Trend-only predictions should match across scenarios.
        wide = annual.pivot(
            index="year", columns="scenario",
            values="trend_only_yield_kg_ha"
        )
        if {"ssp245", "ssp585"}.issubset(wide.columns):
            maxdiff = (wide["ssp245"] - wide["ssp585"]).abs().max()
            check(
                "Trend-only baseline identical across scenarios",
                maxdiff < 1e-6,
                f"Maximum difference: {maxdiff}"
            )

        for col in ["trend_only_yield_kg_ha", "climate_model_yield_kg_ha"]:
            if col in annual:
                print(f"{col}: min={annual[col].min():.2f}, max={annual[col].max():.2f}")
                if (annual[col] < 0).any():
                    warn("Negative yield predictions", col)

        if "climate_prediction_below_zero" in annual:
            print("Flagged negative climate predictions:",
                  int(annual["climate_prediction_below_zero"].sum()))

if decadal is not None:
    print("\nDecadal summary:")
    print(decadal.to_string(index=False))

    expected_periods = {"2030s", "2050s", "2080s"}
    for scenario in ["ssp245", "ssp585"]:
        sub = decadal[decadal["scenario"] == scenario]
        check(
            f"{scenario} has all 3 decadal summaries",
            set(sub["period"]) == expected_periods,
            f"Periods: {sub['period'].tolist()}"
        )

# ---------------------------------------------------------
# 6. Baseline validation metrics
# ---------------------------------------------------------
print("\n[6] MODEL VALIDATION")

metrics = None
if METRICS_FILE.exists():
    try:
        metrics = json.loads(METRICS_FILE.read_text())
        for name, item in metrics.items():
            print(
                name,
                "| MAE:", round(item["mean_mae_kg_ha"], 2),
                "| RMSE:", round(item["mean_rmse_kg_ha"], 2)
            )
        if "trend_only" in metrics and "climate_plus_trend" in metrics:
            trend_mae = metrics["trend_only"]["mean_mae_kg_ha"]
            climate_mae = metrics["climate_plus_trend"]["mean_mae_kg_ha"]
            if climate_mae > trend_mae:
                warn(
                    "Climate model underperforms trend baseline",
                    f"Climate MAE {climate_mae:.2f} > trend MAE {trend_mae:.2f}; "
                    "do not claim climate model improves predictive accuracy."
                )
    except Exception as e:
        check("Model metrics JSON readable", False, str(e))
else:
    warn("Model metrics missing", f"Could not find {METRICS_FILE}")

# ---------------------------------------------------------
# 7. Figures and Earth Engine script inspection
# ---------------------------------------------------------
print("\n[7] FIGURES AND EXTRACTION SCRIPT")

expected_figures = [
    "future_temperature_scenarios.png",
    "conditional_yield_scenarios.png",
    "decadal_yield_comparison.png",
]
for name in expected_figures:
    check(
        f"Figure exists: {name}",
        (FIG_DIR / name).exists(),
        str(FIG_DIR / name)
    )

if EE_SCRIPT.exists():
    code = EE_SCRIPT.read_text(errors="replace")
    print("Earth Engine extraction script:", EE_SCRIPT)
    for label, pattern in [
        ("Kelvin-to-Celsius conversion present", r"subtract\(273\.15\)"),
        ("Precipitation conversion present", r"multiply\(86400\)"),
        ("Season starts June 1", r"fromYMD\(year,\s*6,\s*1\)"),
        ("Season ends December 1", r"fromYMD\(year,\s*12,\s*1\)"),
        ("Uttar Pradesh 2025 boundary fields present", r"GAUL0_NAME"),
    ]:
        check(label, re.search(pattern, code) is not None, "Inspect extraction script if failed")
else:
    warn("Earth Engine script not found", str(EE_SCRIPT))

# ---------------------------------------------------------
# 8. Final summary
# ---------------------------------------------------------
print("\n" + "=" * 76)
print("AUDIT SUMMARY")
print("=" * 76)

for status, label, detail in checks:
    print(f"[{status}] {label}" + (f" — {detail}" if detail else ""))

print("\nWARNINGS (review; not automatically fatal):")
if warnings:
    for item in warnings:
        print("[REVIEW]", item)
else:
    print("None.")

print("\nFAILED CHECKS:")
if issues:
    for item in issues:
        print("[FAIL]", item)
else:
    print("None.")

print("\nOverall:")
if issues:
    print("NOT READY: fix failed checks before final documentation.")
elif warnings:
    print("DATA CHECKS PASSED WITH REVIEW ITEMS: investigate warnings before final claims.")
else:
    print("All automated checks passed. Scientific interpretation still requires judgment.")
