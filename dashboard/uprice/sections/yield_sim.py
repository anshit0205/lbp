from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from .. import calc, charts, config as C, data as D, ui

APPROACH = {
    "v8": "IAM-anchored technology pathway (v8 headline)",
    "v8c": "IAM-anchored × climate ratio, η = 0.75 (unvalidated)",
    "trend": "Trend-only Ridge (v7)",
    "clim": "Climate-informed Ridge (v7, failed validation)",
}
SHORT = {"v8": "IAM-anchored", "v8c": "IAM-anchored × climate ratio", "trend": "Trend-only v7", "clim": "Climate-informed v7"}
DASH = {"v8": "dash", "v8c": "longdash", "trend": "dot", "clim": "dashdot"}


def build_long(v7: pd.DataFrame, v8: pd.DataFrame) -> pd.DataFrame:
    """Reshape project outputs to one long table. Values are copied unchanged."""
    parts = []
    for e in C.ETAS:
        d = v8[["scenario", "year", f"tech_anchored_yield_eta{e:.2f}_kg_ha"]].rename(columns={f"tech_anchored_yield_eta{e:.2f}_kg_ha": "kg_ha"})
        d["approach"], d["eta"] = "v8", e; parts.append(d)
    d = v8[["scenario", "year", "tech_plus_climate_eta0.75_unvalidated_kg_ha"]].rename(columns={"tech_plus_climate_eta0.75_unvalidated_kg_ha": "kg_ha"})
    d["approach"], d["eta"] = "v8c", 0.75; parts.append(d)
    for k, col in (("trend", "trend_only_yield_kg_ha"), ("clim", "climate_plus_trend_yield_kg_ha")):
        d = v7[["scenario", "year", col]].rename(columns={col: "kg_ha"}); d["approach"], d["eta"] = k, float("nan"); parts.append(d)
    return pd.concat(parts, ignore_index=True)


def render() -> None:
    ui.header("Future rice-yield simulation",
              "Simulated yield trajectories under the project's climate pathways and agricultural assumptions. Every control below drives the charts and tables.")
    obs, v7, v8 = D.yield_obs(), D.yield_v7(), D.v8_annual()
    long = build_long(v7, v8)
    ui.note(f"{ui.tags('obs')} black line = observed. {ui.tags('sim')} dashed lines = <b>conditional simulations, not forecasts</b>. v8 scenarios start in 2025 (anchored to observed 2023–25); "
            "v7 statistical scenarios start in 2015 and were fitted only on 1987–2014. Approaches differ in method and should not be averaged.")

    r1 = st.columns([1.1, 1.9, 1.3])
    scens = r1[0].multiselect("SSP scenario", list(C.SCEN_LABEL), default=list(C.SCEN_LABEL), format_func=C.SCEN_LABEL.get, key="y_scen")
    appr = r1[1].multiselect("Simulation approach", list(APPROACH), default=["v8", "trend"], format_func=APPROACH.get, key="y_appr")
    etas = r1[2].multiselect("η (technology transfer, v8)", C.ETAS, default=C.ETAS, format_func=lambda e: f"{e:.2f}", key="y_eta",
                             help="Applies to the v8 IAM-anchored approach only. η is a sensitivity exponent, not an estimate.")
    r2 = st.columns([1.6, 1.8, 1.1, 1.0])
    yr = r2[0].slider("Year range", 1987, 2100, (1987, 2100), key="y_yr")
    base_label = r2[1].selectbox("Baseline for % change", list(C.BASELINES), index=1, key="y_base")
    units = r2[2].radio("Units", ["kg/ha", "% vs baseline"], key="y_units", horizontal=False)
    show_obs = r2[3].checkbox("Show observed", True, key="y_obs")
    base = calc.baseline_value(obs, base_label)
    pct = units.startswith("%")
    conv = (lambda v: calc.pct_vs(v, base)) if pct else (lambda v: v)
    yl = "Change vs baseline (%)" if pct else "Rice yield (kg/ha)"
    fmt = "%{y:+.1f}%" if pct else "%{y:,.0f} kg/ha"

    if not scens or not appr:
        st.info("Select at least one SSP and one approach."); return
    if "v8" in appr and not etas:
        st.info("Select at least one η value for the v8 approach.")
    sel = long[long.scenario.isin(scens) & long.approach.isin(appr) & long.year.between(*yr)]
    sel = sel[~((sel.approach == "v8") & ~sel.eta.isin(etas))]

    fig = go.Figure()
    if show_obs:
        o = obs[obs.Year.between(*yr)]
        fig.add_trace(go.Scatter(x=o.Year, y=conv(o[C.TARGET]), name="Observed (ICAR-IIRR)", mode="lines+markers", line=dict(color=C.OBS, width=2), marker=dict(size=5),
                                 hovertemplate=f"Observed: {fmt}<extra></extra>"))
    for s in scens:
        col = C.SCEN_COLOR[s]
        if "v8" in appr and len(etas) >= 2:
            g = sel[(sel.scenario == s) & (sel.approach == "v8")]
            lo = g.groupby("year").kg_ha.min(); hi = g.groupby("year").kg_ha.max()
            if len(lo):
                charts.band(fig, lo.index, conv(lo.values), conv(hi.values), col, f"{C.SCEN_LABEL[s]} v8 η range", legendgroup=s + "v8")
        for (a, e), g in sel[sel.scenario == s].groupby(["approach", "eta"], dropna=False):
            nm = f"{C.SCEN_LABEL[s]} · {SHORT[a]}" + (f" η={e:.2f}" if a == "v8" else "")
            fig.add_trace(go.Scatter(x=g.year, y=conv(g.kg_ha), name=nm, line=dict(color=col, width=2 if a == "v8" else 1.6, dash=DASH[a]),
                                     opacity=1 if a == "v8" else .85, hovertemplate=f"{nm}: {fmt}<extra></extra>"))
    if pct:
        fig.add_hline(y=0, line=dict(color=C.MUTED, width=1))
    if yr[0] < 2014.5 < yr[1]:
        charts.add_boundary(fig, 2014.5, "v7 training ends")
    if yr[0] < C.V8_START < yr[1]:
        charts.add_boundary(fig, C.V8_START, "v8 scenarios start", y=0.93)
    charts.base_layout(fig, "Observed and simulated rice yield, Uttar Pradesh", yl, height=500)
    ui.show(fig, "y_main")
    st.caption(f"Baseline for % change: {base_label} = {base:,.0f} kg/ha. The % view re-expresses the same numbers; nothing is refitted.")

    # KPI strip at a chosen year
    st.markdown("### Year-wise comparison")
    pick = st.multiselect("Years to compare", list(range(2025, 2101, 5)), default=[2030, 2050, 2085, 2100], key="y_pick")
    yrs_ok = [y for y in pick if yr[0] <= y <= yr[1]] or pick
    cmp = long[long.scenario.isin(scens) & long.approach.isin(appr) & long.year.isin(yrs_ok)]
    cmp = cmp[~((cmp.approach == "v8") & ~cmp.eta.isin(etas))].copy()
    if cmp.empty:
        st.info("No data for the chosen years/approaches.")
    else:
        cmp["case"] = cmp.apply(lambda r: f"{SHORT[r.approach]}" + (f" η={r.eta:.2f}" if r.approach == "v8" else ""), axis=1)
        cmp["val"] = conv(cmp.kg_ha.values)
        fig = go.Figure()
        pal = ["#257de0", "#f47230", "#00a07f", "#6a4ce2", "#f2a600", "#ee7fac"]
        for i, (case, g) in enumerate(cmp.groupby("case")):
            g = g.assign(x=g.scenario.map(C.SCEN_LABEL) + " " + g.year.astype(str)).sort_values(["scenario", "year"])
            fig.add_trace(go.Bar(x=g.x, y=g.val, name=case, marker_color=pal[i % len(pal)], hovertemplate=f"{case}: {fmt}<extra></extra>"))
        charts.base_layout(fig, "Simulated yield by SSP, year and approach", yl, xtitle=None, height=400).update_layout(barmode="group", hovermode="closest")
        ui.show(fig, "y_bar")
        wide = cmp.assign(SSP=cmp.scenario.map(C.SCEN_LABEL)).pivot_table(index=["SSP", "year"], columns="case", values="kg_ha").round(0).reset_index().rename(columns={"year": "Year"})
        ui.table(wide)

    st.markdown("### Scenario differences and long-term productivity trend")
    c1, c2 = st.columns(2)
    with c1:
        if {"ssp245", "ssp585"} <= set(scens) and appr:
            f = go.Figure()
            for (a, e), g in sel.groupby(["approach", "eta"], dropna=False):
                p = g.pivot(index="year", columns="scenario", values="kg_ha").dropna()
                if p.empty or not {"ssp245", "ssp585"} <= set(p.columns): continue
                nm = SHORT[a] + (f" η={e:.2f}" if a == "v8" else "")
                f.add_trace(go.Scatter(x=p.index, y=p.ssp585 - p.ssp245, name=nm, line=dict(width=2, dash=DASH[a]), hovertemplate=f"{nm}: %{{y:+,.0f}} kg/ha<extra></extra>"))
            f.add_hline(y=0, line=dict(color=C.MUTED, width=1))
            charts.base_layout(f, "SSP5-8.5 minus SSP2-4.5 (kg/ha)", "Difference (kg/ha)", height=360)
            ui.show(f, "y_diff")
            st.caption("Differences arise from different IAM pathways (v8) or different climate inputs (v7); they are descriptive, not a causal effect of the SSP.")
        else:
            st.info("Select both SSPs to compare scenarios.")
    with c2:
        rows = []
        for (s, a, e), g in sel.groupby(["scenario", "approach", "eta"], dropna=False):
            g = g[g.year >= C.V8_START]
            if g.year.min() != C.V8_START or g.year.max() != 2100: continue
            v0, v1 = g[g.year == C.V8_START].kg_ha.iloc[0], g[g.year == 2100].kg_ha.iloc[0]
            rows.append({"SSP": C.SCEN_LABEL[s], "Approach": SHORT[a] + (f" η={e:.2f}" if a == "v8" else ""), "2025 (kg/ha)": round(v0), "2100 (kg/ha)": round(v1),
                         "Change 2025→2100 (%)": round(calc.pct_vs(v1, v0), 1), "CAGR (%/yr)": round(calc.cagr(v0, v1, 75), 2)})
        st.markdown("**Long-term trend, 2025 → 2100** (requires 2025–2100 in the year range)")
        ui.table(pd.DataFrame(rows)) if rows else st.info("Widen the year range to 2025–2100.")
    out = sel.assign(units="kg/ha").rename(columns={"kg_ha": "yield_kg_ha"})
    ui.csv_button(out, "simulated_yield_selection.csv", "Download selected simulation (CSV)", key="y_dl")
