"""
UK Corporate & National Emissions Dashboard.

Entry point. Streamlit auto-discovers pages in the ./pages/ folder; this
file is the landing page and project intro.

Run locally:
    streamlit run app.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.theme import COMPANY_SECTOR_COLOURS, SECTOR_COLOURS, apply_theme, header

# --------------------------------------------------------------------------- #
# Page configuration                                                          #
# --------------------------------------------------------------------------- #

st.set_page_config(
    page_title="UK Emissions Dashboard",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_theme()

PROCESSED = Path(__file__).resolve().parent / "data" / "processed"


# --------------------------------------------------------------------------- #
# Data loaders (cached)                                                       #
# --------------------------------------------------------------------------- #

@st.cache_data(show_spinner=False)
def load_national() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "national_emissions.parquet")


@st.cache_data(show_spinner=False)
def load_sectors() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "sector_emissions.parquet")


@st.cache_data(show_spinner=False)
def load_companies() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "companies.parquet")


# --------------------------------------------------------------------------- #
# Sidebar                                                                     #
# --------------------------------------------------------------------------- #

with st.sidebar:
    st.markdown("## UK Emissions Dashboard")
    st.markdown(
        "An analysis of UK national and corporate greenhouse gas emissions, "
        "from territorial sources through to FTSE 100 corporate disclosures."
    )
    st.markdown("---")
    st.markdown("**Built by**")
    st.markdown("[Mithila D.](https://www.linkedin.com/in/mithila-r)")
    st.markdown(
        "[GitHub repository](https://github.com/mithrdd/uk-emissions-dashboard)"
    )
    st.markdown("---")
    st.caption(
        "Data sources: DESNZ, ONS, Our World in Data, and corporate "
        "annual reports. See **Methodology** for full citations."
    )


# --------------------------------------------------------------------------- #
# Hero                                                                        #
# --------------------------------------------------------------------------- #

header(
    "UK Emissions",
    "From territory to corporate. A 33-year view of how the United Kingdom and "
    "its largest listed companies report greenhouse gas emissions.",
)


# --------------------------------------------------------------------------- #
# Headline metrics                                                            #
# --------------------------------------------------------------------------- #

national = load_national()
companies = load_companies()

terr = national[national["scope_type"] == "Territorial GHG"].sort_values("year")
latest_terr = terr.iloc[-1]
earliest_terr = terr.iloc[0]
pct_change = (latest_terr["mtco2e"] - earliest_terr["mtco2e"]) / earliest_terr["mtco2e"] * 100

c1, c2, c3, c4 = st.columns(4)
c1.metric(
    "UK Territorial GHG, 2023",
    f"{latest_terr['mtco2e']:,.0f} Mt CO₂e",
    f"{pct_change:+.0f}% vs 1990",
)
c2.metric(
    "Largest emitting sector, 2023",
    "Transport",
    "29% of total",
)

populated = companies[companies["scope_1_ktco2e"].notna()]
scope_3_total = populated["scope_3_total_ktco2e"].sum() / 1000  # Mt
c3.metric(
    "Scope 3 in sample (5 cos)",
    f"{scope_3_total:,.0f} Mt CO₂e",
    "all 5 companies combined",
)
c4.metric(
    "Companies in sample",
    f"{len(companies)}",
    f"{len(populated)} fully populated",
)

st.markdown("<br>", unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
# UK national emissions chart                                                 #
# --------------------------------------------------------------------------- #

st.markdown("## The arc of UK emissions, 1990 to today")

st.markdown(
    "Territorial emissions, the figure used for the UK's Net Zero targets, "
    "have fallen by roughly half since 1990, largely through the "
    "decarbonisation of electricity supply. Consumption-based emissions, "
    "which include the carbon embedded in imports, tell a more measured "
    "story and remain stubbornly higher."
)

sub = national[national["scope_type"].isin(["Territorial GHG", "Consumption-based GHG"])]
fig = go.Figure()
for stype, colour in zip(["Territorial GHG", "Consumption-based GHG"], ["#0E3B43", "#D55E00"]):
    s = sub[sub["scope_type"] == stype].sort_values("year")
    fig.add_trace(
        go.Scatter(
            x=s["year"], y=s["mtco2e"], name=stype,
            mode="lines+markers",
            line=dict(color=colour, width=2.5),
            marker=dict(size=6),
            hovertemplate="%{x}: %{y:.0f} Mt CO₂e<extra>" + stype + "</extra>",
        )
    )
fig.update_layout(
    title="UK greenhouse gas emissions, MtCO₂e",
    xaxis_title="Year",
    yaxis_title="MtCO₂e",
    height=420,
    legend=dict(orientation="h", y=-0.18, x=0),
)
st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------------------------------- #
# Sector mix                                                                  #
# --------------------------------------------------------------------------- #

st.markdown("## Where the emissions sit today")

st.markdown(
    "Sector composition has shifted profoundly. Energy supply, the dominant "
    "source in 1990, has been overtaken by transport. Industry, agriculture, "
    "and waste have all reduced but at varying speeds."
)

sectors = load_sectors()
latest_year = int(sectors["year"].max())
latest_sectors = (
    sectors[sectors["year"] == latest_year]
    .sort_values("mtco2e", ascending=True)
)
fig = go.Figure(
    go.Bar(
        y=latest_sectors["sector"],
        x=latest_sectors["mtco2e"],
        orientation="h",
        marker_color=[SECTOR_COLOURS.get(s, "#0E3B43") for s in latest_sectors["sector"]],
        hovertemplate="<b>%{y}</b><br>%{x:.1f} MtCO₂e<extra></extra>",
    )
)
fig.update_layout(
    title=f"UK GHG emissions by sector, {latest_year}",
    xaxis_title="MtCO₂e",
    yaxis_title="",
    height=420,
    showlegend=False,
)
st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------------------------------- #
# Corporate sample preview                                                    #
# --------------------------------------------------------------------------- #

st.markdown("## How does the corporate picture compare?")
st.markdown(
    "A national-scale view tells only part of the story. The next pages drill "
    "into specific sectors and into the largest UK-listed companies, where "
    "Scope 3 emissions, frequently 10 to 30 times the operational figure, "
    "reshape the picture entirely."
)

pop = companies[companies["scope_1_ktco2e"].notna()].copy()
pop["scope_3_mt"] = pop["scope_3_total_ktco2e"] / 1000
pop["scope_1_2_mt"] = (
    pop["scope_1_ktco2e"].fillna(0) + pop["scope_2_market_ktco2e"].fillna(0)
) / 1000

fig = go.Figure()
fig.add_trace(
    go.Bar(
        name="Scope 1 + 2",
        x=pop["company"], y=pop["scope_1_2_mt"],
        marker_color="#0E3B43",
        hovertemplate="%{x}<br>Scope 1+2: %{y:.1f} Mt CO₂e<extra></extra>",
    )
)
fig.add_trace(
    go.Bar(
        name="Scope 3 (reported)",
        x=pop["company"], y=pop["scope_3_mt"],
        marker_color="#D55E00",
        hovertemplate="%{x}<br>Scope 3: %{y:.0f} Mt CO₂e<extra></extra>",
    )
)
fig.update_layout(
    title="Reported emissions across the sample, latest available year",
    barmode="stack",
    yaxis_title="MtCO₂e",
    yaxis_type="log",
    height=420,
    legend=dict(orientation="h", y=-0.2, x=0),
)
fig.add_annotation(
    text="Log scale: Shell's Scope 3 (1,084 Mt) is ~1,400× HSBC's operational footprint.",
    xref="paper", yref="paper", x=0, y=1.08, showarrow=False,
    font=dict(size=11, color="#5A5A5A", style="italic"),
)
st.plotly_chart(fig, use_container_width=True)

st.markdown(
    "Use the sidebar to navigate: **Sectors** for the cross-industry view, "
    "**Companies** for an intensity-ranked corporate table, **Scope 3 deep-dive** "
    "for value-chain analysis, **Key insights** for the analytical takeaways, "
    "and **Methodology** for data sources and caveats."
)
