from __future__ import annotations

import pandas as pd
import streamlit as st

from .. import data as D, ui


def render() -> None:
    ui.header("Methodology, assumptions and limitations", "What was actually implemented in the submitted project, how, and what it cannot tell you.")
    tabs = st.tabs(["Workflow & data", "Equations", "Assumption register", "Limitations & interpretation", "Inspection findings", "Data integrity checks"])

    with tabs[0]:
        st.markdown("""
**1. Data sources**
- *Rice area, production, yield (UP, 1987–2025)* — ICAR-IIRR Rice APY Dashboard; 39 annual rows; reported yield equals production/area within 0.5 kg/ha.
- *Climate (historical 1987–2014)* — NASA NEX-GDDP-CMIP6, ACCESS-CM2 historical run, via Google Earth Engine; UP boundary from FAO GAUL 2025.
- *Climate (future 2015–2100)* — same product; ACCESS-CM2, ACCESS-ESM1-5, MPI-ESM1-2-LR, MRI-ESM2-0, NorESM2-MM; SSP2-4.5 and SSP5-8.5 (a pragmatic subset, not skill-weighted).
- *Technology proxy* — IIASA ScenarioMIP explorer, India cereal yield (WITCH 6.0 Medium-SSP2, High-SSP5; others unused).
- *Fertilizer* — UP N+P+K per hectare (1990-91 → 2018-19, transcribed) and totals 2022-25; all-crop, not rice-specific.

**2. Historical processing** — yield read skipping an HTML comment; years standardised; inner join to climate on year → 28 overlap rows. Climate indicators: seasonal rain sum, mean of (Tmin+Tmax)/2, days with Tmax > 30 °C, days with rain > 50 mm, all spatially averaged over UP.

**3. Baselines** — v7: yield models fit on 1987–2014. v8: level fixed to the observed mean of 2023–2025 (2,804 kg/ha); IAM index rebased to 2024. The dashboard lets you choose among three observed baselines for % change.

**4. Climate ensemble** — annual median, p10, p90, min, max across five models, per scenario. Variable-wise medians need not correspond to one physical model member.
        """)
    with tabs[1]:
        st.markdown("**v7 statistical models** (scikit-learn pipelines, standardised inputs, `t = year − 1987`)")
        st.latex(r"\hat Y^{trend}_t=\mathrm{Ridge}_{\alpha=1}(t),\qquad \hat Y^{clim}_t=\mathrm{Ridge}_{\alpha=10}(t,\,R_t,\,T_t,\,H_t,\,E_t)")
        st.caption("R = seasonal rainfall, T = mean temperature, H = hot days, E = heavy-rain days. Future inputs are ensemble medians. Validation: TimeSeriesSplit, 4 folds, 3-year test windows.")
        st.markdown("**v8 SSP-anchored headline**")
        st.latex(r"Y^{v8}_{s,\eta}(t)=\overline{Y}_{2023\text{–}25}\left[\frac{P_{s}(t)}{P_{s}(2024)}\right]^{\eta},\quad P_s\ \text{log-linearly interpolated IAM India cereal yield}")
        st.markdown("**v8 separate (non-headline) columns**")
        st.latex(r"C_s(t)=\frac{\hat Y^{clim}_{s,t}/\hat Y^{trend}_{s,t}}{\overline{\,\hat Y^{clim}/\hat Y^{trend}\,}_{2015\text{–}25}},\qquad Y^{v8+c}=Y^{v8}_{\eta=0.75}\cdot C_s(t)")
        st.latex(r"F_s(t)=\min\!\big[(1+g_s)^{\min(t,2050)-2025},\,1+cap_s\big]^{0.10}")
        st.markdown("**Legacy** multiplier scenario")
        st.latex(r"Y^{ext}=\hat Y^{clim}_{ACCESS\text{-}CM2}\times \mathrm{Tech}\times \mathrm{Fert}^{0.10}\times \mathrm{NUE}^{0.15}")
        st.markdown("**Dashboard-derived (display-only)** quantities: % change vs a chosen baseline; 10-yr rolling mean; anomalies vs 1987–2014 ACCESS-CM2 mean; detrended correlations and Fisher-z CIs; CAGR; log-share split of the legacy multiplier; yield × (fertilizer factor − 1).")
    with tabs[2]:
        reg = pd.DataFrame([
            ["Yield–time relationship (linear trend)", "Estimated (28 obs, Ridge)", "Extrapolated far beyond sample; under-predicts 2015–25"],
            ["Climate coefficients", "Estimated, but on modelled-climate years", "Not identifiable: GCM years are not real weather (r = −0.106 vs ERA5-Land)"],
            ["India IAM cereal-yield pathway", "External model output (proxy)", "Aggregate cereals in t DM; prerelease; SSP↔RCP pairing by convention"],
            ["η = 0.50 / 0.75 / 1.00", "Analyst assumption", "Cannot be estimated without India rice series"],
            ["Fertilizer growth, caps, elasticity 0.10", "Analyst assumption", "Data compatible with but cannot test it"],
            ["Legacy technology/NUE growth, elasticities 0.15", "Analyst assumption (legacy)", "Double-counting risk"],
            ["Season window Jun–Nov", "Analyst assumption", "Not validated against district crop calendars"],
            ["Thresholds 30 °C, 50 mm/day", "Analyst definition", "Diagnostic only"],
        ], columns=["Item", "Status", "Comment"])
        ui.table(reg)
    with tabs[3]:
        st.markdown("""
- **Small sample:** 28 overlap years; validation scores are noisy.
- **Climate model ≠ weather:** the climate response cannot be causally interpreted; no observed-weather calibration or bias correction was done (ACCESS-CM2 vs ERA5-Land: mean bias +1.204 °C, RMSE 1.437 °C — a project-reported comparison; the ERA5 data are not in the submission).
- **Both fitted models under-predict observed 2015–25 yields**; climate-informed is worse than trend-only.
- **Rising simulated yields** under both SSPs reflect assumed technology/trend growth, *not* evidence that warming benefits rice.
- **Not modelled:** irrigation, CO₂ fertilization, cultivar heat tolerance, soils, pests, prices, policy, adaptation uptake, district heterogeneity.
- **Spread is not uncertainty quantification:** p10/p90 are across five selected models; η bands and legacy low/base/high are scenario bounds; no calibrated prediction intervals exist.
- **Scenario names** describe forcing pathways, not probabilities.
        """)
    with tabs[4]:
        st.markdown("""
Documented separately from the research and **not corrected** in the dashboard (see `docs/INSPECTION_REPORT.md`).

| # | Finding | Implication |
|---|---|---|
| 1 | Task asks for SSP-specific fertilizer/technology assumptions; the project has no UP rice-specific SSP data. Technology = India cereal proxy; fertilizer = analyst factor. | Adaptation controls are limited to what is implemented (SSP, η, year, approach). |
| 2 | Climate model selection exists for climate only; yield models use ensemble-median inputs. | No per-model yield view is offered. |
| 3 | Only SSP2-4.5 and SSP5-8.5; WITCH Low-SSP2 and REMIND SSP3 yield series are in the data but unused. | No SSP1/SSP3/SSP4 comparison. |
| 4 | Raw per-model climate exports (`data/projections/multimodel/`) are absent from the ZIP; only the combined long file exists. | `build_multimodel_climate_ensemble.py` cannot be rerun from the ZIP. `data/projections/README.md` still says the folder is empty. |
| 5 | `build_ssp_anchored_benchmark.py` cannot run (India rice series missing); η is therefore unestimated. | v8 range is a sensitivity, not a calibration. |
| 6 | Observed area jumps ~27% in 2024; yield steps up ~18% in 2018. | Unexplained; verify source. |
| 7 | Historical climate is ACCESS-CM2 only; future uses a 5-model median. Anomalies mix a single-model baseline with ensemble values. | Small discontinuity at 2014/15 possible. |
| 8 | Climate-informed model fails validation yet feeds the v8 climate-ratio column. | Column kept separate and flagged unvalidated. |
| 9 | README repository map and 'nine figures' text, and some docs, predate v7/v8. | Use v8 files; docs partly stale. |
| 10 | Rice-yield export date/version/licence and fertilizer transcription (2013-14 drop; 2019-20 missing) unverified. | Resolve before publication. |
        """)
    with tabs[5]:
        checks = D.integrity_checks()
        ok = sum(c.ok for c in checks)
        st.markdown(f"**{ok} / {len(checks)} checks passed** (computed live from the loaded files).")
        ui.table(pd.DataFrame([{"Check": c.name, "Result": "✅ pass" if c.ok else "❌ FAIL", "Detail": c.detail} for c in checks]))
