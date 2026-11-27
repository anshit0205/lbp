"""Pure calculation helpers (no Streamlit, no plotting)."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from . import config as C


def baseline_value(obs: pd.DataFrame, label: str) -> float:
    _, a, b = C.BASELINES[label]
    return float(obs[obs.Year.between(a, b)][C.TARGET].mean())


def pct_vs(value, base):
    return (np.asarray(value, dtype=float) / base - 1.0) * 100.0


def linear_slope(x, y) -> tuple[float, float]:
    """OLS slope and intercept."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    m = ~(np.isnan(x) | np.isnan(y))
    s, i = np.polyfit(x[m], y[m], 1)
    return float(s), float(i)


def detrend(x, y_vals) -> np.ndarray:
    s, i = linear_slope(x, y_vals)
    return np.asarray(y_vals, float) - (s * np.asarray(x, float) + i)


def pearson_ci(x, y, level_z: float = 1.96) -> dict:
    """Pearson r with Fisher-z 95% CI. Descriptive; n is small."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    m = ~(np.isnan(x) | np.isnan(y)); x, y = x[m], y[m]
    n = len(x)
    r = float(np.corrcoef(x, y)[0, 1])
    if n > 3 and abs(r) < 1:
        z = math.atanh(r); se = 1 / math.sqrt(n - 3)
        lo, hi = math.tanh(z - level_z * se), math.tanh(z + level_z * se)
    else:
        lo = hi = float("nan")
    return {"r": r, "n": n, "lo": lo, "hi": hi, "significant_95": (lo > 0 or hi < 0) if n > 3 else False}


def cagr(v0: float, v1: float, years: int) -> float:
    return ((v1 / v0) ** (1 / years) - 1) * 100 if v0 > 0 and years > 0 else float("nan")


def legacy_decomposition(lg: pd.DataFrame) -> pd.DataFrame:
    """Exact log-share split of the legacy multiplier A = Tech × Fert^eF × NUE^eN.

    Returns percentage-point contributions to (A − 1)·100. This is arithmetic on assumed
    multipliers, NOT causal attribution.
    """
    d = lg[["scenario", "year"]].copy()
    parts = {
        "Technology index": np.log(lg.technology_productivity_index_2025_1),
        "Fertilizer intensity (^0.10)": 0.10 * np.log(lg.fertilizer_intensity_index_2025_1),
        "Nutrient-use efficiency (^0.15)": 0.15 * np.log(lg.nutrient_use_efficiency_index_2025_1),
    }
    total_log = sum(parts.values())
    total_pp = (np.exp(total_log) - 1) * 100
    for k, v in parts.items():
        share = np.where(total_log.abs() > 1e-12, v / total_log.replace(0, np.nan), 0.0)
        d[k] = np.nan_to_num(share) * total_pp
    d["Total adjustment (%)"] = total_pp
    return d


def fertilizer_effect_kg(yield_kg: pd.Series, factor: pd.Series) -> pd.Series:
    """Dashboard-derived: kg/ha added if the v8 bounded fertilizer factor were applied."""
    return yield_kg * (factor - 1.0)


def clip_years(df: pd.DataFrame, col: str, yr: tuple[int, int]) -> pd.DataFrame:
    return df[df[col].between(yr[0], yr[1])]


def period_means(df: pd.DataFrame, value_cols, periods: dict[str, tuple[int, int]], by="scenario", year="year") -> pd.DataFrame:
    rows = []
    for key, g in df.groupby(by):
        for p, (a, b) in periods.items():
            s = g[g[year].between(a, b)]
            if len(s):
                rows.append({by: key, "period": p, **{c: s[c].mean() for c in value_cols}})
    return pd.DataFrame(rows)
