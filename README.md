# Uttar Pradesh Rice Yield & Climate Scenario Analysis

**Research project | Uttar Pradesh, India | Historical analysis: 1987–2014 | Scenario horizon: 2015–2100**

## Executive overview

This project combines annual state-level rice statistics for Uttar Pradesh with June–November climate indicators from NASA NEX-GDDP-CMIP6. The historical overlap uses ACCESS-CM2; the primary future climate scenario analysis uses a five-model CMIP6 subset (ACCESS-CM2, ACCESS-ESM1-5, MPI-ESM1-2-LR, MRI-ESM2-0 and NorESM2-MM) under SSP2-4.5 and SSP5-8.5. A separate ACCESS-CM2-only pathway is retained as a sensitivity case. The project compares trend-only and climate-informed Ridge regression and generates conditional yield scenarios.

The project is designed to be transparent and reproducible. The scenario estimates are **exploratory conditional model outputs, not official forecasts and not causal estimates of climate impacts**.

### Main findings at a glance

- Rice yield data cover **1987–2025** (39 annual records); climate data cover **1987–2014** (28 annual records). The merged model sample contains **28 years**.
- The four climate indicators have no missing values or duplicate years in the supplied historical climate file; the merge is one-to-one.
- In expanding-window validation, the trend-only Ridge baseline has mean MAE **156.75 kg/ha** and RMSE **182.32 kg/ha**. The climate-plus-trend model has mean MAE **177.76 kg/ha** and RMSE **214.74 kg/ha**. Climate features therefore did **not** improve predictive performance in this test.
- The historical climate series uses ACCESS-CM2. Future climate analysis includes five selected CMIP6 models; this is a pragmatic subset, not a complete or skill-weighted CMIP6 ensemble. An ACCESS-CM2 versus ERA5-Land temperature comparison for 1987–2014 gave mean bias **+1.204°C**, MAE **1.299°C**, RMSE **1.437°C**, and correlation **−0.106**. ERA5-Land is a reanalysis reference, not ground truth.
- Future yield curves extrapolate a relationship fitted to a small historical sample. They should be interpreted cautiously, especially because the climate-informed model underperformed the trend-only baseline.

## Repository map

```text
UP_Rice_Yield_Climate_Scenarios/
├── data/
│   ├── external/            # Curated India SSP and national historical inputs (user-acquired)
│   ├── raw/
│   │   ├── crop_yield/       # Original/normalized annual rice-yield input
│   │   └── climate/          # Historical ACCESS-CM2 climate indicators
│   ├── processed/            # Year-matched historical analysis dataset
│   └── projections/          # Future SSP2-4.5 and SSP5-8.5 climate inputs
├── docs/                     # Research and reproducibility documentation
├── notebooks/                # Notebook notes / optional exploratory work
├── outputs/
│   ├── figures/              # Nine current figures: 3 projection, 6 supporting
│   └── tables/               # Projection tables, EDA tables, JSON reports
├── scripts/                  # Earth Engine export workflow
├── src/                      # Validation, EDA, modelling and reporting scripts
│   └── build_ssp_anchored_benchmark.py  # Evidence-first India-to-UP benchmark
├── requirements.txt
└── README.md
```

## Data sources and attribution

- **Rice area, production and yield (Uttar Pradesh):** ICAR–Indian Institute of Rice Research (ICAR-IIRR), [Rice APY Dashboard — Area, Production & Yield Analytics](https://icar-iirr.org/Rice_APY_Dashboard/). The dashboard offers state and district data and includes Uttar Pradesh as a state selection. Accessed 2026-10-29. The project uses a normalized annual series for 1987–2025. The saved CSV does not retain the original dashboard export metadata, so the exact export date/version and reuse licence should be checked if required; see `docs/DATA_PROVENANCE.md`.
- **Climate:** NASA NEX-GDDP-CMIP6 via Google Earth Engine (`NASA/GDDP-CMIP6`); spatial boundary from FAO GAUL 2025. Details and processing assumptions are recorded in `docs/DATA_PROVENANCE.md` and `docs/MULTIMODEL_CLIMATE_WORKFLOW.md`.

## Data and scope

| Component | Coverage | Role |
|---|---|---|
| Rice yield | 1987–2025; 39 rows | Outcome and agricultural context |
| Historical climate | 1987–2014; 28 rows | Historical climate indicators |
| Merged analysis sample | 1987–2014; 28 rows | Model fitting and time-series validation |
| Future climate scenarios | 2015–2100; 86 years per scenario | Five-model ensemble plus ACCESS-CM2 sensitivity case |
| Future climate model subset | ACCESS-CM2, ACCESS-ESM1-5, MPI-ESM1-2-LR, MRI-ESM2-0, NorESM2-MM | Pragmatic subset; not a full or skill-weighted CMIP6 ensemble |

The crop-season climate window is June 1 through December 1, with the end date exclusive; thus June–November is included. It is an approximate state-level seasonal window and has not been validated against district-specific crop calendars.

## Main outputs

### Three primary scenario figures
1. `outputs/figures/future_temperature_scenarios.png` — projected June–November mean temperature under SSP2-4.5 and SSP5-8.5.
2. `outputs/figures/conditional_yield_scenarios.png` — climate-informed conditional yield trajectories.
3. `outputs/figures/decadal_yield_comparison.png` — decadal means from the trend-only and climate-informed models.

### Supporting figures
- `yield_trend.png`
- `trend_rain_mm.png`
- `trend_tmean_c.png`
- `trend_hot_days_30c.png`
- `trend_heavy_rain_days_50mm.png`
- `correlation_heatmap.png`

### Tables and machine-readable reports
- `annual_yield_scenario_projections.csv` — 172 annual rows: 86 years × 2 scenarios.
- `decadal_yield_scenario_summary.csv` — scenario-by-period summaries for the 2030s, 2050s and 2080s.
- `descriptive_statistics.csv` — numeric-variable descriptive statistics.
- `correlation_matrix.csv` — pairwise Pearson correlations for yield and four climate indicators.
- `baseline_model_metrics.json` — fold-wise and mean validation metrics for both baseline models.
- `data_validation_report.json` — row counts, year ranges, duplicate-year checks and missing climate counts.

The CSV/JSON outputs are supporting artifacts. A report may choose to display only selected tables and figures while retaining the full outputs for auditability.

## Evidence-based SSP extension (new)

See [`docs/SSP_DATA_WORKFLOW.md`](docs/SSP_DATA_WORKFLOW.md) before interpreting agricultural-development scenarios. The previous `extended_agriculture_scenarios.py` remains an **illustrative sensitivity experiment** with analyst-selected parameters; it is not the preferred evidence-anchored pathway. The new SSP benchmark script requires real, source-documented national SSP and historical India yield files and intentionally stops if they are missing. It does not invent data. It produces a separate benchmark to avoid double-counting productivity/climate effects.

## Setup

Use Python 3.10 or 3.11 if possible, in a dedicated virtual environment.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Reproduction sequence

Run commands from the repository root:

```bash
python src/validate_data.py
python src/merge_historical.py
python src/exploratory_analysis.py
python src/model_baseline.py
python src/validate_projections.py
python src/project_scenarios.py
python src/final_visualizations.py
python src/quality_check.py
python src/final_audit.py
python src/build_multimodel_climate_ensemble.py
python src/project_multimodel_scenarios.py
```

Notes:
- Run `merge_historical.py` before EDA or model scripts.
- `project_scenarios.py` expects exactly one CSV per scenario matching `*ssp245*.csv` and `*ssp585*.csv` in `data/projections/`.
- The Earth Engine export script is separate from the local analysis pipeline and requires Google Earth Engine authentication and a configured project.
- The listed scripts may overwrite outputs. Preserve copies of any final outputs you need to compare.
- `final_audit.py` should be reviewed for warnings as well as failures; a passing file-integrity audit does not establish scientific validity.

## Reproducibility and provenance

The climate inputs were exported from `NASA/GDDP-CMIP6` in Google Earth Engine using the Uttar Pradesh boundary from `FAO/GAUL/2025/level1`. The original rice-yield provider URL, publication/version, retrieval metadata and licence are not present in the project records and remain an unresolved provenance item; do not invent them. See `docs/DATA_PROVENANCE.md` and `docs/FINAL_REVIEW_STATUS.md`.

## Responsible interpretation

Do not describe the climate-informed estimates as validated predictions. The small sample, historical climate-model/reanalysis mismatch, five-model subset limitations, omitted agricultural covariates and poor relative validation performance constrain interpretation. See `docs/ASSUMPTIONS_AND_LIMITATIONS.md` and `docs/FINAL_REPORT.md`.


## Extended agricultural-development scenarios (new)

The project now includes an explicitly assumption-driven extension for technology-related productivity growth, fertilizer intensity and nutrient-use efficiency. These are transparent scenario assumptions, not official SSP-specific Uttar Pradesh forecasts. Read [`docs/AGRICULTURAL_SCENARIOS.md`](docs/AGRICULTURAL_SCENARIOS.md) before interpreting the results.

Run after the climate-only projections have been generated:

```bash
python src/extended_agriculture_scenarios.py
python src/plot_extended_agriculture_scenarios.py
```

New outputs:
- `outputs/tables/annual_extended_agriculture_scenarios.csv`
- `outputs/tables/decadal_extended_agriculture_summary.csv`
- `outputs/tables/agriculture_assumption_sensitivity.csv`
- `outputs/figures/extended_agriculture_yield_scenarios.png`

The extended results are exploratory conditional scenarios. The current climate-informed yield model performed worse than the trend-only baseline in expanding-window validation, so the extension does not establish reliable future yield levels or causal input effects.


## Evidence integration update (v5)

This release adds the corrected UP fertilizer history (170.1 kg/ha in 2018–19; 2019–20 missing), a separate 2022–23 to 2024–25 total fertilizer-consumption table, and India-wide IAM cereal-yield pathways stored as a proxy rather than rice-specific evidence. See `docs/AGRICULTURE_EVIDENCE_INTEGRATION.md`. The main climate-conditioned model remains exploratory because its historical expanding-window validation did not outperform a trend-only benchmark.


## Current integrated multi-model release (v7)

The v7 integrated outputs supersede older single-model descriptions where they conflict:
- Climate ensemble: `outputs/tables/multimodel_climate/multimodel_climate_long.csv`, `multimodel_climate_ensemble_annual.csv`, and `multimodel_climate_decadal_summary.csv`.
- Conditional yield scenarios: `outputs/tables/multimodel_yield/annual_multimodel_yield_scenarios.csv` and `decadal_multimodel_yield_summary.csv`.
- Validation reports: `outputs/tables/multimodel_yield/multimodel_yield_validation_report.json` and `historical_validation_metrics.json`.
- Updated figures: `outputs/figures/multimodel_yield/multimodel_temperature_ensemble.png` and `multimodel_conditional_yield_scenarios.png`.

The five-model annual climate ensemble has 172 scenario-year rows (86 years × 2 scenarios), with five model members for each scenario-year. The ensemble median is used as the central climate pathway. p10/p90 are descriptive cross-model spread, not confidence intervals; marginal medians across variables do not necessarily describe one physically realized model member. The yield model still trains on only 28 historical overlap years and climate features performed worse than the trend-only baseline in expanding-window validation (MAE 177.76 versus 156.75 kg/ha; RMSE 214.74 versus 182.32 kg/ha). Treat all future yield curves as conditional exploratory scenarios, not forecasts or causal effects.

The exact original rice-yield source URL/version/licence is still missing. This ZIP is internally documented, but that external provenance gap should be resolved from the actual source file/page before formal publication or a source-critical academic submission.


## Review update (v8)

See [`docs/REVIEW_AND_CHANGES_V8.md`](docs/REVIEW_AND_CHANGES_V8.md). New scripts: `src/backtest_2015_2025.py` (hold-out test on observed 2015-2025 yields; both fitted models under-predict) and `src/ssp_anchored_scenarios_v8.py` (SSP-specific scenarios anchored to observed 2023-2025 yield and IAM cereal-yield pathways, without multiplier stacking). `src/extended_agriculture_scenarios.py` and its outputs are legacy illustrative sensitivity results built on the older single-model projections; prefer the v8 outputs. No data files were changed.
