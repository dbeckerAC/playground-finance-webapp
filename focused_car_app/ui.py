from __future__ import annotations

from collections.abc import Iterable
from html import escape

import plotly.graph_objects as go
import streamlit as st

from focused_car_app.types import TimeSeriesPoint


def eur(value: float) -> str:
    return f"{value:,.0f} EUR".replace(",", ".")


def comparison_table(rows: list[tuple[str, float | str]]) -> None:
    st.markdown(
        """
        <style>
        .finance-table { border-collapse: collapse; margin: 0.25rem 0 1.25rem; width: 100%; }
        .finance-table td { border-bottom: 1px solid rgba(49, 51, 63, 0.12); padding: 0.55rem 0.25rem; vertical-align: top; }
        .finance-table tr:last-child td { border-bottom: 0; }
        .finance-table .label { color: rgba(49, 51, 63, 0.82); font-size: 0.95rem; line-height: 1.3; }
        .finance-table .value { color: rgb(49, 51, 63); font-size: 1rem; font-weight: 650; line-height: 1.3; text-align: right; white-space: nowrap; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    body = []
    for label, value in rows:
        shown_value = eur(value) if isinstance(value, (float, int)) else value
        body.append(
            "<tr>"
            f'<td class="label">{escape(label)}</td>'
            f'<td class="value">{escape(shown_value)}</td>'
            "</tr>"
        )
    st.markdown(f'<table class="finance-table"><tbody>{"".join(body)}</tbody></table>', unsafe_allow_html=True)


def line_chart(series: list[TimeSeriesPoint], keys: list[str], title: str) -> go.Figure:
    fig = go.Figure()
    years = [point.year for point in series]
    for key in keys:
        fig.add_trace(
            go.Scatter(
                x=years,
                y=[point.values.get(key, 0.0) for point in series],
                mode="lines+markers",
                name=key,
            )
        )
    fig.update_layout(
        title=title,
        xaxis_title="Jahr",
        yaxis_title="EUR",
        hovermode="x unified",
        legend_title=None,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig


def banded_line_chart(
    series: list[TimeSeriesPoint],
    bands: dict[str, tuple[list[float], list[float]]],
    keys: list[str],
    title: str,
) -> go.Figure:
    colors = {
        "Kaufen: Restwert + Depot": ("rgba(0, 102, 204, 1.0)", "rgba(0, 102, 204, 0.14)"),
        "Leasing: Depotwert": ("rgba(30, 136, 229, 1.0)", "rgba(30, 136, 229, 0.14)"),
    }
    fig = go.Figure()
    years = [point.year for point in series]

    for key in keys:
        line_color, fill_color = colors.get(key, ("rgba(80,80,80,1.0)", "rgba(80,80,80,0.14)"))
        if key in bands:
            lows, highs = bands[key]
            fig.add_trace(
                go.Scatter(
                    x=years,
                    y=lows,
                    mode="lines",
                    line=dict(width=0),
                    hoverinfo="skip",
                    showlegend=False,
                    name=f"{key} Untergrenze",
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=years,
                    y=highs,
                    mode="lines",
                    fill="tonexty",
                    fillcolor=fill_color,
                    line=dict(width=0),
                    hoverinfo="skip",
                    showlegend=False,
                    name=f"{key} Obergrenze",
                )
            )
        fig.add_trace(
            go.Scatter(
                x=years,
                y=[point.values.get(key, 0.0) for point in series],
                mode="lines+markers",
                name=key,
                line=dict(color=line_color, width=3),
            )
        )

    fig.update_layout(
        title=title,
        xaxis_title="Jahr",
        yaxis_title="EUR",
        hovermode="x unified",
        legend_title=None,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig


def render_formula_block(formulas: Iterable[tuple[str, str]]) -> None:
    with st.expander("Formeln", expanded=True):
        for title, formula in formulas:
            st.caption(title)
            st.latex(formula)
