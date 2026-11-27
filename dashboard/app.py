"""UP Rice Yield–Climate Scenario Dashboard.

Run:  streamlit run app.py     (from the `dashboard/` folder inside the research project)
Override data location with env var UP_RICE_PROJECT_ROOT.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st

st.set_page_config(page_title="UP Rice Yield · Climate & SSP Scenarios", page_icon="🌾", layout="wide", initial_sidebar_state="expanded")

from uprice import data as D, ui  # noqa: E402
from uprice.sections import adaptation, climate, explorer, historical, methodology, overview, sensitivity, yield_sim  # noqa: E402

SECTIONS = {
    "Executive overview": overview.render,
    "Historical analysis": historical.render,
    "Climate projections": climate.render,
    "Adaptation & SSP assumptions": adaptation.render,
    "Yield simulation": yield_sim.render,
    "Scenarios & sensitivity": sensitivity.render,
    "Data explorer": explorer.render,
    "Methodology & limitations": methodology.render,
}


def main() -> None:
    ui.inject_css()
    with st.sidebar:
        st.markdown("### 🌾 UP Rice · Climate & SSP")
        st.caption("Uttar Pradesh · observed 1987–2025 · scenarios to 2100")
        page = st.radio("Navigate", list(SECTIONS), label_visibility="collapsed", key="nav")
        st.markdown("---")
        st.markdown("**Reading the charts**")
        st.markdown("<span class='tag obs'>OBSERVED</span> solid dark line<br><span class='tag mod'>MODELLED CLIMATE</span> GCM output<br>"
                    "<span class='tag sim'>SIMULATED</span> dashed, conditional<br><span class='tag ass'>ASSUMPTION</span> analyst-set", unsafe_allow_html=True)
        st.markdown("---")
        st.caption("Exploratory conditional scenarios — not forecasts, not causal estimates.")
    try:
        with st.spinner("Loading project data…"):
            D.project_root()
            D.yield_obs()
        SECTIONS[page]()
    except (D.DataError, FileNotFoundError) as exc:
        st.error(f"**Data problem:** {exc}")
        st.info("Place the `dashboard/` folder inside the research project (the folder containing `data/` and `outputs/`), or set `UP_RICE_PROJECT_ROOT`.")
    except Exception as exc:  # noqa: BLE001
        st.error("The section could not be rendered.")
        st.exception(exc)


main()
