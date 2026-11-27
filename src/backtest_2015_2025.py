"""Out-of-sample backtest of the fitted yield models against observed 2015-2025 yields.

Why this exists: the original pipeline trains on 1987-2014 (the climate-overlap years) but the
rice-yield file runs to 2025. Observed 2015-2025 yields are therefore a genuine hold-out that was
never used. Models are fitted exactly as in project_multimodel_scenarios.py (no refitting, no data
changes) and evaluated on 2015-2025 using the five-model SSP2-4.5 / SSP5-8.5 median climate as inputs
(2015-2025 is the scenario period of CMIP6, so these are modelled, not observed, weather inputs).
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge

ROOT = Path(__file__).resolve().parents[1]
HIST = ROOT / "data/processed/historical_merged.csv"
YIELD = ROOT / "data/raw/crop_yield/rice_yield_uttar_pradesh.csv"
ENS = ROOT / "outputs/tables/multimodel_climate/multimodel_climate_ensemble_annual.csv"
OUT = ROOT / "outputs/tables/backtest"; FIG = ROOT / "outputs/figures/backtest"
OUT.mkdir(parents=True, exist_ok=True); FIG.mkdir(parents=True, exist_ok=True)

CC = ["rain_mm", "tmean_c", "hot_days_30c", "heavy_rain_days_50mm"]
T = "Yield (Kg/ha)"
hist = pd.read_csv(HIST).sort_values("Year").reset_index(drop=True)
obs_all = pd.read_csv(YIELD).sort_values("Year").reset_index(drop=True)
ens = pd.read_csv(ENS)
base_year = int(hist.Year.min())
hist["t"] = hist.Year - base_year

trend = make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(hist[["t"]], hist[T])
clim = make_pipeline(StandardScaler(), Ridge(alpha=10.0)).fit(hist[["t"] + CC], hist[T])

test = obs_all[obs_all.Year.between(2015, 2025)][["Year", T]].rename(columns={T: "observed_kg_ha"}).copy()
test["t"] = test.Year - base_year
test["trend_only_kg_ha"] = trend.predict(test[["t"]])
for scen in ["ssp245", "ssp585"]:
    e = ens[(ens.scenario == scen) & ens.year.between(2015, 2025)].set_index("year")
    X = test.set_index("Year")[["t"]].join(e[[f"{c}_median" for c in CC]].rename(columns=lambda c: c.replace("_median", "")))
    test[f"climate_informed_{scen}_kg_ha"] = clim.predict(X[["t"] + CC]).astype(float)
test["naive_last_obs_2014_kg_ha"] = float(hist[T].iloc[-1])
test["naive_mean_2012_2014_kg_ha"] = float(hist[T].tail(3).mean())
test.drop(columns="t").to_csv(OUT / "backtest_2015_2025_annual.csv", index=False)

def metrics(pred):
    e = test.observed_kg_ha - pred
    return {"mae_kg_ha": float(e.abs().mean()), "rmse_kg_ha": float(np.sqrt((e**2).mean())),
            "mean_error_obs_minus_pred_kg_ha": float(e.mean()),
            "mape_pct": float((e.abs() / test.observed_kg_ha).mean() * 100)}
cols = [c for c in test.columns if c.endswith("_kg_ha") and c != "observed_kg_ha"]
report = {"holdout_years": [2015, 2025], "n_years": int(len(test)),
          "metrics": {c: metrics(test[c]) for c in cols},
          "full_sample_trend_slope_kg_ha_per_year_1987_2025": float(np.polyfit(obs_all.Year, obs_all[T], 1)[0]),
          "overlap_trend_slope_kg_ha_per_year_1987_2014": float(np.polyfit(hist.Year, hist[T], 1)[0]),
          "note": ("Fitted models are NOT refitted. Both under-predict observed 2015-2025 yields (positive "
                   "obs-minus-pred error), and the climate-informed model is worse than trend-only again. "
                   "Climate inputs for 2015-2025 are CMIP6 scenario medians, not observed weather.")}
(OUT / "backtest_2015_2025_metrics.json").write_text(json.dumps(report, indent=2))

fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(obs_all.Year, obs_all[T], "k-o", ms=3, label="Observed (ICAR-IIRR)")
ax.axvspan(2015, 2025, color="0.9", label="Hold-out 2015-2025")
ax.plot(test.Year, test.trend_only_kg_ha, "--", label="Trend-only (fit 1987-2014)")
ax.plot(test.Year, test.climate_informed_ssp245_kg_ha, label="Climate-informed, SSP2-4.5 median")
ax.plot(test.Year, test.climate_informed_ssp585_kg_ha, label="Climate-informed, SSP5-8.5 median")
ax.set_xlabel("Year"); ax.set_ylabel("Rice yield (kg/ha)")
ax.set_title("Hold-out backtest: both fitted models under-predict 2015-2025")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(FIG / "backtest_2015_2025.png", dpi=180); plt.close(fig)
print(json.dumps(report["metrics"], indent=1))
