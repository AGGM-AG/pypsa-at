# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Extract the Statistik Austria municipality register into one long table.

Reads the sheet ``Gemeinden`` of the ``RegGemVz<year>.ods`` workbook and writes
one row per municipality, indicator (area, buildings, population) and reference
date. The table is the archived version of the dataset ``statistik-at-regions``
(F-DA-02, F-DA-07). With `source: build` the extraction stops when the
workbook is not the pinned edition.
"""

import logging
import re

import pandas as pd
from snakemake.script import Snakemake

from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)

SHEET = "Gemeinden"
JUDICIAL_CODE = "Gerichtsbezirks kennziffer"
IDENTIFIERS = {
    "Bundeslandkennziffer": "federal_state_code",
    "Bundesland": "federal_state",
    "NUTS3-Code": "nuts3_code",
    "NUTS3": "nuts3_name",
    "Kennziffer Bezirk": "district_code",
    "Name Bezirk": "district_name",
    JUDICIAL_CODE: "district_code_judicial",
    "Gerichtsbezirksname": "district_name_judicial",
    "Gemeinde kennziffer": "municipality_code",
    "Gemeindename": "municipality_name",
    "Status": "status",
    "PLZ Gemeindeamt": "postal_code",
}
INDICATORS = {
    "Fläche in ha": "area_ha",
    "Gebäude": "buildings",
    "Bevölkerungszahl": "population",
}
INDICATOR_COLUMN = re.compile(
    r"(?P<label>.+) (?P<day>\d{2})\.(?P<month>\d{2})\.(?P<year>\d{4})"
)
# Codes are integers; the empty cells of the sheet make pandas read them as floats
CODES = [
    "federal_state_code",
    "district_code",
    "district_code_judicial",
    "municipality_code",
    "postal_code",
]
OUTPUT_COLUMNS = [*IDENTIFIERS.values(), "indicator", "date", "value"]


def indicator_columns(columns: pd.Index) -> dict[str, tuple[str, str]]:
    """
    Map the dated indicator columns to their indicator and ISO date.

    Parameters
    ----------
    columns
        Columns of the sheet ``Gemeinden``.

    Returns
    -------
    :
        Column name to (indicator, date), e.g.
        ``"Bevölkerungszahl 01.01.2025" -> ("population", "2025-01-01")``.
    """
    mapping = {}
    for column in columns:
        if column in IDENTIFIERS:
            continue
        match = INDICATOR_COLUMN.fullmatch(str(column))
        if match is None or match["label"] not in INDICATORS:
            raise ValueError(f"Unknown column in the municipality register: {column!r}")
        date = f"{match['year']}-{match['month']}-{match['day']}"
        mapping[column] = (INDICATORS[match["label"]], date)
    return mapping


def extract(sheet: pd.DataFrame, version: str | None) -> pd.DataFrame:
    """
    Turn the municipality sheet into a long table.

    Parameters
    ----------
    sheet
        Sheet ``Gemeinden`` read with its header row.
    version
        Registry version of the dataset, the year of the register; None skips the check.

    Returns
    -------
    :
        One row per municipality, indicator and reference date.
    """
    indicators = indicator_columns(sheet.columns)
    newest = max(date for _, date in indicators.values())[:4]
    if version is not None and newest != version:
        raise ValueError(
            f"The register holds data up to {newest}, the registry pins {version}. "
            "Bump the version in data/pypsa-at/versions.csv and the configuration."
        )
    # Rows of municipalities in several judicial districts carry the list of
    # districts (with commas) and are followed by one row per judicial district.
    sheet = sheet.ffill()[
        ~(
            sheet[JUDICIAL_CODE].isna()
            | sheet[JUDICIAL_CODE].astype(str).str.contains(",")
        )
    ]
    sheet = sheet.rename(columns=IDENTIFIERS)
    sheet[CODES] = sheet[CODES].apply(pd.to_numeric, errors="raise").astype("Int64")
    long = sheet.melt(
        id_vars=list(IDENTIFIERS.values()), var_name="column", value_name="value"
    )
    long[["indicator", "date"]] = pd.DataFrame(
        long["column"].map(indicators).tolist(), index=long.index
    )
    long["value"] = pd.to_numeric(long["value"], errors="raise")
    logger.info(
        f"Extracted {len(sheet)} municipality rows and {len(indicators)} indicator columns."
    )
    return long[OUTPUT_COLUMNS]


def main(snakemake: Snakemake) -> None:
    """
    Write the long municipality register table.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object providing inputs, params, and config.

    Returns
    -------
    :
        Result is written to the snakemake output
    """
    sheet = pd.read_excel(snakemake.input.ods, sheet_name=SHEET, engine="odf")
    extract(sheet, snakemake.params.version).to_csv(
        snakemake.output.regions, index=False
    )


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("extract_statistik_at_regions_at")
    configure_logging(snakemake)
    set_scenario_config(snakemake)
    main(snakemake)
