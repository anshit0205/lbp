"""Project exploratory UP rice-yield scenarios using median climate across five CMIP6 models.

Important: this is a conditional scenario exercise, not a validated forecast. Historical
climate/yield overlap is only 28 years and the climate-plus-trend model underperformed
trend-only expanding-window validation. Ensemble p10/p90 are marginal model-spread summaries,
not confidence intervals; this script uses median climate inputs for the central pathway.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error

ROOT = Path(__file__).resolve().parents[1]
HIST = ROOT / "data/processed/historical_merged.csv"
CLIMATE = ROOT / "outputs/tables/multimodel_climate/multimodel_climate_ensemble_annual.csv"
OUT = ROOT / "outputs/tables/multimodel_yield"
FIG = ROOT / "outputs/figures/multimodel_yield"
OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

climate_cols = ["rain_mm", "tmean_c", "hot_days_30c", "heavy_rain_days_50mm"]
hist = pd.read_csv(HIST).sort_values("Year").reset_index(drop=True)
ens = pd.read_csv(CLIMATE).sort_values(["scenario", "year"]).reset_index(drop=True)

required_hist = {"Year", "Yield (Kg/ha)", *climate_cols}
required_ens = {"scenario", "year", "n_models", *[f"{c}_median" for c in climate_cols]}
if missing := required_hist - set(hist.columns):
    raise ValueError(f"Historical file missing columns: {sorted(missing)}")
if missing := required_ens - set(ens.columns):
    raise ValueError(f"Ensemble file missing columns: {sorted(missing)}")
if ens.duplicated(["scenario", "year"]).any():
    raise ValueError("Duplicate scenario/year rows in ensemble summary")
if set(ens.scenario) != {"ssp245", "ssp585"}:
    raise ValueError(f"Unexpected scenarios: {sorted(ens.scenario.unique())}")
if (ens.n_models != 5).any():
    raise ValueError("Expected five climate models for every scenario-year")
if ens[ [f"{c}_median" for c in climate_cols] ].isna().any().any():
    raise ValueError("Missing climate ensemble median values")

hist["Year"] = pd.to_numeric(hist["Year"], errors="raise").astype(int)
hist["time_index"] = hist["Year"] - int(hist["Year"].min())
ens["year"] = pd.to_numeric(ens["year"], errors="raise").astype(int)
for col in climate_cols:
    ens[col] = pd.to_numeric(ens[f"{col}_median"], errors="raise")
ens["time_index"] = ens["year"] - int(hist["Year"].min())

# Re-run expanding-window validation consistently against the current historical overlap.
models = {
    "trend_only": (["time_index"], make_pipeline(StandardScaler(), Ridge(alpha=1.0))),
    "climate_plus_trend": (["time_index"] + climate_cols,
                            make_pipeline(StandardScaler(), Ridge(alpha=10.0))),
}
cv = TimeSeriesSplit(n_splits=4, test_size=3)
metrics = {}
for name, (features, estimator) in models.items():
    fold_rows=[]
    for tr, te in cv.split(hist):
        estimator.fit(hist.iloc[tr][features], hist.iloc[tr]["Yield (Kg/ha)"])
        pred=estimator.predict(hist.iloc[te][features])
        fold_rows.append({
            "train_start_year": int(hist.iloc[tr].Year.min()),
            "train_end_year": int(hist.iloc[tr].Year.max()),
            "test_start_year": int(hist.iloc[te].Year.min()),
            "test_end_year": int(hist.iloc[te].Year.max()),
            "mae_kg_ha": float(mean_absolute_error(hist.iloc[te]["Yield (Kg/ha)"], pred)),
            "rmse_kg_ha": float(np.sqrt(mean_squared_error(hist.iloc[te]["Yield (Kg/ha)"], pred))),
        })
    metrics[name]={"features":features,"folds":fold_rows,
                   "mean_mae_kg_ha":float(np.mean([x["mae_kg_ha"] for x in fold_rows])),
                   "mean_rmse_kg_ha":float(np.mean([x["rmse_kg_ha"] for x in fold_rows]))}

# Fit full-overlap models for conditional scenario pathways.
trend = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
climate = make_pipeline(StandardScaler(), Ridge(alpha=10.0))
trend.fit(hist[["time_index"]], hist["Yield (Kg/ha)"])
climate.fit(hist[["time_index"] + climate_cols], hist["Yield (Kg/ha)"])
ens["trend_only_yield_kg_ha"] = trend.predict(ens[["time_index"]])
ens["climate_plus_trend_yield_kg_ha"] = climate.predict(ens[["time_index"] + climate_cols])
ens["climate_prediction_below_zero"] = ens["climate_plus_trend_yield_kg_ha"] < 0
ens["climate_model"] = "Five-model CMIP6 median climate inputs"
ens["yield_interpretation"] = "Exploratory conditional scenario; not a validated forecast"

keep = ["scenario","year","n_models",*climate_cols,
        "tmean_c_p10","tmean_c_p90","rain_mm_p10","rain_mm_p90",
        "hot_days_30c_p10","hot_days_30c_p90",
        "heavy_rain_days_50mm_p10","heavy_rain_days_50mm_p90",
        "trend_only_yield_kg_ha","climate_plus_trend_yield_kg_ha",
        "climate_prediction_below_zero","climate_model","yield_interpretation"]
annual=ens[keep].copy()
annual.to_csv(OUT/"annual_multimodel_yield_scenarios.csv",index=False)

periods={"2030s":(2030,2039),"2050s":(2050,2059),"2080s":(2080,2089),"2090s":(2090,2099),"2100":(2100,2100)}
rows=[]
for scenario,g in annual.groupby("scenario"):
    for period,(start,end) in periods.items():
        sub=g[g.year.between(start,end)]
        if len(sub) != end-start+1:
            raise ValueError(f"{scenario} {period}: expected {end-start+1} years, found {len(sub)}")
        row={"scenario":scenario,"period":period,"start_year":start,"end_year":end,"n_years":len(sub)}
        for col in [*climate_cols,"trend_only_yield_kg_ha","climate_plus_trend_yield_kg_ha"]:
            row[f"mean_{col}"]=float(sub[col].mean())
        row["mean_tmean_model_spread_p10"] = float(sub["tmean_c_p10"].mean())
        row["mean_tmean_model_spread_p90"] = float(sub["tmean_c_p90"].mean())
        row["negative_climate_predictions"] = int(sub["climate_prediction_below_zero"].sum())
        rows.append(row)
summary=pd.DataFrame(rows)
summary.to_csv(OUT/"decadal_multimodel_yield_summary.csv",index=False)
(OUT/"historical_validation_metrics.json").write_text(json.dumps(metrics,indent=2))

# Figures
for scenario, g in annual.groupby("scenario"):
    plt.plot(g.year,g.tmean_c,label=f"{scenario.upper()} ensemble median")
    plt.fill_between(g.year,g.tmean_c_p10,g.tmean_c_p90,alpha=0.18)
plt.xlabel("Year"); plt.ylabel("June-November mean temperature (°C)")
plt.title("UP seasonal temperature: five-model CMIP6 ensemble")
plt.legend(); plt.tight_layout(); plt.savefig(FIG/"multimodel_temperature_ensemble.png",dpi=180); plt.close()

for scenario,g in annual.groupby("scenario"):
    plt.plot(g.year,g.trend_only_yield_kg_ha,linestyle="--",label=f"{scenario.upper()} trend-only")
    plt.plot(g.year,g.climate_plus_trend_yield_kg_ha,label=f"{scenario.upper()} climate-informed")
plt.xlabel("Year"); plt.ylabel("Conditional rice yield (kg/ha)")
plt.title("Exploratory UP rice-yield scenarios (not validated forecasts)")
plt.legend(ncol=2); plt.tight_layout(); plt.savefig(FIG/"multimodel_conditional_yield_scenarios.png",dpi=180); plt.close()

report={
 "historical_rows":int(len(hist)),"historical_year_min":int(hist.Year.min()),"historical_year_max":int(hist.Year.max()),
 "climate_ensemble_rows":int(len(ens)),"climate_models_per_scenario_year":5,
 "scenarios":sorted(ens.scenario.unique().tolist()),
 "projection_year_min":int(ens.year.min()),"projection_year_max":int(ens.year.max()),
 "duplicate_scenario_year_rows":int(ens.duplicated(["scenario","year"]).sum()),
 "missing_climate_median_values":int(ens[climate_cols].isna().sum().sum()),
 "negative_climate_yield_predictions":int(annual.climate_prediction_below_zero.sum()),
 "validation_metrics":metrics,
 "limitations":[
  "Only 28 annual observations overlap between historical yield and climate data.",
  "The climate-informed model underperformed trend-only validation in earlier runs; metrics are recomputed here.",
  "Future yields are conditional statistical scenarios, not reliable point forecasts or causal estimates.",
  "Climate p10/p90 are marginal spreads across five selected models, not formal confidence intervals.",
  "The central yield pathway uses marginal ensemble medians for climate variables; those medians need not correspond to one physically realized model member.",
  "Fertilizer series is aggregate agriculture-wide and is not used as a causal rice-yield predictor.",
  "India cereal-yield IAM scenarios are contextual productivity benchmarks, not rice-specific projections."
 ]
}
(OUT/"multimodel_yield_validation_report.json").write_text(json.dumps(report,indent=2))
print("Multi-model yield scenario integration complete.")
print("Annual rows:",len(annual),"| scenarios:",annual.scenario.nunique(),"| years:",annual.year.min(),"-",annual.year.max())
print("Validation MAE:",{k:round(v['mean_mae_kg_ha'],2) for k,v in metrics.items()})
print("Outputs:",OUT)
print("Figures:",FIG)
print("Reminder: exploratory conditional scenarios, not validated forecasts.")
