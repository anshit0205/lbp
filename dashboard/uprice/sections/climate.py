from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from .. import calc, charts, config as C, data as D, ui

PERIODS = {"2030s": (2030, 2039), "2050s": (2050, 2059), "2080s": (2080, 2089)}


def render() -> None:
    ui.header("Future climate projections",
              "June–November climate indicators for Uttar Pradesh from five CMIP6 models under SSP2-4.5 and SSP5-8.5.")
    cl, ens, hc = D.clim_long(), D.clim_ens(), D.hist_climate()
    ui.note(f"{ui.tags('mod')} All series here are model output. The historical baseline comes from <b>ACCESS-CM2 only</b>; the other four models have no historical run in the project, "
            "so anomalies are relative to one model's 1987–2014 mean. Ensemble p10/p90 are descriptive spread across 5 models, <b>not confidence intervals</b>.")
    c1, c2, c3, c4 = st.columns([1.3, 1, 1.3, 1.2])
    var = c1.selectbox("Indicator", C.CLIMATE_VARS, format_func=lambda v: C.CLIMATE_LABELS[v][0], key="c_var")
    scens = c2.multiselect("SSP scenario", list(C.SCEN_LABEL), default=list(C.SCEN_LABEL), format_func=C.SCEN_LABEL.get, key="c_scen")
    models = c3.multiselect("Show individual models", C.MODELS, default=[], key="c_models")
    yr = c4.slider("Year range", 1987, 2100, (1987, 2100), key="c_yr")
    c5, c6, c7 = st.columns(3)
    show_band = c5.checkbox("Ensemble p10–p90 spread", True, key="c_band")
    roll = c6.checkbox("10-year rolling mean (display only)", False, key="c_roll")
    anom = c7.checkbox("Anomaly vs ACCESS-CM2 1987–2014 mean", False, key="c_anom")
    lab, unit = C.CLIMATE_LABELS[var]
    if not scens:
        st.info("Select at least one scenario."); return
    hbase = float(hc[var].mean())
    off = hbase if anom else 0.0
    smooth = (lambda s: s.rolling(10, min_periods=5, center=True).mean()) if roll else (lambda s: s)
    ylab = f"{lab} {'anomaly ' if anom else ''}({unit})"

    fig = go.Figure()
    h = hc[hc.year.between(yr[0], yr[1])]
    if len(h):
        fig.add_trace(go.Scatter(x=h.year, y=smooth(h[var]) - off, name="Historical (ACCESS-CM2, modelled)", line=dict(color=C.MODELLED_HIST, width=2),
                                 hovertemplate=f"Historical: %{{y:,.2f}} {unit}<extra></extra>"))
    for s in scens:
        e = ens[(ens.scenario == s) & ens.year.between(yr[0], yr[1])]
        if e.empty: continue
        col = C.SCEN_COLOR[s]
        if show_band:
            charts.band(fig, e.year, smooth(e[f"{var}_p10"]) - off, smooth(e[f"{var}_p90"]) - off, col, f"{C.SCEN_LABEL[s]} p10–p90", legendgroup=s)
        fig.add_trace(go.Scatter(x=e.year, y=smooth(e[f"{var}_median"]) - off, name=f"{C.SCEN_LABEL[s]} ensemble median", line=dict(color=col, width=2.5),
                                 legendgroup=s, hovertemplate=f"{C.SCEN_LABEL[s]} median: %{{y:,.2f}} {unit}<extra></extra>"))
        for m in models:
            g = cl[(cl.scenario == s) & (cl.model == m) & cl.year.between(yr[0], yr[1])]
            fig.add_trace(go.Scatter(x=g.year, y=smooth(g[var]) - off, name=f"{C.SCEN_LABEL[s]} · {m}", line=dict(color=C.MODEL_COLOR[m], width=1, dash="solid" if s == "ssp245" else "dot"),
                                     opacity=.85, hovertemplate=f"{m}: %{{y:,.2f}} {unit}<extra></extra>"))
    if yr[0] < C.PROJ_START <= yr[1]:
        charts.add_boundary(fig, C.PROJ_START - .5, "historical | projected")
    charts.base_layout(fig, f"{lab}: historical baseline and projected scenarios", ylab, height=470)
    ui.show(fig, "c_main")
    st.caption("Grey = modelled historical period (1987–2014). Coloured = projections (2015–2100). Dotted individual-model lines = SSP5-8.5. "
               "Annual values are strongly affected by internal variability; the ensemble median across five members smooths but does not remove it.")

    st.markdown("### Scenario comparison by period")
    base_ens = ens.copy()
    pm = calc.period_means(base_ens, [f"{var}_median", f"{var}_p10", f"{var}_p90"], PERIODS)
    pm = pm[pm.scenario.isin(scens)]
    left, right = st.columns([1.2, 1])
    with left:
        f = go.Figure()
        f.add_hline(y=0, line=dict(color=C.MUTED, width=1))
        for s in scens:
            g = pm[pm.scenario == s]
            f.add_trace(go.Bar(x=g.period, y=g[f"{var}_median"] - hbase, name=C.SCEN_LABEL[s], marker_color=C.SCEN_COLOR[s],
                               hovertemplate=f"{C.SCEN_LABEL[s]} %{{x}}: %{{y:+,.2f}} {unit}<extra></extra>"))
        charts.base_layout(f, f"Change vs 1987–2014 ACCESS-CM2 mean ({unit})", f"Δ {lab} ({unit})", xtitle="Period (ensemble median, decade mean)").update_layout(barmode="group", hovermode="closest")
        ui.show(f, "c_bar")
    with right:
        t = pm.copy()
        t["Δ vs baseline"] = t[f"{var}_median"] - hbase
        t = t.rename(columns={"scenario": "SSP", f"{var}_median": "Median", f"{var}_p10": "p10", f"{var}_p90": "p90"})
        t["SSP"] = t["SSP"].map(C.SCEN_LABEL)
        ui.table(t[["SSP", "period", "Median", "p10", "p90", "Δ vs baseline"]].round(2))
        st.caption(f"Historical baseline: {hbase:,.2f} {unit} (ACCESS-CM2, 1987–2014 mean).")
    if {"ssp245", "ssp585"} <= set(scens):
        d = pm.pivot(index="period", columns="scenario", values=f"{var}_median")
        st.markdown("**SSP5-8.5 minus SSP2-4.5 (ensemble median):** " + " · ".join(f"{p}: {d.loc[p,'ssp585']-d.loc[p,'ssp245']:+.2f} {unit}" for p in d.index))
    ui.csv_button(pd.concat([ens[(ens.scenario.isin(scens)) & ens.year.between(*yr)][["scenario", "year", f"{var}_median", f"{var}_p10", f"{var}_p90"]]]), f"projection_{var}.csv", key="c_dl")
