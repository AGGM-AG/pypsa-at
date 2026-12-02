# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for the 1990 baseline of the national CO2 budgets."""

import pandas as pd
import pytest

from mods.constraints.co2_budget import co2_emissions_1990

SECTORS = {
    "transport": True,
    "heating": True,
    "industry": True,
    "agriculture": False,
}


@pytest.fixture
def co2_totals_file(tmp_path) -> str:
    """Two countries, two years, in the (country, year) layout of PyPSA-Eur."""
    columns = [
        "electricity",
        "rail non-elec",
        "road non-elec",
        "residential non-elec",
        "services non-elec",
        "industrial non-elec",
        "industrial processes",
        "domestic aviation",
        "domestic navigation",
        "international aviation",
        "international navigation",
        "agriculture",
        "LULUCF",
    ]
    rows = {
        ("AT", 1990): [1.0] * len(columns),
        ("AT", 2020): [9.0] * len(columns),
        ("DE", 1990): [2.0] * len(columns),
        ("DE", 2020): [9.0] * len(columns),
    }
    df = pd.DataFrame.from_dict(rows, orient="index", columns=columns)
    df.index = pd.MultiIndex.from_tuples(df.index, names=["country", "year"])
    path = tmp_path / "co2_totals.csv"
    df.to_csv(path)
    return str(path)


def test_uses_1990_row_per_country(co2_totals_file):
    result = co2_emissions_1990(co2_totals_file, SECTORS)

    assert result.index.tolist() == ["AT", "DE"]


def test_sums_modelled_sectors_including_international_bunkers(co2_totals_file):
    result = co2_emissions_1990(co2_totals_file, SECTORS)

    # 11 sectors: everything except agriculture (disabled) and LULUCF
    assert result["AT"] == pytest.approx(11.0)
    assert result["DE"] == pytest.approx(22.0)


def test_follows_sector_switches(co2_totals_file):
    options = SECTORS | {"industry": False, "agriculture": True}
    result = co2_emissions_1990(co2_totals_file, options)

    # electricity, 2 transport, 2 heating, agriculture
    assert result["AT"] == pytest.approx(6.0)
