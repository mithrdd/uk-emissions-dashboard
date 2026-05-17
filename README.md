# UK Emissions Dashboard

An interactive analysis of UK national and corporate greenhouse gas emissions, from territorial sources through to FTSE 100 corporate disclosures.

**Live dashboard:** _<add Streamlit Community Cloud URL after deployment>_

**Built by:** [Mithila Devarinti](https://www.linkedin.com/in/mithila-r)

---

## What this dashboard does

Six pages, each addressing a different question a sustainability analyst would be asked in an interview:

1. **Overview** — the arc of UK emissions since 1990, headline metrics, and how the corporate picture compares to the national one.
2. **Sectors** — stacked time series of UK GHG by sector, percentage change since 1990, and emissions intensity by SIC industry.
3. **Companies** — a sample of 14 FTSE 100 companies ranked by emissions intensity, with toggleable Scope 1+2 vs Scope 1+2+3 metrics and a downloadable CSV.
4. **Scope 3 deep-dive** — value-chain emissions as a multiple of operations, plus a 15-category reporting matrix that makes disclosure gaps visible.
5. **Key insights** — four analytical takeaways including the territorial vs consumption-based gap (~85%) and why intensity-metric choice is itself a normative call.
6. **Methodology** — full data sources, definitions, judgment calls, and limitations.

## Data sources

| Source | Coverage | Licence |
|---|---|---|
| DESNZ Final UK GHG Emissions 1990 to 2023 | UK territorial emissions by sector | Open Government Licence v3.0 |
| ONS Atmospheric emissions: GHG intensity by industry | Industry-level tCO₂e per £m GVA | Crown copyright, OGL v3.0 |
| Our World in Data CO₂ and GHG dataset | Consumption-based emissions, cross-checks | CC BY |
| Defra UK Carbon Footprint | Consumption-based UK series | Crown copyright |
| Corporate annual reports | Scope 1/2/3 for FTSE 100 sample | Used under fair dealing for non-commercial analysis |

Every figure in the dashboard is traceable through the processed Parquet files back to its raw source.

## Project structure

```
.
├── app.py                 # Streamlit entry point (landing page)
├── pages/                 # Streamlit auto-discovers each as a nav page
│   ├── 1_Sectors.py
│   ├── 2_Companies.py
│   ├── 3_Scope_3_deep_dive.py
│   ├── 4_Key_insights.py
│   └── 5_Methodology.py
├── src/
│   ├── acquire.py         # Downloads raw source files
│   ├── clean.py           # Parses Excel/CSV into tidy long-format Parquet
│   ├── config.py          # Source URLs and metadata
│   ├── fallback_data.py   # Hand-encoded public figures used if raw files missing
│   └── theme.py           # Colour palette, Plotly template, CSS
├── data/
│   ├── raw/               # Downloaded source files + hand-curated companies CSV
│   └── processed/         # Tidy Parquet + Tableau-ready CSV
├── notebooks/             # Exploratory analysis
├── docs/                  # Methodology notes
├── .streamlit/config.toml # Theme configuration
├── requirements.txt
└── README.md
```

## Reproduce locally

```bash
git clone https://github.com/mithrdd/uk-emissions-dashboard
cd uk-emissions-dashboard
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m src.acquire      # download raw sources (~5 MB)
python -m src.clean        # build processed datasets
streamlit run app.py       # http://localhost:8501
```

If the network call to gov.uk or ons.gov.uk fails, the pipeline falls back to hand-encoded public statistics so the dashboard still renders for development purposes.

## Tableau / Power BI

After running `python -m src.clean`, four CSVs land in `data/processed/`:

- `national_emissions.csv` — UK GHG by year and scope type
- `sector_emissions.csv` — UK GHG by sector and year (DESNZ)
- `sector_intensity.csv` — GHG intensity by SIC industry (ONS)
- `companies.csv` — FTSE company Scope 1/2/3 with computed intensity

All are tidy long-format and import directly into Tableau Public or Power BI.

## Deploy to Streamlit Community Cloud

1. Push this repo to a public GitHub repository.
2. Sign in to [share.streamlit.io](https://share.streamlit.io) with the same GitHub account.
3. Click **New app**, select the repository and `main` branch, set the main file path to `app.py`.
4. Click **Deploy**. Streamlit installs dependencies from `requirements.txt` and provides a public URL within ~2 minutes.
5. Update the live dashboard URL at the top of this README.

The app uses ~0.5 GB of memory cold and well under the 1 GB free-tier limit. No secrets or API keys are required.

## Methodology highlights

A few decisions made explicit, because how a sustainability analyst handles ambiguity matters more than the numbers themselves:

- **Scope 3 gaps marked "Not disclosed", not zero.** Imputing zero where companies stay silent flatters the worst reporters. The Scope 3 deep-dive page makes the gaps visible.
- **Intensity defaults to revenue-based**, with a toggle for Scope 1+2 only vs 1+2+3. The Key insights page argues the choice of denominator is a normative call.
- **Reporting years differ across companies.** Each row carries the company's most recent fully reported year. Cross-company comparisons therefore mix calendar and financial-year cycles.
- **National emissions shown both territorially and on a consumption basis.** UK Net Zero targets use the territorial figure; consumption-based emissions are roughly 85% higher.

Full caveats on the **Methodology** page in the dashboard.

## Licence

Source code: MIT.
Data: each source retains its own licence (listed above). Aggregated and derived datasets in `data/processed/` are released under CC BY 4.0; please cite this repository if you reuse them.
