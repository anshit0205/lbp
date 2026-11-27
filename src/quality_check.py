
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

historical = pd.read_csv(
    ROOT / "data/raw/climate/historical_climate_access_cm2.csv"
)

future_files = list((ROOT / "data/projections").glob("*.csv"))

climate_vars = [
    "rain_mm", "tmean_c",
    "hot_days_30c", "heavy_rain_days_50mm"
]

print("HISTORICAL CLIMATE SUMMARY (1987–2014)")
print(historical[climate_vars].describe().round(2))

for file in future_files:
    future = pd.read_csv(file)
    scenario = str(future["scenario"].iloc[0])

    print(f"\n{scenario.upper()} — TEMPERATURE CHECK")
    print(
        future.loc[
            future["tmean_c"].idxmax(),
            ["year", "tmean_c", "rain_mm",
             "hot_days_30c", "heavy_rain_days_50mm"]
        ]
    )

    for period, start, end in [
        ("2030s", 2030, 2039),
        ("2050s", 2050, 2059),
        ("2080s", 2080, 2089),
        ("2090s", 2090, 2099),
    ]:
        subset = future[future["year"].between(start, end)]
        print(
            period,
            "| Mean temperature:",
            round(subset["tmean_c"].mean(), 2),
            "°C | Mean rainfall:",
            round(subset["rain_mm"].mean(), 1),
            "mm"
        )
