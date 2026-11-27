# Dashboard documentation

Colour/label convention: **Observed** (solid dark) · **Modelled climate** (GCM output) · **Simulated** (dashed, conditional) · **Assumption** (analyst-set).

| Section | Purpose | Variables / files | Calculations |
|---|---|---|---|
| Executive overview | Summary, KPIs, status table | observed yield; ensemble temperature; v8 annual; validation JSONs | Means over fixed windows; warming = 2050–59 ensemble median − 1987–2014 ACCESS-CM2 mean |
| Historical analysis | Observed yield/area/production; modelled historical climate; climate–yield relation | `rice_yield_uttar_pradesh.csv`, `historical_merged.csv`, `historical_climate_access_cm2.csv` | OLS trend; Pearson r with Fisher-z 95% CI; optional linear detrending of both series (derived diagnostic) |
| Climate projections | Compare SSPs, models, baseline | `multimodel_climate_long.csv`, `…ensemble_annual.csv` | Period means (2030s/2050s/2080s) of annual medians; Δ vs ACCESS-CM2 1987–2014 mean; optional 10-yr rolling mean |
| Adaptation & SSP assumptions | Show how technology and fertilizer assumptions enter | v8 annual (IAM index, fertilizer factor), legacy annual, fertilizer CSVs, IAM cereal yield | Index rebasing is the project's; log-share split of legacy multiplier is derived (arithmetic, not causal) |
| Yield simulation | Central simulation explorer | v7 (`trend_only`, `climate_plus_trend`) and v8 (`η` 0.5/0.75/1.0; climate-ratio) | Values copied unchanged; % vs chosen observed baseline; CAGR 2025→2100; SSP5−SSP2 differences |
| Scenarios & sensitivity | Method spread, η, fertilizer, climate ratio, legacy cases, credibility | v8, v7, legacy sensitivity, backtest, validation metrics | Fertilizer effect = headline × (factor − 1) (derived); spreads are structural, not CIs |
| Data explorer | Filter, inspect, download | 13 registered datasets | Year/scenario/model filters; column dictionary |
| Methodology & limitations | Equations, assumption register, findings, live checks | all | 18 integrity checks recomputed on load |

## Controls and what they drive
- **SSP** (Yield, Climate, Adaptation, Sensitivity): filters scenarios in charts and tables.
- **Climate models** (Climate section only): adds individual-model lines. The yield models use ensemble-median inputs, so there is deliberately no model selector in the yield section.
- **Approach / η**: choose which project outputs are plotted; η applies only to v8.
- **Baseline / units**: re-expresses the same values as % change relative to a chosen observed baseline (1987–2014 mean, 2023–25 mean, or 2025).
- **Year range**: clips every series.
- Not offered, because not implemented in the project: fertilizer or technology sliders, SSP1/3/4, per-model yield.
