# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Extract the Statistik Austria vehicle stock into one long table.

Reads table 7 (vehicle stock by Bundesland, registration district and vehicle
type) of the ``kfz-bestand_<year>.ods`` workbook and writes one row per
registration district and vehicle type. The registration districts without a
region (Polizei, Post, Bahn) keep the Bundesland whose total counts them (Wien). The table is the archived version of
the dataset ``kfz-bestand-at`` (F-DA-02, F-DA-07). The extraction stops when the
districts do not add up to the published totals and, with `source: build`, when
the workbook is not the pinned edition.
"""

import logging
import re

import pandas as pd
from snakemake.script import Snakemake

from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)

SHEET = "tab_7"
DISTRICT_COLUMN = "Bundesland und Zulassungsbezirk"
NATIONAL_TOTAL = "Österreich"
STATE_TOTAL_SUFFIX = " insgesamt"
ROW_TOTAL = "Kfz insgesamt"
OUTPUT_COLUMNS = ["federal_state", "district", "vehicle_type", "date", "vehicles"]


def stock_date(raw: pd.DataFrame, version: str | None) -> str:
    """
    Return the reference date of the table and check it against the version.

    Parameters
    ----------
    raw
        Sheet ``tab_7`` read without a header.
    version
        Registry version of the dataset, the year of the stock; None skips the check.

    Returns
    -------
    :
        Reference date in ISO format, e.g. ``2025-12-31``.
    """
    title = str(raw.iloc[0, 0])
    match = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", title)
    if match is None:
        raise ValueError(f"No reference date in the table title: {title!r}")
    day, month, year = match.groups()
    if version is not None and year != version:
        raise ValueError(
            f"The workbook holds the stock of {year}, the registry pins {version}. "
            "Bump the version in data/pypsa-at/versions.csv and the configuration."
        )
    return f"{year}-{month}-{day}"


def extract(raw: pd.DataFrame, version: str | None) -> pd.DataFrame:
    """
    Turn table 7 into a long table and check it against its totals.

    Parameters
    ----------
    raw
        Sheet ``tab_7`` read without a header.
    version
        Registry version of the dataset, the year of the stock; None skips the check.

    Returns
    -------
    :
        One row per registration district and vehicle type.
    """
    date = stock_date(raw, version)
    table = raw.iloc[1:].copy()
    table.columns = table.iloc[0]
    table = table.iloc[1:].rename(columns={DISTRICT_COLUMN: "district"})
    table["district"] = table["district"].astype("string").str.strip()
    table = table.loc[
        table["district"].notna() & ~table["district"].str.startswith("Q:")
    ]
    # footnote markers follow a lower-case letter: "Motorräder1" -> "Motorräder",
    # while "Lkw N1" and "Lkw N2 + N3" stay
    table.columns = [re.sub(r"(?<=[a-zäöü])\d+$", "", str(c)) for c in table.columns]
    table = table.set_index("district").replace({"-": 0}).apply(pd.to_numeric)

    is_state = table.index.str.endswith(STATE_TOTAL_SUFFIX)
    state = pd.Series(
        table.index.where(is_state).str.removesuffix(STATE_TOTAL_SUFFIX),
        index=table.index,
    ).ffill()
    national = table.loc[NATIONAL_TOTAL]
    districts = table.loc[~is_state & (table.index != NATIONAL_TOTAL)]
    states = state[districts.index]

    for name, total in table.loc[is_state].iterrows():
        rows = districts.loc[states == name.removesuffix(STATE_TOTAL_SUFFIX)]
        if not rows.sum().equals(total):
            raise ValueError(f"The districts of {name} do not add up to its total.")
    if not districts.sum().equals(national):
        raise ValueError("The districts do not add up to the national total.")
    if not districts.drop(columns=ROW_TOTAL).sum(axis=1).equals(districts[ROW_TOTAL]):
        raise ValueError(f"The vehicle types do not add up to {ROW_TOTAL!r}.")
    districts = districts.drop(columns=ROW_TOTAL)

    long = (
        districts.rename_axis(columns="vehicle_type")
        .stack()
        .rename("vehicles")
        .reset_index()
    )
    long.insert(0, "federal_state", long["district"].map(states))
    long["date"] = date
    logger.info(
        f"Extracted {len(districts)} registration districts and "
        f"{districts.shape[1]} vehicle types of the stock at {date}."
    )
    return long[OUTPUT_COLUMNS]


def main(snakemake: Snakemake) -> None:
    """
    Write the long vehicle-stock table.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object providing inputs, params, and config.

    Returns
    -------
    :
        Result is written to the snakemake output
    """
    raw = pd.read_excel(snakemake.input.ods, sheet_name=SHEET, header=None)
    extract(raw, snakemake.params.version).to_csv(
        snakemake.output.kfz_bestand, index=False
    )


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("extract_kfz_bestand_at")
    configure_logging(snakemake)
    set_scenario_config(snakemake)
    main(snakemake)
