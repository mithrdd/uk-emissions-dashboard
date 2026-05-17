"""Key insights: four analytical takeaways."""

from __future__ import annotations

import streamlit as st

from src.theme import apply_theme, header

st.set_page_config(page_title="Key insights | UK Emissions", page_icon="💡", layout="wide")
apply_theme()
header(
    "Key insights",
    "Four observations from the data that should reshape how a generalist "
    "reads UK emissions statistics.",
)


# --------------------------------------------------------------------------- #
# Insight 1                                                                   #
# --------------------------------------------------------------------------- #

st.markdown("## 1. The UK's headline decarbonisation story is almost entirely electricity")

st.markdown(
    "UK territorial GHG emissions are down roughly 52% since 1990. Strip out "
    "energy supply, where coal-to-gas-to-renewables transitions delivered "
    "an 80% reduction, and the rest of the economy has barely shifted: "
    "transport is essentially flat, and domestic transport remains the single "
    "largest emitting sector in 2023.\n\n"
    "**The analytical implication:** further decarbonisation is structurally "
    "harder than the past three decades. The 'easy' wins (power sector fuel "
    "switching) are largely banked. Transport, buildings, and agriculture "
    "all require demand-side change, not just supply-side substitution."
)


# --------------------------------------------------------------------------- #
# Insight 2                                                                   #
# --------------------------------------------------------------------------- #

st.markdown("## 2. Territorial vs consumption-based emissions disagree by ~85%")

st.markdown(
    "Territorial emissions, the figure the UK reports to the UNFCCC and the "
    "metric for Net Zero targets, was 385 MtCO₂e in 2023. Consumption-based "
    "emissions, which include the carbon embedded in imported goods, are "
    "consistently 70 to 90% higher: roughly 720 to 740 MtCO₂e in the most "
    "recent year published.\n\n"
    "**Why this matters:** the UK has partly decarbonised by importing goods "
    "whose production emissions stay on someone else's national balance "
    "sheet. Climate policy debates that ignore this measure overstate "
    "national progress. ESG strategies that include supply-chain due "
    "diligence implicitly track the consumption metric."
)


# --------------------------------------------------------------------------- #
# Insight 3                                                                   #
# --------------------------------------------------------------------------- #

st.markdown("## 3. Scope 3 is where the action is, and where the reporting is worst")

st.markdown(
    "For every company in the sample where Scope 3 is reported, it is at "
    "least 10× the size of Scope 1+2; for oil majors and miners it is over "
    "30× and approaches the scale of national emissions. Shell's Scope 3 "
    "alone, at 1,084 MtCO₂e in 2024, exceeds the UK's entire annual "
    "territorial footprint.\n\n"
    "Yet Scope 3 reporting is uneven: most companies disclose 4 to 6 of the "
    "15 categories. Banks disclose financed emissions for priority sectors "
    "only. Investor pressure on Scope 3 disclosure has grown sharply since "
    "SBTi began validating Scope 3 targets, but disclosure quality remains "
    "the weakest link in corporate climate data.\n\n"
    "**Practical takeaway for in-house ESG teams:** Scope 3 is the area "
    "where a methodological improvement, a single new category disclosed "
    "credibly, can move the credibility of the whole disclosure more than "
    "a year's worth of operational reduction."
)


# --------------------------------------------------------------------------- #
# Insight 4                                                                   #
# --------------------------------------------------------------------------- #

st.markdown("## 4. Intensity metrics reshape the league table dramatically")

st.markdown(
    "Ranked by absolute Scope 1+2+3 emissions, the UK corporate league table "
    "is the same as the global one: oil majors first, miners second, "
    "everyone else nowhere. Ranked by intensity (tCO₂e per £m revenue), the "
    "picture splits in two: high-intensity primary producers (oil, gas, "
    "mining, airlines, utilities at 200 to 800 tCO₂e/£m), and "
    "low-intensity service businesses (banks, consumer goods, retail, "
    "telecoms, pharma at 5 to 30 tCO₂e/£m).\n\n"
    "Adding Scope 3 collapses this gap for some sectors (consumer goods, "
    "where the value chain dominates) and amplifies it for others (oil, "
    "where Scope 3 is the entire product use case).\n\n"
    "**The analytical move that matters:** choosing the intensity metric "
    "is itself a normative choice. Per-revenue penalises low-margin "
    "businesses; per-employee penalises capital-intensive ones; per-unit "
    "of physical output is sector-specific. Any cross-sector intensity "
    "ranking is making an implicit policy claim. Naming that claim is "
    "what separates competent ESG analysis from naive league tables."
)


st.markdown("---")
st.markdown(
    "*See **Methodology** for full data sources, caveats on reporting "
    "boundaries, and a list of limitations on this analysis.*"
)
