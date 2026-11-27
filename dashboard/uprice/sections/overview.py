from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from .. import calc, charts, config as C, data as D, ui


def render() -> None:
    ui.header("Rice yields in Uttar Pradesh under climate and agricultural scenarios",
              "A research dashboard for the project <i>“Simulating future crop yields by combining temperature/precipitation "
              "datasets with SSP-specific assumptions on agricultural technology and fertilizer use”</i>, applied to rice in Uttar Pradesh (UP), India.")
    obs, hm, ens, v8, v7 = D.yield_obs(), D.hist_merged(), D.clim_ens(), D.v8_annual(), D.yield_v7()
    bt = D.backtest_metrics()["metrics"]
    base_hist = calc.baseline_value(obs, "Observed mean 1987–2014 (model-training period)")
    base_anchor = float(v8.base_level_2023_2025_kg_ha.iloc[0])
    latest = obs.iloc[-1]
    hist_t = D.hist_climate().tmean_c.mean()
    t50 = ens[(ens.scenario == "ssp245") & ens.year.between(2050, 2059)].tmean_c_median.mean()
    t50h = ens[(ens.scenario == "ssp585") & ens.year.between(2050, 2059)].tmean_c_median.mean()
    r45 = v8[(v8.scenario == "ssp245") & (v8.year == 2050)].iloc[0]
    r85 = v8[(v8.scenario == "ssp585") & (v8.year == 2050)].iloc[0]

    ui.kpi_row([
        ("Baseline yield 1987–2014", f"{base_hist:,.0f}<small> kg/ha</small>", "observed mean, 28 years", "obs"),
        ("Baseline yield 2023–2025", f"{base_anchor:,.0f}<small> kg/ha</small>", f"v8 anchor · {calc.pct_vs(base_anchor, base_hist):+.0f}% vs 1987–2014", "obs"),
        ("Latest observed (2025)", f"{latest[C.TARGET]:,.0f}<small> kg/ha</small>", f"{latest['Area (Ha)']/1e6:.2f} Mha · {latest['Production (Tonnes)']/1e6:.1f} Mt", "obs"),
        ("Warming by 2050s", f"+{t50 - hist_t:.1f} / +{t50h - hist_t:.1f}<small> °C</small>", "SSP2-4.5 / SSP5-8.5 vs 1987–2014 (ACCESS-CM2)", "clim"),
        ("Projected 2050 yield (v8)", f"{r45['tech_anchored_yield_eta0.50_kg_ha']:,.0f}–{r85['tech_anchored_yield_eta1.00_kg_ha']:,.0f}",
         "kg/ha, all SSP × eta cases · conditional", "proj"),
    ])
    st.write("")
    left, right = st.columns([1.55, 1])
    with left:
        fig = go.Figure()
        charts.observed_line(fig, obs.Year, obs[C.TARGET])
        for s in ("ssp245", "ssp585"):
            g = v8[v8.scenario == s]
            col = C.SCEN_COLOR[s]
            charts.band(fig, g.year, g["tech_anchored_yield_eta0.50_kg_ha"], g["tech_anchored_yield_eta1.00_kg_ha"], col, f"{C.SCEN_LABEL[s]} range (η 0.5–1.0)")
            fig.add_trace(go.Scatter(x=g.year, y=g["tech_anchored_yield_eta0.75_kg_ha"], name=f"{C.SCEN_LABEL[s]} η=0.75",
                                     line=dict(color=col, width=2, dash="dash"),
                                     hovertemplate=f"{C.SCEN_LABEL[s]} η=0.75: %{{y:,.0f}} kg/ha<extra></extra>"))
        charts.add_boundary(fig, C.V8_START, "scenarios start (2025)")
        charts.base_layout(fig, "Observed and SSP-anchored simulated rice yield", "Rice yield (kg/ha)")
        ui.show(fig, "ov_hero")
        st.caption("Solid black = observed (ICAR-IIRR). Dashed/shaded = simulated conditional scenarios (v8, India cereal-yield IAM proxy). Not forecasts.")
    with right:
        st.markdown("#### What the research does")
        st.markdown(
            "1. Takes **observed** UP rice yield (1987–2025) and **modelled** June–November climate from NASA NEX-GDDP-CMIP6.\n"
            "2. Fits a trend-only and a climate-informed Ridge model on the 28 overlap years (1987–2014).\n"
            "3. Projects climate to 2100 under **SSP2-4.5** and **SSP5-8.5** using a five-model subset.\n"
            "4. Tests the fitted models: the climate model does **not** beat trend-only, and both under-predict 2015–25.\n"
            "5. In v8, builds headline scenarios anchored to observed 2023–25 yield and to **IAM India cereal-yield pathways** "
            "(technology/management), with fertilizer and climate kept as separate sensitivities.")
        ui.note("Scenario outputs are <b>exploratory conditional model outputs</b> — not official forecasts and not causal estimates of climate impact.", warn=True)

    st.markdown("### Key findings from the submitted analysis")
    m7 = D.metrics_v7()
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f"- **Validation (expanding window, 4 folds):** trend-only MAE {m7['trend_only']['mean_mae_kg_ha']:.1f} kg/ha vs "
            f"climate-informed {m7['climate_plus_trend']['mean_mae_kg_ha']:.1f} kg/ha — climate features did not improve prediction.\n"
            f"- **Hold-out 2015–25:** trend-only MAE {bt['trend_only_kg_ha']['mae_kg_ha']:.0f} kg/ha; climate-informed (SSP2-4.5) "
            f"{bt['climate_informed_ssp245_kg_ha']['mae_kg_ha']:.0f} kg/ha. Both under-predict observed yield.\n"
            f"- Observed yield trend: {D.backtest_metrics()['overlap_trend_slope_kg_ha_per_year_1987_2014']:.1f} kg/ha/yr (1987–2014) vs "
            f"{D.backtest_metrics()['full_sample_trend_slope_kg_ha_per_year_1987_2025']:.1f} kg/ha/yr (1987–2025).")
    with c2:
        s85 = v8[(v8.scenario == "ssp585") & (v8.year == 2085)].iloc[0]
        s45 = v8[(v8.scenario == "ssp245") & (v8.year == 2085)].iloc[0]
        st.markdown(
            f"- **v8 headline 2085:** SSP2-4.5 {s45['tech_anchored_yield_eta0.50_kg_ha']:,.0f}–{s45['tech_anchored_yield_eta1.00_kg_ha']:,.0f} kg/ha; "
            f"SSP5-8.5 {s85['tech_anchored_yield_eta0.50_kg_ha']:,.0f}–{s85['tech_anchored_yield_eta1.00_kg_ha']:,.0f} kg/ha.\n"
            "- Rising simulated yields come from the **assumed technology pathway** (IAM proxy), not from an estimated climate benefit.\n"
            f"- Fertilizer sensitivity adds at most +{D.v8_audit()['max_fertilizer_sensitivity_uplift_pct']:.2f}% and is excluded from the headline.")

    st.markdown("### Research workflow")
    steps = ["Raw data", "Cleaning & merge", "Climate–yield integration", "Feature engineering", "CMIP6 projections (5 models, 2 SSPs)",
             "Ridge models (trend / climate)", "Validation & hold-out", "IAM-anchored scenarios (v8)", "Scenario comparison"]
    st.markdown("<div class='flow'>" + "<span class='arrow'>→</span>".join(f"<span class='step'>{s}</span>" for s in steps) + "</div>", unsafe_allow_html=True)

    st.markdown("### Scope and implementation status")
    table = pd.DataFrame([
        ["Geography", "Uttar Pradesh (state level, spatial mean over FAO GAUL polygon)", "Implemented"],
        ["Historical yield", "1987–2025, 39 annual records (ICAR-IIRR)", "Implemented"],
        ["Historical climate", "1987–2014, ACCESS-CM2 historical run (modelled, not observed weather)", "Implemented"],
        ["Future climate", "2015–2100; ACCESS-CM2, ACCESS-ESM1-5, MPI-ESM1-2-LR, MRI-ESM2-0, NorESM2-MM; SSP2-4.5 and SSP5-8.5", "Implemented (SSP1/SSP3 climate not available)"],
        ["Technology assumption", "India IAM cereal-yield pathway (WITCH 6.0), damped by η = 0.5/0.75/1.0", "Implemented as proxy; η not estimated"],
        ["Fertilizer assumption", "Bounded analyst factor (cap +5%/+10%, elasticity 0.10), outside headline", "Assumption only; not identifiable from data"],
        ["Climate → yield response", "Ridge on 28 modelled-climate years", "Implemented but failed validation; unvalidated"],
        ["Observed-weather calibration; rice-specific SSP pathways; irrigation, CO₂, adaptation", "—", "Not implemented"],
    ], columns=["Component", "What the project contains", "Status"])
    ui.table(table)
