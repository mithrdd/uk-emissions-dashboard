"""
Shared visual theme. Imported by every page.

Palette: Okabe-Ito (colour-blind safe). Layered with a muted off-white
background and serif typography to read as editorial rather than default
Streamlit.
"""

from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# Okabe-Ito 8-colour palette, ordered for narrative use.
PALETTE = [
    "#0E3B43",  # deep teal (primary)
    "#D55E00",  # vermilion (high-emission sector accents)
    "#0072B2",  # blue (financial / utilities)
    "#009E73",  # green (positive trends, declines)
    "#CC79A7",  # rose (consumer / retail)
    "#E69F00",  # amber (transport)
    "#56B4E9",  # sky (telecoms / pharma)
    "#7F4F24",  # umber (mining)
]

SECTOR_COLOURS = {
    "Energy supply": "#D55E00",
    "Transport": "#E69F00",
    "Industry": "#7F4F24",
    "Buildings and product uses": "#0072B2",
    "Agriculture": "#009E73",
    "Waste": "#56B4E9",
    "Fuel supply": "#CC79A7",
    "LULUCF": "#0E3B43",
}

COMPANY_SECTOR_COLOURS = {
    "Oil & Gas": "#D55E00",
    "Mining": "#7F4F24",
    "Utilities": "#E69F00",
    "Airlines": "#56B4E9",
    "Banks": "#0072B2",
    "Insurance": "#0E3B43",
    "Consumer Goods": "#CC79A7",
    "Retail": "#009E73",
    "Telecoms": "#56B4E9",
    "Pharma": "#CC79A7",
}


def _build_plotly_template() -> go.layout.Template:
    """Build the master Plotly template for all charts."""
    tpl = go.layout.Template()
    tpl.layout = go.Layout(
        font=dict(family="Georgia, 'Times New Roman', serif", size=14, color="#1A1A1A"),
        title=dict(font=dict(size=18, color="#0E3B43"), x=0.0, xanchor="left"),
        paper_bgcolor="#FAFAF7",
        plot_bgcolor="#FAFAF7",
        colorway=PALETTE,
        xaxis=dict(
            gridcolor="#E5E1D5",
            linecolor="#1A1A1A",
            ticks="outside",
            tickfont=dict(size=12),
            zeroline=False,
        ),
        yaxis=dict(
            gridcolor="#E5E1D5",
            linecolor="#1A1A1A",
            ticks="outside",
            tickfont=dict(size=12),
            zeroline=False,
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            bordercolor="#E5E1D5",
            borderwidth=0,
            font=dict(size=12),
        ),
        margin=dict(t=70, b=50, l=60, r=30),
        hoverlabel=dict(
            bgcolor="white", bordercolor="#0E3B43",
            font=dict(family="Georgia, serif", size=12),
        ),
    )
    return tpl


PLOTLY_TEMPLATE = _build_plotly_template()
pio.templates["editorial"] = PLOTLY_TEMPLATE
pio.templates.default = "editorial"


CUSTOM_CSS = """
<style>
    /* Page max width and typography */
    .block-container {
        max-width: 1100px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    h1, h2, h3 {
        font-family: Georgia, 'Times New Roman', serif !important;
        color: #0E3B43 !important;
        letter-spacing: -0.01em;
    }
    h1 { font-weight: 700; font-size: 2.4rem; line-height: 1.1; }
    h2 { font-weight: 600; font-size: 1.6rem; margin-top: 2.5rem; }
    h3 { font-weight: 600; font-size: 1.2rem; }
    /* Body copy */
    .stMarkdown p, .stMarkdown li {
        font-family: Georgia, 'Times New Roman', serif;
        font-size: 1.05rem;
        line-height: 1.55;
        color: #1A1A1A;
    }
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #F0EDE5;
        border-right: 1px solid #E5E1D5;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #0E3B43 !important;
    }
    /* Metric tiles */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        padding: 1rem 1.2rem;
        border-radius: 4px;
        border: 1px solid #E5E1D5;
    }
    div[data-testid="stMetricLabel"] {
        font-family: Georgia, serif;
        color: #5A5A5A;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        font-size: 0.75rem !important;
    }
    div[data-testid="stMetricValue"] {
        font-family: Georgia, serif;
        color: #0E3B43;
        font-weight: 700;
    }
    /* Hide Streamlit chrome */
    #MainMenu, footer { visibility: hidden; }
    /* Subtle horizontal rules between sections */
    hr { border-color: #E5E1D5; margin: 2rem 0; }
    /* Mobile */
    @media (max-width: 768px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        h1 { font-size: 1.8rem; }
    }
</style>
"""


def apply_theme() -> None:
    """Inject custom CSS. Call at top of every page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def header(title: str, subtitle: str | None = None) -> None:
    """Render a consistent page header."""
    st.markdown(f"# {title}")
    if subtitle:
        st.markdown(
            f"<p style='font-size: 1.15rem; color: #5A5A5A; "
            f"margin-top: -1rem; font-style: italic;'>{subtitle}</p>",
            unsafe_allow_html=True,
        )
    st.markdown("<hr>", unsafe_allow_html=True)
