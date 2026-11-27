from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge, LinearRegression
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed/historical_merged.csv"
OUT = ROOT / "outputs/tables/baseline_model_metrics.json"
df = pd.read_csv(DATA).sort_values("Year").reset_index(drop=True)

target = "Yield (Kg/ha)"
climate_cols = ["rain_mm", "tmean_c", "hot_days_30c", "heavy_rain_days_50mm"]
# Use a centered time index for numerical stability; same information as year.
df["time_index"] = df["Year"] - df["Year"].min()

if len(df) < 20:
    raise ValueError("Too few annual observations for this baseline comparison.")

models = {
    "trend_only": (["time_index"], make_pipeline(StandardScaler(), Ridge(alpha=1.0))),
    "climate_plus_trend": (
        ["time_index"] + climate_cols,
        make_pipeline(StandardScaler(), Ridge(alpha=10.0))
    ),
}

# Expanding-window validation: first 12 years as initial training window.
splitter = TimeSeriesSplit(n_splits=4, test_size=3)
results = {}
for name, (features, estimator) in models.items():
    fold_results = []
    for train_idx, test_idx in splitter.split(df):
        X_train = df.iloc[train_idx][features]
        X_test = df.iloc[test_idx][features]
        y_train = df.iloc[train_idx][target]
        y_test = df.iloc[test_idx][target]
        estimator.fit(X_train, y_train)
        pred = estimator.predict(X_test)
        fold_results.append({
            "train_years": [int(df.iloc[train_idx]["Year"].min()), int(df.iloc[train_idx]["Year"].max())],
            "test_years": [int(df.iloc[test_idx]["Year"].min()), int(df.iloc[test_idx]["Year"].max())],
            "mae_kg_ha": float(mean_absolute_error(y_test, pred)),
            "rmse_kg_ha": float(np.sqrt(mean_squared_error(y_test, pred))),
            "r2": float(r2_score(y_test, pred)) if len(y_test) > 1 else None
        })
    results[name] = {
        "features": features,
        "folds": fold_results,
        "mean_mae_kg_ha": float(np.mean([x["mae_kg_ha"] for x in fold_results])),
        "mean_rmse_kg_ha": float(np.mean([x["rmse_kg_ha"] for x in fold_results])),
        "note": "Small-sample time-series baseline; not causal; fold metrics are uncertain."
    }

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(results, indent=2))
print(json.dumps(results, indent=2))
