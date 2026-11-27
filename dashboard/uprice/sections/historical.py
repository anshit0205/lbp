from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from .. import calc, charts, config as C, data as D, ui


def render() -> None:
    ui.header("Historical agricultural and climate analysis",
              "Observed rice statistics alongside the modelled historical climate used to fit the yield models.")
    obs, hm = D.yield_obs(), D.hist_merged()
    ui.note(f"{ui.tags('obs')} yield, area, production (ICAR-IIRR). &nbsp; {ui.tags('mod')} rainfall/temperature indicators are the "
            "<b>ACCESS-CM2 historical simulation</b> (NASA NEX-GDDP-CMIP6), <i>not</i> weather observations.")
    t1, t2, t3 = st.tabs(["Yield, area & production", "Modelled historical climate", "Climate–yield relationships"])

    with t1:
        yr = ui.year_slider("Year range", int(obs.Year.min()), int(obs.Year.max()), key="h_yr1")
        g = calc.clip_years(obs, "Year", yr)
        show_trend = st.checkbox("Show linear trend (OLS) over selected years", True, key="h_trend")
        fig = go.Figure()
        charts.observed_line(fig, g.Year, g[C.TARGET])
        if show_trend and len(g) > 2:
            s, i = calc.linear_slope(g.Year, g[C.TARGET])
            fig.add_trace(go.Scatter(x=g.Year, y=s * g.Year + i, name=f"Linear trend ({s:.1f} kg/ha/yr)", line=dict(color=C.ACCENT, dash="dash", width=1.5)))
        if yr[0] <= 2014 < yr[1]:
            charts.add_boundary(fig, 2014.5, "end of model-training period")
        charts.base_layout(fig, "Rice yield, Uttar Pradesh (observed)", "Yield (kg/ha)")
        ui.show(fig, "h_yield")
        c1, c2 = st.columns(2)
        for col, name, unit, scale in ((c1, "Area (Ha)", "Mha", 1e6), (c2, "Production (Tonnes)", "Mt", 1e6)):
            f = go.Figure(go.Bar(x=g.Year, y=g[name] / scale, marker_color="#8a9a94", hovertemplate=f"%{{y:.2f}} {unit}<extra></extra>", name=name))
            charts.base_layout(f, f"Rice {'area' if 'Area' in name else 'production'} (observed)", f"{unit}", height=300).update_layout(showlegend=False)
            with col:
                ui.show(f, f"h_{name[:4]}")
        ui.note("Data-quality flags worth noting (observed series, unaltered here): area rises ~27% from 2023 to 2024 (5.77 → 7.35 Mha) while yield barely changes; "
                "and yield steps up by ~420 kg/ha between 2017 and 2018. Neither is explained in the project documentation; verify against the source before publication.", warn=True)

    with t2:
        c1, c2 = st.columns([1, 1])
        var = c1.selectbox("Indicator", C.CLIMATE_VARS, format_func=lambda v: f"{C.CLIMATE_LABELS[v][0]} ({C.CLIMATE_LABELS[v][1]})", key="h_var")
        yr = c2.slider("Year range", 1987, 2014, (1987, 2014), key="h_yr2")
        hc = D.hist_climate(); g = hc[hc.year.between(*yr)]
        lab, unit = C.CLIMATE_LABELS[var]
        fig = go.Figure(go.Scatter(x=g.year, y=g[var], mode="lines+markers", name="ACCESS-CM2 historical (modelled)",
                                   line=dict(color=C.MODELLED_HIST, width=2), marker=dict(size=5),
                                   hovertemplate=f"%{{y:,.2f}} {unit}<extra></extra>"))
        if len(g) > 2:
            s, i = calc.linear_slope(g.year, g[var])
            fig.add_trace(go.Scatter(x=g.year, y=s * g.year + i, name=f"Linear trend ({s:+.3g} {unit}/yr)", line=dict(color=C.ACCENT, dash="dash")))
        charts.base_layout(fig, f"{lab}, June–November (modelled, UP mean)", f"{lab} ({unit})")
        ui.show(fig, "h_clim")
        st.caption("June 1 – Nov 30 window; spatial mean over Uttar Pradesh. Hot/heavy-rain day counts are grid-cell averages and can be fractional. Thresholds (30 °C, 50 mm/day) are diagnostic, not agronomic damage thresholds.")
        stats = hc[C.CLIMATE_VARS].describe().T[["mean", "std", "min", "max"]].round(2)
        stats.insert(0, "indicator", [f"{C.CLIMATE_LABELS[v][0]} ({C.CLIMATE_LABELS[v][1]})" for v in stats.index])
        ui.table(stats.reset_index(drop=True))

    with t3:
        c1, c2, c3 = st.columns([1.2, 1, 1])
        var = c1.selectbox("Climate indicator", C.CLIMATE_VARS, index=1, format_func=lambda v: C.CLIMATE_LABELS[v][0], key="h_var3")
        detr = c2.checkbox("Detrend both series (diagnostic)", False, key="h_detr",
                           help="Removes a linear time trend from yield and climate before correlating. Dashboard-derived diagnostic; not part of the original project outputs.")
        yr = c3.slider("Years", 1987, 2014, (1987, 2014), key="h_yr3")
        g = hm[hm.Year.between(*yr)]
        x, y = g[var].values, g[C.TARGET].values
        if detr:
            x, y = calc.detrend(g.Year.values, x), calc.detrend(g.Year.values, y)
        res = calc.pearson_ci(x, y)
        lab, unit = C.CLIMATE_LABELS[var]
        left, right = st.columns([1.3, 1])
        with left:
            fig = go.Figure(go.Scatter(x=x, y=y, mode="markers+text", text=g.Year.astype(str).str[-2:], textposition="top center", textfont=dict(size=9, color=C.MUTED),
                                       marker=dict(size=9, color=g.Year, colorscale=[[0, "#cce3fd"], [1, "#0e3d7e"]], colorbar=dict(title="Year", thickness=8), line=dict(width=1, color="#fff")),
                                       hovertemplate=f"{lab}: %{{x:.2f}}<br>Yield: %{{y:,.0f}}<extra></extra>", name="Years"))
            if len(x) > 2:
                s, i = calc.linear_slope(x, y); xs = np.array([x.min(), x.max()])
                fig.add_trace(go.Scatter(x=xs, y=s * xs + i, mode="lines", line=dict(color=C.ACCENT, dash="dash"), name="OLS fit"))
            charts.base_layout(fig, f"Yield vs {lab.lower()}" + (" (detrended residuals)" if detr else ""),
                               ("Yield residual (kg/ha)" if detr else "Yield (kg/ha)"), xtitle=f"{lab} ({unit})" + (" residual" if detr else "")).update_layout(hovermode="closest")
            ui.show(fig, "h_scatter")
        with right:
            st.metric("Pearson r", f"{res['r']:+.2f}")
            st.caption(f"n = {res['n']} years · 95% CI (Fisher z) [{res['lo']:+.2f}, {res['hi']:+.2f}] · "
                       + ("interval excludes 0" if res["significant_95"] else "interval includes 0"))
            ui.note("Climate series are <b>modelled</b>: year-to-year GCM output is not synchronised with real weather (project's own ERA5-Land check: r = −0.106 for temperature). "
                    "A correlation here is not evidence of a physical climate effect. Yield and temperature both trend upward, so raw correlations are trend-driven.", warn=True)
        cm = hm[[C.TARGET, *C.CLIMATE_VARS]].copy()
        if detr:
            cm = cm.apply(lambda s: pd.Series(calc.detrend(hm.Year.values, s.values), index=s.index))
        labels = {C.TARGET: "Yield", **{k: v[0] for k, v in C.CLIMATE_LABELS.items()}}
        ui.show(charts.heatmap_corr(cm.corr(), labels), "h_heat")
        st.caption("Pairwise Pearson correlations over 1987–2014 (n = 28)" + (", linearly detrended." if detr else ", matching the project's correlation_matrix.csv."))
