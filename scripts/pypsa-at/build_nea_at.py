# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Build the combined Austrian Useful Energy Analysis (NEA) dataset.

Stacks the per-Bundesland NEA workbooks of Statistik Austria into one long
table. The build stops when a cell is not numeric, when the kept rows do not
reproduce a published total, or when the newest year is not the pinned
edition. Every row it leaves out is written to a second table with its energy
and the reason (F-IN-01-REQ-04 criterion 5).
"""

import logging
import re
from pathlib import Path

import pandas as pd
from snakemake.script import Snakemake

from mods.constants import NUTS2_CODES, TJ_PER_TWH
from mods.utils import check_complete, edition_year
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)


# =============================================================================
# Configuration
# =============================================================================

ROW_TOTAL_COLUMN = "Nutzenergiekategorien insgesamt"

# Sector blocks that aggregate the detail sectors, with the category they sum up
# (None: every category).
AGGREGATE_SECTORS = {
    "Wirtschaftsbereiche insgesamt": None,
    "Produzierender Bereich insgesamt": "Produzierender Bereich",
    "Transport insgesamt": "Transport",
    "Sonstige Wirtschaftsbereiche insgesamt": "Sonstige Wirtschaftsbereiche",
}

# Reasons for the rows left out of the long table
EXCLUDED_ROW_REASONS = {
    "Sonstige Energieträger": "subtotal of Umgebungswärme etc., Gichtgas, Kokereigas "
    "and Brenntorf, which are kept as single rows",
    "Energieträger insgesamt": "total of the sector block",
}

TOTAL_ROW = "Energieträger insgesamt"

# Absolute tolerance in TJ when kept rows are compared with a published total
TOTAL_ATOL_TJ = 0.01

# Published inconsistencies: in these files the steel rows split process heat
# differently between "<200 °C" and ">200 °C" than the totals do (0.25-10.7 TJ,
# opposite signs). The sum over both columns matches, so only that sum is checked.
SPLIT_PROCESS_HEAT = ["Prozesswärme <200 °C", "Prozesswärme >200 °C"]
KNOWN_SPLIT_DEVIATIONS = {
    ("Oberoesterreich", 2006),
    ("Steiermark", 2005),
    ("Steiermark", 2006),
    ("Steiermark", 2007),
}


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


def to_number(block: pd.DataFrame, where: str) -> pd.DataFrame:
    """
    Convert cleaned cells to float and stop on any cell that is not a number.

    Parameters
    ----------
    block
        Cleaned cells of one sector block, carriers in the index.
    where
        Location used in the error message.

    Returns
    -------
    :
        The block as floats.

    Raises
    ------
    ValueError
        If a cell is empty or not numeric.
    """
    numbers = block.apply(pd.to_numeric, errors="coerce")
    bad = numbers.isna()
    if bad.any().any():
        cells = block.stack()[bad.stack()]
        raise ValueError(
            f"Non-numeric NEA cells in {where}: {cells.to_dict()}. "
            "Only '.' and '-' are read as zero."
        )
    return numbers


def check_total(
    kept: pd.DataFrame, total: pd.Series, where: str, merge_split: bool = False
) -> None:
    """
    Stop if the kept rows of a block do not add up to its published total.

    Parameters
    ----------
    kept
        Kept carrier rows in TJ, useful-energy categories as columns.
    total
        Published total row in TJ.
    where
        Location used in the error message.
    merge_split
        Compare the two process-heat columns as one sum (KNOWN_SPLIT_DEVIATIONS).

    Raises
    ------
    ValueError
        If any column sum deviates from the total by more than TOTAL_ATOL_TJ.
    """
    deviation = kept.sum() - total.reindex(kept.columns)
    if merge_split and set(SPLIT_PROCESS_HEAT) <= set(deviation.index):
        merged = deviation[SPLIT_PROCESS_HEAT].sum()
        if deviation[SPLIT_PROCESS_HEAT].abs().gt(TOTAL_ATOL_TJ).any():
            logger.info(
                f"{where}: published process-heat split deviates by "
                f"{deviation[SPLIT_PROCESS_HEAT[0]]:.2f} TJ; the sum matches."
            )
        deviation = deviation.drop(SPLIT_PROCESS_HEAT)
        deviation["Prozesswärme"] = merged
    deviation = deviation.abs()
    # a column without a published total cannot be checked, so it stops too
    failed = deviation.isna() | deviation.gt(TOTAL_ATOL_TJ)
    if failed.any():
        raise ValueError(
            f"NEA rows of {where} do not reproduce the published total; "
            f"deviation in TJ (NaN: no total): {deviation[failed].to_dict()}."
        )


def read_workbook(
    path: str | Path, bundesland: str
) -> tuple[list[pd.DataFrame], list[dict]]:
    """
    Read and reshape one NEA workbook into stacked (long) blocks.

    Every sector block must reproduce its published total row, every
    useful-energy row its total column, and the detail sectors each aggregate
    block per carrier and category.

    Parameters
    ----------
    path
        Path to the source NEA ODS workbook
    bundesland
        Name of the federal state the workbook belongs to

    Returns
    -------
    :
        List of long-format DataFrames, one per sector and year, and the
        excluded rows with their energy and the reason.

    Raises
    ------
    ValueError
        If a cell is not numeric, a total is not reproduced, or a sector is
        unknown.
    """
    # calamine reads the ODS files about 100x faster than odfpy and returns
    # error cells (#DIV/0!) as NaN; they only occur in the share rows.
    with pd.ExcelFile(path, engine="calamine") as workbook:
        sheet_names = [sn for sn in workbook.sheet_names if YEAR_SHEET.fullmatch(sn)]
        sheets = pd.read_excel(
            workbook,
            sheet_name=sheet_names,
            header=None,
            usecols="A:I",
        )

    workbook_data = []
    excluded = []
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

        details = {}
        aggregates = {}
        for position, header_row in enumerate(header_rows):
            next_header_row = (
                header_rows[position + 1]
                if position + 1 < len(header_rows)
                else len(table)
            )

            sector = find_sector(table, header_row)
            if sector not in AGGREGATE_SECTORS and sector not in SECTOR_TO_CATEGORY:
                raise ValueError(
                    f"Unknown NEA sector {sector!r} in {bundesland} {year}."
                )
            where = f"{bundesland} {year} {sector!r}"

            header = table.iloc[header_row]
            # a block runs from its header to its total row; the share row and
            # footnotes after it are not read
            rows = table.iloc[header_row + 1 : next_header_row, 0]
            if not rows.eq(TOTAL_ROW).any():
                raise ValueError(f"NEA block {where} has no {TOTAL_ROW!r} row.")
            end = rows.index[rows.eq(TOTAL_ROW)][0]
            block = table.loc[header_row + 1 : end, :].copy()
            block.columns = header
            block = block.set_index("Energieträger")
            block = to_number(block.loc[:, header.iloc[1:].tolist()], where)

            row_total = block.pop(ROW_TOTAL_COLUMN)
            check_total(
                block.T, row_total, f"{where} (categories against the row total)"
            )

            total = block.loc[TOTAL_ROW]
            kept = block.drop(index=list(EXCLUDED_ROW_REASONS))
            merge_split = (bundesland, year) in KNOWN_SPLIT_DEVIATIONS
            check_total(kept, total, where, merge_split)

            for carrier, reason in EXCLUDED_ROW_REASONS.items():
                excluded.append(
                    {
                        "Bundesland": bundesland,
                        "year": year,
                        "Bereich": sector,
                        "Energieträger": carrier,
                        "value_TWh": row_total[carrier] / TJ_PER_TWH,
                        "reason": reason,
                    }
                )

            if sector in AGGREGATE_SECTORS:
                aggregates[sector] = kept
                excluded.append(
                    {
                        "Bundesland": bundesland,
                        "year": year,
                        "Bereich": sector,
                        "Energieträger": TOTAL_ROW,
                        "value_TWh": row_total[TOTAL_ROW] / TJ_PER_TWH,
                        "reason": "aggregate of the detail sectors",
                    }
                )
                continue

            details[sector] = kept

            # Convert the wide table into stacked format
            long = (
                kept.rename_axis(index="Energieträger", columns="Nutzenergiekategorie")
                .stack()
                .rename("value_TJ")
                .reset_index()
            )
            long["Bundesland"] = bundesland
            long["NUTS-2 Code"] = NUTS2_CODES[bundesland]
            long["year"] = year
            long["Bereich"] = sector
            long["Kategorie"] = SECTOR_TO_CATEGORY[sector]
            long["value_TWh"] = long["value_TJ"] / TJ_PER_TWH

            workbook_data.append(
                long[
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

        for aggregate, category in AGGREGATE_SECTORS.items():
            if aggregate not in aggregates:
                raise ValueError(
                    f"Missing NEA block {aggregate!r} in {bundesland} {year}."
                )
            members = [
                kept
                for sector, kept in details.items()
                if category is None or SECTOR_TO_CATEGORY[sector] == category
            ]
            for carrier, row in aggregates[aggregate].iterrows():
                check_total(
                    pd.DataFrame([m.loc[carrier] for m in members]),
                    row,
                    f"{bundesland} {year} {aggregate!r} carrier {carrier!r}",
                    (bundesland, year) in KNOWN_SPLIT_DEVIATIONS,
                )

    return workbook_data, excluded


def check_edition(nea: pd.DataFrame, version: str) -> None:
    """
    Stop if the newest NEA year is not the pinned edition.

    Parameters
    ----------
    nea
        Stacked NEA data.
    version
        Pinned edition from the dataset registry, e.g. "2025-v1".

    Raises
    ------
    ValueError
        If the newest year differs from the edition, or a Bundesland misses a
        year or a category of the edition.
    """
    newest = int(nea["year"].max())
    if newest != edition_year(version):
        raise ValueError(
            f"The NEA files hold data up to {newest}, but the registry pins edition "
            f"{version}. Bump the version in data/versions.csv and the configuration."
        )
    check_complete(nea, "NUTS-2 Code", set(NUTS2_CODES.values()), "NEA")


def main(snakemake: Snakemake) -> None:
    """
    Combine NEA workbooks for all Bundesländer into a single CSV file.

    Parameters
    ----------
    snakemake
        Snakemake object providing ``input`` (per-Bundesland ODS paths),
        ``params.version`` and ``output.nea_at`` / ``output.excluded``
    """
    records = []
    excluded = []

    for bundesland, path in snakemake.input.items():
        if bundesland == "code_files":  # rerun trigger only (F-WF-07)
            continue
        data, dropped = read_workbook(path=path, bundesland=bundesland)
        records.extend(data)
        excluded.extend(dropped)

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
    check_edition(result, snakemake.params.version)

    result.to_csv(snakemake.output.nea_at, index=False)
    pd.DataFrame(excluded).to_csv(snakemake.output.excluded, index=False)
    logger.info(f"Wrote combined NEA at file to {snakemake.output.nea_at}")


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_nea_at")

    configure_logging(snakemake)
    set_scenario_config(snakemake)
    main(snakemake)
