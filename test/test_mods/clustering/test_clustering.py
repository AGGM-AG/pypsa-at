# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Unit tests for mods.clustering — DE5_GROUPS, map_at_nuts3_to_nuts2, map_de_nuts1_to_de5."""

import pandas as pd
import pytest

from mods.clustering.constants import DE5_GROUPS
from mods.clustering.utils import (
    _map_de_nuts1_to_de5,
    clustering_name,
    combine_regions_by_clustering,
    map_at_nuts3_to_nuts2,
)
from mods.utils import network_config
from test.reference_values import AT10, AT35, DE16, MACRO_REGIONS


class TestDE5Groups:
    def test_covers_all_16_nuts1_states(self):
        all_nuts1 = {
            "DE1",
            "DE2",
            "DE3",
            "DE4",
            "DE5",
            "DE6",
            "DE7",
            "DE8",
            "DE9",
            "DEA",
            "DEB",
            "DEC",
            "DED",
            "DEE",
            "DEF",
            "DEG",
        }
        grouped = {code for codes in DE5_GROUPS.values() for code in codes}
        assert grouped == all_nuts1

    def test_no_state_belongs_to_multiple_groups(self):
        seen = []
        for codes in DE5_GROUPS.values():
            seen.extend(codes)
        assert len(seen) == len(set(seen))

    def test_produces_exactly_five_aggregates(self):
        assert set(DE5_GROUPS) == set(MACRO_REGIONS)


class TestMapAtNuts3ToNuts2:
    @pytest.mark.parametrize(
        "code,expected",
        [
            # AT NUTS3 → NUTS2
            ("AT125", "AT12"),
            ("AT126", "AT12"),
            ("AT311", "AT31"),
            ("AT312", "AT31"),
            ("AT314", "AT31"),
            ("AT315", "AT31"),
            ("AT323", "AT32"),
            # AT333 preserved as standalone NUTS2 region
            ("AT333", "AT333"),
            # AT NUTS2 codes pass through unchanged
            ("AT11", "AT11"),
            ("AT12", "AT12"),
            ("AT32", "AT32"),
            # non-AT codes pass through unchanged
            ("DE7", "DE7"),
            ("BE", "BE"),
            ("SK", "SK"),
        ],
    )
    def test_mapping(self, code, expected):
        assert map_at_nuts3_to_nuts2(code) == expected


class TestMapDeNuts1ToDe5:
    @pytest.mark.parametrize(
        "code,expected",
        [
            # DE NUTS1 → DE5
            ("DE1", "DEH"),
            ("DE2", "DEJ"),
            ("DE7", "DEK"),
            ("DEB", "DEK"),
            ("DEC", "DEK"),
            ("DEA", "DEK"),
            ("DE3", "DEL"),
            ("DE4", "DEL"),
            ("DE8", "DEL"),
            ("DED", "DEL"),
            ("DEE", "DEL"),
            ("DEG", "DEL"),
            ("DEF", "DEM"),
            ("DE6", "DEM"),
            ("DE9", "DEM"),
            ("DE5", "DEM"),
            # non-DE codes pass through unchanged
            ("AT125", "AT125"),
            ("FR0", "FR0"),
            ("NL", "NL"),
        ],
    )
    def test_mapping(self, code, expected):
        assert _map_de_nuts1_to_de5(code) == expected


@pytest.mark.parametrize(
    ("levels", "expected"),
    [
        ({"AT": 2, "DE": 3}, "AT10DE5"),
        ({"AT": 2, "DE": 1}, "AT10DE16"),
        ({"AT": 3, "DE": 3}, "AT35DE5"),
        ({"AT": 3, "DE": 1}, "AT35DE16"),
    ],
)
def test_clustering_name_follows_the_levels(levels, expected):
    """Verifies F-SP-01-REQ-01."""
    assert clustering_name(levels) == expected


@pytest.mark.parametrize("levels", [{"AT": 1, "DE": 3}, {"AT": 3, "DE": 0}, {}])
def test_unsupported_levels_raise(levels):
    """Verifies F-SP-01-REQ-01."""
    with pytest.raises(ValueError, match="Unsupported clustering"):
        clustering_name(levels)


@pytest.mark.parametrize("clustering", ["AT10DE5", "AT10DE16", "AT35DE5", "AT35DE16"])
def test_combining_twice_changes_nothing(clustering):
    """Verifies F-SP-07-REQ-01."""
    codes = ["AT111", "AT112", "AT333", *(f"DE{c}" for c in "123456789ABCDEFG"), "CH"]
    data = pd.Series(range(len(codes)), index=codes)
    once = combine_regions_by_clustering(data, clustering)
    pd.testing.assert_series_equal(
        combine_regions_by_clustering(once, clustering), once
    )
    assert once.sum() == data.sum()


@pytest.mark.parametrize(
    ("file", "columns"),
    [
        ("AGGM_gas_network_base_AT35.csv", ["bus0", "bus1"]),
        ("gas_input_locations_s_AT35DE16_updated.csv", ["Region"]),
        ("grenzkraftwerke_AT.csv", ["bus"]),
    ],
)
def test_data_files_name_german_regions_by_nuts1_code(project_root, file, columns):
    """Verifies F-SP-07-REQ-01."""
    data = pd.read_csv(project_root / "data" / "pypsa-at" / file)
    codes = pd.unique(data[columns].stack())
    german = {code for code in codes if code.startswith("DE")}
    assert german
    assert german <= DE16


def expected_locations(config: dict) -> set[str]:
    """Locations a network has to have for its countries and levels."""
    levels = config["clustering"]["administrative"]
    regions = {
        "AT": {2: AT10, 3: AT35}[levels["AT"]],
        "DE": {1: DE16, 3: set(MACRO_REGIONS)}[levels["DE"]],
    }
    splits = {
        "DK": {"DK0", "DK1"},
        "FR": {"FR0", "FR1"},
        "GB": {"GB0", "GB1"},
        "IT": {"IT0", "IT1", "IT2"},
    }
    regions |= {c: nodes for c, nodes in splits.items() if levels.get(c) == 1}
    return {"EU"}.union(*(regions.get(c, {c}) for c in config["countries"]))


def test_custom_clustering(nc):
    """
    A network has the regions of its clustering and one node per other country.

    The AC node of a region has the plain region code as its name.

    Verifies F-SP-01-REQ-01, F-SP-01-REQ-02 and F-SP-07-REQ-01.
    """
    for n in nc.networks.values():
        expected = expected_locations(network_config(n))
        assert set(n.buses["location"]) == expected
        assert set(n.buses.query("carrier == 'AC'").index) == expected - {"EU"}
