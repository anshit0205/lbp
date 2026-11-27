"""Validate multi-model climate exports and build annual ensemble summaries.

Expected inputs in data/projections/multimodel/:
UP_<MODEL>_<ssp245|ssp585>_2015_2100.csv for each of five models and two SSPs.
Outputs are written to outputs/tables/multimodel_climate/.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT_DIR = ROOT / "data" / "projections" / "multimodel"
OUTPUT_DIR = ROOT / "outputs" / "tables" / "multimodel_climate"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MODELS = ["ACCESS-CM2", "ACCESS-ESM1-5", "MPI-ESM1-2-LR", "MRI-ESM2-0", "NorESM2-MM"]
SCENARIOS = ["ssp245", "ssp585"]
INDICATORS = ["rain_mm", "tmean_c", "hot_days_30c", "heavy_rain_days_50mm"]
EXPECTED_YEARS = set(range(2015, 2101))

frames = []
issues = []
for model in MODELS:
    for scenario in SCENARIOS:
        path = INPUT_DIR / f"UP_{model}_{scenario}_2015_2100.csv"
        if not path.exists():
            issues.append(f"Missing file: {path.name}")
            continue
        df = pd.read_csv(path)
        df.columns = [c.strip() for c in df.columns]
        required = {"year", "model", "scenario", *INDICATORS}
        missing = required - set(df.columns)
        if missing:
            issues.append(f"{path.name}: missing columns {sorted(missing)}")
            continue
        df["year"] = pd.to_numeric(df["year"], errors="coerce")
        for col in INDICATORS:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        if df["year"].duplicated().any():
            issues.append(f"{path.name}: duplicate year values")
        years = set(df["year"].dropna().astype(int))
        if years != EXPECTED_YEARS:
            issues.append(
                f"{path.name}: year coverage differs from 2015-2100; "
                f"missing={sorted(EXPECTED_YEARS-years)[:10]}, "
                f"extra={sorted(years-EXPECTED_YEARS)[:10]}"
            )
        if df[INDICATORS].isna().any().any():
            issues.append(f"{path.name}: missing/non-numeric indicator values")
        if not (df["model"].astype(str) == model).all():
            issues.append(f"{path.name}: model labels do not match expected {model}")
        if not (df["scenario"].astype(str) == scenario).all():
            issues.append(f"{path.name}: scenario labels do not match expected {scenario}")
        if (df[["rain_mm", "hot_days_30c", "heavy_rain_days_50mm"]] < 0).any().any():
            issues.append(f"{path.name}: negative precipitation/count value")
        if ((df["hot_days_30c"] > 183) | (df["heavy_rain_days_50mm"] > 183)).any():
            issues.append(f"{path.name}: seasonal count exceeds 183 days")
        frames.append(df[["year", "model", "scenario", *INDICATORS]])

if issues:
    print("VALIDATION ISSUES — fix these before using the ensemble:")
    for issue in issues:
        print("-", issue)
    raise SystemExit("Ensemble not built because input validation found issues.")

long = pd.concat(frames, ignore_index=True).sort_values(["scenario", "model", "year"])
if len(long) != len(MODELS) * len(SCENARIOS) * 86:
    raise SystemExit(f"Unexpected total row count: {len(long)}")
long.to_csv(OUTPUT_DIR / "multimodel_climate_long.csv", index=False)

# Quantiles across model members are descriptive model-spread summaries,
# not formal probabilistic confidence intervals.
summary_rows = []
for (scenario, year), group in long.groupby(["scenario", "year"]):
    row = {"scenario": scenario, "year": int(year), "n_models": group["model"].nunique()}
    for indicator in INDICATORS:
        row[f"{indicator}_median"] = group[indicator].median()
        row[f"{indicator}_p10"] = group[indicator].quantile(0.10)
        row[f"{indicator}_p90"] = group[indicator].quantile(0.90)
        row[f"{indicator}_min"] = group[indicator].min()
        row[f"{indicator}_max"] = group[indicator].max()
    summary_rows.append(row)
summary = pd.DataFrame(summary_rows).sort_values(["scenario", "year"])
summary.to_csv(OUTPUT_DIR / "multimodel_climate_ensemble_annual.csv", index=False)

# Selected decadal summaries use the ensemble annual median indicator values.
summary["period"] = (summary["year"] // 10 * 10).astype(str) + "s"
summary["period"] = summary["year"].map(
    lambda y: "2030s" if 2030 <= y <= 2039 else
              "2040s" if 2040 <= y <= 2049 else
              "2050s" if 2050 <= y <= 2059 else
              "2060s" if 2060 <= y <= 2069 else
              "2070s" if 2070 <= y <= 2079 else
              "2080s" if 2080 <= y <= 2089 else
              "2090s" if 2090 <= y <= 2099 else "2100"
)
periods = summary[summary["period"].isin(["2030s", "2050s", "2080s", "2090s", "2100"])].groupby(
    ["scenario", "period"], as_index=False
).agg(
    start_year=("year", "min"), end_year=("year", "max"),
    **{f"{col}_median_of_annual_medians": (f"{col}_median", "mean") for col in INDICATORS},
    **{f"{col}_p10_lowest": (f"{col}_p10", "mean") for col in INDICATORS},
    **{f"{col}_p90_highest": (f"{col}_p90", "mean") for col in INDICATORS},
)
periods.to_csv(OUTPUT_DIR / "multimodel_climate_decadal_summary.csv", index=False)

print("Validation passed.")
print(f"Models: {len(MODELS)} | Scenarios: {len(SCENARIOS)} | Rows: {len(long)}")
print("Outputs:")
print(OUTPUT_DIR / "multimodel_climate_long.csv")
print(OUTPUT_DIR / "multimodel_climate_ensemble_annual.csv")
print(OUTPUT_DIR / "multimodel_climate_decadal_summary.csv")
print("Note: ensemble p10/p90 are model-spread summaries, not formal confidence intervals.")
