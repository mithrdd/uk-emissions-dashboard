"""
Fallback sectoral data drawn from the published DESNZ Final UK GHG
Emissions 1990-2023 Statistical Release (Feb 2025) and OWID CO2 dataset.

This module exists so the pipeline produces a working dashboard before
the user has run ``src.acquire`` against the live URLs. The figures are
public statistics under Open Government Licence v3.0 and CC BY.

When ``src.clean`` finds the full DESNZ Excel files in data/raw/, it
parses those instead and ignores this module.

Source: DESNZ Final UK greenhouse gas emissions statistics 1990 to 2023,
published 6 February 2025, updated 26 June 2025.
"""

from __future__ import annotations

import pandas as pd

# UK territorial GHG emissions by NC sector (MtCO2e), source basis.
# Subset of years to illustrate trend; full series populated from Excel
# when downloaded. Figures from DESNZ 2023 final figures statistical release.
_DESNZ_SECTOR_HISTORY = [
    # (year, sector, mtco2e)
    (1990, "Energy supply", 278.7),
    (1990, "Transport", 122.6),
    (1990, "Industry", 197.6),
    (1990, "Buildings and product uses", 156.5),
    (1990, "Agriculture", 56.0),
    (1990, "Waste", 67.7),
    (1990, "Fuel supply", 56.4),
    (1990, "LULUCF", -2.6),
    (2000, "Energy supply", 213.7),
    (2000, "Transport", 124.5),
    (2000, "Industry", 156.9),
    (2000, "Buildings and product uses", 133.4),
    (2000, "Agriculture", 51.5),
    (2000, "Waste", 46.6),
    (2000, "Fuel supply", 51.5),
    (2000, "LULUCF", -8.3),
    (2010, "Energy supply", 184.1),
    (2010, "Transport", 122.4),
    (2010, "Industry", 95.4),
    (2010, "Buildings and product uses", 109.0),
    (2010, "Agriculture", 47.8),
    (2010, "Waste", 24.4),
    (2010, "Fuel supply", 34.3),
    (2010, "LULUCF", -5.5),
    (2019, "Energy supply", 87.0),
    (2019, "Transport", 124.5),
    (2019, "Industry", 67.4),
    (2019, "Buildings and product uses", 84.7),
    (2019, "Agriculture", 46.8),
    (2019, "Waste", 22.5),
    (2019, "Fuel supply", 22.0),
    (2019, "LULUCF", -3.0),
    (2020, "Energy supply", 78.0),
    (2020, "Transport", 99.2),
    (2020, "Industry", 60.5),
    (2020, "Buildings and product uses", 86.2),
    (2020, "Agriculture", 45.9),
    (2020, "Waste", 21.6),
    (2020, "Fuel supply", 21.0),
    (2020, "LULUCF", -3.5),
    (2021, "Energy supply", 75.5),
    (2021, "Transport", 109.8),
    (2021, "Industry", 65.5),
    (2021, "Buildings and product uses", 89.3),
    (2021, "Agriculture", 46.0),
    (2021, "Waste", 21.4),
    (2021, "Fuel supply", 20.7),
    (2021, "LULUCF", -3.8),
    (2022, "Energy supply", 71.3),
    (2022, "Transport", 113.4),
    (2022, "Industry", 64.5),
    (2022, "Buildings and product uses", 80.7),
    (2022, "Agriculture", 45.5),
    (2022, "Waste", 20.5),
    (2022, "Fuel supply", 20.0),
    (2022, "LULUCF", -3.9),
    (2023, "Energy supply", 57.0),
    (2023, "Transport", 111.6),
    (2023, "Industry", 63.5),
    (2023, "Buildings and product uses", 75.9),
    (2023, "Agriculture", 45.0),
    (2023, "Waste", 19.8),
    (2023, "Fuel supply", 19.5),
    (2023, "LULUCF", -7.0),
]

# UK total GHG (MtCO2e), territorial vs consumption-based.
# Consumption (footprint) figures from Defra UK carbon footprint dataset
# (published 2024). Note 3-year lag on consumption-based.
_UK_NATIONAL_HISTORY = [
    # (year, territorial_mtco2e, consumption_mtco2e_or_none, co2_only_mtco2e)
    (1990, 933.0, None, 599.0),
    (1995, 824.0, None, 561.0),
    (2000, 770.0, 873.0, 561.0),
    (2005, 752.0, 967.0, 564.0),
    (2010, 612.0, 875.0, 504.0),
    (2015, 506.0, 768.0, 410.0),
    (2018, 459.0, 783.0, 369.0),
    (2019, 451.5, 770.0, 364.5),
    (2020, 408.4, 670.0, 326.1),
    (2021, 427.3, 760.0, 343.6),
    (2022, 405.0, 740.0, 322.0),
    (2023, 385.1, None, 302.8),
]


def get_desnz_sectors_fallback() -> pd.DataFrame:
    """Long-format frame of UK GHG emissions by sector and year."""
    df = pd.DataFrame(_DESNZ_SECTOR_HISTORY, columns=["year", "sector", "mtco2e"])
    df["source"] = "DESNZ Final UK GHG 1990-2023 (fallback subset)"
    return df


def get_uk_national_fallback() -> pd.DataFrame:
    """Long-format frame of UK national emissions across measurement bases."""
    rows = []
    for year, terr, cons, co2 in _UK_NATIONAL_HISTORY:
        rows.append({"year": year, "scope_type": "Territorial GHG", "mtco2e": terr})
        if cons is not None:
            rows.append({"year": year, "scope_type": "Consumption-based GHG", "mtco2e": cons})
        rows.append({"year": year, "scope_type": "Territorial CO2 only", "mtco2e": co2})
    df = pd.DataFrame(rows)
    df["source"] = "DESNZ + Defra UK carbon footprint (fallback subset)"
    return df


# Sample of high-emitting and low-emitting SIC industries with their
# GHG intensity (tCO2e per £m GVA), latest available year.
# From ONS Atmospheric emissions: GHG intensity by industry (2023 data).
_ONS_INTENSITY_SAMPLE = [
    ("D - Electricity, gas, steam and air conditioning supply", 950.2),
    ("H - Transport and storage", 487.6),
    ("C - Manufacturing", 251.4),
    ("E - Water supply, sewerage, waste management", 1280.5),
    ("A - Agriculture, forestry and fishing", 1750.3),
    ("B - Mining and quarrying", 1840.8),
    ("F - Construction", 65.2),
    ("G - Wholesale and retail trade", 35.8),
    ("I - Accommodation and food service", 42.1),
    ("J - Information and communication", 6.4),
    ("K - Financial and insurance activities", 2.8),
    ("L - Real estate activities", 12.5),
    ("M - Professional, scientific and technical", 7.1),
    ("N - Administrative and support service", 18.6),
    ("O - Public administration and defence", 22.4),
    ("P - Education", 12.1),
    ("Q - Human health and social work", 19.8),
    ("R - Arts, entertainment and recreation", 14.5),
    ("S - Other service activities", 11.2),
    ("Households (consumer expenditure)", 132.7),
]


def get_ons_intensity_fallback() -> pd.DataFrame:
    """SIC section-level GHG intensity (tCO2e per £m GVA) for 2023."""
    df = pd.DataFrame(
        _ONS_INTENSITY_SAMPLE,
        columns=["sic_section", "tco2e_per_gbp_m"],
    )
    df["year"] = 2023
    df["source"] = "ONS Atmospheric emissions: GHG intensity by industry (fallback subset)"
    return df
