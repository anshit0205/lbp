from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
YIELD_FILE = ROOT / "data/raw/crop_yield/rice_yield_uttar_pradesh.csv"
CLIMATE_FILE = ROOT / "data/raw/climate/historical_climate_access_cm2.csv"
OUTPUT_FILE = ROOT / "data/processed/historical_merged.csv"

yield_df = pd.read_csv(YIELD_FILE)
climate_df = pd.read_csv(CLIMATE_FILE)

yield_df["Year"] = pd.to_numeric(yield_df["Year"], errors="raise").astype(int)
climate_df["year"] = pd.to_numeric(climate_df["year"], errors="raise").astype(int)

climate_cols = [
    "year", "rain_mm", "tmean_c", "hot_days_30c",
    "heavy_rain_days_50mm", "model", "scenario"
]
merged = yield_df.merge(
    climate_df[climate_cols],
    left_on="Year", right_on="year", how="inner", validate="one_to_one"
).sort_values("Year")

merged["calculated_yield_kg_ha"] = (
    merged["Production (Tonnes)"] * 1000 / merged["Area (Ha)"]
)
merged["yield_consistency_error_kg_ha"] = (
    merged["Yield (Kg/ha)"] - merged["calculated_yield_kg_ha"]
)

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
merged.to_csv(OUTPUT_FILE, index=False)
print(f"Saved {len(merged)} rows to {OUTPUT_FILE}")
print(f"Years: {merged['Year'].min()}–{merged['Year'].max()}")
print(merged.head())
