from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from .. import calc, charts, config as C, data as D, ui

IAM_COLORS = {"Low - SSP2": "#00a07f", "Medium - SSP2": "#257de0", "High - SSP5": "#f47230", "Medium - SSP3": "#6a4ce2"}


def render() -> None:
    ui.header("Agricultural adaptation and SSP assumptions",
              "How technology and fertilizer assumptions enter the simulation — and what is, and is not, empirically grounded.")
    ui.note("The project contains <b>no state-specific, rice-specific SSP technology or fertilizer trajectory</b>. Technology is represented by an India-wide IAM cereal-yield proxy; "
            "fertilizer is an analyst-set bounded sensitivity. SSP2→RCP4.5 and SSP5→RCP8.5 pairing is a convention, not a derived link.", warn=True)
    t1, t2, t3, t4 = st.tabs(["Technology pathway (v8 headline)", "Fertilizer", "Legacy analyst multipliers", "Evidence base"])
    v8 = D.v8_annual()

    with t1:
        st.latex(r"Y_{UP,s}(t)=Y_{base}\times\left[\frac{P_{IAM,s}(t)}{P_{IAM,s}(2024)}\right]^{\eta},\quad Y_{base}=\overline{Y}_{2023\text{–}25},\ \eta\in\{0.50,0.75,1.00\}")
        st.markdown(f"{ui.tags('ass')} <b>η</b> is the damping/transfer exponent from an India cereal proxy to UP rice. It is <b>not estimated</b> (no India historical rice series in the project) — it is a sensitivity range. "
                    "Climate, input intensification and adaptation are assumed to be already embedded in the IAM pathway, so no extra multipliers are applied.", unsafe_allow_html=True)
        c1, c2 = st.columns([1, 1])
        scens = c1.multiselect("SSP pathway", list(C.SCEN_LABEL), default=list(C.SCEN_LABEL), format_func=C.SCEN_LABEL.get, key="a_scen")
        yr = c2.slider("Year range", 2025, 2100, (2025, 2100), key="a_yr")
        fig = go.Figure()
        for s in scens:
            g = calc.clip_years(v8[v8.scenario == s], "year", yr)
            name = f"{C.SCEN_LABEL[s]} → {g.iam_model.iloc[0]} {g.iam_scenario.iloc[0]}"
            fig.add_trace(go.Scatter(x=g.year, y=g.iam_relative_index_2024_1, name=name, line=dict(color=C.SCEN_COLOR[s], width=2.5),
                                     hovertemplate="Index (2024 = 1): %{y:.3f}<extra></extra>"))
        fig.add_hline(y=1, line=dict(color=C.MUTED, width=1, dash="dot"))
        charts.base_layout(fig, "IAM India cereal-yield pathway, relative to 2024", "Relative index (2024 = 1)")
        ui.show(fig, "a_iam")
        st.caption("5-year IAM points, log-linearly interpolated to annual values (a disclosed interpolation).")
        if scens:
            yrs = [y for y in (2030, 2050, 2085, 2100) if yr[0] <= y <= yr[1]]
            rows = []
            for s in scens:
                for y in yrs:
                    r = v8[(v8.scenario == s) & (v8.year == y)].iloc[0]
                    rows.append({"SSP": C.SCEN_LABEL[s], "Year": y, "IAM index": round(r.iam_relative_index_2024_1, 3),
                                 **{f"η={e:.2f} (kg/ha)": round(r[f"tech_anchored_yield_eta{e:.2f}_kg_ha"]) for e in C.ETAS}})
            ui.table(pd.DataFrame(rows))

    with t2:
        st.markdown("#### Fertilizer in the simulation")
        st.latex(r"F(t)=\min\!\big[(1+g_s)^{\min(t,2050)-2025},\,1+cap_s\big]^{0.10},\quad g_{2.45}=0.1\%,\ g_{5.85}=0.3\%\ \text{p.a.};\ cap=5\%,10\%")
        st.markdown(f"{ui.tags('ass')} Growth rates, caps and the 0.10 elasticity are <b>analyst assumptions</b>. The factor is saved as a separate column "
                    "(<code>fertilizer_sensitivity_factor_not_in_headline</code>) and is <b>not</b> part of the headline, to avoid double counting with IAM input intensification.", unsafe_allow_html=True)
        g = v8[v8.scenario.isin(["ssp245", "ssp585"])]
        fig = go.Figure()
        for s in ("ssp245", "ssp585"):
            d = g[g.scenario == s]
            fig.add_trace(go.Scatter(x=d.year, y=(d.fertilizer_sensitivity_factor_not_in_headline - 1) * 100, name=C.SCEN_LABEL[s], line=dict(color=C.SCEN_COLOR[s], width=2.5),
                                     hovertemplate="%{y:.2f}%<extra></extra>"))
        charts.base_layout(fig, "Fertilizer sensitivity: assumed yield uplift (not in headline)", "Yield uplift (%)")
        ui.show(fig, "a_fert")
        st.caption(f"Maximum uplift anywhere in the horizon: {D.v8_audit()['max_fertilizer_sensitivity_uplift_pct']:.2f}%.")
        ui.note("The historical data cannot test this elasticity. With a time trend included, the log-log elasticity of yield to fertilizer was 0.07 (SE 0.16) and 0.11 (SE 0.26) in first differences "
                "(project review, n = 29): compatible with 0.10, but uninformative.")

    with t3:
        ui.note("<b>Legacy / superseded.</b> These multipliers were applied on top of a trend-fitted model that already embeds technology growth, and start from single-model (ACCESS-CM2) output — "
                "the v8 review flags double counting. Shown for transparency; prefer the v8 pathway.", warn=True)
        st.latex(r"A(t,s)=\mathrm{Tech}(t)\times \mathrm{Fert}(t)^{0.10}\times \mathrm{NUE}(t)^{0.15},\qquad Y_{ext}=Y_{climate}\times A")
        pars = pd.DataFrame({"Parameter": ["Technology growth (%/yr)", "Fertilizer-intensity growth to 2050 (%/yr)", "Fertilizer cap (%)", "Nutrient-use-efficiency growth (%/yr)", "NUE cap (%)", "Fertilizer elasticity", "NUE elasticity"],
                             "SSP2-4.5": [0.40, 0.10, 5, 0.30, 20, 0.10, 0.15], "SSP5-8.5": [0.60, 0.30, 10, 0.50, 30, 0.10, 0.15]})
        ui.table(pars)
        lg = D.legacy_annual(); dec = calc.legacy_decomposition(lg)
        c1, c2 = st.columns([1, 2])
        s = c1.selectbox("SSP", list(C.SCEN_LABEL), format_func=C.SCEN_LABEL.get, key="a_lg_s")
        yr2 = c2.slider("Year range", 2025, 2100, (2025, 2100), key="a_lg_y")
        d = calc.clip_years(dec[dec.scenario == s], "year", yr2)
        comps = ["Technology index", "Fertilizer intensity (^0.10)", "Nutrient-use efficiency (^0.15)"]
        cols = ["#257de0", "#00a07f", "#f2a600"]
        fig = go.Figure()
        for c, col in zip(comps, cols):
            fig.add_trace(go.Scatter(x=d.year, y=d[c], name=c, stackgroup="one", line=dict(width=0.5, color="#fff"), fillcolor=col, hovertemplate="%{y:.2f} pp<extra></extra>"))
        charts.base_layout(fig, f"Assumed multiplier contributions, {C.SCEN_LABEL[s]} (arithmetic split of A − 1)", "Percentage points")
        ui.show(fig, "a_lg")
        st.caption("Exact log-share split of the assumed multiplier. It describes assumptions, not causal contributions to yield.")

    with t4:
        c1, c2 = st.columns(2)
        with c1:
            f = D.fert_ha().copy()
            fig = go.Figure(go.Scatter(x=f.year_start, y=f.fertilizer_consumption_kg_per_ha, mode="lines+markers", line=dict(color=C.OBS, width=2), connectgaps=False,
                                       text=f.agricultural_year, hovertemplate="%{text}: %{y:.1f} kg/ha<extra></extra>", name="UP N+P+K per ha"))
            fig.add_annotation(x=2013, y=138.4, text="2013-14 drop: verify", showarrow=True, ax=40, ay=30, font=dict(size=10))
            fig.add_annotation(x=2019, y=170, text="2019-20 missing", showarrow=False, yshift=-18, font=dict(size=10, color=C.MUTED))
            charts.base_layout(fig, "UP fertilizer use per hectare (all crops, transcribed)", "kg N+P+K per ha", xtitle="Agricultural year (start)").update_layout(showlegend=False)
            ui.show(fig, "a_fh")
            st.caption("All-crop aggregate; not rice-specific. Transcribed from screenshots — the project asks for verification against the original table.")
        with c2:
            ft = D.fert_total().copy()
            fig = go.Figure()
            for k, nm, col in (("N_thousand_tonnes", "N", "#257de0"), ("P_thousand_tonnes", "P", "#f47230"), ("K_thousand_tonnes", "K", "#00a07f")):
                fig.add_trace(go.Bar(x=ft.financial_year, y=ft[k], name=nm, marker_color=col, hovertemplate=f"{nm}: %{{y:,.0f}} kt<extra></extra>"))
            charts.base_layout(fig, "UP total nutrient consumption (all agriculture)", "Thousand tonnes", xtitle="Financial year").update_layout(barmode="stack")
            ui.show(fig, "a_ft")
            st.caption("Different measure from kg/ha; not combined with it.")
        iam = D.iam_yield()
        fig = go.Figure()
        for (m, s), g in iam.groupby(["model", "scenario"]):
            fig.add_trace(go.Scatter(x=g.year, y=g.value, name=f"{m} · {s}", line=dict(color=IAM_COLORS.get(s, C.MUTED), width=2),
                                     hovertemplate="%{y:.2f} t DM/ha<extra></extra>"))
        charts.base_layout(fig, "India cereal yield, IAM pathways (context; proxy only)", "t DM/ha/yr")
        ui.show(fig, "a_iam_all")
        st.caption("Aggregate cereals in dry matter, not rice. v8 uses only WITCH Medium-SSP2 and High-SSP5. WITCH Low-SSP2 and REMIND-MAgPIE SSP3 are in the data but unused. Prerelease explorer data should be independently verified.")
