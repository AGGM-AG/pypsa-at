# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Build the combined Austrian Useful Energy Analysis (NEA) dataset."""

import logging
import re
from pathlib import Path

import pandas as pd
from snakemake.script import Snakemake

from mods.constants import NUTS2_CODES, TJ_PER_TWH
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)


# =============================================================================
# Configuration
# =============================================================================

REMOVE_COLUMNS = ["Nutzenergiekategorien insgesamt"]

REMOVE_ROWS = [
    "Sonstige Energieträger",
    "Energieträger insgesamt",
    "Anteil der Nutzenergiekategorie – in Prozent",
]

SKIP_SECTORS = [
    "Wirtschaftsbereiche insgesamt",
    "Produzierender Bereich insgesamt",
    "Transport insgesamt",
    "Sonstige Wirtschaftsbereiche insgesamt",
]

# cover and contents sheets are skipped
YEAR_SHEET = re.compile(r"NEA_(\d{4})")

SECTOR_TO_CATEGORY = {
    "Eisen- und Stahlerzeugung": "Produzierender Bereich",
    "Chemie und Petrochemie": "Produzierender Bereich",
    "Nicht-Eisen Metalle": "Produzierender Bereich",
    "Steine und Erden, Glas": "Produzierender Bereich",
    "Fahrzeugbau": "Produzierender Bereich",
    "Maschinenbau": "Produzierender Bereich",
    "Bergbau": "Produzierender Bereich",
    "Nahrungs- und Genussmittel, Tabak": "Produzierender Bereich",
    "Papier und Druck": "Produzierender Bereich",
    "Holzverarbeitung": "Produzierender Bereich",
    "Bau": "Produzierender Bereich",
    "Textil und Leder": "Produzierender Bereich",
    "Sonstiger Produzierender Bereich": "Produzierender Bereich",
    "Eisenbahn": "Transport",
    "Sonstiger Landverkehr": "Transport",
    "Transport in Rohrfernleitungen": "Transport",
    "Binnenschiffahrt": "Transport",
    "Flugverkehr": "Transport",
    "Offentliche und Private Dienstleistungen": "Sonstige Wirtschaftsbereiche",
    "Private Haushalte": "Sonstige Wirtschaftsbereiche",
    "Landwirtschaft": "Sonstige Wirtschaftsbereiche",
}


def clean_text(value: object) -> str:
    """
    Normalize a raw ODS cell value to a clean string.

    Parameters
    ----------
    value
        Raw cell value

    Returns
    -------
    cleaned
        Normalized string, or "" if the value is NaN
    """
    if pd.isna(value):
        return ""

    value = str(value).replace("\n", "")  # remove newline
    value = re.sub(r"\s+", " ", value).strip()  # clean consecutive whitespace and strip
    value = "0" if value in (".", "-") else value  # replace - or . with 0

    return value


def find_sector(table: pd.DataFrame, header_row: int) -> str:
    """
    Get the sector name belonging to a header row.

    Parameters
    ----------
    table
        Raw sheet data
    header_row
        Row index of the "Energieträger" header

    Returns
    -------
    sector
        Cleaned sector name from the title row above the header
    """
    title_row = header_row - 1
    value = table.iloc[title_row]
    return clean_text(value.iloc[0])


def read_workbook(path: str | Path, bundesland: str) -> list[pd.DataFrame]:
    """
    Read and reshape one NEA workbook into stacked (long) blocks.

    Parameters
    ----------
    path
        Path to the source NEA ODS workbook
    bundesland
        Name of the federal state the workbook belongs to

    Returns
    -------
    :
        List of long-format DataFrames, one per sector and year
    """
    # calamine reads the ODS files about 100x faster than odfpy and returns
    # error cells (#DIV/0!) as NaN, so they need no cleaning beforehand.
    with pd.ExcelFile(path, engine="calamine") as workbook:
        sheet_names = [sn for sn in workbook.sheet_names if YEAR_SHEET.fullmatch(sn)]
        sheets = pd.read_excel(
            workbook,
            sheet_name=sheet_names,
            header=None,
            usecols="A:I",
        )

    workbook_data = []
    for sheet_name, table in sheets.items():
        year = int(YEAR_SHEET.fullmatch(sheet_name).group(1))
        table = table.apply(lambda column: column.map(clean_text))

        # Find header rows
        header_rows = table.index[
            table.apply(
                lambda row: row.eq("Energieträger").any(),
                axis=1,
            )
        ].tolist()

        for position, header_row in enumerate(header_rows):
            next_header_row = (
                header_rows[position + 1]
                if position + 1 < len(header_rows)
                else len(table)
            )

            sector = find_sector(table, header_row)

            # Skip all aggregate sectors
            if sector in SKIP_SECTORS:
                continue

            category = SECTOR_TO_CATEGORY[sector]

            header = table.iloc[header_row]
            header_columns = header[~header.isin(REMOVE_COLUMNS)]

            block = table.iloc[
                header_row + 1 : next_header_row - 2,
                header_columns.index,
            ].copy()

            block.columns = header_columns

            # Convert the wide table into stacked format
            block = block.melt(
                id_vars="Energieträger",
                var_name="Nutzenergiekategorie",
                value_name="value_TJ",
            )

            # Keep only individual carriers from the configured list
            block = block[~block["Energieträger"].isin(REMOVE_ROWS)]

            block["value_TJ"] = pd.to_numeric(block["value_TJ"], errors="coerce")

            block["Bundesland"] = bundesland
            block["NUTS-2 Code"] = NUTS2_CODES[bundesland]
            block["year"] = year
            block["Bereich"] = sector
            block["Kategorie"] = category
            block["value_TWh"] = block["value_TJ"] / TJ_PER_TWH

            workbook_data.append(
                block[
                    [
                        "Bundesland",
                        "NUTS-2 Code",
                        "year",
                        "Kategorie",
                        "Bereich",
                        "Nutzenergiekategorie",
                        "Energieträger",
                        "value_TWh",
                    ]
                ]
            )

    return workbook_data


def main(snakemake: Snakemake) -> None:
    """
    Combine NEA workbooks for all Bundesländer into a single CSV file.

    Parameters
    ----------
    snakemake
        Snakemake object providing ``input`` (per-Bundesland ODS paths)
        and ``output.nea_at`` (combined CSV path)
    """
    records = []

    for bundesland, path in snakemake.input.items():
        if bundesland == "code_files":  # rerun trigger only (F-WF-07)
            continue
        records.extend(
            read_workbook(
                path=path,
                bundesland=bundesland,
            )
        )

    result = pd.concat(records, ignore_index=True).sort_values(
        [
            "Bundesland",
            "year",
            "Kategorie",
            "Bereich",
            "Energieträger",
            "Nutzenergiekategorie",
        ]
    )

    result.to_csv(snakemake.output.nea_at, index=False)
    logger.info(f"Wrote combined NEA at file to {snakemake.output.nea_at}")


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_nea_at")

    configure_logging(snakemake)
    set_scenario_config(snakemake)
    main(snakemake)
