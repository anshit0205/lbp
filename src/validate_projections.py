
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "data" / "projections"

required = {
    "year", "rain_mm", "tmean_c",
    "hot_days_30c", "heavy_rain_days_50mm"
}

files = list(FOLDER.glob("*.csv"))

if not files:
    raise FileNotFoundError(f"No CSV files found in {FOLDER}")

for path in files:
    print(f"\n{'=' * 60}")
    print("FILE:", path.name)

    df = pd.read_csv(path)
    print("Shape:", df.shape)
    print("Columns:", df.columns.tolist())

    missing_cols = required - set(df.columns)
    if missing_cols:
        print("❌ Missing columns:", sorted(missing_cols))
        continue

    df["year"] = pd.to_numeric(df["year"], errors="coerce")

    climate_cols = [
        "rain_mm", "tmean_c",
        "hot_days_30c", "heavy_rain_days_50mm"
    ]
    for col in climate_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    print("Year range:", df["year"].min(), "-", df["year"].max())
    print("Duplicate years:", df["year"].duplicated().sum())
    print("Missing values:\n", df[["year"] + climate_cols].isna().sum())

    print("\nClimate summary:")
    print(df[climate_cols].describe().round(2))

    problems = []

    if df["year"].duplicated().any():
        problems.append("Duplicate years")
    if df[["year"] + climate_cols].isna().any().any():
        problems.append("Missing or non-numeric values")
    if not df["year"].between(2015, 2100).all():
        problems.append("Years outside 2015–2100")
    if (df["rain_mm"].dropna() < 0).any():
        problems.append("Negative seasonal rainfall")
    if (df["hot_days_30c"].dropna() < 0).any():
        problems.append("Negative hot-day count")
    if (df["heavy_rain_days_50mm"].dropna() < 0).any():
        problems.append("Negative heavy-rain-day count")

    if problems:
        print("\n❌ CHECK REQUIRED:", "; ".join(problems))
    else:
        print("\n✅ Basic checks passed. Review values and coverage above.")

    if "model" in df.columns:
        print("Models:", df["model"].unique())
    if "scenario" in df.columns:
        print("Scenarios:", df["scenario"].unique())
