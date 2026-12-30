# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Convert the NEFI industry workbook of AIT to the IAMC table PyPSA-AT reads.

The block positions, label mappings and hydrogen rules follow Max Nutz,
infra-ensure/ESM_scenario_preprocessing, pull requests 28 and 29 (MIT, Copyright
(c) 2026 Institute of Sustainable Economic Development). Four points differ
from that IAMC export:

- scenarios carry the NEFI names POI and ZEM;
- district heating and solar thermal are separate variables, because solar
  heat is produced behind the plant gate and is no Load (F-IN-07-REQ-01);
- the oil feedstock of the chemical industry and the steel routes are added;
- chemicals in POI come from the sheet ``test``. The sector table of that
  scenario breaks after 2025: electricity falls from 5.5 to 2.2 TWh in 2030.
  With the values of ``test`` the sectors add up to the manufacturing total.

Rule
----
None. The workbook is not public, so no rule runs this script. Run it by hand
for a new edition: ``python scripts/pypsa-at/build_nefi_at.py <xlsx> <csv>``.
"""

import argparse

import openpyxl
import pandas as pd
from openpyxl.worksheet.worksheet import Worksheet

YEARS = [2025, 2030, 2035, 2040, 2045, 2050]
FIRST_YEAR_COLUMN = 8  # column H; columns C to G hold 2017 to 2021
TOLERANCE_TWH = 1e-6

SHEETS = {"POI": "Scenario 1", "ZEM": "Scenario 2.a"}

# sector -> (first, last) row of its block in the POI and in the ZEM sheet
BLOCKS = {
    "Iron and Steel": ((24, 40), (38, 54)),
    # row 43 of the POI sheet is a hydrogen share of the gas grid with a shifted label
    "Chemicals": ((44, 59), (58, 74)),
    "Pulp and Paper": ((64, 77), (78, 92)),
    "Non-Metallic Minerals": ((81, 95), (98, 112)),
    "Machinery": ((99, 113), (116, 130)),
    "Non-Ferrous Metals": ((117, 131), (134, 148)),
    "Transport Equipment": ((135, 149), (152, 166)),
    "Food and Beverages": ((153, 167), (170, 184)),
    "Wood": ((171, 185), (188, 202)),
    "Textiles": ((189, 203), (206, 220)),
    "Non-Specified": ((207, 221), (224, 238)),
    "Construction": ((225, 239), (242, 256)),
    "Mining": ((243, 257), (260, 274)),
}

CARRIERS = {
    "Waste": "Waste",
    "Biofuels": "Biomass",
    "Electricity": "Electricity",
    "El. for Heat Pumps": "Electricity",
    "Electricity for HPs": "Electricity",
    "Solar thermal": "Solar Thermal",
    "Coal": "Coal and Coke",
    "Oil": "Oil",
    "Gas grid mix": "Methane",
    "CH4": "Methane",
    "Bio-CH4": "Methane",
    "Biogas": "Methane",
    "Synth-CH4": "Methane",
    "District Heating": "District Heating",
    "Hydrogen": "Hydrogen",
    # labels of the sheet "test"
    "Gas": "Methane",
    "Hydrogen, H2": "Hydrogen",
}

# Chemicals of POI in the sheet "test": the rows of both tables and the label
# columns of final energy and of feedstock and conversion losses. The unit and
# the years 2017 to 2021 stand between a label and the value of 2025.
CHEMICALS_ROWS = range(64, 76)
CHEMICALS_HEADER_ROW = 62
CHEMICALS_LABEL_COLUMNS = (2, 16)
LABEL_TO_FIRST_YEAR = 7
TWH_PER_GWYR = 8.76

FEEDSTOCK_LABEL = "Chem. Ind. Foss. Rohstoffe (ölbasiert)"
FEEDSTOCK_ROW = 18

# steel route -> label in the sheet "Economy"
STEEL_LABELS = {
    "Primary": "Iron & Steel, primary",
    "Imported HBI": "of which imported as HB-DRI",
    "Secondary EAF": "Steel secondary (EAF)",
}
ECONOMY_ROWS = {"POI": range(46, 81), "ZEM": range(85, 115)}


def year_values(
    sheet: Worksheet, row: int, first: int = FIRST_YEAR_COLUMN
) -> list[float]:
    """
    Read the values of the scenario years in one row; empty cells count as 0.

    Parameters
    ----------
    sheet
        Worksheet to read.
    row
        Row number.
    first
        Column of the year 2025.

    Returns
    -------
    :
        One value per entry of ``YEARS``.
    """
    cells = [sheet.cell(row, first + i).value for i in range(len(YEARS))]
    return [float(value or 0.0) for value in cells]


def read_sector(sheet: Worksheet, first: int, last: int) -> pd.DataFrame:
    """
    Read the final energy of one sector block per carrier.

    Rows below the total are alternative splits of the same energy, and a
    hydrogen row above district heating is a share of the gas grid, so both
    would count energy twice.

    Parameters
    ----------
    sheet
        Scenario worksheet.
    first
        First row of the block.
    last
        Last row of the block.

    Returns
    -------
    :
        TWh per carrier (index) and year (columns).

    Raises
    ------
    ValueError
        If a label is unknown or the carriers do not add up to the total of
        the block.
    """
    labels = {r: str(sheet.cell(r, 1).value or "").strip() for r in range(first, last)}
    total = next((r for r, label in labels.items() if label == "Total energy"), None)
    heat = next((r for r, label in labels.items() if label == "District Heating"), None)
    where = f"{sheet.title} rows {first}-{last}"
    if total is None or heat is None:
        raise ValueError(f"{where}: no total or district heating row.")
    rows = {
        r: label
        for r, label in labels.items()
        if label and r < total and not (label == "Hydrogen" and r < heat)
    }
    if unknown := sorted(set(rows.values()) - set(CARRIERS)):
        raise ValueError(f"{where}: unknown labels {unknown}.")
    table = pd.DataFrame(
        [year_values(sheet, r) for r in rows],
        index=[CARRIERS[label] for label in rows.values()],
        columns=YEARS,
    )
    table = table.groupby(level=0).sum()
    gap = (table.sum() - year_values(sheet, total)).abs().max()
    if gap > TOLERANCE_TWH:
        raise ValueError(f"{where}: carriers miss the total by {gap:.6f} TWh.")
    return table


def read_poi_chemicals(workbook: openpyxl.Workbook) -> pd.DataFrame:
    """
    Read the energy of the POI chemical industry, feedstock included.

    Parameters
    ----------
    workbook
        NEFI workbook.

    Returns
    -------
    :
        TWh per carrier (index) and year (columns).

    Raises
    ------
    ValueError
        If a table moved, a label is unknown or a carrier is negative.
    """
    sheet = workbook["test"]
    tables = []
    for column in CHEMICALS_LABEL_COLUMNS:
        first = column + LABEL_TO_FIRST_YEAR
        labels = [str(sheet.cell(r, column).value).strip() for r in CHEMICALS_ROWS]
        unknown = sorted(set(labels) - set(CARRIERS))
        if unknown or year_values(sheet, CHEMICALS_HEADER_ROW, first) != YEARS:
            raise ValueError(f"test: the chemicals table moved, labels {unknown}.")
        values = [year_values(sheet, r, first) for r in CHEMICALS_ROWS]
        carriers = [CARRIERS[label] for label in labels]
        tables.append(pd.DataFrame(values, index=carriers, columns=YEARS))
    table = pd.concat(tables).groupby(level=0).sum() * TWH_PER_GWYR
    if (table < -TOLERANCE_TWH).any(axis=None):
        raise ValueError(f"test: negative energy of chemicals:\n{table}")
    return table


def read_energy(workbook: openpyxl.Workbook) -> pd.DataFrame:
    """
    Read the final energy of every scenario, sector and carrier.

    Parameters
    ----------
    workbook
        NEFI workbook.

    Returns
    -------
    :
        Wide table with scenario, variable, unit and one column per year.
    """
    tables = []
    for position, (scenario, name) in enumerate(SHEETS.items()):
        for sector, blocks in BLOCKS.items():
            if (scenario, sector) == ("POI", "Chemicals"):
                table = read_poi_chemicals(workbook)
            else:
                table = read_sector(workbook[name], *blocks[position])
            table.insert(0, "variable", f"Demand|Industry|{sector}|" + table.index)
            tables.append(table.assign(scenario=scenario, unit="TWh/yr"))
    return pd.concat(tables, ignore_index=True)


def read_feedstock(workbook: openpyxl.Workbook) -> pd.DataFrame:
    """
    Read the oil feedstock of the chemical industry, which only POI reports.

    Parameters
    ----------
    workbook
        NEFI workbook.

    Returns
    -------
    :
        One row in the layout of ``read_energy``.

    Raises
    ------
    ValueError
        If the row or its year header moved.
    """
    sheet = workbook[SHEETS["POI"]]
    # this block has no unit column, so its years start one column earlier
    first = FIRST_YEAR_COLUMN - 1
    if sheet.cell(FEEDSTOCK_ROW, 1).value != FEEDSTOCK_LABEL or (
        year_values(sheet, 3, first) != YEARS
    ):
        raise ValueError(f"{sheet.title}: the feedstock row {FEEDSTOCK_ROW} moved.")
    row = dict(zip(YEARS, year_values(sheet, FEEDSTOCK_ROW, first)))
    variable = "Demand|Industry|Chemicals|Oil Feedstock"
    return pd.DataFrame(
        [{"scenario": "POI", "variable": variable, "unit": "TWh/yr"} | row]
    )


def read_steel(workbook: openpyxl.Workbook) -> pd.DataFrame:
    """
    Read the Austrian steel output per route.

    Parameters
    ----------
    workbook
        NEFI workbook.

    Returns
    -------
    :
        Rows in the layout of ``read_energy``, in Mt of steel per year.

    Raises
    ------
    ValueError
        If a route is missing or listed twice.
    """
    sheet = workbook["Economy"]
    records = []
    for scenario, rows in ECONOMY_ROWS.items():
        for route, label in STEEL_LABELS.items():
            found = [r for r in rows if str(sheet.cell(r, 1).value).strip() == label]
            if len(found) != 1:
                raise ValueError(f"Economy: {len(found)} rows {label!r} in {scenario}.")
            variable = f"Production|Industry|Iron and Steel|{route}"
            record = {"scenario": scenario, "variable": variable, "unit": "Mt/yr"}
            records.append(record | dict(zip(YEARS, year_values(sheet, found[0]))))
    return pd.DataFrame(records)


def build_nefi(path: str) -> pd.DataFrame:
    """
    Build the IAMC table from the workbook.

    Parameters
    ----------
    path
        Path of the NEFI workbook.

    Returns
    -------
    :
        Wide IAMC table, sorted by scenario and variable.
    """
    workbook = openpyxl.load_workbook(path, data_only=True)
    readers = (read_energy, read_feedstock, read_steel)
    table = pd.concat([read(workbook) for read in readers], ignore_index=True)
    table = table.assign(model="NEFI", region="Austria")
    columns = ["model", "scenario", "region", "variable", "unit", *YEARS]
    return table[columns].sort_values(["scenario", "variable"], ignore_index=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build nefi.csv from the workbook.")
    parser.add_argument("workbook", help="NEFI workbook (xlsx)")
    parser.add_argument("csv", help="output file, data/pypsa-at/nefi.csv")
    arguments = parser.parse_args()
    build_nefi(arguments.workbook).to_csv(
        arguments.csv, index=False, float_format="%.6f"
    )
