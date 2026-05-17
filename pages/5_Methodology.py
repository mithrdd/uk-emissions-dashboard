"""Methodology: data sources, definitions, caveats."""

from __future__ import annotations

import streamlit as st

from src.theme import apply_theme, header

st.set_page_config(page_title="Methodology | UK Emissions", page_icon="📚", layout="wide")
apply_theme()
header(
    "Methodology",
    "Transparency on every figure, source, and judgment call.",
)


st.markdown("## Data sources")

st.markdown(
    """
**National and sectoral data**

- **Final UK greenhouse gas emissions statistics 1990 to 2023**, Department
  for Energy Security and Net Zero (DESNZ), published February 2025,
  updated June 2025. Open Government Licence v3.0.
  [Landing page](https://www.gov.uk/government/statistics/final-uk-greenhouse-gas-emissions-statistics-1990-to-2023).
  Used for: UK territorial emissions by sector, 1990 to 2023.
- **UK Environmental Accounts: Atmospheric emissions, GHG intensity by
  industry**, Office for National Statistics (ONS). Open Government
  Licence v3.0. Used for: per-£m intensity by SIC industry section.
- **CO₂ and Greenhouse Gas Emissions dataset**, Our World in Data,
  drawing on Global Carbon Project and Jones et al. 2024. CC BY licence.
  Used for: consumption-based emissions and cross-checks on territorial
  figures.
- **UK's Carbon Footprint**, Department for Environment, Food and Rural
  Affairs (Defra). Used for: consumption-based UK emissions in the
  national overview.

**Corporate data**

Hand-curated from each company's most recently published annual report
or standalone sustainability report. The full source URL for each
company is in the **Companies** page table. Companies in the populated
sample are reported on a calendar year 2024 basis except where the
financial year-end differs.
"""
)


st.markdown("## Definitions")

st.markdown(
    """
- **Territorial emissions**: greenhouse gases emitted within the UK's
  geographical borders. The figure used for UK Net Zero targets and
  reported to the UNFCCC.
- **Consumption-based emissions** (sometimes called *footprint*): the
  emissions associated with UK consumption, including those embedded in
  imported goods. Published with a three-year lag.
- **Scope 1**: direct emissions from sources owned or controlled by the
  reporting entity.
- **Scope 2**: indirect emissions from purchased electricity, steam,
  heating, and cooling. Reported on both a **market-based** (taking
  procurement choices into account) and **location-based** (grid-average)
  basis.
- **Scope 3**: all other indirect emissions across the value chain,
  organised into 15 categories by the GHG Protocol. Includes purchased
  goods (Cat 1), business travel (Cat 6), use of sold products (Cat 11),
  and financed emissions (Cat 15), among others.
- **Emissions intensity**: emissions divided by a measure of economic
  output. Two forms appear here: tCO₂e per £m revenue (for companies)
  and tCO₂e per £m gross value added (for industries, from ONS).
- **MtCO₂e**: million tonnes of carbon dioxide equivalent. Non-CO₂
  gases (methane, nitrous oxide, fluorinated gases) are converted using
  100-year global warming potentials from IPCC AR5.
"""
)


st.markdown("## Judgment calls and caveats")

st.markdown(
    """
**Reporting year alignment.** Companies' financial years end at different
points. The corporate sample uses each company's most recent fully
reported year. Cross-company comparisons therefore mix years; this is
shown in the Year column on the Companies page.

**Scope 3 boundary inconsistency.** The GHG Protocol's 15 categories
are not consistently reported. Oil majors typically report Cat 11 (use
of sold products) and treat Scope 3 total as Cat 11 alone, omitting
upstream supply chain emissions. Diversified miners report Cat 10
(processing of sold products) but rarely Cat 11. Banks report Cat 15
(financed emissions) for priority sectors. Where a category is
material but not disclosed, this dashboard marks it "Not disclosed"
rather than imputing zero. This decision matters: imputing zero would
flatter banks and oil majors significantly.

**Intensity metric choice.** This dashboard defaults to tCO₂e per £m
revenue. This penalises low-margin businesses (mining, airlines) and
flatters high-margin ones (banks, pharma). Alternative metrics
(per employee, per unit of physical output) yield different rankings.
The Companies page offers a Scope 1+2 only and Scope 1+2+3 toggle so
the difference is visible.

**Sample size and selection.** The 14 companies were chosen for
sector breadth, not statistical representativeness. The five fully
populated rows are oil and gas (Shell, BP), mining (Rio Tinto), a
bank (HSBC), and a consumer goods firm (Unilever): high-emitters with
strong public disclosure. Adding 20 more companies would extend the
intensity ranking, not change the analytical story.

**Net zero target asymmetry.** The dashboard lists target years and
SBTi validation status. It does not measure target credibility,
interim milestone progress, or alignment quality. Climate Action 100+,
Transition Plan Taskforce, and the TPI Centre publish such assessments.

**Currency.** All financial figures are in pounds sterling. For
companies reporting in USD or EUR, figures have been converted at the
reporting period's average rate where the source disclosed both.
"""
)


st.markdown("## Limitations")

st.markdown(
    """
- DESNZ figures cover the UK; international aviation and shipping are
  reported separately and shown here as memo items only.
- ONS intensity figures use SIC 2007 industry codes, not the same
  sector taxonomy as DESNZ's NCF categorisation. Comparisons between
  the Sectors and Companies pages are therefore approximate.
- This dashboard treats corporate emissions disclosure at face value.
  Assurance levels (limited, reasonable, or unassured) vary; some firms
  obtain external assurance over operational emissions but not Scope 3.
- The historical national series uses the 2023 vintage of DESNZ
  estimates. Prior-year figures are restated each annual cycle as
  methodologies improve, which is why a 2010 figure shown here may
  differ slightly from a 2010 figure quoted in an older DESNZ release.
"""
)


st.markdown("## Reproducibility")

st.markdown(
    """
Source code is publicly available. To reproduce this dashboard locally:

```bash
git clone https://github.com/your-handle/uk-emissions-dashboard
cd uk-emissions-dashboard
pip install -r requirements.txt
python -m src.acquire    # download raw sources from DESNZ, ONS, OWID
python -m src.clean      # build processed Parquet + Tableau CSVs
streamlit run app.py     # launch dashboard
```

The processed datasets are also exported as CSV under
`data/processed/` for direct import into Tableau Public or Power BI.

Every figure cited on this dashboard is traceable through the
processed Parquet files back to its raw source file in `data/raw/`,
and from there to the URLs documented above.
"""
)
