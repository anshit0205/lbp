"""Build a national-SSP-anchored Uttar Pradesh rice-yield benchmark.

This script intentionally refuses to fabricate SSP values. It requires a curated
national pathway file and an India historical rice-yield series. Output is a
separate benchmark and is NOT merged multiplicatively with the existing climate
model, because that could double-count productivity or climate effects.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
UP_FILE = ROOT / "data/raw/crop_yield/rice_yield_uttar_pradesh.csv"
INDIA_HIST_FILE = ROOT / "data/external/historical_national/india_historical_rice_yield.csv"
SSP_FILE = ROOT / "data/external/ssp/india_ssp_rice_pathways.csv"
OUT = ROOT / "outputs/tables/ssp_anchored"
OUT.mkdir(parents=True, exist_ok=True)

def fail(message):
    raise SystemExit("INPUT REQUIRED: " + message)

for p in [UP_FILE, INDIA_HIST_FILE, SSP_FILE]:
    if not p.exists():
        fail(f"Missing {p.relative_to(ROOT)}. See docs/SSP_DATA_WORKFLOW.md; no values were generated.")

up = pd.read_csv(UP_FILE)
# Source project files have column labels as reported in the cleaned raw data.
year_col = next((c for c in up.columns if c.strip().lower() == "year"), None)
yield_col = next((c for c in up.columns if "yield" in c.strip().lower()), None)
if not year_col or not yield_col:
    fail(f"Cannot identify year/yield columns in {UP_FILE.name}: {list(up.columns)}")
up = up[[year_col, yield_col]].rename(columns={year_col:"year", yield_col:"up_yield_kg_ha"})
up["year"] = pd.to_numeric(up["year"], errors="coerce")
up["up_yield_kg_ha"] = pd.to_numeric(up["up_yield_kg_ha"], errors="coerce")
up = up.dropna().astype({"year":int}).sort_values("year")
up = up.drop_duplicates("year", keep="last")
if up.empty or (up.up_yield_kg_ha <= 0).any():
    fail("UP rice yield data are empty or contain non-positive yields.")

india = pd.read_csv(INDIA_HIST_FILE)
req_hist = {"year", "india_rice_yield_kg_ha"}
if not req_hist.issubset(india.columns):
    fail(f"India historical file must contain {sorted(req_hist)}.")
india["year"] = pd.to_numeric(india.year, errors="coerce")
india["india_rice_yield_kg_ha"] = pd.to_numeric(india.india_rice_yield_kg_ha, errors="coerce")
india = india.dropna(subset=["year", "india_rice_yield_kg_ha"]).astype({"year":int})
if india.year.duplicated().any() or (india.india_rice_yield_kg_ha <= 0).any():
    fail("India historical series has duplicate years or non-positive yields; clean it first.")

ssp = pd.read_csv(SSP_FILE)
req_ssp = {"model", "scenario", "year", "variable", "value", "unit", "source_url", "source_version"}
if not req_ssp.issubset(ssp.columns):
    fail(f"SSP file must contain {sorted(req_ssp)}.")
ssp["year"] = pd.to_numeric(ssp.year, errors="coerce")
ssp["value"] = pd.to_numeric(ssp.value, errors="coerce")
ssp = ssp.dropna(subset=["year", "value"]).astype({"year":int})
if ssp.empty:
    fail("SSP file contains no numeric pathway records.")
if (ssp.value <= 0).any():
    fail("Pathway values must be positive for ratio scaling.")
# Accept only variables explicitly identified as rice yield or a crop productivity index.
allowed = {"rice_yield_kg_ha", "rice_yield_t_ha", "crop_productivity_index"}
ssp["variable"] = ssp.variable.astype(str).str.strip().str.lower()
bad = sorted(set(ssp.variable) - allowed)
if bad:
    fail(f"Unsupported variable labels {bad}. Allowed: {sorted(allowed)}. Map source variables explicitly; do not guess.")
if ssp[["model", "scenario", "year", "variable"]].duplicated().any():
    fail("Duplicate model/scenario/year/variable rows. Select one consistent model-variable series or resolve duplicates.")

# India-vs-UP transferability eta is estimated from overlapping historical log-yield
# changes, not chosen as a free scenario knob. It remains uncertain and is bounded.
paired = up.merge(india, on="year", how="inner").sort_values("year")
if len(paired) < 15:
    fail(f"Only {len(paired)} overlapping UP/India historical years; require at least 15 for transferability calibration.")
paired["log_up"] = np.log(paired.up_yield_kg_ha)
paired["log_india"] = np.log(paired.india_rice_yield_kg_ha)
paired["dlog_up"] = paired.log_up.diff()
paired["dlog_india"] = paired.log_india.diff()
fit = paired.dropna(subset=["dlog_up", "dlog_india"])
x = fit.dlog_india.to_numpy()
y = fit.dlog_up.to_numpy()
denom = float(np.sum((x - x.mean())**2))
eta_raw = float(np.sum((x - x.mean()) * (y - y.mean())) / denom) if denom > 1e-12 else np.nan
if not np.isfinite(eta_raw):
    fail("Could not estimate transferability parameter from historical yield changes.")
eta = float(np.clip(eta_raw, 0.0, 2.0))
# Use the latest year shared by UP and India as the common state baseline.
common_base_year = int(paired.year.max())
up_base = float(paired.loc[paired.year == common_base_year, "up_yield_kg_ha"].iloc[0])
india_base = float(paired.loc[paired.year == common_base_year, "india_rice_yield_kg_ha"].iloc[0])

outputs=[]
for (model, scenario, variable), g in ssp.groupby(["model", "scenario", "variable"]):
    g=g.sort_values("year")
    # Convert rice-yield units to kg/ha. Productivity index is relative, so only ratios matter.
    vals=g.value.astype(float).to_numpy()
    if variable == "rice_yield_t_ha": vals=vals*1000.0
    pathway=pd.DataFrame({"year":g.year.to_numpy(),"pathway_value":vals})
    # Need a national pathway value at/near common base year. Use exact year only; no hidden interpolation.
    base_rows=pathway[pathway.year==common_base_year]
    if base_rows.empty:
        fail(f"{model}/{scenario}/{variable} has no pathway value for common base year {common_base_year}; choose and document a common base year explicitly.")
    path_base=float(base_rows.pathway_value.iloc[0])
    for _,r in pathway[pathway.year>=common_base_year].iterrows():
        relative=float(r.pathway_value/path_base)
        yhat=up_base*(relative**eta)
        outputs.append({
            "model":model,"scenario":scenario,"pathway_variable":variable,"year":int(r.year),
            "up_yield_baseline_year":common_base_year,"up_yield_baseline_kg_ha":up_base,
            "india_pathway_base_value":path_base,"india_pathway_value":float(r.pathway_value),
            "india_pathway_relative_change":relative,"transferability_eta_raw":eta_raw,
            "transferability_eta_used_clipped_0_2":eta,"ssp_anchored_up_yield_kg_ha":yhat,
            "interpretation":"separate national-pathway benchmark; not combined with climate model",
            "climate_effects_in_pathway_verified":False,
            "double_counting_warning":"Do not multiply by existing trend/climate projection without decomposing overlapping effects."
        })
result=pd.DataFrame(outputs)
if result.empty:
    fail("No output rows produced.")
outpath=OUT/"annual_ssp_anchored_up_yield_benchmark.csv"
result.to_csv(outpath,index=False)
# Simple decadal summaries where at least 5 years are present; record count to expose incomplete decades.
result["decade"]=(result.year//10)*10
summary=(result.groupby(["model","scenario","pathway_variable","decade"],as_index=False)
         .agg(years_present=("year","nunique"),mean_india_pathway_relative_change=("india_pathway_relative_change","mean"),
              mean_ssp_anchored_up_yield_kg_ha=("ssp_anchored_up_yield_kg_ha","mean"),
              min_yield_kg_ha=("ssp_anchored_up_yield_kg_ha","min"),max_yield_kg_ha=("ssp_anchored_up_yield_kg_ha","max")))
summary.to_csv(OUT/"decadal_ssp_anchored_up_yield_benchmark.csv",index=False)
audit={"overlap_years_for_transferability":int(len(fit)),"common_baseline_year":common_base_year,
       "transferability_eta_raw":eta_raw,"transferability_eta_used":eta,
       "eta_clipped":bool(eta != eta_raw),"input_ssp_models":sorted(result.model.unique().tolist()),
       "input_ssp_scenarios":sorted(result.scenario.unique().tolist()),
       "pathway_variables":sorted(result.pathway_variable.unique().tolist()),
       "rows_output":int(len(result)),
       "warning":"This is a scaled benchmark. National SSP pathway may embed climate, technology, inputs and trade effects; inspect source metadata before interpreting it as a climate-only or technology-only effect."}
(OUT/"ssp_benchmark_audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
print("Created:",outpath)
print("Created:",OUT/"decadal_ssp_anchored_up_yield_benchmark.csv")
print("Audit:",OUT/"ssp_benchmark_audit.json")
print(json.dumps(audit,indent=2))
