from __future__ import annotations

import pandas as pd
import streamlit as st

from .. import metadata as M, ui


def render() -> None:
    ui.header("Data explorer", "Inspect, filter and download the datasets behind every chart. Files are shown exactly as stored in the project (technical Earth Engine columns dropped where noted).")
    key = st.selectbox("Dataset", list(M.REGISTRY), format_func=lambda k: M.REGISTRY[k][0], key="e_ds")
    label, loader, kind, desc = M.REGISTRY[key]
    df = loader().copy()
    st.markdown(f"**Type:** `{kind}` — {desc}")
    ycol = next((c for c in ("Year", "year", "year_start") if c in df.columns), None)
    f = st.columns(3)
    out = df
    if ycol:
        lo, hi = int(df[ycol].min()), int(df[ycol].max())
        yr = f[0].slider("Year range", lo, hi, (lo, hi), key=f"e_yr_{key}") if lo < hi else (lo, hi)
        out = out[out[ycol].between(*yr)]
    if "scenario" in df.columns:
        opts = sorted(df["scenario"].dropna().unique())
        sel = f[1].multiselect("Scenario", opts, default=opts, key=f"e_sc_{key}")
        out = out[out["scenario"].isin(sel)]
    if "model" in df.columns:
        opts = sorted(df["model"].dropna().unique())
        sel = f[2].multiselect("Model", opts, default=opts, key=f"e_mo_{key}")
        out = out[out["model"].isin(sel)]
    c1, c2, c3 = st.columns(3)
    c1.metric("Rows (filtered / total)", f"{len(out):,} / {len(df):,}")
    c2.metric("Columns", len(df.columns))
    c3.metric("Missing cells", int(out.isna().sum().sum()))
    ui.table(out)
    ui.csv_button(out, f"{key}_filtered.csv", "Download filtered CSV", key=f"e_dl_{key}")
    st.markdown("#### Column descriptions")
    rows = [{"column": c, "description": M.COL.get(c, ("(no description recorded in project codebook)", "—"))[0],
             "unit": M.COL.get(c, ("", "—"))[1], "dtype": str(df[c].dtype)} for c in df.columns]
    ui.table(pd.DataFrame(rows))
    st.markdown("#### Source and transformation notes")
    st.markdown(
        "- **Yield:** ICAR-IIRR Rice APY Dashboard, normalised to 1987–2025; export date/version/licence not stored in the CSV.\n"
        "- **Climate:** NASA NEX-GDDP-CMIP6 via Google Earth Engine; June 1–Dec 1 (exclusive); UP polygon (FAO GAUL 2025); precipitation × 86,400; Kelvin → °C; threshold-day counts averaged spatially.\n"
        "- **Ensemble:** across-model median/p10/p90 per scenario-year (5 models). **IAM:** IIASA ScenarioMIP explorer, India `Yield|Cropland|Cereals`.\n"
        "- **Fertilizer:** user transcription of RBI/DESagri tables (verify before publication).")
