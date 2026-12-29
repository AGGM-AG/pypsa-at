# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Unit tests for scripts/pypsa-at/build_tyndp_trajectories_at.py."""

import pandas as pd
import pytest
from build_tyndp_trajectories_at import build_trajectories, interpolate_horizons

from mods.utils import read_tyndp_zones, select_tyndp
from test.conftest import TYNDP_ZONES_CSV

CARRIER_MAP = pd.read_csv("data/pypsa-at/pemmdb_technology_map.csv")


def _capacity(node, carrier, type_, year, value, quantity="p_nom"):
    return {
        "edition": "2026",
        "scenario": "NT+",
        "market_node": node,
        "pemmdb_carrier": carrier,
        "pemmdb_type": type_,
        "quantity": quantity,
        "unit": "MW",
        "value": value,
        "year": year,
    }


def test_select_tyndp_fails_on_a_missing_scenario():
    table = pd.DataFrame([_capacity("AT00", "Wind", "Onshore wind e-market", 2030, 1)])
    with pytest.raises(ValueError, match="no rows for edition 2026, scenario DE"):
        select_tyndp(table, {"edition": 2026, "scenario": "DE"}, "pemmdb_capacities")


def test_select_tyndp_keeps_scenario_independent_rows():
    table = pd.DataFrame(
        {"edition": ["2026", "2026", "2024"], "scenario": ["none", "DE", "none"]}
    ).assign(value=[1, 2, 3])
    out = select_tyndp(table, {"edition": 2026, "scenario": "NT+"}, "ntc")
    assert out["value"].tolist() == [1]
    assert list(out.columns) == ["value"]


def test_interpolate_horizons_is_linear_inside_and_constant_outside():
    bands = pd.DataFrame(
        {
            "bus": "AT00",
            "pypsa_eur_carrier": "onwind",
            "year": [2030, 2040],
            "value": [100.0, 200.0],
        }
    )
    out = interpolate_horizons(bands, [2025, 2035, 2050]).set_index("pyear")
    assert out["value"].to_dict() == {2025: 100.0, 2035: 150.0, 2050: 200.0}


def test_build_trajectories_sums_types_and_sets_nt_plus_as_upper_band():
    capacities = pd.DataFrame(
        [
            _capacity("AT00", "Wind", "Onshore wind e-market", 2030, 8000.0),
            _capacity("AT00", "Wind", "Onshore wind dedicated", 2030, 400.0),
            _capacity("AT00", "Solar", "Rooftop", 2030, 5000.0),
            # no corridor carrier: dropped
            _capacity("AT00", "Hydro", "Run of River - Turbine", 2030, 5217.8),
            # an energy quantity never feeds a power band
            _capacity(
                "AT00",
                "Battery",
                "Battery Utility Scale Discharge",
                2030,
                9.0,
                quantity="e_nom",
            ),  # fmt: skip
            # a node without a modelled country: dropped
            _capacity("TR00", "Solar", "Rooftop", 2030, 10.0),
        ]
    )
    zones = read_tyndp_zones(TYNDP_ZONES_CSV)
    zones.loc[zones["market_node"] == "TR00", ["country", "zone"]] = ""
    out = build_trajectories(capacities, CARRIER_MAP, zones, [2030], "NT+").set_index(
        ["bus", "pypsa_eur_carrier"]
    )
    assert set(out.index) == {("AT00", "onwind"), ("AT00", "solar rooftop")}
    assert out.loc[("AT00", "onwind"), "p_nom_max"] == 8400.0
    assert (out["p_nom_min"] == 0.0).all()
    assert (out["scenario"] == "NT+").all()


def test_carrier_map_has_one_carrier_per_pemmdb_type():
    key = ["pemmdb_carrier", "pemmdb_type", "quantity"]
    assert not CARRIER_MAP.duplicated(key).any()
