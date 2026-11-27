from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from .. import calc, charts, config as C, data as D, ui


def render() -> None:
    ui.header("Scenario comparison and sensitivity",
              "How the choice of method and assumption changes simulated yield. These are descriptive comparisons — not causal attribution and not probabilistic uncertainty.")
    obs, v7, v8 = D.yield_obs(), D.yield_v7(), D.v8_annual()
    base = calc.baseline_value(obs, "Observed mean 2023–2025 (v8 anchor)")
    tabs = st.tabs(["Method spread", "η (technology transfer)", "Fertilizer", "Climate ratio", "Legacy assumption cases", "Model credibility"])

    with tabs[0]:
        c1, c2 = st.columns([1, 2])
        year = c1.slider("Year", 2025, 2100, 2050, key="s_year")
        unit = c2.radio("Units", ["kg/ha", "% vs observed 2023–25 mean"], horizontal=True, key="s_unit")
        pct = unit.startswith("%")
        lg = D.legacy_annual()
        rows = []
        for s in ("ssp245", "ssp585"):
            r8 = v8[(v8.scenario == s) & (v8.year == year)].iloc[0]; r7 = v7[(v7.scenario == s) & (v7.year == year)].iloc[0]
            rl = lg[(lg.scenario == s) & (lg.year == year)]
            cases = {"v8 IAM-anchored η=0.50": r8["tech_anchored_yield_eta0.50_kg_ha"], "v8 IAM-anchored η=0.75": r8["tech_anchored_yield_eta0.75_kg_ha"],
                     "v8 IAM-anchored η=1.00": r8["tech_anchored_yield_eta1.00_kg_ha"], "v8 + climate ratio (unvalidated)": r8["tech_plus_climate_eta0.75_unvalidated_kg_ha"],
                     "v7 trend-only": r7.trend_only_yield_kg_ha, "v7 climate-informed": r7.climate_plus_trend_yield_kg_ha}
            if len(rl): cases["Legacy analyst multipliers (ACCESS-CM2)"] = rl.extended_yield_kg_ha.iloc[0]
            for k, v in cases.items(): rows.append({"SSP": C.SCEN_LABEL[s], "case": k, "kg_ha": v})
        d = pd.DataFrame(rows); d["val"] = calc.pct_vs(d.kg_ha, base) if pct else d.kg_ha
        fig = go.Figure()
        for s in ("ssp245", "ssp585"):
            g = d[d.SSP == C.SCEN_LABEL[s]]
            fig.add_trace(go.Bar(y=g.case, x=g.val, orientation="h", name=C.SCEN_LABEL[s], marker_color=C.SCEN_COLOR[s],
                                 hovertemplate="%{y}: " + ("%{x:+.1f}%" if pct else "%{x:,.0f} kg/ha") + "<extra></extra>"))
        charts.base_layout(fig, f"Simulated yield in {year} by method and SSP", None, xtitle=("Change vs 2023–25 mean (%)" if pct else "Yield (kg/ha)"), height=470).update_layout(barmode="group", hovermode="closest")
        fig.update_yaxes(autorange="reversed")
        ui.show(fig, "s_spread")
        rng = d.groupby("SSP").kg_ha.agg(["min", "max"])
        st.markdown(" · ".join(f"**{k}** range across methods: {v['min']:,.0f}–{v['max']:,.0f} kg/ha ({v['max']-v['min']:,.0f} spread)" for k, v in rng.iterrows()))
        st.caption("This spread is structural (method) uncertainty. It is not a confidence interval; the true outcome may lie outside it.")
        ui.csv_button(d[["SSP", "case", "kg_ha"]].assign(year=year), f"method_spread_{year}.csv", key="s_dl")

    with tabs[1]:
        st.markdown("η scales how much of the India IAM cereal-yield growth is transferred to UP rice. Values 0.5/0.75/1.0 are a sensitivity range.")
        s = st.radio("SSP", list(C.SCEN_LABEL), format_func=C.SCEN_LABEL.get, horizontal=True, key="s_eta_s")
        g = v8[v8.scenario == s]
        fig = go.Figure()
        for e, col in zip(C.ETAS, ["#9dc8f7", "#257de0", "#0e3d7e"]):
            fig.add_trace(go.Scatter(x=g.year, y=g[f"tech_anchored_yield_eta{e:.2f}_kg_ha"], name=f"η = {e:.2f}", line=dict(color=col, width=2.2),
                                     hovertemplate="%{y:,.0f} kg/ha<extra></extra>"))
        charts.base_layout(fig, f"{C.SCEN_LABEL[s]}: yield under alternative η", "Yield (kg/ha)")
        ui.show(fig, "s_eta")
        w = (g["tech_anchored_yield_eta1.00_kg_ha"] - g["tech_anchored_yield_eta0.50_kg_ha"])
        st.markdown(f"Width of the η band: **{w[g.year==2050].iloc[0]:,.0f} kg/ha in 2050**, **{w[g.year==2085].iloc[0]:,.0f} in 2085**, **{w[g.year==2100].iloc[0]:,.0f} in 2100** — "
                    "the largest single source of spread within v8.")

    with tabs[2]:
        eta = st.selectbox("η for the base path", C.ETAS, index=1, format_func=lambda e: f"{e:.2f}", key="s_f_eta")
        fig = go.Figure()
        for s in ("ssp245", "ssp585"):
            g = v8[v8.scenario == s]
            up = calc.fertilizer_effect_kg(g[f"tech_anchored_yield_eta{eta:.2f}_kg_ha"], g.fertilizer_sensitivity_factor_not_in_headline)
            fig.add_trace(go.Scatter(x=g.year, y=up, name=C.SCEN_LABEL[s], line=dict(color=C.SCEN_COLOR[s], width=2.4), hovertemplate="+%{y:,.1f} kg/ha<extra></extra>"))
        charts.base_layout(fig, "Added yield if the bounded fertilizer factor were applied (dashboard-derived)", "kg/ha")
        ui.show(fig, "s_fert")
        ui.note("Computed here as headline yield × (factor − 1) from two project columns; it is <b>not</b> a column in the project outputs. The factor reaches at most "
                f"+{D.v8_audit()['max_fertilizer_sensitivity_uplift_pct']:.2f}% by construction (growth caps, elasticity 0.10); it reflects the assumption, not evidence of a small fertilizer effect.")

    with tabs[3]:
        fig = go.Figure()
        for s in ("ssp245", "ssp585"):
            g = v8[v8.scenario == s]
            fig.add_trace(go.Scatter(x=g.year, y=g.climate_ratio_unvalidated, name=C.SCEN_LABEL[s], line=dict(color=C.SCEN_COLOR[s], width=2.2), hovertemplate="%{y:.3f}<extra></extra>"))
        fig.add_hline(y=1, line=dict(color=C.MUTED, width=1, dash="dot"))
        charts.base_layout(fig, "Climate ratio (climate-informed ÷ trend-only, rebased to 2015–25) — UNVALIDATED", "Ratio")
        ui.show(fig, "s_cr")
        s = st.radio("SSP", list(C.SCEN_LABEL), format_func=C.SCEN_LABEL.get, horizontal=True, key="s_cr_s")
        g = v8[(v8.scenario == s) & v8.year.isin([2030, 2050, 2085, 2100])]
        ui.table(pd.DataFrame({"Year": g.year, "η=0.75 headline (kg/ha)": g["tech_anchored_yield_eta0.75_kg_ha"].round(0),
                               "× climate ratio (kg/ha)": g["tech_plus_climate_eta0.75_unvalidated_kg_ha"].round(0), "Ratio": g.climate_ratio_unvalidated.round(3)}))
        ui.note("The ratio comes from a model that failed both expanding-window validation and the 2015–25 hold-out, using modelled (not observed) weather. Treat it as an illustration of the "
                "model's implied sign and size, not as a climate-impact estimate. Ratios near 0.95–1.0 mean a mild negative implied effect, within noise.", warn=True)

    with tabs[4]:
        ui.note("Legacy analyst-multiplier cases (single-model ACCESS-CM2 climate). Low/base/high scale the assumed growth and elasticities by 0.5/1.0/1.5; they are scenario bounds, not confidence intervals, and carry double-counting risk.", warn=True)
        ls = D.legacy_sens()
        s = st.radio("SSP", list(C.SCEN_LABEL), format_func=C.SCEN_LABEL.get, horizontal=True, key="s_leg_s")
        g = ls[ls.scenario == s]
        fig = go.Figure()
        for case, col in (("low_assumption", "#9dc8f7"), ("base_assumption", "#257de0"), ("high_assumption", "#0e3d7e")):
            d = g[g.assumption_case == case]
            fig.add_trace(go.Scatter(x=d.year, y=d.extended_yield_kg_ha, name=case.replace("_", " "), line=dict(color=col, width=2), hovertemplate="%{y:,.0f} kg/ha<extra></extra>"))
        d0 = g[g.assumption_case == "base_assumption"]
        fig.add_trace(go.Scatter(x=d0.year, y=d0.climate_only_yield_kg_ha, name="climate-only (no multipliers)", line=dict(color=C.MUTED, dash="dot")))
        charts.base_layout(fig, f"Legacy assumption cases, {C.SCEN_LABEL[s]}", "Yield (kg/ha)")
        ui.show(fig, "s_leg")

    with tabs[5]:
        m = D.metrics_v7(); bt = D.backtest(); bm = D.backtest_metrics()["metrics"]
        c1, c2 = st.columns([1, 1.2])
        with c1:
            rows = [{"Model": "Trend-only", "Mean MAE": m["trend_only"]["mean_mae_kg_ha"], "Mean RMSE": m["trend_only"]["mean_rmse_kg_ha"]},
                    {"Model": "Climate + trend", "Mean MAE": m["climate_plus_trend"]["mean_mae_kg_ha"], "Mean RMSE": m["climate_plus_trend"]["mean_rmse_kg_ha"]}]
            st.markdown("**Expanding-window validation (1987–2014; 4 folds × 3 test years), kg/ha**")
            ui.table(pd.DataFrame(rows).round(1))
            rows = [{"Predictor": k.replace("_kg_ha", "").replace("_", " "), "MAE": v["mae_kg_ha"], "RMSE": v["rmse_kg_ha"], "Mean error (obs − pred)": v["mean_error_obs_minus_pred_kg_ha"]} for k, v in bm.items()]
            st.markdown("**Hold-out 2015–2025 (models not refitted), kg/ha**")
            ui.table(pd.DataFrame(rows).round(0))
        with c2:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=bt.Year, y=bt.observed_kg_ha, name="Observed", line=dict(color=C.OBS, width=2.4), mode="lines+markers"))
            fig.add_trace(go.Scatter(x=bt.Year, y=bt.trend_only_kg_ha, name="Trend-only (fit 1987–2014)", line=dict(color="#257de0", dash="dot")))
            fig.add_trace(go.Scatter(x=bt.Year, y=bt.climate_informed_ssp245_kg_ha, name="Climate-informed (SSP2-4.5 inputs)", line=dict(color="#f47230", dash="dashdot")))
            charts.base_layout(fig, "Hold-out backtest: both models under-predict", "Yield (kg/ha)", height=360)
            ui.show(fig, "s_bt")
        st.caption("Climate inputs for 2015–25 are CMIP6 scenario medians, not observed weather. Read the climate-informed v7 output and the v8 climate ratio with this in mind.")
