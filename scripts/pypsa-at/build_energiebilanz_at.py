# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Build the long-format Austrian energy balance (Energiebilanz) table.

Reads the Statistik Austria Energiebilanz workbooks of Austria and the nine
Bundesländer (one sheet per carrier, one column per year, values in TJ) and
keeps the rows the industry gate boundary needs (F-IN-01-REQ-07,
F-IN-07-REQ-01):

- ``Nichtenergetischer Verbrauch``: non-energy use,
- ``Umwandlungseinsatz Hochofen`` and ``Umwandlungseinsatz Kokerei``: input
  to blast furnaces and coke ovens,
- ``Umwandlungsausstoß Kokerei``: coke-oven output,
- ``Verbrauch des Sektors Energie Hochofen``: the fuel of the blast furnaces
  that does not leave as furnace gas; with the transformation input it makes up
  the coal and coke the furnaces use,
- ``Energetischer Endverbrauch``: final energy use per industry sector, an
  independent reference for the NEA.

The carriers are kept at the level of the NEA carriers, plus the single oil
products of non-energy use. In the balance rows they must add up to the grand
total sheet, or the build stops.
"""

import logging
import re
from pathlib import Path

import pandas as pd
from snakemake.script import Snakemake

from mods import NUTS2_CODES, TJ_PER_TWH, check_complete, edition_year
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)

NUTS_CODES = {"Oesterreich": "AT", **NUTS2_CODES}

# Carrier sheets kept, at the level of the NEA carriers; the oil products of
# non-energy use are kept one by one. Together they make up the grand total
# sheet. Sub-carrier sheets (Kokskohle, Heizöl<1%, ...) are not read: their
# split does not match the aggregates in every Bundesland and year.
CARRIERS = [
    "Steinkohle",
    "Braunkohle",
    "Brenntorf",
    "Koks",
    "Erdöl",
    "Sonstiger_Raffinerieeinsatz",
    "Benzin",
    "Petroleum",
    "Diesel",
    "Gasöl_für_Heizzwecke",
    "Heizöl",
    "Flüssiggas",
    "Naphta",
    "Bitumen",
    "Schmiermittel",
    "Petrolkoks",
    "Sonstige",
    "Raffinerie-Restgas",
    "Wasserstoff",
    "Erdgas",
    "Gichtgas",
    "Kokereigas",
    "Brennbare_Abfälle",
    "Scheitholz",
    "Biogene_Brenn-_u__Treibstoffe",
    "Umgebungswärme_etc_",
    "Wasserkraft",
    "Wind_und_Photovoltaik",
    "Fernwärme",
    "Elektrische_Energie",
]
TOTAL_SHEET = "Gesamtenergiebilanz"

# Rows kept from the balance block: (label in the file, parent row or None)
BALANCE_ROWS = {
    "Nichtenergetischer Verbrauch": ("Nichtenergetischer Verbrauch", None),
    "Umwandlungseinsatz Hochofen": ("Hochofen", "Umwandlungseinsatz"),
    "Umwandlungseinsatz Kokerei": ("Kokerei", "Umwandlungseinsatz"),
    "Umwandlungsausstoß Kokerei": ("Kokerei", "Umwandlungsausstoß"),
}
# The balance block has only the total of the energy sector; its plants are
# listed in a block of their own.
FURNACE_OWN_USE = "Verbrauch des Sektors Energie Hochofen"
OWN_USE_TITLE = "Verbrauch Sektor Energie – in Terajoule"
FINAL_ENERGY = "Energetischer Endverbrauch"
SECTOR_TITLE = "Sektoraler Energetischer Endverbrauch – in Terajoule"
BALANCE_TITLE = "Energiebilanz – in Terajoule"

INDUSTRY_SECTORS = [
    "Eisen- und Stahlerzeugung",
    "Chemie und Petrochemie",
    "Nicht Eisen Metalle",
    "Steine und Erden, Glas",
    "Fahrzeugbau",
    "Maschinenbau",
    "Bergbau",
    "Nahrungs- und Genußmittel, Tabak",
    "Papier und Druck",
    "Holzverarbeitung",
    "Bau",
    "Textil und Leder",
    "Sonst. Produzierender Bereich",
]

# First year kept: the NEA starts in 2005, and before about 1990 the balance has
# no split of the coal and oil aggregates into their carriers
FIRST_YEAR = 2005

# Absolute tolerance in TJ (14 GWh) when the kept carriers are compared with the
# grand total: from 2023 the GAS aggregate of Lower and Upper Austria holds up to
# 36 TJ of non-energy use that neither the Erdgas nor the Wasserstoff sheet shows
TOTAL_ATOL_TJ = 50.0


def clean_label(value: object) -> str:
    """
    Normalise a row label: collapse whitespace, strip, drop footnote digits.

    Parameters
    ----------
    value
        Raw cell value.

    Returns
    -------
    :
        Cleaned label, "" for an empty cell.
    """
    if pd.isna(value):
        return ""
    label = re.sub(r"\s+", " ", str(value)).strip()
    return re.sub(r"(?<=[a-zäöüß])\d$", "", label)  # "Lager1" -> "Lager"


def to_number(row: pd.Series, where: str) -> pd.Series:
    """
    Convert one row of year cells to float; "." and "-" are zero.

    Parameters
    ----------
    row
        Year cells of one row.
    where
        Location used in the error message.

    Returns
    -------
    :
        The row as floats.

    Raises
    ------
    ValueError
        If a cell is empty or not numeric.
    """
    cells = row.map(lambda v: 0.0 if str(v).strip() in (".", "-") else v)
    numbers = pd.to_numeric(cells, errors="coerce")
    if numbers.isna().any():
        raise ValueError(
            f"Non-numeric Energiebilanz cells in {where}: "
            f"{row[numbers.isna()].to_dict()}."
        )
    return numbers.astype(float)


def find_title(labels: pd.Series, title: str, where: str) -> int:
    """
    Return the row index of a block title.

    Parameters
    ----------
    labels
        Cleaned labels of the first column.
    title
        Title to look for.
    where
        Location used in the error message.

    Returns
    -------
    :
        Row index of the title.

    Raises
    ------
    ValueError
        If the title does not occur exactly once.
    """
    rows = labels.index[labels.eq(title)]
    if len(rows) != 1:
        raise ValueError(f"Expected one {title!r} block in {where}, found {len(rows)}.")
    return rows[0]


def find_row(labels: pd.Series, title: str, label: str, where: str) -> int:
    """
    Return the index of the first row with a label below a block title.

    Parameters
    ----------
    labels
        Cleaned labels of the first column.
    title
        Title of the block.
    label
        Label of the row.
    where
        Location used in the error message.

    Returns
    -------
    :
        Row index.

    Raises
    ------
    ValueError
        If the block or the row is missing.
    """
    start = find_title(labels, title, where)
    found = labels.index[(labels.index > start) & labels.eq(label)]
    if len(found) == 0:
        raise ValueError(f"Row {label!r} missing below {title!r} in {where}.")
    return found[0]


def read_carrier_sheet(table: pd.DataFrame, where: str) -> pd.DataFrame:
    """
    Read the kept rows of one carrier sheet.

    Parameters
    ----------
    table
        Raw sheet without header.
    where
        Location used in the error message.

    Returns
    -------
    :
        Wide table with columns item, sector and one column per year (TJ).

    Raises
    ------
    ValueError
        If a block, a row or a sector is missing, or a cell is not numeric.
    """
    labels = table.iloc[:, 0].map(clean_label)

    start = find_title(labels, BALANCE_TITLE, where)
    years = table.iloc[start, 1:].dropna().astype(int)
    years = years[years.ge(FIRST_YEAR)]
    end = labels.index[(labels.index > start) & labels.eq("")][0]
    balance = labels.loc[start + 1 : end - 1]

    rows = []
    parent = None
    for index, label in balance.items():
        if label in ("Umwandlungseinsatz", "Umwandlungsausstoß"):
            parent = label
        elif label in ("Verbrauch des Sektors Energie",):
            parent = None
        for item, (wanted, wanted_parent) in BALANCE_ROWS.items():
            if (
                label == wanted
                and parent == wanted_parent
                and not any(r["item"] == item for r in rows)
            ):
                rows.append({"item": item, "sector": "", "row": index})
    missing = set(BALANCE_ROWS) - {r["item"] for r in rows}
    if missing:
        raise ValueError(f"Rows {sorted(missing)} missing in {where}.")

    furnace = find_row(labels, OWN_USE_TITLE, "Hochofen", where)
    rows.append({"item": FURNACE_OWN_USE, "sector": "", "row": furnace})
    for sector in INDUSTRY_SECTORS:
        row = find_row(labels, SECTOR_TITLE, sector, where)
        rows.append({"item": FINAL_ENERGY, "sector": sector, "row": row})

    result = pd.DataFrame(
        [
            {
                "item": r["item"],
                "sector": r["sector"],
                **to_number(
                    table.loc[r["row"], years.index], f"{where} {r['item']}"
                ).set_axis(years.values),
            }
            for r in rows
        ]
    )
    return result


def read_workbook(path: str | Path, land: str) -> pd.DataFrame:
    """
    Read one Energiebilanz workbook into long format.

    Parameters
    ----------
    path
        Path to the ODS workbook.
    land
        ``Oesterreich`` or the name of a Bundesland.

    Returns
    -------
    :
        Long table with land, NUTS code, year, item, sector, carrier and TWh.

    Raises
    ------
    ValueError
        If a sheet is missing or the kept carriers do not add up to the grand
        total in a balance row.
    """
    with pd.ExcelFile(path, engine="calamine") as workbook:
        missing = set(CARRIERS + [TOTAL_SHEET]) - set(workbook.sheet_names)
        if missing:
            raise ValueError(
                f"Energiebilanz sheets missing in {land}: {sorted(missing)}."
            )
        sheets = pd.read_excel(
            workbook, sheet_name=[*CARRIERS, TOTAL_SHEET], header=None
        )

    tables = {
        name: read_carrier_sheet(table, f"{land} {name!r}").set_index(
            ["item", "sector"]
        )
        for name, table in sheets.items()
    }

    # The balance rows that feed Loads must add up to the grand total. The
    # sectoral final energy is a reference only and is not checked: the grand
    # total books part of the industry diesel elsewhere.
    balance = [*BALANCE_ROWS, FURNACE_OWN_USE]
    check(
        sum(tables[name].loc[balance].stack() for name in CARRIERS),
        tables[TOTAL_SHEET].loc[balance].stack(),
        f"{land} {TOTAL_SHEET!r}",
    )

    long = []
    for name in CARRIERS:
        table = (
            tables[name]
            .reset_index()
            .melt(id_vars=["item", "sector"], var_name="year", value_name="value_TJ")
        )
        table["carrier"] = name.replace("_", " ")
        long.append(table)
    result = pd.concat(long, ignore_index=True)
    result.insert(0, "nuts", NUTS_CODES[land])
    result.insert(0, "land", land)
    result["year"] = result["year"].astype(int)
    # checked in TJ, the unit of the source; written in TWh like nea_at.csv
    result["value_TWh"] = result.pop("value_TJ") / TJ_PER_TWH
    return result[["land", "nuts", "year", "item", "sector", "carrier", "value_TWh"]]


def check(parts: pd.Series, total: pd.Series, where: str) -> None:
    """
    Stop if summed carriers deviate from a published aggregate.

    Parameters
    ----------
    parts
        Sum of the member carriers, indexed by item, sector and year.
    total
        Published aggregate with the same index.
    where
        Location used in the error message.

    Raises
    ------
    ValueError
        If any deviation exceeds TOTAL_ATOL_TJ.
    """
    deviation = (parts - total.reindex(parts.index)).abs()
    # an entry without a published aggregate cannot be checked, so it stops too
    deviation = deviation.fillna(float("inf"))
    if deviation.gt(TOTAL_ATOL_TJ).any():
        worst = deviation.sort_values(ascending=False).head(5)
        raise ValueError(
            f"Carriers of {where} do not add up to the published aggregate; "
            f"largest deviations in TJ: {worst.to_dict()}."
        )


def check_edition(result: pd.DataFrame, version: str) -> None:
    """
    Stop if the newest year is not the pinned edition.

    Parameters
    ----------
    result
        Long Energiebilanz table.
    version
        Pinned edition from the dataset registry, e.g. "2025-v1".

    Raises
    ------
    ValueError
        If the newest year differs from the edition, or a Bundesland misses a
        year of the edition.
    """
    newest = int(result["year"].max())
    if newest != edition_year(version):
        raise ValueError(
            f"The Energiebilanz files hold data up to {newest}, but the registry pins "
            f"edition {version}. Bump the version in data/versions.csv and the "
            "configuration."
        )
    check_complete(result, "nuts", set(NUTS_CODES.values()), "Energiebilanz")


def main(snakemake: Snakemake) -> None:
    """
    Combine the Energiebilanz workbooks into one long CSV.

    Parameters
    ----------
    snakemake
        Snakemake object with one ODS input per land, ``params.version`` and
        ``output.energiebilanz_at``.
    """
    result = pd.concat(
        [
            read_workbook(path, land)
            for land, path in snakemake.input.items()
            if land != "code_files"  # rerun trigger only (F-WF-07)
        ],
        ignore_index=True,
    )
    check_edition(result, snakemake.params.version)
    result.to_csv(snakemake.output.energiebilanz_at, index=False)
    logger.info(f"Wrote {len(result)} Energiebilanz rows")


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_energiebilanz_at")

    configure_logging(snakemake)
    set_scenario_config(snakemake)
    main(snakemake)
