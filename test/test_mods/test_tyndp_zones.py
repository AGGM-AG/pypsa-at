# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""TYNDP zone table and its loader (F-OT-02-REQ-01)."""

import pandas as pd
import pypsa
import pytest

from mods.utils import (
    TYNDP_ZONE_COLUMNS,
    get_tyndp_location,
    read_tyndp_zones,
    resolve_tyndp_locations,
    tyndp_proxies,
)
from test.conftest import TYNDP_ZONES_CSV

ZONES = read_tyndp_zones(TYNDP_ZONES_CSV)
SPLIT = {"DK": 1, "GB": 1, "IT": 1, "ES": 1}


class TestTable:
    def test_austria_and_germany_are_border_only(self):
        rows = ZONES[ZONES["country"].isin(["AT", "DE"])]
        assert not rows.empty
        assert (rows["scope"] == "border-only").all()

    def test_other_modelled_nodes_are_full(self):
        rows = ZONES[(ZONES["country"] != "") & ~ZONES["country"].isin(["AT", "DE"])]
        assert (rows["scope"] == "full").all()

    def test_unmodelled_nodes_have_no_zone(self):
        rows = ZONES[ZONES["country"] == ""]
        assert (rows["zone"] == "").all() and (rows["scope"] == "").all()

    def test_every_zone_lies_in_its_country(self):
        rows = ZONES[ZONES["country"] != ""]
        assert (rows["zone"].str[:2] == rows["country"]).all()

    def test_serbia_and_kosovo_share_one_node(self):
        assert set(ZONES.query("market_node == 'RS00'")["country"]) == {"RS", "XK"}


class TestReader:
    def test_rejects_other_columns(self, tmp_path):
        file = tmp_path / "zones.csv"
        ZONES.drop(columns="note").to_csv(file, index=False)
        with pytest.raises(ValueError, match="columns"):
            read_tyndp_zones(file)

    def test_rejects_duplicates(self, tmp_path):
        file = tmp_path / "zones.csv"
        pd.concat([ZONES, ZONES.head(1)]).to_csv(file, index=False)
        with pytest.raises(ValueError, match="duplicate"):
            read_tyndp_zones(file)

    def test_columns(self):
        assert list(ZONES.columns) == TYNDP_ZONE_COLUMNS


class TestResolve:
    def test_split_nodes_with_level_one(self):
        mapping = resolve_tyndp_locations(SPLIT, "AT35DE5", ZONES)
        assert mapping["ITSI"] == "IT1"
        assert mapping["ITN1"] == "IT0"
        assert mapping["DKE1"] == "DK1"
        assert mapping["UKNI"] == "GB1"

    def test_split_nodes_collapse_without_level_one(self):
        mapping = resolve_tyndp_locations({"IT": 0, "DK": 0}, "AT35DE5", ZONES)
        assert mapping["ITSI"] == "IT"
        assert mapping["DKE1"] == "DK"

    def test_austria_and_germany(self):
        mapping = resolve_tyndp_locations(SPLIT, "AT35DE5", ZONES)
        assert mapping["AT00"] == "AT"
        assert mapping["DE00"] == "DE"

    def test_shared_node_maps_to_first_country(self):
        assert resolve_tyndp_locations(SPLIT, "AT35DE5", ZONES)["RS00"] == "RS"

    def test_nodes_outside_the_run_are_none(self):
        mapping = resolve_tyndp_locations(SPLIT, "AT35DE5", ZONES, countries=["AT"])
        assert mapping["AT00"] == "AT"
        assert mapping["TR00"] is None
        assert mapping["FR00"] is None

    def test_corsica_is_one_node_apart_from_mainland_france(self):
        mapping = resolve_tyndp_locations({"FR": 1}, "AT35DE5", ZONES)
        assert mapping["FR00"] == "FR0"
        assert mapping["FR15"] == mapping["ITCO"] == "FR1"

    def test_unmodelled_nodes_are_none(self):
        zones = ZONES.copy()
        zones.loc[zones["market_node"] == "TR00", ["country", "zone"]] = ""
        assert resolve_tyndp_locations(SPLIT, "AT35DE5", zones)["TR00"] is None

    def test_hydrogen_nodes(self):
        mapping = resolve_tyndp_locations(SPLIT, "AT35DE5", ZONES, carrier="hydrogen")
        assert mapping["ATh2"] == "AT"
        assert mapping["IB_SKh2E"] == "SK"


def test_proxies():
    assert tyndp_proxies(ZONES) == {"XK": "RS"}


def _network(buses: dict[str, str]) -> pypsa.Network:
    n = pypsa.Network()
    for bus, country in buses.items():
        n.add("Bus", bus, country=country, location=bus)
    n.add("Bus", "AT11 gas", country="AT", location="AT11", carrier="gas")
    return n


@pytest.mark.parametrize(
    "buses",
    [
        # AT10 x DE5 (macro regions with custom names)
        {"AT11": "AT", "AT34": "AT", "DE5": "DE", "DE1": "DE"},
        # AT35 x DE16 (NUTS3 x NUTS1)
        {"AT111": "AT", "AT342": "AT", "DE1": "DE", "DEG": "DE"},
    ],
    ids=["AT10xDE5", "AT35xDE16"],
)
def test_austrian_and_german_regions_collapse(buses):
    location = get_tyndp_location(_network(buses), ZONES)
    for bus, country in buses.items():
        assert location[bus] == country
    assert "AT11 gas" not in location


@pytest.mark.parametrize(
    ("buses", "expected"),
    [
        (
            {"IT0": "IT", "IT1": "IT", "IT2": "IT", "DK0": "DK", "DK1": "DK"},
            {"IT0": "IT0", "IT1": "IT1", "IT2": "IT2", "DK0": "DK0", "DK1": "DK1"},
        ),
        ({"IT": "IT", "DK": "DK"}, {"IT": "IT", "DK": "DK"}),
    ],
    ids=["level-1", "level-0"],
)
def test_split_buses(buses, expected):
    assert get_tyndp_location(_network(buses), ZONES) == expected


def test_kosovo_maps_to_the_serbian_zone():
    location = get_tyndp_location(_network({"RS": "RS", "XK": "XK"}), ZONES)
    assert location == {"RS": "RS", "XK": "RS"}


def test_greece_and_britain_use_model_codes():
    location = get_tyndp_location(_network({"GR": "GR", "GB0": "GB"}), ZONES)
    assert location == {"GR": "GR", "GB0": "GB0"}
