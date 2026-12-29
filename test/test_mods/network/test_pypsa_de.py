# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Kept PyPSA-DE patches that live in ``mods`` (F-EQ-11-REQ-03)."""

import pandas as pd
import pypsa
import pytest

from mods.network.german_chp import (
    aggregate_chps,
    check_no_german_ppm_chps,
    select_chps,
)
from mods.network.pypsa_de import (
    add_onight_cost_columns,
    drop_onight_cost_columns,
    lossy_bidirectional_links,
    scale_loads,
)

CHP = {
    "Set": "CHP",
    "Fueltype": "Natural Gas",
    "DateIn": 2005.0,
    "DateOut": float("nan"),
    "Capacity": 10.0,
    "Capacity_thermal": 10.0,
    "Industry": False,
}


def _select(rows: list[dict], industry: bool = True) -> pd.DataFrame:
    ppl = pd.DataFrame([CHP | row for row in rows])
    return select_chps(ppl, [2000, 2005, 2010, 2020], 2025, 25, 40, industry)


def test_german_chps_are_not_counted_twice() -> None:
    """Verifies F-EQ-11-REQ-03: German CHPs come from MaStR only."""
    ppl = pd.DataFrame({"Country": ["DE", "AT"], "Set": ["CHP", "CHP"]})
    with pytest.raises(ValueError, match="MaStR"):
        check_no_german_ppm_chps(ppl)
    check_no_german_ppm_chps(ppl.query("Country == 'AT'"))


def test_select_chps_keeps_operating_plants() -> None:
    """Verifies F-EQ-11-REQ-03: retired plants and excluded fuels are left out."""
    chps = _select(
        [{}, {"DateOut": 2020.0}, {"Fueltype": "Waste"}, {"Fueltype": "Lignite"}]
    )
    # the lignite plant of 2005 reaches 25 years only in 2030
    assert chps["Fueltype"].tolist() == ["gas", "lignite"]
    assert chps["lifetime"].tolist() == [40, 25]


def test_select_chps_without_industry() -> None:
    """Verifies F-EQ-11-REQ-03: industrial CHPs need the industry sector."""
    assert _select([{"Industry": True}], industry=False).empty


def test_aggregate_chps_weights_by_capacity() -> None:
    """Verifies F-EQ-11-REQ-03: group efficiencies are weighted by capacity."""
    chp = pd.DataFrame(
        {
            "grouping_year": 2010,
            "Fueltype": "gas",
            "bus": "DE1",
            "p_nom": [10.0, 30.0],
            "Efficiency": [0.2, 0.4],
            "efficiency-heat": 0.5,
            "lifetime": 40,
        }
    )
    group = aggregate_chps(chp, capacity_threshold=10).iloc[0]
    assert group["p_nom"] == 40
    assert group["efficiency"] == pytest.approx(0.35)
    assert aggregate_chps(chp, capacity_threshold=40).empty


@pytest.fixture
def pipes() -> pypsa.Network:
    """Two pipes of 1000 km and one hourly load."""
    n = pypsa.Network(snapshots=range(2))
    n.add("Bus", ["a", "b"])
    n.add(
        "Link",
        ["old", "new"],
        bus0="a",
        bus1="b",
        carrier="H2 pipeline",
        p_min_pu=-1,
        length=1000,
        capital_cost=10,
    )
    n.add("Load", ["flat", "hourly"], bus="a", p_set=2)
    n.loads_t.p_set["hourly"] = [1.0, 3.0]
    return n


def test_lossy_links_only_for_subset(pipes: pypsa.Network) -> None:
    """Verifies F-EQ-11-REQ-03: links of earlier horizons are not split again."""
    lossy_bidirectional_links(
        pipes, "H2 pipeline", {"efficiency_per_1000km": 0.9}, pd.Index(["new"])
    )
    assert set(pipes.links.index) == {"old", "new", "new-reversed"}
    assert pipes.links.at["new", "efficiency"] == pytest.approx(0.9)
    assert pipes.links.at["old", "p_min_pu"] == -1


def test_scale_loads_scales_profiles(pipes: pypsa.Network) -> None:
    """Verifies F-EQ-11-REQ-03: static and hourly loads are scaled."""
    scale_loads(pipes, pd.Index(["flat", "hourly"]), 2)
    assert pipes.loads.at["flat", "p_set"] == 4
    assert pipes.loads_t.p_set["hourly"].tolist() == [2, 6]


def test_onight_cost_leaves_no_trace(pipes: pypsa.Network) -> None:
    """Verifies F-EQ-11-REQ-02: overnight costs are dropped from the network."""
    before = pipes.links.copy()
    add_onight_cost_columns(pipes)
    drop_onight_cost_columns(pipes)
    pd.testing.assert_frame_equal(pipes.links, before)
