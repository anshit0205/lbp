"""Styling and small UI helpers."""
from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from . import config as C

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:wght@500;600&display=swap');
html, body, [class*="css"], .stApp {{ font-family: 'Inter', -apple-system, 'Segoe UI', Roboto, sans-serif; color: {C.INK}; }}
.block-container {{ padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1280px; }}
h1, h2, h3 {{ font-family: 'Source Serif 4', Georgia, serif; letter-spacing: -0.01em; color: {C.INK}; }}
h1 {{ font-size: 1.9rem !important; margin-bottom: .1rem; }}
h2 {{ font-size: 1.35rem !important; }} h3 {{ font-size: 1.1rem !important; }}
section[data-testid="stSidebar"] {{ background: #12302a; }}
section[data-testid="stSidebar"] * {{ color: #dfeae5; }}
section[data-testid="stSidebar"] hr {{ border-color: rgba(255,255,255,.12); }}
section[data-testid="stSidebar"] div[role="radiogroup"] label {{ padding: .38rem .6rem; border-radius: 8px; margin-bottom: 2px; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{ background: rgba(255,255,255,.07); }}
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"],
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{ background: rgba(255,255,255,.14); }}
section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {{ display: none; }}
.kpi {{ background: #fff; border: 1px solid {C.GRID}; border-radius: 12px; padding: .9rem 1rem .8rem; height: 100%;
        box-shadow: 0 1px 2px rgba(20,40,35,.04); }}
.kpi .lab {{ font-size: .72rem; text-transform: uppercase; letter-spacing: .06em; color: {C.MUTED}; font-weight: 600; }}
.kpi .val {{ font-family: 'Source Serif 4', Georgia, serif; font-size: 1.65rem; font-weight: 600; line-height: 1.25; margin-top: .15rem; }}
.kpi .sub {{ font-size: .78rem; color: {C.MUTED}; margin-top: .1rem; }}
.kpi.obs {{ border-top: 3px solid {C.OBS}; }} .kpi.proj {{ border-top: 3px solid #f47230; }}
.kpi.clim {{ border-top: 3px solid #257de0; }} .kpi.neutral {{ border-top: 3px solid {C.ACCENT}; }}
.tag {{ display:inline-block; font-size:.68rem; font-weight:600; padding:.08rem .5rem; border-radius:999px; margin-right:.3rem; letter-spacing:.03em; }}
.tag.obs {{ background:#e6ebe8; color:{C.INK}; }} .tag.mod {{ background:#e1ecfa; color:#174f94; }}
.tag.sim {{ background:#fde9dd; color:#a2400f; }} .tag.ass {{ background:#f6efd5; color:#6b5200; }}
.note {{ border-left: 3px solid {C.ACCENT}; background: #eef4f1; padding: .6rem .9rem; border-radius: 0 8px 8px 0; font-size: .88rem; margin: .5rem 0 1rem; }}
.warn {{ border-left: 3px solid #d28e05; background: #fbf5e4; padding: .6rem .9rem; border-radius: 0 8px 8px 0; font-size: .88rem; margin: .5rem 0 1rem; }}
.sub-lead {{ color: {C.MUTED}; font-size: .98rem; margin: 0 0 1rem; max-width: 62rem; }}
.flow {{ display:flex; flex-wrap:wrap; gap:.4rem; align-items:center; margin:.4rem 0 1rem; }}
.flow .step {{ background:#fff; border:1px solid {C.GRID}; border-radius:8px; padding:.35rem .65rem; font-size:.8rem; font-weight:500; }}
.flow .arrow {{ color:{C.MUTED}; }}
.stTabs [data-baseweb="tab-list"] {{ gap: 4px; border-bottom: 1px solid {C.GRID}; }}
.stTabs [data-baseweb="tab"] {{ padding: .45rem .9rem; font-weight: 500; }}
div[data-testid="stMetric"] {{ background:#fff; border:1px solid {C.GRID}; border-radius:10px; padding:.5rem .8rem; }}
footer {{ visibility: hidden; }}
@media (max-width: 800px) {{ .kpi .val {{ font-size: 1.3rem; }} .block-container {{ padding-left: 1rem; padding-right: 1rem; }} }}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def header(title: str, lead: str) -> None:
    st.markdown(f"# {title}")
    st.markdown(f"<p class='sub-lead'>{lead}</p>", unsafe_allow_html=True)


def kpi(label: str, value: str, sub: str = "", kind: str = "neutral") -> str:
    return (f"<div class='kpi {kind}'><div class='lab'>{html.escape(label)}</div>"
            f"<div class='val'>{value}</div><div class='sub'>{sub}</div></div>")


def kpi_row(items: list[tuple]) -> None:
    cols = st.columns(len(items))
    for col, it in zip(cols, items):
        col.markdown(kpi(*it), unsafe_allow_html=True)


def note(text: str, warn: bool = False) -> None:
    st.markdown(f"<div class='{'warn' if warn else 'note'}'>{text}</div>", unsafe_allow_html=True)


def tags(*kinds: str) -> str:
    names = {"obs": "OBSERVED", "mod": "MODELLED CLIMATE", "sim": "SIMULATED SCENARIO", "ass": "ASSUMPTION"}
    return "".join(f"<span class='tag {k}'>{names[k]}</span>" for k in kinds)


def show(fig, key: str | None = None) -> None:
    """Render Plotly figure, compatible across Streamlit versions."""
    try:
        st.plotly_chart(fig, width="stretch", key=key, config={"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]})
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, key=key, config={"displaylogo": False})


def table(df: pd.DataFrame, **kw) -> None:
    try:
        st.dataframe(df, width="stretch", hide_index=True, **kw)
    except TypeError:
        st.dataframe(df, use_container_width=True, hide_index=True, **kw)


def csv_button(df: pd.DataFrame, name: str, label: str = "Download CSV", key: str | None = None) -> None:
    st.download_button(label, df.to_csv(index=False).encode("utf-8"), file_name=name, mime="text/csv", key=key)


def year_slider(label: str, lo: int, hi: int, default: tuple[int, int] | None = None, key: str | None = None):
    return st.slider(label, lo, hi, default or (lo, hi), key=key)
