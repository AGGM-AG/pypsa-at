# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for scripts/pypsa-at/build_heating_stock_at.py with mocked inputs."""

from pathlib import Path

import build_heating_stock_at as module
import pandas as pd
import pytest

ROOT = Path(__file__).parents[1]
EFFICIENCIES = {
    sector: {"gas": 0.8, "oil": 0.5, "biomass": 0.75}
    for sector in ("households", "services")
}
HEAT = "Raumklima und Warmwasser"
PROCESS = "Prozesswärme <200 °C"


@pytest.fixture
def nea() -> pd.DataFrame:
    """NEA of one Bundesland; useful heat of buildings is 10 TWh."""
    rows = [
        ("Private Haushalte", "Erdgas", HEAT, 5.0),
        ("Private Haushalte", "Heizöl", HEAT, 2.0),
        ("Private Haushalte", "Scheitholz", HEAT, 4.0),
        ("Private Haushalte", "Umgebungswärme etc.", HEAT, 1.0),
        ("Offentliche und Private Dienstleistungen", "Elektrische Energie", HEAT, 1.5),
        # none of these is decentral building heat
        ("Private Haushalte", "Fernwärme", HEAT, 50.0),
        ("Private Haushalte", "Erdgas", PROCESS, 50.0),
        ("Landwirtschaft", "Scheitholz", PROCESS, 4.0),
        ("Landwirtschaft", "Elektrische Energie", HEAT, 1.0),
    ]
    table = pd.DataFrame(
        rows, columns=["Bereich", "Energieträger", "Nutzenergiekategorie", "value_TWh"]
    )
    return table.assign(year=2025, **{"NUTS-2 Code": "AT12"})


@pytest.fixture
def boilers(nea) -> pd.DataFrame:
    """Boiler shares; half a TWh of the services electricity is cooling."""
    return module.boiler_shares(nea, 2025, EFFICIENCIES, {"services": 0.5})


@pytest.fixture
def heat() -> pd.DataFrame:
    """Heat of two regions; agriculture is on the rural bus."""
    rows = [
        ("AT121", "rural heat", 60.0),
        ("AT121", "agriculture heat", 20.0),
        ("AT121", "urban decentral heat", 80.0),
        ("AT122", "rural heat", 30.0),
        ("AT122", "agriculture heat", 10.0),
        ("AT122", "urban central heat", 500.0),
    ]
    table = pd.DataFrame(rows, columns=["region", "carrier", "value"])
    return module.system_heat(table.assign(year=2025), 2025)


@pytest.fixture
def shares(boilers, heat) -> pd.DataFrame:
    """Shares per region and heat system in columns per technology."""
    dwellings = pd.DataFrame(
        {"heat pump": [70], "resistive heater": [30]}, index=["AT12"]
    )
    table = module.stock_shares(boilers, dwellings, heat)
    return table.pivot(
        index=["region", "heat_system"], columns="technology", values="share"
    )


def test_boilers_take_their_share_of_useful_heat(boilers):
    """Verifies F-HT-04-REQ-01."""
    expected = {"gas boiler": 0.4, "oil boiler": 0.1, "biomass boiler": 0.3}
    assert boilers.loc[("buildings", "AT12")].to_dict() == pytest.approx(expected)
    # agriculture includes process heat: 3 of 4 TWh from biomass
    assert boilers.loc[("agriculture", "AT12"), "biomass boiler"] == pytest.approx(0.75)


def test_dwellings_split_the_rest(shares):
    """Verifies F-HT-04-REQ-01."""
    urban = shares.loc[("AT121", "urban decentral")]
    assert urban["resistive heater"] == pytest.approx(0.2 * 0.3)
    assert urban["air heat pump"] == pytest.approx(0.2 * 0.7)
    assert urban["ground heat pump"] == 0


def test_shares_cover_the_whole_peak(shares):
    """Verifies F-HT-04-REQ-01."""
    assert shares.sum(axis=1).to_numpy() == pytest.approx(1.0)


def test_rural_shares_include_agriculture(shares):
    """Verifies F-HT-04-REQ-01."""
    rural = shares.xs("rural", level="heat_system")
    assert rural["biomass boiler"].to_numpy() == pytest.approx(0.75 * 0.3 + 0.25 * 0.75)


def test_ground_share_holds_per_bundesland(shares):
    """Verifies F-HT-04-REQ-01."""
    size = pd.Series({"rural": 120.0, "urban decentral": 80.0})
    pumps = shares.loc["AT121", ["air heat pump", "ground heat pump"]].mul(size, axis=0)
    ground = pumps["ground heat pump"].sum() / pumps.sum().sum()
    assert ground == pytest.approx(module.GROUND_SHARE)


def test_collectors_follow_building_heat(heat):
    """Verifies F-HT-04-REQ-01."""
    area = module.solar_area(heat)
    assert area["area"].sum() == pytest.approx(module.SOLAR_AREA)
    rural = area.query("region == 'AT122' & heat_system == 'rural'")["area"].item()
    assert rural == pytest.approx(module.SOLAR_AREA * 30 / 170)


def test_vintages_end_in_the_base_year():
    """Verifies F-HT-04-REQ-05."""
    years = pd.DataFrame(
        {
            "technology": "gas boiler",
            "build_year": [2015, 2016, 2020, 2021, 2025],
            "share": [0.1, 0.2, 0.3, 0.2, 0.2],
        }
    )
    vintages = module.bin_build_years(years, 2025, 5).set_index("build_year")["share"]
    assert vintages.to_dict() == pytest.approx({2015: 0.1, 2020: 0.5, 2025: 0.4})
    with pytest.raises(ValueError, match="after the base year"):
        module.bin_build_years(years, 2020, 5)


def test_build_year_table_is_complete():
    """Verifies F-HT-04-REQ-05: every share names its basis and source."""
    table = pd.read_csv(ROOT / "data/pypsa-at/heating_build_years_AT.csv", comment="#")
    totals = table.groupby("technology")["share"].sum()
    assert totals.to_numpy() == pytest.approx(1.0, abs=0.002)
    assert table["basis"].isin(["reported", "chart", "derived", "assumed"]).all()
    assert table["source"].notna().all()
    derived = table.query("technology.isin(['gas boiler', 'oil boiler'])")
    assert (derived["basis"].eq("derived") == derived["build_year"].lt(2013)).all()
