# UP Rice Yield · Climate & SSP Scenario Dashboard

Interactive Streamlit dashboard for the research project *UP_Rice_Yield_Climate_Scenarios_v8_reviewed*:
simulated rice yields in Uttar Pradesh under CMIP6 climate pathways (SSP2-4.5, SSP5-8.5) and
SSP-based agricultural-technology / fertilizer assumptions. It **reads the project's own files** and
adds no new models, data or results. Everything it computes itself (percent change, anomalies, rolling means,
detrended correlations, CAGR, etc.) is labelled "dashboard-derived" in the interface.

> Outputs are exploratory conditional scenarios — not forecasts, not causal estimates.

## Directory structure
Place this `dashboard/` folder **inside the project root**:

```
UP_Rice_Yield_Climate_Scenarios/        <- project root (found automatically)
├── data/  outputs/  src/  docs/ ...    <- untouched research files
└── dashboard/
    ├── app.py                          <- entry point
    ├── requirements.txt
    ├── README.md
    ├── .streamlit/config.toml
    ├── docs/DASHBOARD_DOCUMENTATION.md
    ├── docs/INSPECTION_REPORT.md
    └── uprice/
        ├── config.py     paths (relative), constants, palette
        ├── data.py       cached loaders + live integrity checks
        ├── calc.py       pure calculations
        ├── charts.py     Plotly builders
        ├── ui.py         CSS, KPI cards, helpers
        ├── metadata.py   dataset registry + column dictionary
        └── sections/     one module per dashboard section
```
The project root is detected by walking up from `app.py` until `outputs/tables/ssp_anchored_v8/annual_ssp_anchored_scenarios_v8.csv` is found.
Override with `UP_RICE_PROJECT_ROOT=/path/to/project`.

## Install and run
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```
Python 3.10+ is recommended (developed on 3.13 with Streamlit 1.67, pandas 3.0, Plotly 7.2).

## Dataset requirements
Files read (all already in the submission): `data/raw/crop_yield/…csv`, `data/processed/historical_merged.csv`,
`data/raw/climate/…csv`, `data/raw/agriculture/*.csv`, `data/external/ssp/india_ssp_cereal_yield_long.csv`,
and under `outputs/tables/`: `multimodel_climate/`, `multimodel_yield/`, `ssp_anchored_v8/`, `backtest/`,
`annual_extended_agriculture_scenarios.csv`, `agriculture_assumption_sensitivity.csv`.
The full list is `FILES` in `uprice/config.py`. A missing file produces a readable error, not a crash.

## Deployment preparation
- Streamlit Community Cloud: push the whole project (≈3 MB) to GitHub, set **Main file** to `dashboard/app.py`;
  dependencies come from `dashboard/requirements.txt`.
- Docker / server: `streamlit run dashboard/app.py --server.port 8501 --server.address 0.0.0.0`.
- The Inter / Source Serif fonts load from Google Fonts when online and fall back to system fonts offline.
- Before public release resolve the open provenance items listed in `docs/INSPECTION_REPORT.md`.

## Testing performed
Run in this build environment: Streamlit `AppTest` of all eight sections, exercising every control
(including empty selections), 18 live data-integrity checks (shown under *Methodology → Data integrity*),
a check that dashboard correlations equal the project's `correlation_matrix.csv`, and a headless server start with browser screenshots.
