"""Sectors page: time series and rankings of UK sector emissions."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.theme import SECTOR_COLOURS, apply_theme, header

st.set_page_config(page_title="Sectors | UK Emissions", page_icon="🏭", layout="wide")
apply_theme()
header(
    "Sectors",
    "Which parts of the UK economy emit, how that has shifted over time, "
    "and which industries are intensive per pound of output.",
)

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"


@st.cache_data(show_spinner=False)
def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    return (
        pd.read_parquet(PROCESSED / "sector_emissions.parquet"),
        pd.read_parquet(PROCESSED / "sector_intensity.parquet"),
    )


sectors, intensity = load()

# --------------------------------------------------------------------------- #
# Time series (stacked area)                                                  #
# --------------------------------------------------------------------------- #

st.markdown("## How the sectoral mix has changed since 1990")

st.markdown(
    "Stacked annual emissions by sector. The clearest movement is the collapse "
    "of energy supply emissions as coal exited the power mix. Transport, which "
    "barely fell over the same period, is now the largest source."
)

pivot = sectors.pivot_table(
    index="year", columns="sector", values="mtco2e", aggfunc="sum"
).sort_index()
sectors_in_order = [
    "Energy supply", "Transport", "Industry", "Buildings and product uses",
    "Agriculture", "Waste", "Fuel supply", "LULUCF",
]
sectors_present = [s for s in sectors_in_order if s in pivot.columns]

fig = go.Figure()
for sector in sectors_present:
    fig.add_trace(
        go.Scatter(
            x=pivot.index, y=pivot[sector],
            name=sector,
            stackgroup="ghg",
            mode="lines",
            line=dict(width=0.5, color=SECTOR_COLOURS.get(sector, "#888")),
            fillcolor=SECTOR_COLOURS.get(sector, "#888"),
            hovertemplate=f"<b>{sector}</b><br>%{{x}}: %{{y:.1f}} MtCO₂e<extra></extra>",
        )
    )
fig.update_layout(
    title="UK GHG emissions by sector (MtCO₂e)",
    xaxis_title="Year",
    yaxis_title="MtCO₂e",
    height=480,
    hovermode="x unified",
)
st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------------------------------- #
# Change since baseline                                                       #
# --------------------------------------------------------------------------- #

st.markdown("## Reductions, sector by sector")

st.markdown(
    "Percentage change in emissions since 1990 by sector. The disparity between "
    "decarbonising electricity and stubborn transport is the story behind UK "
    "Net Zero strategy debates."
)

baseline_year = int(pivot.index.min())
latest_year = int(pivot.index.max())

# Filter to years present in the data
if baseline_year in pivot.index and latest_year in pivot.index:
    base = pivot.loc[baseline_year, sectors_present]
    latest = pivot.loc[latest_year, sectors_present]
    change = ((latest - base) / base.replace(0, pd.NA) * 100).dropna()
    change = change.sort_values()

    fig = go.Figure(
        go.Bar(
            x=change.values, y=change.index,
            orientation="h",
            marker_color=["#009E73" if v < 0 else "#D55E00" for v in change.values],
            text=[f"{v:+.0f}%" for v in change.values],
            textposition="outside",
            hovertemplate=(
                "<b>%{y}</b><br>"
                f"{baseline_year}: %{{customdata[0]:.1f}} MtCO₂e<br>"
                f"{latest_year}: %{{customdata[1]:.1f}} MtCO₂e<br>"
                "Change: %{x:+.0f}%<extra></extra>"
            ),
            customdata=list(zip(base[change.index], latest[change.index])),
        )
    )
    fig.update_layout(
        title=f"Change in sector emissions, {baseline_year} to {latest_year}",
        xaxis_title="% change",
        yaxis_title="",
        height=420,
        showlegend=False,
    )
    fig.add_vline(x=0, line_color="#1A1A1A", line_width=1)
    st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------------------------------- #
# Intensity ranking                                                           #
# --------------------------------------------------------------------------- #

st.markdown("## Emissions intensity by industry")
st.markdown(
    "Tonnes of CO₂-equivalent emitted per million pounds of gross value added. "
    "An intensity view normalises for industry size and lets us see which "
    "industries are inherently carbon-heavy versus those that have decarbonised "
    "per unit of output. Source: ONS Atmospheric Emissions accounts."
)

show_top_n = st.slider("Show top N industries", min_value=5, max_value=20, value=10)
ranked = intensity.sort_values("tco2e_per_gbp_m", ascending=False).head(show_top_n)
ranked = ranked.sort_values("tco2e_per_gbp_m", ascending=True)  # for plot

fig = go.Figure(
    go.Bar(
        x=ranked["tco2e_per_gbp_m"], y=ranked["sic_section"],
        orientation="h",
        marker_color="#0E3B43",
        hovertemplate="<b>%{y}</b><br>%{x:,.1f} tCO₂e per £m GVA<extra></extra>",
        text=[f"{v:,.0f}" for v in ranked["tco2e_per_gbp_m"]],
        textposition="outside",
    )
)
fig.update_layout(
    title=f"Top {show_top_n} industries by GHG intensity (tCO₂e per £m GVA), 2023",
    xaxis_title="tCO₂e per £m of gross value added",
    yaxis_title="",
    height=max(360, 30 * show_top_n),
    showlegend=False,
)
st.plotly_chart(fig, use_container_width=True)
