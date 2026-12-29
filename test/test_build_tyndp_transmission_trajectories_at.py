# SPDX-FileCopyrightText: 2025-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Unit tests for scripts/pypsa-at/build_tyndp_transmission_trajectories_at.py."""

import pandas as pd
import pypsa
import pytest
from build_tyndp_transmission_trajectories_at import (
    build_tyndp_transmission_trajectories_at,
    check_ntc_complete,
    ntc_per_horizon,
)

from mods.utils import read_tyndp_zones, resolve_tyndp_locations
from test.conftest import TYNDP_ZONES_CSV

ZONES = read_tyndp_zones(TYNDP_ZONES_CSV)
LOCATIONS = resolve_tyndp_locations({}, False, ZONES, countries=["AT", "DE", "CH"])


def _ntc(year, border, item, direct, indirect):
    from_node, to_node = border.split("-")
    return {
        "edition": "2026",
        "scenario": "none",
        "year": year,
        "border": border,
        "from_node": from_node,
        "to_node": to_node,
        "item": item,
        "direct": direct,
        "indirect": indirect,
        "unit": "MW",
    }


NTC = pd.DataFrame(
    [
        _ntc(2030, "AT00-DE00", "reference", 4900.0, 4900.0),
        _ntc(2030, "AT00-DE00", "summary", 5000.0, 4950.0),
        _ntc(2040, "AT00-DE00", "reference", 4900.0, 4900.0),
        _ntc(2040, "AT00-DE00", "summary", 8050.0, 7550.0),
        _ntc(2040, "AT00-DE00", "P47", 3150.0, 2650.0),
        _ntc(2030, "CH00-AT00", "reference", 1200.0, 1100.0),
        _ntc(2030, "CH00-AT00", "summary", 1200.0, 1100.0),
        _ntc(2040, "CH00-AT00", "summary", 1700.0, 1500.0),
        # outside the run's countries: dropped
        _ntc(2030, "AT00-SI00", "summary", 500.0, 500.0),
        _ntc(2040, "AT00-SI00", "summary", 500.0, 500.0),
    ]
)


def test_ntc_per_horizon_takes_the_latest_summary_up_to_the_horizon():
    out = ntc_per_horizon(NTC, [2025, 2035, 2050])
    at_de = out[(out["FROM NODE"] == "AT00") & (out["TO NODE"] == "DE00")]
    assert at_de.set_index("year")["direct_capacity"].to_dict() == {
        2025: 4900.0,
        2035: 5000.0,
        2050: 8050.0,
    }


def test_build_tyndp_transmission_trajectories_maps_and_orients_borders():
    result = build_tyndp_transmission_trajectories_at(NTC, LOCATIONS, [2030, 2040])
    expected = pd.DataFrame(
        [
            ("AT", "CH", 1100.0, 1200.0, 2030),
            ("AT", "DE", 5000.0, 4950.0, 2030),
            ("AT", "CH", 1500.0, 1700.0, 2040),
            ("AT", "DE", 8050.0, 7550.0, 2040),
        ],
        columns=[
            "from_node",
            "to_node",
            "direct_capacity",
            "indirect_capacity",
            "year",
        ],
    ).set_index(["from_node", "to_node"])
    pd.testing.assert_frame_equal(result, expected)


def _network(*pairs: tuple[str, str]) -> pypsa.Network:
    n = pypsa.Network()
    countries = sorted({c for pair in pairs for c in pair})
    buses = [f"{c}0" for c in countries]
    n.add("Bus", buses, location=buses, country=countries, carrier="AC")
    for a, b in pairs:
        n.add("Line", f"{a}-{b}", bus0=f"{a}0", bus1=f"{b}0", carrier="AC", x=1)
    return n


def test_check_ntc_complete_passes_with_a_row_per_connected_pair():
    trajectories = build_tyndp_transmission_trajectories_at(NTC, LOCATIONS, [2030])
    network = _network(("AT", "DE"), ("AT", "CH"))
    assert check_ntc_complete(network, ZONES, trajectories) is None


def test_check_ntc_complete_names_the_missing_pair_and_horizon():
    trajectories = build_tyndp_transmission_trajectories_at(NTC, LOCATIONS, [2030])
    with pytest.raises(ValueError, match=r"2030: .*\('CH', 'DE'\)"):
        check_ntc_complete(_network(("AT", "DE"), ("CH", "DE")), ZONES, trajectories)
