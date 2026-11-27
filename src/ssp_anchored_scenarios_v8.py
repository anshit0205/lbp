"""SSP-specific rice-yield scenarios anchored to OBSERVED 2023-2025 UP yield (v8).

Design (addresses double counting in extended_agriculture_scenarios.py):
  * Level: mean observed UP rice yield 2023-2025 (ICAR-IIRR file, unchanged).
  * Technology / management growth: relative change in India cereal yield from IAM runs already in the
    project (WITCH 6.0 Medium-SSP2 for SSP2-4.5; WITCH 6.0 High-SSP5 for SSP5-8.5), interpolated
    log-linearly between 5-year points and rebased to 2024. Damped by a transfer exponent eta
    (0.50 / 0.75 / 1.00), because India cereal yield is a PROXY for UP rice and eta cannot be
    estimated (no India historical rice series in the project). eta is a sensitivity range, not a fit.
  * Fertilizer: NOT added to the headline. IAM yield pathways already embed input intensification, so
    multiplying again would double count. A separate bounded sensitivity column is provided.
  * Climate: the existing five-model climate-informed model minus trend-only gives a climate-attributable
    ratio, rebased to its 2015-2025 mean. It is reported as a separate, UNVALIDATED column (the model
    failed both expanding-window and 2015-2025 hold-out tests) and is not in the headline.
Everything is a conditional scenario, not a forecast.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
UPY = ROOT / "data/raw/crop_yield/rice_yield_uttar_pradesh.csv"
SSP = ROOT / "data/external/ssp/india_ssp_cereal_yield_long.csv"
MM = ROOT / "outputs/tables/multimodel_yield/annual_multimodel_yield_scenarios.csv"
OLD = ROOT / "outputs/tables/annual_extended_agriculture_scenarios.csv"
OUT = ROOT / "outputs/tables/ssp_anchored_v8"; FIG = ROOT / "outputs/figures/ssp_anchored_v8"
OUT.mkdir(parents=True, exist_ok=True); FIG.mkdir(parents=True, exist_ok=True)

PAIR = {"ssp245": ("WITCH 6.0", "Medium - SSP2"), "ssp585": ("WITCH 6.0", "High - SSP5")}
ETAS = [0.50, 0.75, 1.00]
BASE_YEARS = (2023, 2025); IAM_REBASE = 2024
# Analyst assumptions carried over from extended_agriculture_scenarios.py (not estimated here):
FERT_CAP = {"ssp245": 0.05, "ssp585": 0.10}; FERT_GROWTH = {"ssp245": 0.001, "ssp585": 0.003}
FERT_ELAST = 0.10; FERT_END = 2050; FERT_BASE = 2025

up = pd.read_csv(UPY)
base_level = float(up[up.Year.between(*BASE_YEARS)]["Yield (Kg/ha)"].mean())
ssp = pd.read_csv(SSP); mm = pd.read_csv(MM)
if (ssp.value <= 0).any(): raise ValueError("Non-positive IAM values")

def iam_index(model, scen):
    g = ssp[(ssp.model == model) & (ssp.scenario == scen)].sort_values("year")
    yrs = np.arange(2020, 2101)
    logv = np.interp(yrs, g.year, np.log(g.value))      # 5-year points; disclosed interpolation
    s = pd.Series(np.exp(logv), index=yrs)
    return s / s.loc[IAM_REBASE]

# Climate-attributable ratio from existing (unvalidated) model, rebased to its 2015-2025 mean
mm["clim_ratio_raw"] = mm.climate_plus_trend_yield_kg_ha / mm.trend_only_yield_kg_ha
rows = []
for scen, (model, name) in PAIR.items():
    idx = iam_index(model, name)
    g = mm[mm.scenario == scen].sort_values("year").set_index("year")
    ref = g.loc[2015:2025, "clim_ratio_raw"].mean()
    for yr in range(2025, 2101):
        r = {"scenario": scen, "year": yr, "iam_model": model, "iam_scenario": name,
             "iam_relative_index_2024_1": float(idx.loc[yr]), "base_level_2023_2025_kg_ha": base_level}
        for eta in ETAS:
            r[f"tech_anchored_yield_eta{eta:.2f}_kg_ha"] = base_level * idx.loc[yr] ** eta
        clim_adj = g.loc[yr, "clim_ratio_raw"] / ref
        r["climate_ratio_unvalidated"] = float(clim_adj)
        r["tech_plus_climate_eta0.75_unvalidated_kg_ha"] = base_level * idx.loc[yr] ** 0.75 * clim_adj
        fy = max(min(yr, FERT_END) - FERT_BASE, 0)
        fidx = min((1 + FERT_GROWTH[scen]) ** fy, 1 + FERT_CAP[scen])
        r["fertilizer_sensitivity_factor_not_in_headline"] = fidx ** FERT_ELAST
        r["v7_trend_only_kg_ha"] = float(g.loc[yr, "trend_only_yield_kg_ha"])
        r["v7_climate_informed_kg_ha"] = float(g.loc[yr, "climate_plus_trend_yield_kg_ha"])
        rows.append(r)
ann = pd.DataFrame(rows)
ann["interpretation"] = "Conditional scenario anchored to observed 2023-2025 UP yield; IAM cereal proxy; not a forecast"
ann.to_csv(OUT / "annual_ssp_anchored_scenarios_v8.csv", index=False)

per = {"2030s": (2030, 2039), "2050s": (2050, 2059), "2080s": (2080, 2089)}
srows = []
for scen, g in ann.groupby("scenario"):
    for p, (a, b) in per.items():
        s = g[g.year.between(a, b)]
        srows.append({"scenario": scen, "period": p, **{c: float(s[c].mean()) for c in s.columns if c.endswith("_kg_ha") or c in
                      ("climate_ratio_unvalidated", "fertilizer_sensitivity_factor_not_in_headline", "iam_relative_index_2024_1")}})
dec = pd.DataFrame(srows); dec.to_csv(OUT / "decadal_ssp_anchored_scenarios_v8.csv", index=False)

# Consistency checks between approaches (2050 & 2085, SSP2 and SSP5)
chk = []
old = pd.read_csv(OLD) if OLD.exists() else None
for scen in PAIR:
    for yr in (2050, 2085, 2100):
        a = ann[(ann.scenario == scen) & (ann.year == yr)].iloc[0]
        d = {"scenario": scen, "year": yr, "observed_base_2023_2025": base_level,
             "iam_anchored_eta1.00": a["tech_anchored_yield_eta1.00_kg_ha"],
             "iam_anchored_eta0.50": a["tech_anchored_yield_eta0.50_kg_ha"],
             "v7_trend_only": a.v7_trend_only_kg_ha, "v7_climate_informed": a.v7_climate_informed_kg_ha}
        if old is not None:
            o = old[(old.scenario == scen) & (old.year == yr)]
            d["legacy_extended_multiplier_scenario"] = float(o.extended_yield_kg_ha.iloc[0]) if len(o) else np.nan
        chk.append(d)
pd.DataFrame(chk).to_csv(OUT / "approach_comparison_2050_2085_2100.csv", index=False)

audit = {"base_level_2023_2025_kg_ha": base_level, "iam_rebase_year": IAM_REBASE, "eta_range": ETAS,
         "pairing": {k: f"{v[0]} / {v[1]}" for k, v in PAIR.items()},
         "max_fertilizer_sensitivity_uplift_pct": float((ann.fertilizer_sensitivity_factor_not_in_headline.max() - 1) * 100),
         "warnings": ["India aggregate cereal yield (t DM/ha) is a proxy for UP rice; eta not estimable.",
                      "IAM pathways may already embed climate, technology, input and trade effects; no extra multipliers applied.",
                      "Climate ratio comes from a model that failed expanding-window and 2015-2025 hold-out tests.",
                      "REMIND-MAgPIE SSP3 series in the project has no matching RCP pairing here and is not used.",
                      "IAM data are 5-year points; annual values are log-linear interpolations."]}
(OUT / "ssp_anchored_v8_audit.json").write_text(json.dumps(audit, indent=2))

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(up.sort_values("Year").Year, up.sort_values("Year")["Yield (Kg/ha)"], "k-", lw=1.5, label="Observed 1987-2025")
col = {"ssp245": "tab:blue", "ssp585": "tab:red"}
for scen, g in ann.groupby("scenario"):
    ax.fill_between(g.year, g["tech_anchored_yield_eta0.50_kg_ha"], g["tech_anchored_yield_eta1.00_kg_ha"], color=col[scen], alpha=0.25,
                    label=f"{scen.upper()} IAM-anchored (eta 0.5-1.0)")
    ax.plot(g.year, g["v7_trend_only_kg_ha"], ":", color=col[scen], label=f"{scen.upper()} v7 trend-only (fit 1987-2014)")
ax.set_xlabel("Year"); ax.set_ylabel("Rice yield (kg/ha)")
ax.set_title("SSP-anchored UP rice-yield scenarios (conditional; not forecasts)")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(FIG / "ssp_anchored_yield_scenarios_v8.png", dpi=180); plt.close(fig)
print(pd.DataFrame(chk).round(0).to_string()); print(json.dumps(audit, indent=1))
print(dec[["scenario","period","tech_anchored_yield_eta0.50_kg_ha","tech_anchored_yield_eta1.00_kg_ha","climate_ratio_unvalidated"]].round(3))
