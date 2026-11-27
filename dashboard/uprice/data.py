"""Data loading + integrity checks. Original files are only read, never modified."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from . import config as C


class DataError(RuntimeError):
    """User-presentable data problem."""


@st.cache_resource(show_spinner=False)
def project_root() -> Path:
    return C.find_project_root()


def _path(key: str) -> Path:
    p = project_root() / C.FILES[key]
    if not p.exists():
        raise DataError(f"Required file missing: `{C.FILES[key]}`")
    return p


def _csv(key: str, required: set[str] | None = None, **kw) -> pd.DataFrame:
    try:
        df = pd.read_csv(_path(key), **kw)
    except DataError:
        raise
    except Exception as exc:  # pragma: no cover - defensive
        raise DataError(f"Could not read `{C.FILES[key]}`: {exc}") from exc
    if required and (missing := required - set(df.columns)):
        raise DataError(f"`{C.FILES[key]}` is missing columns: {sorted(missing)}")
    return df


def _json(key: str) -> dict:
    try:
        return json.loads(_path(key).read_text())
    except DataError:
        raise
    except Exception as exc:  # pragma: no cover
        raise DataError(f"Could not parse `{C.FILES[key]}`: {exc}") from exc


# ---- observed ------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def yield_obs() -> pd.DataFrame:
    df = _csv("yield_obs", {"Year", "Area (Ha)", "Production (Tonnes)", C.TARGET})
    return df.sort_values("Year").reset_index(drop=True)


@st.cache_data(show_spinner=False)
def hist_merged() -> pd.DataFrame:
    df = _csv("hist_merged", {"Year", C.TARGET, *C.CLIMATE_VARS})
    return df.sort_values("Year").reset_index(drop=True)


@st.cache_data(show_spinner=False)
def hist_climate() -> pd.DataFrame:
    df = _csv("hist_climate", {"year", *C.CLIMATE_VARS})
    return df.drop(columns=[c for c in ("system:index", ".geo") if c in df.columns]).sort_values("year").reset_index(drop=True)


@st.cache_data(show_spinner=False)
def fert_ha() -> pd.DataFrame:
    df = _csv("fert_ha", {"agricultural_year", "fertilizer_consumption_kg_per_ha"})
    df["year_start"] = df["agricultural_year"].str[:4].astype(int)
    return df


@st.cache_data(show_spinner=False)
def fert_total() -> pd.DataFrame:
    return _csv("fert_total")


# ---- climate -------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def clim_long() -> pd.DataFrame:
    return _csv("clim_long", {"year", "model", "scenario", *C.CLIMATE_VARS}).sort_values(["scenario", "model", "year"]).reset_index(drop=True)


@st.cache_data(show_spinner=False)
def clim_ens() -> pd.DataFrame:
    return _csv("clim_ens", {"scenario", "year", "n_models", "tmean_c_median"}).sort_values(["scenario", "year"]).reset_index(drop=True)


# ---- yield scenarios -----------------------------------------------------------------
@st.cache_data(show_spinner=False)
def yield_v7() -> pd.DataFrame:
    return _csv("yield_v7", {"scenario", "year", "trend_only_yield_kg_ha", "climate_plus_trend_yield_kg_ha"})


@st.cache_data(show_spinner=False)
def v8_annual() -> pd.DataFrame:
    return _csv("v8_annual", {"scenario", "year", "iam_relative_index_2024_1",
                              *[f"tech_anchored_yield_eta{e:.2f}_kg_ha" for e in C.ETAS]})


@st.cache_data(show_spinner=False)
def v8_compare() -> pd.DataFrame:
    return _csv("v8_compare")


@st.cache_data(show_spinner=False)
def v8_audit() -> dict:
    return _json("v8_audit")


@st.cache_data(show_spinner=False)
def iam_yield() -> pd.DataFrame:
    return _csv("iam_yield", {"model", "scenario", "year", "value", "unit"})


@st.cache_data(show_spinner=False)
def backtest() -> pd.DataFrame:
    return _csv("backtest")


@st.cache_data(show_spinner=False)
def backtest_metrics() -> dict:
    return _json("backtest_metrics")


@st.cache_data(show_spinner=False)
def metrics_v7() -> dict:
    return _json("metrics_v7")


@st.cache_data(show_spinner=False)
def legacy_annual() -> pd.DataFrame:
    df = _csv("legacy_annual", {"scenario", "year", "technology_productivity_index_2025_1",
                                "fertilizer_intensity_index_2025_1", "nutrient_use_efficiency_index_2025_1",
                                "agriculture_adjustment_factor", "climate_model_yield_kg_ha", "extended_yield_kg_ha"})
    return df.drop(columns=[c for c in ("system:index", ".geo") if c in df.columns])


@st.cache_data(show_spinner=False)
def legacy_sens() -> pd.DataFrame:
    return _csv("legacy_sens")


# ---- integrity checks ----------------------------------------------------------------
@dataclass
class Check:
    name: str
    ok: bool
    detail: str


@st.cache_data(show_spinner=False)
def integrity_checks() -> list[Check]:
    """Live validation of the loaded data (shown in Methodology → Data integrity)."""
    out: list[Check] = []

    def add(name, ok, detail):
        out.append(Check(name, bool(ok), detail))

    y = yield_obs()
    add("Observed yield: unique years", not y.Year.duplicated().any(), f"{len(y)} rows, {y.Year.min()}–{y.Year.max()}")
    add("Observed yield: no missing values", not y.isna().any().any(), "area, production, yield complete")
    calc = y["Production (Tonnes)"] * 1000 / y["Area (Ha)"]
    add("Observed yield ≈ production/area", (calc - y[C.TARGET]).abs().max() < 1.0,
        f"max |reported − calculated| = {(calc - y[C.TARGET]).abs().max():.2f} kg/ha")

    h = hist_merged()
    add("Historical merge: 28 one-to-one years (1987–2014)", len(h) == 28 and h.Year.min() == 1987 and h.Year.max() == 2014 and not h.Year.duplicated().any(),
        f"{len(h)} rows, {h.Year.min()}–{h.Year.max()}")
    hy = h.set_index("Year")[C.TARGET]
    oy = y.set_index("Year")[C.TARGET].reindex(hy.index)
    add("Merged yield equals observed yield file", (hy == oy).all(), "year-by-year identical")
    hc = hist_climate().set_index("year")[C.CLIMATE_VARS]
    add("Merged climate equals historical climate file", np.allclose(h.set_index("Year")[C.CLIMATE_VARS].values, hc.reindex(h.Year).values),
        "all four indicators identical")

    cl = clim_long()
    add("Climate ensemble members: 5 models × 2 SSPs × 86 years", len(cl) == 860 and cl.groupby(["scenario", "model"]).year.nunique().eq(86).all(),
        f"{len(cl)} rows; years {cl.year.min()}–{cl.year.max()}")
    add("Climate members: no missing / duplicate keys", not cl[C.CLIMATE_VARS].isna().any().any() and not cl.duplicated(["scenario", "model", "year"]).any(), "complete")
    ens = clim_ens()
    rec = cl.groupby(["scenario", "year"])[C.CLIMATE_VARS].median().reset_index().merge(ens, on=["scenario", "year"])
    dev = max((rec[v] - rec[f"{v}_median"]).abs().max() for v in C.CLIMATE_VARS)
    add("Ensemble medians recomputed from member file", dev < 1e-9, f"max deviation {dev:.2e}")

    v7 = yield_v7()
    add("v7 yield scenarios: 2 SSPs × 86 years, no duplicates", len(v7) == 172 and not v7.duplicated(["scenario", "year"]).any(), f"{len(v7)} rows")
    v8 = v8_annual()
    add("v8 scenarios: 2 SSPs × 76 years (2025–2100)", len(v8) == 152 and v8.year.min() == 2025 and v8.year.max() == 2100, f"{len(v8)} rows")
    base = y[y.Year.between(2023, 2025)][C.TARGET].mean()
    add("v8 anchor equals observed 2023–25 mean", abs(v8["base_level_2023_2025_kg_ha"].iloc[0] - base) < 1e-6, f"{base:.2f} kg/ha")
    mono = all((g[f"tech_anchored_yield_eta{e:.2f}_kg_ha"].diff().dropna() > -1e-9).all()
               for _, g in v8.groupby("scenario") for e in C.ETAS)
    add("v8 headline paths non-decreasing (IAM index monotone)", mono, "by construction of the IAM pathways")
    add("v8 eta ordering (0.50 ≤ 0.75 ≤ 1.00 for index ≥ 1)",
        bool(((v8["tech_anchored_yield_eta0.50_kg_ha"] <= v8["tech_anchored_yield_eta0.75_kg_ha"] + 1e-9) &
              (v8["tech_anchored_yield_eta0.75_kg_ha"] <= v8["tech_anchored_yield_eta1.00_kg_ha"] + 1e-9))[v8.iam_relative_index_2024_1 >= 1].all()), "")

    lg = legacy_annual()
    prod = lg.technology_productivity_index_2025_1 * lg.fertilizer_intensity_index_2025_1 ** 0.10 * lg.nutrient_use_efficiency_index_2025_1 ** 0.15
    add("Legacy factor A = Tech × Fert^0.10 × NUE^0.15", np.allclose(prod, lg.agriculture_adjustment_factor), "recomputed from index columns")
    add("Legacy extended yield = climate yield × A", np.allclose(lg.climate_model_yield_kg_ha * lg.agriculture_adjustment_factor, lg.extended_yield_kg_ha), "")

    iam = iam_yield()
    add("IAM cereal-yield: positive values, unit t DM/ha/yr", (iam.value > 0).all() and (iam.unit == "t DM/ha/yr").all(), f"{iam.groupby(['model','scenario']).ngroups} pathways")
    f = fert_ha()
    add("Fertilizer per-ha: 30 agricultural years, 2019–20 missing", len(f) == 30 and f.fertilizer_consumption_kg_per_ha.isna().sum() == 1, "1 missing value (not interpolated)")
    return out
