"""Plotly figure builders. Consistent units, legends and observed/projected styling."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from . import config as C


def base_layout(fig: go.Figure, title: str | None = None, ytitle: str | None = None, xtitle: str | None = "Year", height: int = 430) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, x=0, xanchor="left", font=dict(size=15, color=C.INK)) if title else None,
        height=height, margin=dict(l=10, r=10, t=50 if title else 20, b=95),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#ffffff",
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color=C.INK),
        legend=dict(orientation="h", yanchor="top", y=-0.2 if xtitle else -0.08, x=0, bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
        hovermode="x unified", hoverlabel=dict(bgcolor="#fff", font_size=12, bordercolor=C.GRID),
    )
    fig.update_xaxes(title=xtitle, gridcolor=C.GRID, zeroline=False, linecolor=C.GRID, ticks="outside", tickcolor=C.GRID)
    fig.update_yaxes(title=ytitle, gridcolor=C.GRID, zeroline=False, linecolor=C.GRID)
    return fig


def hex_rgba(h: str, a: float) -> str:
    h = h.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})"


def add_boundary(fig: go.Figure, x: float, label: str, y: float = 1.0) -> None:
    fig.add_vline(x=x, line=dict(color=C.MUTED, width=1, dash="dot"))
    fig.add_annotation(x=x, y=y, yref="paper", text=label, showarrow=False, xanchor="left", yanchor="top",
                       font=dict(size=10, color=C.MUTED), xshift=4)


def band(fig, x, lo, hi, color, name, alpha=0.18, showlegend=True, legendgroup=None):
    fig.add_trace(go.Scatter(x=list(x) + list(x)[::-1], y=list(hi) + list(lo)[::-1], fill="toself",
                             fillcolor=hex_rgba(color, alpha), line=dict(width=0), name=name, hoverinfo="skip",
                             showlegend=showlegend, legendgroup=legendgroup))


def observed_line(fig, x, y, name="Observed (ICAR-IIRR)", unit="kg/ha", markers=True):
    fig.add_trace(go.Scatter(x=x, y=y, name=name, mode="lines+markers" if markers else "lines",
                             line=dict(color=C.OBS, width=2), marker=dict(size=5, color=C.OBS),
                             hovertemplate=f"{name}: %{{y:,.0f}} {unit}<extra></extra>"))


def heatmap_corr(corr: pd.DataFrame, labels: dict[str, str]) -> go.Figure:
    z = corr.values
    names = [labels.get(c, c) for c in corr.columns]
    fig = go.Figure(go.Heatmap(z=z, x=names, y=names, zmin=-1, zmax=1, text=np.round(z, 2), texttemplate="%{text}",
                               colorscale=[[0, "#ec4647"], [0.5, "#efefef"], [1, "#257de0"]], colorbar=dict(title="r", thickness=10),
                               hovertemplate="%{y} × %{x}: r = %{z:.2f}<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    return base_layout(fig, xtitle=None, height=420).update_layout(hovermode="closest")
