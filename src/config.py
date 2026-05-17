"""Data source URLs and metadata. Verified May 2026."""

SOURCES = {
    "desnz_ghg_final": {
        "name": "DESNZ Final UK GHG emissions 1990-2023",
        "url": "https://assets.publishing.service.gov.uk/media/67e3e460e8428b01705de02f/final-greenhouse-gas-emissions-tables-2023.xlsx",
        "filename": "desnz_ghg_final_2023.xlsx",
        "licence": "Open Government Licence v3.0",
        "publisher": "Department for Energy Security and Net Zero",
        "landing_page": "https://www.gov.uk/government/statistics/final-uk-greenhouse-gas-emissions-statistics-1990-to-2023",
    },
    "desnz_ghg_sic": {
        "name": "DESNZ UK GHG emissions by SIC 2023",
        "url": "https://assets.publishing.service.gov.uk/media/685a8ea9e9509f1a908eb10d/final-greenhouse-gas-emissions-sic-tables-2023.xlsx",
        "filename": "desnz_ghg_sic_2023.xlsx",
        "licence": "Open Government Licence v3.0",
        "publisher": "Department for Energy Security and Net Zero",
        "landing_page": "https://www.gov.uk/government/statistics/final-uk-greenhouse-gas-emissions-statistics-1990-to-2023",
    },
    "ons_ghg_intensity": {
        "name": "ONS Atmospheric emissions: GHG intensity by industry",
        "url": "https://www.ons.gov.uk/file?uri=/economy/environmentalaccounts/datasets/ukenvironmentalaccountsatmosphericemissionsgreenhousegasemissionsintensitybyeconomicsectorunitedkingdom/current/correctionatmosphericemissionsghgintensity.xlsx",
        "filename": "ons_ghg_intensity.xlsx",
        "licence": "Open Government Licence v3.0 / Crown copyright",
        "publisher": "Office for National Statistics",
        "landing_page": "https://www.ons.gov.uk/economy/environmentalaccounts/datasets/ukenvironmentalaccountsatmosphericemissionsgreenhousegasemissionsintensitybyeconomicsectorunitedkingdom/current",
    },
    "owid_co2": {
        "name": "Our World in Data CO2 and GHG dataset",
        "url": "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv",
        "filename": "owid_co2_data.csv",
        "licence": "Creative Commons BY",
        "publisher": "Our World in Data / Global Carbon Project / Jones et al. 2024",
        "landing_page": "https://github.com/owid/co2-data",
    },
}

# Sector roll-up mapping for the dashboard's Sectors page.
# Maps DESNZ NCF sectors (Source basis) to broader categories.
DESNZ_SECTOR_ROLLUP = {
    "Energy supply": "Energy supply",
    "Business": "Industry & business",
    "Transport": "Transport",
    "Public": "Public sector",
    "Residential": "Residential buildings",
    "Agriculture": "Agriculture",
    "Industrial process": "Industry & business",
    "Land use, land use change and forestry (LULUCF)": "LULUCF",
    "Waste management": "Waste",
}

FTSE_SECTOR_COLOURS = {
    "Oil & Gas": "#8C564B",
    "Mining": "#7F7F7F",
    "Utilities": "#FFB000",
    "Airlines": "#17BECF",
    "Banks": "#2CA02C",
    "Consumer Goods": "#E377C2",
    "Retail": "#9467BD",
    "Telecoms": "#1F77B4",
    "Pharma": "#D62728",
}
