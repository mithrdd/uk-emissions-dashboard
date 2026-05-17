"""Companies page: FTSE 100 sample ranked by emissions intensity, with
Scope 1/2/3 split."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.theme import COMPANY_SECTOR_COLOURS, apply_theme, header

st.set_page_config(page_title="Companies | UK Emissions", page_icon="🏢", layout="wide")
apply_theme()
header(
    "FTSE 100 corporate emissions",
    "A sample of 14 large UK-listed companies. Where Scope 1/2/3 are "
    "fully disclosed, they appear here ranked by intensity.",
)

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"


@st.cache_data(show_spinner=False)
def load() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "companies.parquet")


companies = load()
populated = companies[companies["scope_1_ktco2e"].notna()].copy()

# --------------------------------------------------------------------------- #
# Filters                                                                     #
# --------------------------------------------------------------------------- #

c1, c2 = st.columns([2, 3])
with c1:
    intensity_metric = st.selectbox(
        "Intensity metric",
        options=[
            "tCO₂e (Scope 1+2) per £m revenue",
            "tCO₂e (Scope 1+2+3) per £m revenue",
        ],
        index=1,
    )
with c2:
    sectors_selected = st.multiselect(
        "Sectors",
        options=sorted(companies["sector"].unique()),
        default=sorted(companies["sector"].unique()),
    )

filtered = populated[populated["sector"].isin(sectors_selected)].copy()

# --------------------------------------------------------------------------- #
# Compute selected intensity                                                  #
# --------------------------------------------------------------------------- #

if "1+2+3" in intensity_metric:
    filtered["selected_intensity"] = (
        (
            filtered["scope_1_ktco2e"].fillna(0)
            + filtered["scope_2_market_ktco2e"].fillna(0)
            + filtered["scope_3_total_ktco2e"].fillna(0)
        )
        * 1000  # ktCO2e -> tCO2e
        / filtered["revenue_gbp_m"]
    )
else:
    filtered["selected_intensity"] = (
        (filtered["scope_1_ktco2e"].fillna(0) + filtered["scope_2_market_ktco2e"].fillna(0))
        * 1000
        / filtered["revenue_gbp_m"]
    )

# --------------------------------------------------------------------------- #
# Intensity ranking                                                           #
# --------------------------------------------------------------------------- #

st.markdown("## Intensity ranking")
st.markdown(
    "Lower is better. Banks score low here because their direct operational "
    "footprint is small; the bigger picture for financial firms is in the "
    "Scope 3 deep-dive page (financed emissions)."
)

ranked = filtered.sort_values("selected_intensity", ascending=True)

fig = go.Figure(
    go.Bar(
        x=ranked["selected_intensity"], y=ranked["company"],
        orientation="h",
        marker_color=[COMPANY_SECTOR_COLOURS.get(s, "#0E3B43") for s in ranked["sector"]],
        text=[f"{v:,.0f}" for v in ranked["selected_intensity"]],
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "%{x:,.0f} tCO₂e per £m revenue<extra></extra>"
        ),
    )
)
fig.update_layout(
    title=f"{intensity_metric}",
    xaxis_title="tCO₂e per £m revenue",
    yaxis_title="",
    xaxis_type="log",
    height=max(280, 50 * len(ranked)),
    showlegend=False,
)
fig.add_annotation(
    text="Log scale. Mining and oil are 30 to 50× the intensity of banks and consumer goods.",
    xref="paper", yref="paper", x=0, y=1.08, showarrow=False,
    font=dict(size=11, color="#5A5A5A", style="italic"),
)
st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------------------------------- #
# Scope split                                                                 #
# --------------------------------------------------------------------------- #

st.markdown("## Scope split per company")
st.markdown(
    "Where the emissions actually live. For oil majors and miners, Scope 3 is "
    "the overwhelming majority. For banks, the reported direct figure is tiny "
    "but masks far larger financed (Scope 3 Cat 15) emissions, which are not "
    "shown comparably here."
)

split_df = filtered[
    ["company", "scope_1_ktco2e", "scope_2_market_ktco2e", "scope_3_total_ktco2e"]
].set_index("company")
split_df = split_df.rename(
    columns={
        "scope_1_ktco2e": "Scope 1",
        "scope_2_market_ktco2e": "Scope 2 (market)",
        "scope_3_total_ktco2e": "Scope 3 (reported)",
    }
).fillna(0)

# Percentage version
pct = split_df.div(split_df.sum(axis=1), axis=0) * 100

fig = go.Figure()
colours = ["#0E3B43", "#0072B2", "#D55E00"]
for scope, colour in zip(pct.columns, colours):
    fig.add_trace(
        go.Bar(
            name=scope, y=pct.index, x=pct[scope],
            orientation="h", marker_color=colour,
            hovertemplate="<b>%{y}</b><br>" + scope + ": %{x:.1f}%<extra></extra>",
        )
    )
fig.update_layout(
    title="Scope split, share of reported emissions (%)",
    xaxis_title="% of total reported emissions",
    yaxis_title="",
    barmode="stack",
    height=max(280, 60 * len(pct)),
    legend=dict(orientation="h", y=-0.2, x=0),
)
st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------------------------------- #
# Raw table                                                                   #
# --------------------------------------------------------------------------- #

st.markdown("## Underlying data")
st.markdown(
    "Sortable and downloadable. Rows marked 'Pending Mithila fill' have the "
    "company identified and source URL captured but headline figures still to "
    "transcribe from the latest annual report. These rows are visible in the "
    "data export so a recruiter can see the methodology end to end."
)

display_cols = [
    "company", "sector", "report_year",
    "scope_1_ktco2e", "scope_2_market_ktco2e", "scope_3_total_ktco2e",
    "revenue_gbp_m", "intensity_tco2e_per_gbp_m",
    "net_zero_target_year", "sbti_validated", "tpi_alignment",
    "source_url",
]
display = companies[display_cols].copy()
display.columns = [
    "Company", "Sector", "Year",
    "Scope 1 (kt)", "Scope 2 mkt (kt)", "Scope 3 (kt)",
    "Revenue (£m)", "Intensity (tCO₂e/£m)",
    "Net zero year", "SBTi", "TPI alignment",
    "Source",
]

st.dataframe(
    display,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Source": st.column_config.LinkColumn("Source", display_text="↗"),
        "Intensity (tCO₂e/£m)": st.column_config.NumberColumn(format="%.1f"),
        "Scope 1 (kt)": st.column_config.NumberColumn(format="%.0f"),
        "Scope 2 mkt (kt)": st.column_config.NumberColumn(format="%.0f"),
        "Scope 3 (kt)": st.column_config.NumberColumn(format="%.0f"),
        "Revenue (£m)": st.column_config.NumberColumn(format="%.0f"),
    },
)

csv = companies.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download CSV",
    csv,
    "uk_emissions_companies.csv",
    "text/csv",
)
