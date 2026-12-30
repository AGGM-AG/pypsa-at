# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for the Austrian industry path after the base year (F-IN-05, F-IN-11)."""

from pathlib import Path

import build_industrial_demand_overrides_at as bni
import pandas as pd
import pytest

NEFI = Path(__file__).parent.parent / "data" / "pypsa-at" / "nefi.csv"
STEEL = "Eisen- und Stahlerzeugung"
CHEMICALS = "Chemie und Petrochemie"


def nefi_row(scenario, variable, *values):
    """One IAMC row with values for 2025, 2030 and 2040."""
    unit = "Mt/yr" if variable.startswith("Production") else "TWh/yr"
    row = {"model": "NEFI", "scenario": scenario, "region": "Austria"}
    row |= {"variable": variable, "unit": unit}
    return row | dict(zip(["2025", "2030", "2040"], values))


@pytest.fixture
def nefi():
    """
    Invented scenarios with a steel and a chemicals sector.

    Against the statistics of ``base`` the factor of 2025 is 0.5 for chemicals
    (12 of 24 TWh) and 0.75 for steel (15 of 20 TWh).
    """
    demand, steel = "Demand|Industry|", "Production|Industry|Iron and Steel|"
    rows = [
        nefi_row("POI", demand + "Chemicals|Electricity", 9, 10, 20),
        nefi_row("POI", demand + "Chemicals|Hydrogen", 0, 6, 8),
        nefi_row("POI", demand + "Chemicals|Solar Thermal", 1, 2, 3),
        nefi_row("POI", demand + "Chemicals|Oil Feedstock", 15, 4, 1),
        nefi_row("POI", demand + "Iron and Steel|Coal and Coke", 20, 10, 0),
        nefi_row("POI", steel + "Primary", 6, 6, 6),
        nefi_row("POI", steel + "Imported HBI", 0, 3, 6),
        nefi_row("POI", steel + "Secondary EAF", 2, 2, 2),
        nefi_row("ZEM", demand + "Chemicals|Electricity", 9, 12, 24),
        nefi_row("ZEM", demand + "Iron and Steel|Coal and Coke", 20, 10, 0),
    ]
    return pd.DataFrame(rows)


@pytest.fixture
def base():
    """Base year: chemicals mostly in AT31, steel only in AT31."""
    rows = [
        ("AT12", CHEMICALS, "electricity", 1.0),
        ("AT31", CHEMICALS, "electricity", 3.0),
        ("AT12", CHEMICALS, "naphtha", 8.0),
        ("AT31", CHEMICALS, "naphtha", 0.0),
        ("AT31", STEEL, "coal", 15.0),
    ]
    return pd.DataFrame(rows, columns=["parent", "sector", "carrier", "value_TWh"])


@pytest.fixture
def keys():
    return pd.DataFrame(
        {"Chemical industry": [1, 1, 3], "Iron and steel": [0, 1, 0]},
        index=["AT121", "AT311", "AT312"],
    )


def build(base, nefi, keys, scenario="POI", horizons=(2025, 2030, 2040)):
    energy = bni.select_nefi(nefi, scenario)
    energy = bni.scale_nefi(energy, bni.sector_factors(base, energy, 2025))
    return bni.build_demand(base, energy, keys, list(horizons), 2025)


def national(demand):
    return demand.groupby(["year", "carrier"])["value_TWh"].sum()


@pytest.mark.parametrize(
    ("scenario", "electricity"), [("POI", [5, 10]), ("ZEM", [6, 12])]
)
def test_scenario_key_selects_the_path(base, nefi, keys, scenario, electricity):
    """Verifies F-IN-05-REQ-01."""
    totals = national(build(base, nefi, keys, scenario)[0])
    assert totals.loc[2025, "electricity"] == pytest.approx(4.0)
    assert [totals.loc[y, "electricity"] for y in (2030, 2040)] == pytest.approx(
        electricity
    )


def test_unknown_scenario_stops(nefi):
    """Verifies F-IN-05-REQ-01."""
    with pytest.raises(ValueError, match=r"'BAU', but the NEFI table has only"):
        bni.select_nefi(nefi, "BAU")


def test_horizon_missing_in_nefi_stops(base, nefi, keys):
    """Verifies F-IN-05-REQ-01."""
    with pytest.raises(ValueError, match="no values for the horizon 2035"):
        build(base, nefi, keys, horizons=(2025, 2035))


def test_horizon_before_the_base_year_stops(base, nefi, keys):
    """Verifies F-IN-05-REQ-01."""
    with pytest.raises(ValueError, match="2020 lies before the base year"):
        build(base, nefi, keys, horizons=(2020, 2030))


def test_bundesland_keeps_its_share_per_sector_and_carrier(base, nefi, keys):
    """Verifies F-IN-05-REQ-01."""
    demand, _ = build(base, nefi, keys)
    rows = demand.query(
        "year == 2030 & nea_sector == @CHEMICALS & carrier == 'electricity'"
    )
    # AT12 used 1 of 4 TWh; within AT31 the site key gives 1:3
    assert rows.set_index("region")["value_TWh"].to_dict() == pytest.approx(
        {"AT121": 1.25, "AT311": 0.9375, "AT312": 2.8125}
    )


def test_new_carrier_takes_the_share_of_the_sector(base, nefi, keys):
    """
    Hydrogen is new in chemicals: AT12 used 9 of the 12 TWh of the sector.

    Verifies F-IN-05-REQ-01.
    """
    demand, _ = build(base, nefi, keys)
    rows = demand.query(
        "year == 2030 & nea_sector == @CHEMICALS & carrier == 'hydrogen'"
    )
    assert rows.set_index("region")["value_TWh"].to_dict() == pytest.approx(
        {"AT121": 2.25, "AT311": 0.1875, "AT312": 0.5625}
    )


@pytest.mark.parametrize("scenario", ["POI", "ZEM"])
def test_oil_feedstock_follows_the_poi_row(base, nefi, keys, scenario):
    """Verifies F-IN-05-REQ-01."""
    totals = national(build(base, nefi, keys, scenario)[0])
    assert totals.loc[2030, "naphtha"] == pytest.approx(2.0)


def test_solar_heat_is_in_no_load(base, nefi, keys):
    """Verifies F-IN-07-REQ-01."""
    demand, excluded = build(base, nefi, keys)
    assert demand.query("year == 2030")["value_TWh"].sum() == pytest.approx(17.5)
    assert set(excluded["source_carrier"]) == {"Solar Thermal"}
    assert set(excluded["reason"]) == {bni.BEHIND_THE_GATE}


def test_every_horizon_sets_every_carrier_in_every_region(base, nefi, keys):
    """
    A carrier without energy gets a zero, so no upstream value remains.

    Verifies F-IN-05-REQ-01.
    """
    demand, _ = build(base, nefi, keys)
    entries = demand.groupby("year")[["region", "carrier"]].apply(
        lambda t: set(zip(t["region"], t["carrier"]))
    )
    assert entries[2025] == entries[2030] == entries[2040]
    assert ("AT121", "coal") in entries[2025]
    assert len(entries[2025]) == 3 * 8


def test_change_splits_into_level_difference_and_path(base, nefi):
    """Verifies F-IN-05-REQ-01."""
    energy = bni.select_nefi(nefi, "POI")
    table = bni.compare_with_nefi(base, energy, [2025, 2030, 2040], 2025)
    row = table.set_index(["sector", "carrier"]).loc[(STEEL, "coal")]
    assert row.to_dict() == pytest.approx(
        {
            "statistics_2025": 15.0,
            "nefi_2025": 20.0,
            "nefi_scaled_2025": 15.0,
            "factor": 0.75,
            "level_difference": 0.0,
            "path_change_2030": -7.5,
            "path_change_2040": -15.0,
        }
    )


@pytest.mark.parametrize("scenario", ["POI", "ZEM"])
def test_scaled_scenario_starts_at_the_statistics(base, nefi, scenario):
    """
    Every sector has the energy of the statistics in the base year.

    Verifies F-IN-05-REQ-01.
    """
    energy = bni.select_nefi(nefi, scenario)
    scaled = bni.scale_nefi(energy, bni.sector_factors(base, energy, 2025))
    start = bni.nefi_totals(scaled, 2025)[0].groupby("sector")["value_TWh"].sum()
    assert start.to_dict() == pytest.approx({CHEMICALS: 12.0, STEEL: 15.0})


def test_scaling_keeps_the_change_and_the_fuel_mix_of_nefi(base, nefi):
    """Verifies F-IN-05-REQ-01."""
    energy = bni.select_nefi(nefi, "POI")
    scaled = bni.scale_nefi(energy, bni.sector_factors(base, energy, 2025))
    years = [2025, 2030, 2040]
    for sector, factor in {CHEMICALS: 0.5, STEEL: 0.75}.items():
        rows = energy["sector"].eq(sector)
        expected = energy.loc[rows, years] * factor
        pd.testing.assert_frame_equal(scaled.loc[rows, years], expected)


def test_sector_without_statistics_stops(base, nefi):
    """Verifies F-IN-05-REQ-01."""
    energy = bni.select_nefi(nefi, "POI")
    with pytest.raises(ValueError, match="No energy in 2025 to scale the NEFI sectors"):
        bni.sector_factors(base.query("sector != @STEEL"), energy, 2025)


def test_steel_report_compares_with_the_announced_furnaces(nefi):
    """Verifies F-IN-05-REQ-01."""
    report = bni.steel_routes(nefi, bni.select_nefi(nefi, "POI"), "POI")
    report = report.set_index("quantity")
    furnace = "Primary steel without blast furnace (from coal use)"
    assert report.loc[furnace, [2025, 2030, 2040]].tolist() == [0.0, 3.0, 6.0]
    gap = report.loc["Deviation from the announcement", [2025, 2030]]
    assert gap.tolist() == pytest.approx([0.0, 3.0 - 2.45])
    assert report.at["Share Primary", 2030] == pytest.approx(0.75)


def test_published_table_covers_both_scenarios_and_all_sectors():
    """Verifies F-IN-11-REQ-01."""
    table = pd.read_csv(NEFI)
    assert set(table["scenario"]) == {"POI", "ZEM"}
    for scenario in ("POI", "ZEM"):
        energy = bni.select_nefi(table, scenario)
        assert set(energy["sector"]) == set(bni.SECTORS.index)
        assert set(energy["source_carrier"]) <= set(bni.NEFI_CARRIERS)
    assert not table.duplicated(["scenario", "variable"]).any()
    assert table.filter(regex=r"^\d{4}$").min(axis=None) >= 0


def test_chemicals_electricity_does_not_break_after_the_first_year():
    """
    The sector table of the workbook falls from 5.5 to 2.2 TWh in 2030.

    Verifies F-IN-11-REQ-01.
    """
    electricity = bni.select_nefi(pd.read_csv(NEFI), "POI").query(
        "sector == @CHEMICALS & source_carrier == 'Electricity'"
    )
    path = electricity.filter(items=[2025, 2030, 2035, 2040, 2045, 2050]).iloc[0]
    assert path.is_monotonic_increasing
