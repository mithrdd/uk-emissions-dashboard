"""
Clean raw downloads into tidy long-format frames.

Writes to data/processed/:
    - national_emissions.parquet : UK total GHG by year and scope_type
    - sector_emissions.parquet   : UK GHG by sector and year (DESNZ)
    - sector_intensity.parquet   : GHG intensity by SIC industry (ONS)
    - companies.parquet          : FTSE company Scope 1/2/3
    - tableau_master.csv         : long-format combined export for Tableau

Behaviour:
    - If the raw Excel/CSV files from src.acquire are present, those are
      parsed and produce the full time series.
    - Otherwise, the fallback module is used so the dashboard still has
      something realistic to render.

Run:
    python -m src.clean
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd

from src import fallback_data
from src.config import SOURCES

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


# --------------------------------------------------------------------------- #
# OWID                                                                        #
# --------------------------------------------------------------------------- #

def _build_national_from_owid(owid_path: Path) -> Optional[pd.DataFrame]:
    """Filter OWID dataset to UK and build a long-format national frame."""
    if not owid_path.exists():
        return None

    cols = [
        "country", "year", "co2", "consumption_co2",
        "total_ghg", "methane", "nitrous_oxide",
        "co2_per_capita", "co2_per_gdp",
        "population", "gdp",
    ]
    df = pd.read_csv(owid_path, usecols=lambda c: c in cols)
    uk = df[df["country"] == "United Kingdom"].copy()
    if uk.empty:
        return None

    long_rows = []
    metric_map = {
        "co2": "Territorial CO2",
        "consumption_co2": "Consumption-based CO2",
        "total_ghg": "Territorial GHG (all gases)",
        "methane": "Methane (CO2e)",
        "nitrous_oxide": "Nitrous oxide (CO2e)",
    }
    for src_col, label in metric_map.items():
        if src_col not in uk.columns:
            continue
        sub = uk[["year", src_col]].dropna().rename(columns={src_col: "mtco2e"})
        sub["scope_type"] = label
        long_rows.append(sub)

    out = pd.concat(long_rows, ignore_index=True)
    out["source"] = "Our World in Data (Global Carbon Project + Jones et al.)"
    return out[["year", "scope_type", "mtco2e", "source"]].sort_values(["scope_type", "year"])


# --------------------------------------------------------------------------- #
# DESNZ sectoral                                                              #
# --------------------------------------------------------------------------- #

def _build_sectors_from_desnz(desnz_path: Path) -> Optional[pd.DataFrame]:
    """Parse DESNZ final figures Excel into a long sector frame.

    The DESNZ workbook layout (Table 1.2 / 1.7) has years across columns,
    NC sectors down rows. This function reads the relevant sheet and
    reshapes. Sheet names occasionally shift between annual releases; if
    parsing fails we fall back.
    """
    if not desnz_path.exists():
        return None

    # Known sheet from the 1990-2023 release. Adjust if DESNZ renames it.
    candidate_sheets = ["Table 1.2", "1.2", "Table_1_2"]
    book = pd.ExcelFile(desnz_path)
    sheet = next((s for s in candidate_sheets if s in book.sheet_names), None)
    if sheet is None:
        return None

    raw = pd.read_excel(book, sheet_name=sheet, header=None)
    # Find header row containing 1990 (first year column)
    header_row_idx = None
    for i in range(min(30, len(raw))):
        row = raw.iloc[i].astype(str)
        if row.str.contains("1990", regex=False).any():
            header_row_idx = i
            break
    if header_row_idx is None:
        return None

    raw.columns = raw.iloc[header_row_idx]
    raw = raw.iloc[header_row_idx + 1 :].reset_index(drop=True)
    raw = raw.rename(columns={raw.columns[0]: "sector"})

    # Keep only rows that look like sectors (text in first col, numeric rest)
    raw = raw[raw["sector"].notna()].copy()
    raw["sector"] = raw["sector"].astype(str).str.strip()

    year_cols = [c for c in raw.columns if isinstance(c, (int, float)) or
                 (isinstance(c, str) and c.isdigit())]
    if not year_cols:
        return None

    long_df = raw.melt(
        id_vars="sector",
        value_vars=year_cols,
        var_name="year",
        value_name="mtco2e",
    )
    long_df["year"] = pd.to_numeric(long_df["year"], errors="coerce")
    long_df["mtco2e"] = pd.to_numeric(long_df["mtco2e"], errors="coerce")
    long_df = long_df.dropna(subset=["year", "mtco2e"])
    long_df["year"] = long_df["year"].astype(int)
    long_df["source"] = "DESNZ Final UK GHG 1990-2023"
    return long_df


# --------------------------------------------------------------------------- #
# ONS intensity                                                               #
# --------------------------------------------------------------------------- #

def _build_intensity_from_ons(ons_path: Path) -> Optional[pd.DataFrame]:
    """Parse ONS GHG intensity by industry Excel.

    ONS workbook layout: Table 1a/1b with SIC section in rows, years in
    columns, intensity values (tCO2e per £m). Sheet naming has shifted
    over releases, so we try several candidates.
    """
    if not ons_path.exists():
        return None

    candidate_sheets = ["1a", "Table 1a", "1.1", "Sheet1"]
    book = pd.ExcelFile(ons_path)
    sheet = next((s for s in candidate_sheets if s in book.sheet_names), None)
    if sheet is None:
        sheet = book.sheet_names[0]

    raw = pd.read_excel(book, sheet_name=sheet, header=None)
    # Heuristic: find row with year 1990
    header_idx = None
    for i in range(min(40, len(raw))):
        if raw.iloc[i].astype(str).str.contains("1990").any():
            header_idx = i
            break
    if header_idx is None:
        return None

    raw.columns = raw.iloc[header_idx]
    raw = raw.iloc[header_idx + 1 :].reset_index(drop=True)
    raw = raw.rename(columns={raw.columns[0]: "sic_section"})
    raw = raw[raw["sic_section"].notna()]

    year_cols = [c for c in raw.columns if isinstance(c, (int, float)) or
                 (isinstance(c, str) and c.isdigit())]
    if not year_cols:
        return None

    long_df = raw.melt(
        id_vars="sic_section",
        value_vars=year_cols,
        var_name="year",
        value_name="tco2e_per_gbp_m",
    )
    long_df["year"] = pd.to_numeric(long_df["year"], errors="coerce")
    long_df["tco2e_per_gbp_m"] = pd.to_numeric(long_df["tco2e_per_gbp_m"], errors="coerce")
    long_df = long_df.dropna(subset=["year", "tco2e_per_gbp_m"])
    long_df["year"] = long_df["year"].astype(int)
    long_df["source"] = "ONS Atmospheric emissions: GHG intensity by industry"
    return long_df


# --------------------------------------------------------------------------- #
# Companies                                                                   #
# --------------------------------------------------------------------------- #

def _load_companies() -> pd.DataFrame:
    """Read the hand-curated companies CSV from data/raw."""
    path = RAW_DIR / "companies_emissions.csv"
    df = pd.read_csv(path)
    df["scope_1_2_total_ktco2e"] = df[["scope_1_ktco2e", "scope_2_market_ktco2e"]].sum(
        axis=1, min_count=1
    )
    # Intensity, where revenue available
    df["intensity_tco2e_per_gbp_m"] = (
        (df["scope_1_2_total_ktco2e"] * 1000) / df["revenue_gbp_m"]
    ).round(1)
    return df


# --------------------------------------------------------------------------- #
# Orchestration                                                               #
# --------------------------------------------------------------------------- #

def build() -> dict[str, pd.DataFrame]:
    """Build all processed datasets and write them to disk."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out: dict[str, pd.DataFrame] = {}

    print("[national] ", end="")
    national = _build_national_from_owid(RAW_DIR / SOURCES["owid_co2"]["filename"])
    if national is None:
        national = fallback_data.get_uk_national_fallback()
        print("using fallback")
    else:
        # Augment with DESNZ totals if available for the recent years
        desnz_total = _build_sectors_from_desnz(RAW_DIR / SOURCES["desnz_ghg_final"]["filename"])
        if desnz_total is not None:
            totals = (
                desnz_total.groupby("year", as_index=False)["mtco2e"]
                .sum()
                .assign(scope_type="DESNZ Territorial GHG", source="DESNZ Final UK GHG 1990-2023")
            )
            national = pd.concat([national, totals], ignore_index=True)
        print(f"OWID + DESNZ ({len(national):,} rows)")
    out["national"] = national

    print("[sectors]  ", end="")
    sectors = _build_sectors_from_desnz(RAW_DIR / SOURCES["desnz_ghg_final"]["filename"])
    if sectors is None:
        sectors = fallback_data.get_desnz_sectors_fallback()
        print("using fallback")
    else:
        print(f"DESNZ ({len(sectors):,} rows)")
    out["sectors"] = sectors

    print("[intensity]", end=" ")
    intensity = _build_intensity_from_ons(RAW_DIR / SOURCES["ons_ghg_intensity"]["filename"])
    if intensity is None:
        intensity = fallback_data.get_ons_intensity_fallback()
        print("using fallback")
    else:
        print(f"ONS ({len(intensity):,} rows)")
    out["intensity"] = intensity

    print("[companies]", end=" ")
    companies = _load_companies()
    print(f"{len(companies)} rows ({companies['scope_1_ktco2e'].notna().sum()} populated)")
    out["companies"] = companies

    # Write Parquet + a single Tableau master CSV
    out["national"].to_parquet(PROCESSED_DIR / "national_emissions.parquet", index=False)
    out["sectors"].to_parquet(PROCESSED_DIR / "sector_emissions.parquet", index=False)
    out["intensity"].to_parquet(PROCESSED_DIR / "sector_intensity.parquet", index=False)
    out["companies"].to_parquet(PROCESSED_DIR / "companies.parquet", index=False)

    # Tableau-friendly CSVs (one per frame for easy import)
    out["national"].to_csv(PROCESSED_DIR / "national_emissions.csv", index=False)
    out["sectors"].to_csv(PROCESSED_DIR / "sector_emissions.csv", index=False)
    out["intensity"].to_csv(PROCESSED_DIR / "sector_intensity.csv", index=False)
    out["companies"].to_csv(PROCESSED_DIR / "companies.csv", index=False)

    print(f"\nWritten to {PROCESSED_DIR}")
    return out


def main() -> None:
    build()


if __name__ == "__main__":
    main()
