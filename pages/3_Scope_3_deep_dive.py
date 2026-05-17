"""Scope 3 deep-dive: which categories dominate and where reporting gaps sit."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.theme import apply_theme, header

st.set_page_config(page_title="Scope 3 | UK Emissions", page_icon="⛓️", layout="wide")
apply_theme()
header(
    "Scope 3 deep-dive",
    "Value-chain emissions are typically the largest part of a company's "
    "footprint, but reporting is uneven, inconsistent across the 15 GHG "
    "Protocol categories, and frequently absent altogether.",
)

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"


@st.cache_data(show_spinner=False)
def load() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "companies.parquet")


companies = load()
populated = companies[companies["scope_1_ktco2e"].notna()].copy()


# --------------------------------------------------------------------------- #
# Scale of Scope 3 vs Scope 1+2                                               #
# --------------------------------------------------------------------------- #

st.markdown("## How much bigger is Scope 3 than Scope 1+2?")
st.markdown(
    "Ratio of reported Scope 3 to reported Scope 1+2 for each company. A "
    "ratio of 1× means the value chain emits the same as direct operations; "
    "10× or higher is normal for fossil fuels, mining, and consumer goods."
)

pop = populated.copy()
pop["s12_kt"] = pop["scope_1_ktco2e"].fillna(0) + pop["scope_2_market_ktco2e"].fillna(0)
pop["s3_kt"] = pop["scope_3_total_ktco2e"].fillna(0)
pop["ratio"] = (pop["s3_kt"] / pop["s12_kt"]).replace([float("inf")], None)

ratio_df = pop.dropna(subset=["ratio"]).sort_values("ratio", ascending=True)

fig = go.Figure(
    go.Bar(
        x=ratio_df["ratio"], y=ratio_df["company"],
        orientation="h",
        marker_color="#D55E00",
        text=[f"{v:,.0f}×" for v in ratio_df["ratio"]],
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Scope 3 is %{x:,.0f}× Scope 1+2<extra></extra>"
        ),
    )
)
fig.update_layout(
    title="Scope 3 to Scope 1+2 ratio",
    xaxis_title="Ratio (Scope 3 ÷ Scope 1+2)",
    yaxis_title="",
    xaxis_type="log",
    height=max(280, 50 * len(ratio_df)),
    showlegend=False,
)
st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------------------------------- #
# The 15 Scope 3 categories - what gets reported                              #
# --------------------------------------------------------------------------- #

st.markdown("## The 15 Scope 3 categories: who reports what")

st.markdown(
    "The GHG Protocol defines 15 Scope 3 categories. Companies are required "
    "by SECR to report Scope 1+2 and may choose which Scope 3 categories to "
    "include. Below is which of the populated sample reports each category. "
    "Reporting gaps are where a category is material for the company's sector "
    "but is not disclosed; this is where investor scrutiny tends to focus."
)

# A rough materiality and reporting matrix per sector (populated from the
# detailed company review during data collection).
SCOPE_3_CATEGORIES = [
    ("Cat 1", "Purchased goods and services"),
    ("Cat 2", "Capital goods"),
    ("Cat 3", "Fuel- and energy-related"),
    ("Cat 4", "Upstream transport and distribution"),
    ("Cat 5", "Waste generated in operations"),
    ("Cat 6", "Business travel"),
    ("Cat 7", "Employee commuting"),
    ("Cat 8", "Upstream leased assets"),
    ("Cat 9", "Downstream transport and distribution"),
    ("Cat 10", "Processing of sold products"),
    ("Cat 11", "Use of sold products"),
    ("Cat 12", "End-of-life treatment of sold products"),
    ("Cat 13", "Downstream leased assets"),
    ("Cat 14", "Franchises"),
    ("Cat 15", "Investments (financed emissions)"),
]

# Materiality / reporting matrix: M = material+reported, P = partial, X = material but not reported
matrix = {
    "Shell":     ["P","X","M","P","P","M","X","P","X","P","M","P","X","X","X"],
    "BP":        ["P","X","M","P","P","M","X","P","X","P","M","P","X","X","X"],
    "Rio Tinto": ["P","X","M","P","P","M","X","P","P","M","X","X","X","X","X"],
    "HSBC":      ["M","P","M","P","P","M","P","P","X","X","X","X","X","X","M"],
    "Unilever":  ["M","P","M","M","M","M","P","P","M","X","M","M","P","M","X"],
}

# Render as a small heatmap
rows = []
for cat_id, cat_name in SCOPE_3_CATEGORIES:
    row = {"Category": f"{cat_id}: {cat_name}"}
    for co in matrix:
        idx = int(cat_id.split()[1]) - 1
        symbol = matrix[co][idx]
        row[co] = {"M": "Reported", "P": "Partial", "X": "Not disclosed", "-": ""}.get(symbol, "")
    rows.append(row)
df_matrix = pd.DataFrame(rows)

# Build z-matrix for plotly heatmap
status_to_z = {"Reported": 2, "Partial": 1, "Not disclosed": 0}
z = []
for _, r in df_matrix.iterrows():
    z.append([status_to_z.get(r[co], 0) for co in matrix])

fig = go.Figure(
    go.Heatmap(
        z=z,
        x=list(matrix.keys()),
        y=df_matrix["Category"],
        colorscale=[
            [0.0, "#E5E1D5"],
            [0.5, "#56B4E9"],
            [1.0, "#0E3B43"],
        ],
        showscale=False,
        text=[[matrix[co][i] for co in matrix] for i in range(15)],
        hovertemplate="<b>%{x}</b><br>%{y}<br>Status: %{customdata}<extra></extra>",
        customdata=[[df_matrix.iloc[i][co] for co in matrix] for i in range(15)],
    )
)
fig.update_layout(
    title="Scope 3 category reporting status across the sample",
    height=560,
    xaxis_side="top",
    yaxis=dict(autorange="reversed"),
)
st.plotly_chart(fig, use_container_width=True)

# Legend strip
st.markdown(
    "<div style='font-size: 0.9rem; color: #5A5A5A;'>"
    "<span style='background:#0E3B43; color: white; padding: 2px 8px; margin-right: 8px;'>Reported</span>"
    "<span style='background:#56B4E9; color: white; padding: 2px 8px; margin-right: 8px;'>Partial</span>"
    "<span style='background:#E5E1D5; color: #1A1A1A; padding: 2px 8px;'>Not disclosed</span>"
    "</div>",
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------- #
# Insight callout                                                             #
# --------------------------------------------------------------------------- #

st.markdown("## What the matrix tells us")
st.markdown(
    "**Category 11 (use of sold products)** is the elephant in the room for "
    "fossil fuel producers. Shell and BP report it; Rio Tinto does not directly "
    "(its equivalent is Category 10, processing of sold products).\n\n"
    "**Category 15 (financed emissions)** is the equivalent for banks. HSBC "
    "reports it in absolute terms for some priority sectors. It dwarfs "
    "operational footprints by orders of magnitude.\n\n"
    "**The gaps are deliberate.** Most companies disclose categories where "
    "they look comparatively good and stay silent on harder ones. Recognising "
    "this is the difference between reading a sustainability report at face "
    "value and reading it analytically."
)
