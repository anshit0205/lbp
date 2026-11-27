from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
YIELD_FILE = ROOT / "data/raw/crop_yield/rice_yield_uttar_pradesh.csv"
CLIMATE_FILE = ROOT / "data/raw/climate/historical_climate_access_cm2.csv"
REPORT_FILE = ROOT / "outputs/tables/data_validation_report.json"

y = pd.read_csv(YIELD_FILE)
c = pd.read_csv(CLIMATE_FILE)

required_y = {"State", "Year", "Area (Ha)", "Production (Tonnes)", "Yield (Kg/ha)"}
required_c = {"year", "rain_mm", "tmean_c", "hot_days_30c",
              "heavy_rain_days_50mm", "model", "scenario"}
assert required_y.issubset(y.columns), f"Missing yield columns: {required_y - set(y.columns)}"
assert required_c.issubset(c.columns), f"Missing climate columns: {required_c - set(c.columns)}"

y["Year"] = pd.to_numeric(y["Year"], errors="raise").astype(int)
c["year"] = pd.to_numeric(c["year"], errors="raise").astype(int)

for name, df, year_col in [("yield", y, "Year"), ("climate", c, "year")]:
    if df[year_col].duplicated().any():
        raise ValueError(f"Duplicate years in {name} dataset")
    print(f"{name}: {len(df)} rows; {df[year_col].min()}–{df[year_col].max()}")

missing_climate = c[["rain_mm", "tmean_c", "hot_days_30c", "heavy_rain_days_50mm"]].isna().sum().to_dict()
if any(missing_climate.values()):
    raise ValueError(f"Missing climate values: {missing_climate}")

merged = y.merge(c[["year", "rain_mm", "tmean_c", "hot_days_30c",
                    "heavy_rain_days_50mm"]], left_on="Year", right_on="year",
                 how="inner", validate="one_to_one")
report = {
    "yield_rows": int(len(y)), "climate_rows": int(len(c)),
    "merged_rows": int(len(merged)),
    "yield_year_range": [int(y["Year"].min()), int(y["Year"].max())],
    "climate_year_range": [int(c["year"].min()), int(c["year"].max())],
    "merged_year_range": [int(merged["Year"].min()), int(merged["Year"].max())],
    "missing_climate_values": {k: int(v) for k, v in missing_climate.items()},
    "yield_duplicate_years": int(y["Year"].duplicated().sum()),
    "climate_duplicate_years": int(c["year"].duplicated().sum())
}
REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
REPORT_FILE.write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
