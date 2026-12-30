# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Integration tests for mods/network/gas.py — gas storage capacity overrides."""

from types import SimpleNamespace

import geopandas as gpd
import numpy as np
import pandas as pd
import pypsa
import pytest
from modify_brownfield_gas_network_at import (
    aggregate_gas_pipeline_corridors_to_nuts2,
    apply_reverse_flow_limits,
    calculate_corridor_lengths,
    corridor_names,
    corridors_of_clustering,
    read_aggm_gas_network,
    update_gas_transport_data,
)
from pypsa import NetworkCollection
from pypsa.geo import haversine_pts
from shapely.geometry import box

from evals.utils import filter_by
from mods.clustering.utils import clustering_name, combine_regions_by_clustering
from mods.network.gas import (
    _TANAP_PIPELINE_CAPACITY,
    check_retrofit_pairing,
    deduct_retrofitted_gas_capacity,
    fix_gas_grid_capacity,
    restore_asymmetric_pipeline_capacities,
    retrofit_start_year,
)
from mods.utils import network_config
from test.conftest import require_config

GAS_NETWORK_COLUMNS = [
    "bus0",
    "bus1",
    "p_nom",
    "p_nom_reverse",
    "p_nom_diameter",
    "max_pressure_bar",
    "build_year",
    "diameter_mm",
    "length",
    "name",
    "p_min_pu",
]


def gas_network(rows: list[tuple[str, str, float, str]]) -> pd.DataFrame:
    """Build a gas network DataFrame from (bus0, bus1, p_nom, name) rows."""
    df = pd.DataFrame(rows, columns=["bus0", "bus1", "p_nom", "name"])
    for column in GAS_NETWORK_COLUMNS:
        if column not in df:
            df[column] = 0
    # corridor identifiers are the index, as in the clustered gas network files
    df.index = "gas pipeline " + df["bus0"] + " -> " + df["bus1"]
    return df[GAS_NETWORK_COLUMNS]


def test_gas_storage_update(nc, project_root, reduced_network_relaxed):
    """
    Verify input data values in solve networks.

    Verifies F-GG-06-REQ-01.

    Parameters
    ----------
    nc
        The solved networks.
    """
    require_config(nc, "mods", "override_gas_storage_capacities", enable=False)
    file_name = "gas_input_locations_s_AT35DE16_updated.csv"
    file_path = project_root / "data" / "pypsa-at" / file_name
    expected = pd.read_csv(file_path, index_col=0)["storage update (GWh)"]
    expected = expected.dropna().mul(1e3)
    expected = expected[expected > 0]
    # aggregate update values depending on custom clustering
    clustering = clustering_name(require_config(nc, "clustering", "administrative"))
    expected = combine_regions_by_clustering(expected, clustering)

    gas_storage_capacity = nc.statistics.optimal_capacity(
        groupby="location",
        components="Store",
        bus_carrier="gas",
    )

    # align indices for CI regions
    if reduced_network_relaxed:
        model_locations = list(gas_storage_capacity.index.unique("location"))
        expected = filter_by(expected, Region=model_locations)

    expected_store_names = {f"{loc} gas Store" for loc in expected.index}

    for year, n in nc.networks.items():
        gas_stores = n.stores.query("carrier == 'gas'")
        # All gas stores are non-extendable
        assert not gas_stores["e_nom_extendable"].any()
        # Only the expected gas Stores exist
        assert set(gas_stores.index) == expected_store_names
        pd.testing.assert_series_equal(
            gas_storage_capacity[year], expected, rtol=1e-03, check_names=False
        )


@pytest.mark.parametrize("block_name", ["eastern_border_block", "turkstream_block"])
def test_block_russian_gas_imports(nc, block_name):
    """
    Verify blockade of Russian gas imports functionality for all years.
    Find country based generators that should be turned off, assert that they are.

    Verifies F-GG-04-REQ-01.

    Parameters
    ----------
    nc
        The solved networks.
    block_name
        name of each corridor that can be blocked.
    """
    corridors = require_config(nc, "mods", "block_russian_gas_imports", enable=False)
    model_countries = require_config(nc, "countries")

    block_config = corridors[block_name]
    if block_config is None:
        pytest.skip(f"No block config for {block_name}, skipping")

    config_countries = block_config.get("countries", [])
    assert config_countries, "No countries in config."

    start_year = block_config["start_year"]
    end_year = block_config.get("end_year", float("inf"))
    countries = [c for c in config_countries if c in model_countries]

    if not countries:
        pytest.skip(
            f"No countries from {block_name} blockade in modeled scope, skipping test."
        )

    # drop years not covered by the block feature
    nc = NetworkCollection(
        pd.Series(
            {
                year: n
                for year, n in nc.networks.items()
                if start_year <= int(year) <= end_year
            }
        )
    )

    # edge case BG has remaining import capacities
    countries_wo_bg = [c for c in countries if c != "BG"]

    pipeline_capacity = nc.statistics.optimal_capacity(
        groupby=["country", "carrier"],
        components="Generator",
        carrier="pipeline gas",
        drop_zero=False,
    )
    pipeline_capacity_wo_bg = filter_by(pipeline_capacity, country=countries_wo_bg)
    assert pipeline_capacity_wo_bg.sum() == 0, (
        f"Remaining pipeline imports detected: {pipeline_capacity}"
    )

    # test for edge case Bulgarian imports. The guard is needed to prevent running the check for 2025
    if block_name == "turkstream_block":
        pipeline_capacity_bg = filter_by(pipeline_capacity, country="BG")
        assert all(pipeline_capacity_bg.sub(_TANAP_PIPELINE_CAPACITY).abs() <= 0.001), (
            f"Bulgarian gas pipeline import capacities not as expected: {pipeline_capacity_bg}"
        )

    pipeline_supply = nc.statistics.supply(
        groupby=["country", "carrier"],
        components="Generator",
        carrier="pipeline gas",
        drop_zero=False,
    ).pipe(filter_by, country=countries_wo_bg)
    assert pipeline_supply.sum() == 0, (
        f"Remaining pipeline imports detected: {pipeline_supply}"
    )


class TestModifyBrownfieldGasNetworkAT:
    """Unit tests for adding AGGM brownfield gas grid"""

    @pytest.fixture
    def raw(self) -> pd.DataFrame:
        """Clustered gas network as built by PyPSA-Eur standard from Sci2Grid data."""
        return gas_network(
            [
                ("AT12", "AT13", 19616.0, "sci2grid_at_internal"),
                ("AT12", "SI", 4689.0, "sci2grid_at_border"),
                ("SK", "AT12", 96080.0, "sci2grid_border_at"),
                ("DE1", "DE2", 12000.0, "sci2grid_de_internal"),
                ("SK", "HU", 8000.0, "sci2grid_sk_hu"),
            ]
        )

    @pytest.fixture
    def input_data(self) -> pd.DataFrame:
        """Mock AGGM expert data for Austrian transport corridors."""
        return gas_network(
            [
                ("AT12", "AT13", 1234.0, "AGGM_pipeline01"),
                ("AT12", "SI", 4500.0, "AGGM_pipeline02"),
                ("SK", "AT12", 65300.0, "AGGM_pipeline03"),
            ]
        )

    @pytest.fixture
    def expected_output(self, raw, input_data) -> pd.DataFrame:
        """Foreign corridors unchanged, AT corridors dropped, AGGM corridors appended."""
        foreign = ["sci2grid_de_internal", "sci2grid_sk_hu"]
        expected_foreign = raw[raw["name"].isin(foreign)]
        return pd.concat([expected_foreign, input_data])

    def test_update_gas_transport_data(self, raw, input_data, expected_output):
        """AT corridors dropped from raw, foreign corridors preserved, AGGM corridors added."""
        result = update_gas_transport_data(raw, input_data)

        pd.testing.assert_frame_equal(result, expected_output)


def corridor_frame(rows: list[tuple]) -> pd.DataFrame:
    """AGGM corridors from (bus0, bus1, p_nom, p_nom_reverse, p_min_pu) tuples."""
    df = pd.DataFrame(
        rows, columns=["bus0", "bus1", "p_nom", "p_nom_reverse", "p_min_pu"]
    )
    df["p_nom_reverse"] = df["p_nom_reverse"].astype(float)
    df.index = corridor_names(df)
    for column in ("p_nom_diameter", "max_pressure_bar", "diameter_mm", "length"):
        df[column] = 0
    df["build_year"] = 1974
    df["name"] = [f"AGGM_pipeline{i:02d}" for i in range(len(df))]
    return df


class TestCorridorNames:
    """Tests for corridor_names."""

    def test_bidirectional_corridor_uses_a_two_way_connector(self):
        """A corridor with p_min_pu -1 is named with <->."""
        corridors = corridor_frame([("AT225", "AT213", 16672.0, 6015.0, -1)])

        assert corridor_names(corridors).tolist() == ["gas pipeline AT225 <-> AT213"]

    def test_one_way_corridor_uses_a_one_way_connector(self):
        """A corridor with p_min_pu 0 is named with ->."""
        corridors = corridor_frame([("AT126", "HU", 6378.0, None, 0)])

        assert corridor_names(corridors).tolist() == ["gas pipeline AT126 -> HU"]

    def test_parallel_strands_are_numbered(self):
        """Strands on the same bus pair and direction get a counter."""
        corridors = corridor_frame(
            [
                ("AT127", "AT126", 575.0, None, -1),
                ("AT127", "AT126", 1725.0, None, -1),
                ("AT127", "AT126", 6900.0, None, -1),
            ]
        )

        assert corridor_names(corridors).tolist() == [
            "gas pipeline AT127 <-> AT126",
            "gas pipeline AT127 <-> AT126 (2)",
            "gas pipeline AT127 <-> AT126 (3)",
        ]

    def test_opposite_bus_order_is_its_own_corridor(self):
        """Rows written in opposite bus order are separate corridors, not strands."""
        corridors = corridor_frame(
            [
                ("AT127", "AT126", 575.0, None, -1),
                ("AT126", "AT127", 16672.0, 6015.0, -1),
            ]
        )

        assert corridor_names(corridors).tolist() == [
            "gas pipeline AT127 <-> AT126",
            "gas pipeline AT126 <-> AT127",
        ]

    def test_names_are_unique(self):
        """Every corridor of a frame gets its own name."""
        corridors = corridor_frame(
            [
                ("AT127", "AT126", 575.0, None, -1),
                ("AT127", "AT126", 1725.0, None, -1),
                ("AT126", "HU", 6378.0, None, 0),
            ]
        )

        assert corridor_names(corridors).is_unique


class TestReadAGGMGasNetwork:
    """Tests for read_aggm_gas_network."""

    @staticmethod
    def write(tmp_path, corridors: pd.DataFrame) -> str:
        """Save corridors as a CSV file like the AGGM file, which carries no names."""
        path = tmp_path / "AGGM_gas_network.csv"
        corridors.to_csv(path, index=False)
        return str(path)

    def test_valid_file_is_read_unchanged(self, tmp_path):
        """A valid file reads back unchanged."""
        corridors = corridor_frame([("AT225", "AT213", 16672.0, 6015.0, -1)])

        result = read_aggm_gas_network(self.write(tmp_path, corridors))

        pd.testing.assert_frame_equal(result, corridors)

    @pytest.mark.parametrize(
        "p_nom",
        [0.0, -5.0, None, "n/a", float("inf")],
        ids=["zero", "negative", "blank", "text", "inf"],
    )
    def test_capacity_without_a_positive_number_raises(self, tmp_path, p_nom):
        """Only a finite capacity above 0 is accepted; the row is named in the error."""
        corridors = corridor_frame(
            [
                ("AT225", "AT213", 16672.0, 6015.0, -1),
                ("DE2", "AT342", p_nom, None, 0),
            ]
        )

        with pytest.raises(ValueError, match="gas pipeline DE2 -> AT342"):
            read_aggm_gas_network(self.write(tmp_path, corridors))

    def test_error_asks_to_check_the_file(self, tmp_path):
        """The error asks to check the file."""
        corridors = corridor_frame([("DE2", "AT342", 0.0, None, 0)])
        path = self.write(tmp_path, corridors)

        with pytest.raises(ValueError, match="Check the file"):
            read_aggm_gas_network(path)

    def test_unknown_build_year_reads_as_nan(self, tmp_path):
        """An unknown commissioning year is read as NaN, not as a number."""
        corridors = corridor_frame([("AT225", "AT213", 16672.0, 6015.0, -1)])
        corridors["build_year"] = "unknown"

        result = read_aggm_gas_network(self.write(tmp_path, corridors))

        assert result["build_year"].isna().all()

    def test_maintained_file_is_accepted(self, project_root):
        """The shipped AGGM file has no zero-capacity corridor."""
        corridors = read_aggm_gas_network(
            project_root / "data" / "pypsa-at" / "AGGM_gas_network_base_AT35.csv"
        )
        assert not corridors.empty


class TestCalculateCorridorLengths:
    """Tests for calculate_corridor_lengths."""

    @pytest.fixture
    def bus_regions(self) -> gpd.GeoDataFrame:
        """Three one-degree regions on the same latitude."""
        return gpd.GeoDataFrame(
            geometry=[box(10, 47, 11, 48), box(12, 47, 13, 48), box(16, 47, 17, 48)],
            index=pd.Index(["AT111", "AT112", "AT113"], name="name"),
            crs="EPSG:4326",
        )

    @pytest.fixture
    def corridors(self) -> pd.DataFrame:
        """One corridor between AT111 and AT112."""
        return pd.DataFrame(
            {"bus0": ["AT111"], "bus1": ["AT112"]},
            index=["gas pipeline AT111 <-> AT112"],
        )

    def test_length_scales_with_the_length_factor(self, bus_regions, corridors):
        """Lengths scale with length_factor."""
        straight = calculate_corridor_lengths(corridors, bus_regions, length_factor=1.0)
        routed = calculate_corridor_lengths(corridors, bus_regions, length_factor=1.25)

        assert routed.iloc[0] == pytest.approx(1.25 * straight.iloc[0])

    def test_length_factor_has_no_default(self, bus_regions, corridors):
        """length_factor must be passed in."""
        with pytest.raises(TypeError):
            calculate_corridor_lengths(corridors, bus_regions)

    def test_length_is_the_centroid_distance(self, bus_regions, corridors):
        """The length is the great-circle distance between region centroids."""
        result = calculate_corridor_lengths(corridors, bus_regions, length_factor=1.0)

        expected = haversine_pts([10.5, 47.5], [12.5, 47.5])
        assert result.iloc[0] == pytest.approx(expected, rel=1e-2)

    def test_each_corridor_gets_its_own_length(self, bus_regions):
        """Lengths follow the rows, in order and in either direction."""
        corridors = pd.DataFrame(
            {"bus0": ["AT111", "AT112", "AT111"], "bus1": ["AT112", "AT111", "AT113"]},
            index=["near", "near reversed", "far"],
        )

        result = calculate_corridor_lengths(corridors, bus_regions, length_factor=1.0)

        assert result.index.equals(corridors.index)
        assert result["near reversed"] == pytest.approx(result["near"])
        assert result["far"] > 2.5 * result["near"]

    def test_missing_region_raises(self, bus_regions):
        """A bus without a region raises and names the corridor."""
        corridors = pd.DataFrame(
            {"bus0": ["AT111"], "bus1": ["AT999"]},
            index=["gas pipeline AT111 <-> AT999"],
        )

        with pytest.raises(ValueError, match="gas pipeline AT111 <-> AT999"):
            calculate_corridor_lengths(corridors, bus_regions, length_factor=1.25)


class TestApplyReverseFlowLimits:
    """Tests for apply_reverse_flow_limits."""

    @pytest.fixture
    def corridors(self) -> pd.DataFrame:
        """One corridor of each shape the AGGM file can hold."""
        return corridor_frame(
            [
                ("AT225", "AT213", 16672.0, 6015.0, -1),  # asymmetric
                ("AT342", "AT341", 575.0, None, -1),  # symmetric
                ("DE2", "AT342", 1269.0, None, 0),  # one way
                ("AT311", "DE2", 7274.0, 7274.0, -1),  # reverse equals forward
                ("AT126", "HU", 6378.0, 0.0, -1),  # reverse capacity of zero
            ]
        )

    def test_asymmetric_corridor_becomes_a_fraction(self, corridors):
        """p_min_pu is minus the reverse share of p_nom."""
        result = apply_reverse_flow_limits(corridors)

        assert result.loc["gas pipeline AT225 <-> AT213", "p_min_pu"] == pytest.approx(
            -6015.0 / 16672.0
        )

    def test_reverse_capacity_is_recoverable(self, corridors):
        """-p_min_pu * p_nom gives back the reverse capacity."""
        result = apply_reverse_flow_limits(corridors)
        row = result.loc["gas pipeline AT225 <-> AT213"]

        assert -row["p_min_pu"] * row["p_nom"] == pytest.approx(6015.0)

    @pytest.mark.parametrize(
        "corridor, expected",
        [
            ("gas pipeline AT342 <-> AT341", -1.0),  # symmetric stays bidirectional
            ("gas pipeline DE2 -> AT342", 0.0),  # one way stays one way
            ("gas pipeline AT311 <-> DE2", -1.0),  # equal capacities are symmetric
            ("gas pipeline AT126 <-> HU", 0.0),  # zero reverse capacity is one way
        ],
    )
    def test_corridor_shapes_map_to_expected_bounds(
        self, corridors, corridor, expected
    ):
        """Corridors without an asymmetry get p_min_pu -1 or 0."""
        result = apply_reverse_flow_limits(corridors)

        assert result.loc[corridor, "p_min_pu"] == pytest.approx(expected)

    def test_zero_reverse_capacity_is_a_plain_zero(self, corridors):
        """Zero reverse capacity is written as 0.0, not -0.0."""
        result = apply_reverse_flow_limits(corridors)

        assert not np.signbit(result.loc["gas pipeline AT126 <-> HU", "p_min_pu"])

    def test_reverse_capacity_column_is_dropped(self, corridors):
        """p_nom_reverse is dropped."""
        result = apply_reverse_flow_limits(corridors)

        assert "p_nom_reverse" not in result.columns

    def test_column_is_dropped_without_any_asymmetry(self, corridors):
        """p_nom_reverse is dropped even without asymmetric corridors."""
        symmetric_only = corridors[corridors["p_nom_reverse"].isna()]

        result = apply_reverse_flow_limits(symmetric_only)

        assert "p_nom_reverse" not in result.columns
        assert result["p_min_pu"].tolist() == [-1, 0]

    def test_input_is_not_modified(self, corridors):
        """The input frame is not modified."""
        before = corridors.copy()

        apply_reverse_flow_limits(corridors)

        pd.testing.assert_frame_equal(corridors, before)

    def test_rows_are_preserved(self, corridors):
        """No rows are dropped or reordered."""
        result = apply_reverse_flow_limits(corridors)

        assert result.index.equals(corridors.index)


class TestAggregateReverseCapacities:
    """Tests for aggregate_gas_pipeline_corridors_to_nuts2."""

    def test_parallel_asymmetric_pipes_sum_per_direction(self):
        """Parallel pipes sum each flow direction separately."""
        corridors = corridor_frame(
            [
                ("AT225", "AT213", 16672.0, 6015.0, -1),
                ("AT225", "AT213", 16672.0, 6015.0, -1),
            ]
        )
        corridors.index = ["first", "second"]

        result = aggregate_gas_pipeline_corridors_to_nuts2(corridors)

        assert len(result) == 1
        assert result["p_nom"].iloc[0] == pytest.approx(2 * 16672.0)
        assert result["p_nom_reverse"].iloc[0] == pytest.approx(2 * 6015.0)

    def test_blank_reverse_capacity_follows_the_corridor_bound(self):
        """A blank p_nom_reverse counts as p_nom (bidirectional) or 0 (one-way)."""
        corridors = corridor_frame(
            [
                ("AT225", "AT213", 16672.0, 6015.0, -1),  # asymmetric
                ("AT226", "AT212", 1000.0, None, -1),  # symmetric, same NUTS2 pair
            ]
        )
        corridors.index = ["asymmetric", "symmetric"]

        result = aggregate_gas_pipeline_corridors_to_nuts2(corridors)

        assert len(result) == 1
        assert result["p_nom"].iloc[0] == pytest.approx(17672.0)
        assert result["p_nom_reverse"].iloc[0] == pytest.approx(6015.0 + 1000.0)

    def test_reverse_capacity_survives_aggregation(self):
        """p_nom_reverse survives the aggregation."""
        corridors = corridor_frame([("AT225", "AT213", 16672.0, 6015.0, -1)])

        result = aggregate_gas_pipeline_corridors_to_nuts2(corridors)

        assert "p_nom_reverse" in result.columns
        assert result["p_nom_reverse"].notna().all()

    def test_aggregation_then_conversion_keeps_the_asymmetry(self):
        """Aggregation then apply_reverse_flow_limits keeps the asymmetry."""
        corridors = corridor_frame(
            [
                ("AT225", "AT213", 16672.0, 6015.0, -1),
                ("AT225", "AT213", 16672.0, 6015.0, -1),
            ]
        )
        corridors.index = ["first", "second"]

        result = apply_reverse_flow_limits(
            aggregate_gas_pipeline_corridors_to_nuts2(corridors)
        )

        row = result.iloc[0]
        assert -row["p_min_pu"] * row["p_nom"] == pytest.approx(2 * 6015.0)

    def test_unknown_build_years_stay_unknown(self):
        """Merging corridors of unknown year keeps the year unknown."""
        corridors = corridor_frame(
            [
                ("AT127", "AT313", 575.0, None, -1),
                ("AT127", "AT313", 1725.0, None, -1),
            ]
        )
        corridors["build_year"] = np.nan

        result = aggregate_gas_pipeline_corridors_to_nuts2(corridors)

        assert result["build_year"].isna().all()

    def test_known_build_years_ignore_unknown_strands(self):
        """A merged corridor averages the years it knows."""
        corridors = corridor_frame(
            [
                ("AT127", "AT313", 575.0, None, -1),
                ("AT127", "AT313", 1725.0, None, -1),
            ]
        )
        corridors["build_year"] = [np.nan, 1974.0]

        result = aggregate_gas_pipeline_corridors_to_nuts2(corridors)

        assert result["build_year"].iloc[0] == pytest.approx(1974.0)

    def test_mirrored_corridors_merge_into_one(self):
        """Rows naming a region pair in opposite order merge."""
        corridors = corridor_frame(
            [
                ("AT314", "AT121", 6900.0, None, -1),
                ("AT121", "AT314", 288.0, None, -1),
            ]
        )

        result = aggregate_gas_pipeline_corridors_to_nuts2(corridors)

        assert len(result) == 1
        assert result["p_nom"].iloc[0] == pytest.approx(6900.0 + 288.0)
        assert result["p_nom_reverse"].iloc[0] == pytest.approx(6900.0 + 288.0)

    def test_mirrored_corridors_sum_each_physical_direction(self):
        """Mirrored rows sum per direction; the corridor points the stronger way."""
        corridors = corridor_frame(
            [
                ("AT313", "AT124", 15547.0, 12000.0, -1),  # strong towards AT12
                ("AT121", "AT312", 3450.0, None, -1),  # symmetric, written AT12 first
            ]
        )

        result = aggregate_gas_pipeline_corridors_to_nuts2(corridors)
        row = result.iloc[0]

        assert len(result) == 1
        assert (row["bus0"], row["bus1"]) == ("AT31", "AT12")
        assert row["p_nom"] == pytest.approx(15547.0 + 3450.0)
        assert row["p_nom_reverse"] == pytest.approx(12000.0 + 3450.0)

    def test_one_way_and_bidirectional_rows_merge(self):
        """One-way and bidirectional rows on the same region pair merge."""
        corridors = corridor_frame(
            [
                ("AT315", "AT323", 2000.0, None, 0),
                ("AT313", "AT322", 500.0, None, -1),
            ]
        )

        result = aggregate_gas_pipeline_corridors_to_nuts2(corridors)

        assert result.index.tolist() == ["gas pipeline AT31 <-> AT32"]
        assert result["p_nom"].iloc[0] == pytest.approx(2000.0 + 500.0)
        assert result["p_nom_reverse"].iloc[0] == pytest.approx(500.0)

    def test_one_way_corridor_keeps_its_direction(self):
        """A one-way corridor keeps its direction."""
        corridors = corridor_frame([("CZ", "AT125", 256.0, None, 0)])

        result = aggregate_gas_pipeline_corridors_to_nuts2(corridors)

        assert result.index.tolist() == ["gas pipeline CZ -> AT12"]
        assert result["p_nom"].iloc[0] == pytest.approx(256.0)
        assert result["p_nom_reverse"].iloc[0] == pytest.approx(0.0)
        assert result["p_min_pu"].iloc[0] == 0


class TestAGGMGasNetworkCapacityData:
    """Data integrity tests for the AGGM brownfield gas network capacity input files."""

    @pytest.fixture(params=["AT10", "AT35"])
    def aggm_data(self, request, project_root) -> pd.DataFrame:
        """AGGM network at AT10 (derived from AT35) and AT35 resolution."""
        at35 = read_aggm_gas_network(
            project_root / "data" / "pypsa-at" / "AGGM_gas_network_base_AT35.csv"
        )
        if request.param == "AT10":
            return aggregate_gas_pipeline_corridors_to_nuts2(at35)
        return at35

    @pytest.fixture
    def source_file(self, project_root) -> pd.DataFrame:
        """The maintained AT35 AGGM file."""
        return read_aggm_gas_network(
            project_root / "data" / "pypsa-at" / "AGGM_gas_network_base_AT35.csv"
        )

    @pytest.fixture
    def raw(self) -> pd.DataFrame:
        """
        Mock network that contains every bus that borders AT regions
        (Germany DE1, DE2, CH, IT0, SI, HU, SK, CZ)
        """
        return gas_network(
            [
                ("DE1", bus, 1.0, f"sci2grid_DE1_{bus}")
                for bus in ["DE2", "CH", "IT0", "SI", "HU", "SK", "CZ"]
            ]
            + [("AT12", "AT13", 19616.0, "sci2grid_at_internal")]
        )

    def test_columns(self, aggm_data):
        """The AGGM data provides exactly the columns of a PyPSA gas network."""
        assert list(aggm_data.columns) == GAS_NETWORK_COLUMNS

    def test_corridors_are_unique(self, aggm_data):
        """Check that each corridor index and name are unique."""
        assert aggm_data.index.is_unique
        assert aggm_data["name"].is_unique

    def test_names_match_buses_and_direction(self, source_file):
        """The corridor names of the shipped file follow from its own columns."""
        pd.testing.assert_index_equal(
            source_file.index, pd.Index(corridor_names(source_file))
        )

    def test_build_years_are_unknown_or_plausible(self, aggm_data):
        """A commissioning year is either unknown or a plausible four-digit year."""
        known = aggm_data["build_year"].dropna()

        assert pd.api.types.is_numeric_dtype(aggm_data["build_year"])
        assert known.between(1900, 2100).all(), f"Implausible: {list(known.unique())}"

    def test_capacities_are_valid(self, aggm_data):
        """Transport capacities are numeric, non-negative and not NaN"""
        p_nom = aggm_data["p_nom"]
        assert pd.api.types.is_numeric_dtype(p_nom)
        assert p_nom.notna().all()
        assert (p_nom >= 0).all()

    def test_reverse_capacities_are_valid(self, aggm_data):
        """Reverse capacities are numeric, non-negative and at most p_nom."""
        reverse = aggm_data["p_nom_reverse"].dropna()
        if reverse.empty:
            pytest.skip("No asymmetric corridors in this file.")

        assert pd.api.types.is_numeric_dtype(reverse)
        assert (reverse >= 0).all()
        assert (reverse <= aggm_data.loc[reverse.index, "p_nom"]).all()

    def test_reverse_capacities_belong_to_bidirectional_corridors(self, source_file):
        """Only bidirectional rows carry a reverse capacity."""
        asymmetric = source_file["p_nom_reverse"].notna()
        assert (source_file.loc[asymmetric, "p_min_pu"] == -1).all()

    def test_directions_are_not_split_across_rows(self, aggm_data):
        """No region pair has one-way rows in both directions."""
        one_way = aggm_data[aggm_data["p_min_pu"] == 0]
        if one_way.empty:
            pytest.skip("No one-way gas pipelines in the dataset.")
        bus_pair = one_way.apply(
            lambda c: " <-> ".join(sorted((c["bus0"], c["bus1"]))), axis=1
        )
        for corridor, group in one_way.groupby(bus_pair):
            assert group["bus0"].nunique() == 1, (
                f"Corridor {corridor} has one-way rows in both directions: "
                f"{list(group.index)}. Merge them into one row with p_nom_reverse."
            )

    def test_nuts2_aggregation_leaves_one_corridor_per_region_pair(self, source_file):
        """The NUTS2 aggregation leaves one corridor per region pair."""
        result = aggregate_gas_pipeline_corridors_to_nuts2(source_file)
        region_pair = result.apply(
            lambda c: " <-> ".join(sorted((c["bus0"], c["bus1"]))), axis=1
        )

        split = result.index[region_pair.duplicated(keep=False)]
        assert split.empty, f"Region pairs split over several corridors: {list(split)}"

    def test_capacities_are_added_to_csv(self, raw, aggm_data):
        """All AGGM capacities are actually added to the clustered gas network csv."""
        result = update_gas_transport_data(raw, apply_reverse_flow_limits(aggm_data))

        at_bus0 = result["bus0"].str.startswith("AT")
        at_bus1 = result["bus1"].str.startswith("AT")
        at_capacity = result.loc[at_bus0 | at_bus1, "p_nom"].sum()
        assert at_capacity == pytest.approx(aggm_data["p_nom"].sum())

    def test_corridor_count(self, raw, aggm_data):
        """The new file contains all raw non-AT capacities plus all added AGGM AT capacities."""
        at_bus0 = raw["bus0"].str.startswith("AT")
        at_bus1 = raw["bus1"].str.startswith("AT")
        foreign_corridors = (~(at_bus0 | at_bus1)).sum()

        result = update_gas_transport_data(raw, aggm_data)

        assert len(result) == foreign_corridors + len(aggm_data)


class TestBrownfieldGasNetworkLinks:
    """Verify the AGGM transport corridor capacities reach the brownfield"""

    @pytest.fixture(scope="class")
    def brownfield_network(self, nc) -> pypsa.Network:
        """Solved 2025 network — topology (Links, buses) matches the pre-solve brownfield build."""
        return nc.networks["2025"]

    @pytest.fixture(scope="class")
    def aggm_data(self, brownfield_network, run_resource) -> pd.DataFrame:
        """
        Raw corridors touching AT are all dropped by update_gas_transport_data.
        Any AT corridor left in the merged resource originates from the AGGM input data.
        """
        merged = run_resource(
            brownfield_network, "gas_network_clustered.csv", index_col=0
        )
        at_bus0 = merged["bus0"].str.startswith("AT")
        at_bus1 = merged["bus1"].str.startswith("AT")
        return merged[at_bus0 | at_bus1]

    @pytest.fixture(scope="class")
    def gas_pipelines(self, brownfield_network) -> pd.DataFrame:
        """Gas pipeline Links of the brownfield network."""
        links = brownfield_network.links
        gas_pipes = links[links["carrier"] == "gas pipeline"]
        return gas_pipes[~gas_pipes.index.str.endswith("-reversed")]

    @pytest.fixture(scope="class")
    def expected_corridors(self, brownfield_network, aggm_data) -> pd.DataFrame:
        """
        To conform to reduced country scope (eg. in CI test runs), drop busses
        that are outside the modeled regions from expected corridors.
        """
        gas_buses = set(
            brownfield_network.buses.index[brownfield_network.buses["carrier"] == "gas"]
        )
        in_scope = aggm_data.apply(
            lambda c: {f"{c.bus0} gas", f"{c.bus1} gas"} <= gas_buses, axis=1
        )
        expected = aggm_data[in_scope]
        assert not expected.empty, "No AGGM corridors within the modeled scope."
        return expected

    def test_every_corridor_is_built(self, gas_pipelines, expected_corridors):
        """
        Every in-scope AGGM corridor exists as a Link in the brownfield network.

        Verifies F-GG-01-REQ-03.
        """
        missing = set(expected_corridors.index) - set(gas_pipelines.index)
        assert not missing, f"AGGM corridors missing from brownfield network: {missing}"

    def test_corridors_connect_the_expected_buses(
        self, gas_pipelines, expected_corridors
    ):
        """
        Each AGGM corridor connects the gas buses of its AGGM bus pair.

        Verifies F-GG-01-REQ-03.
        """
        built = gas_pipelines.loc[expected_corridors.index]

        assert (built["bus0"] == expected_corridors["bus0"] + " gas").all()
        assert (built["bus1"] == expected_corridors["bus1"] + " gas").all()

    def test_capacities_are_built(self, gas_pipelines, expected_corridors):
        """
        Every AGGM transport capacity is present as Link capacity in brownfield network.

        Verifies F-GG-01-REQ-03.
        """
        built = gas_pipelines.loc[expected_corridors.index, "p_nom"]

        pd.testing.assert_series_equal(
            built,
            expected_corridors["p_nom"],
            check_names=False,
            check_dtype=False,
            check_index_type=False,
        )

    def test_every_corridor_has_a_length(self, gas_pipelines, expected_corridors):
        """Every AGGM corridor is built with a positive length (F-GG-10-REQ-02)."""
        built = gas_pipelines.loc[expected_corridors.index, "length"]

        assert (built > 0).all(), (
            f"Corridors without a length: {list(built.index[built <= 0])}"
        )

    def test_lengths_are_built(self, gas_pipelines, expected_corridors):
        """
        Each AGGM corridor is built with its clustered gas network length.

        Verifies F-GG-10-REQ-02.
        """
        built = gas_pipelines.loc[expected_corridors.index, "length"]

        pd.testing.assert_series_equal(
            built,
            expected_corridors["length"],
            check_names=False,
            check_dtype=False,
            check_index_type=False,
        )


class TestRestoreAsymmetricPipelineCapacities:
    """Tests for restore_asymmetric_pipeline_capacities."""

    @staticmethod
    def clustered_gas_network(tmp_path) -> str:
        """Asymmetric, symmetric, AT one-way, foreign one-way and out-of-scope rows."""
        path = tmp_path / "gas_network.csv"
        pd.DataFrame(
            {
                "bus0": ["AT225", "AT342", "DE2", "SK", "AT999"],
                "bus1": ["AT213", "AT341", "AT342", "HU", "AT998"],
                "p_nom": [16672.0, 575.0, 1269.0, 8000.0, 100.0],
                "p_min_pu": [-6015.0 / 16672.0, -1.0, 0.0, 0.0, -0.5],
            },
            index=[
                "gas pipeline AT225 <-> AT213",
                "gas pipeline AT342 <-> AT341",
                "gas pipeline DE2 -> AT342",
                "gas pipeline SK -> HU",
                "gas pipeline AT999 <-> AT998",
            ],
        ).to_csv(path)
        return str(path)

    @staticmethod
    def snakemake(
        path: str,
        enabled: bool = True,
        planning_horizons: str = "2025",
        threshold_year: int = 2040,
        retrofit_start: int = 2030,
        h2_retrofit: bool = True,
    ) -> SimpleNamespace:
        """Minimal Snakemake stand-in."""
        return SimpleNamespace(
            params=SimpleNamespace(
                mods={
                    "modify_brownfield_gas_network_AT": {
                        "enable": enabled,
                        "threshold_year": threshold_year,
                    },
                },
                sector={"H2_retrofit": h2_retrofit},
                technology_occurrence={
                    "Link": {"H2 pipeline retrofitted": retrofit_start}
                },
            ),
            input=SimpleNamespace(clustered_gas_network=path),
            wildcards=SimpleNamespace(horizon=planning_horizons),
        )

    @staticmethod
    def network(split: bool = True, drop: str | None = None) -> pypsa.Network:
        """Pre-network with gas pipelines, optionally split into legs."""
        n = pypsa.Network()
        n.add(
            "Bus",
            [
                "AT225 gas",
                "AT213 gas",
                "AT342 gas",
                "AT341 gas",
                "DE2 gas",
                "SK gas",
                "HU gas",
            ],
        )

        legs = {
            "gas pipeline AT225 <-> AT213": ("AT225 gas", "AT213 gas", 16672.0, False),
            "gas pipeline AT342 <-> AT341": ("AT342 gas", "AT341 gas", 575.0, False),
            "gas pipeline DE2 -> AT342": ("DE2 gas", "AT342 gas", 1269.0, False),
            "gas pipeline SK -> HU": ("SK gas", "HU gas", 8000.0, False),
        }
        if split:
            legs |= {
                "gas pipeline AT225 <-> AT213-reversed": (
                    "AT213 gas",
                    "AT225 gas",
                    16672.0,
                    True,
                ),
                "gas pipeline AT342 <-> AT341-reversed": (
                    "AT341 gas",
                    "AT342 gas",
                    575.0,
                    True,
                ),
                "gas pipeline DE2 -> AT342-reversed": (
                    "AT342 gas",
                    "DE2 gas",
                    1269.0,
                    True,
                ),
                "gas pipeline SK -> HU-reversed": (
                    "HU gas",
                    "SK gas",
                    8000.0,
                    True,
                ),
            }
        legs.pop(drop, None)

        for name, (bus0, bus1, p_nom, reversed_leg) in legs.items():
            n.add(
                "Link",
                name,
                bus0=bus0,
                bus1=bus1,
                p_nom=p_nom,
                p_nom_extendable=True,
                carrier="gas pipeline",
                reversed=reversed_leg,
            )
        return n

    @pytest.fixture
    def restored(self, tmp_path) -> pypsa.Network:
        """Network after restore_asymmetric_pipeline_capacities."""
        n = self.network()
        restore_asymmetric_pipeline_capacities(
            n, self.snakemake(self.clustered_gas_network(tmp_path))
        )
        return n

    def test_reverse_leg_carries_the_reverse_capacity(self, restored):
        """The reverse leg gets the reverse capacity."""
        assert restored.links.at[
            "gas pipeline AT225 <-> AT213-reversed", "p_nom"
        ] == pytest.approx(6015.0)

    def test_reverse_leg_bounds_follow_the_capacity(self, restored):
        """p_nom_min and p_nom_max follow p_nom."""
        leg = restored.links.loc["gas pipeline AT225 <-> AT213-reversed"]

        assert leg["p_nom_min"] == pytest.approx(6015.0)
        assert leg["p_nom_max"] == pytest.approx(6015.0)

    def test_reverse_leg_is_fixed(self, restored):
        """The reverse leg is fixed, so it is not synced to the forward leg."""
        assert not restored.links.at[
            "gas pipeline AT225 <-> AT213-reversed", "p_nom_extendable"
        ]

    def test_forward_leg_is_untouched(self, restored):
        """The forward leg keeps its capacity and stays extendable."""
        leg = restored.links.loc["gas pipeline AT225 <-> AT213"]

        assert leg["p_nom"] == pytest.approx(16672.0)
        assert leg["p_nom_extendable"]

    def test_one_way_reverse_leg_carries_no_capacity(self, restored):
        """A one-way corridor's reverse leg has zero capacity."""
        leg = restored.links.loc["gas pipeline DE2 -> AT342-reversed"]

        assert leg["p_nom"] == pytest.approx(0.0)
        assert leg["p_nom_min"] == pytest.approx(0.0)
        assert leg["p_nom_max"] == pytest.approx(0.0)

    def test_one_way_reverse_leg_is_fixed(self, restored):
        """A one-way corridor's reverse leg is fixed."""
        assert not restored.links.at[
            "gas pipeline DE2 -> AT342-reversed", "p_nom_extendable"
        ]

    def test_one_way_reverse_leg_is_a_plain_zero(self, restored):
        """The closed reverse leg holds 0.0, not -0.0."""
        leg = restored.links.loc["gas pipeline DE2 -> AT342-reversed"]

        for attribute in ("p_nom", "p_nom_min", "p_nom_max"):
            assert not np.signbit(leg[attribute]), attribute

    def test_one_way_forward_leg_is_untouched(self, restored):
        """A one-way corridor's forward leg keeps its capacity."""
        leg = restored.links.loc["gas pipeline DE2 -> AT342"]

        assert leg["p_nom"] == pytest.approx(1269.0)
        assert leg["p_nom_extendable"]

    def test_symmetric_corridor_is_untouched(self, restored):
        """Symmetric corridors are not resized."""
        leg = restored.links.loc["gas pipeline AT342 <-> AT341-reversed"]

        assert leg["p_nom"] == pytest.approx(575.0)
        assert leg["p_nom_extendable"]

    @pytest.mark.parametrize(
        "leg", ["gas pipeline SK -> HU", "gas pipeline SK -> HU-reversed"]
    )
    def test_foreign_corridors_are_untouched(self, restored, leg):
        """Corridors outside Austria are not resized."""
        assert restored.links.at[leg, "p_nom"] == pytest.approx(8000.0)
        assert restored.links.at[leg, "p_nom_extendable"]

    def test_corridor_outside_the_modelled_scope_is_skipped(self, restored):
        """Corridors missing from the network are skipped without error."""
        assert "gas pipeline AT999 <-> AT998-reversed" not in restored.links.index

    def test_disabled_feature_changes_nothing(self, tmp_path):
        """Nothing changes when the AGGM gas network is disabled."""
        n = self.network()
        before = n.links["p_nom"].copy()

        restore_asymmetric_pipeline_capacities(
            n, self.snakemake(self.clustered_gas_network(tmp_path), enabled=False)
        )

        pd.testing.assert_series_equal(n.links["p_nom"], before)

    def test_expansion_horizon_changes_nothing(self, tmp_path):
        """Nothing changes after the threshold year."""
        n = self.network()
        before = n.links[["p_nom", "p_nom_extendable"]].copy()

        restore_asymmetric_pipeline_capacities(
            n,
            self.snakemake(
                self.clustered_gas_network(tmp_path),
                planning_horizons="2050",
                threshold_year=2040,
            ),
        )

        pd.testing.assert_frame_equal(n.links[["p_nom", "p_nom_extendable"]], before)

    def test_threshold_year_is_still_brownfield(self, tmp_path):
        """The threshold year itself is still resized."""
        n = self.network()

        restore_asymmetric_pipeline_capacities(
            n,
            self.snakemake(
                self.clustered_gas_network(tmp_path),
                planning_horizons="2040",
                threshold_year=2040,
                retrofit_start=2050,
            ),
        )

        leg = n.links.loc["gas pipeline AT225 <-> AT213-reversed"]
        assert leg["p_nom"] == pytest.approx(6015.0)
        assert not leg["p_nom_extendable"]

    def test_last_year_before_the_retrofit_start_is_still_resized(self, tmp_path):
        """The last horizon before the retrofit start year is still resized."""
        n = self.network()

        restore_asymmetric_pipeline_capacities(
            n,
            self.snakemake(
                self.clustered_gas_network(tmp_path),
                planning_horizons="2029",
                retrofit_start=2030,
            ),
        )

        leg = n.links.loc["gas pipeline AT225 <-> AT213-reversed"]
        assert leg["p_nom"] == pytest.approx(6015.0)
        assert not leg["p_nom_extendable"]

    def test_retrofit_start_year_is_left_symmetric(self, tmp_path):
        """From the retrofit start year on the reverse legs follow the forward legs."""
        n = self.network()
        before = n.links[["p_nom", "p_nom_extendable"]].copy()

        restore_asymmetric_pipeline_capacities(
            n,
            self.snakemake(
                self.clustered_gas_network(tmp_path),
                planning_horizons="2030",
                retrofit_start=2030,
            ),
        )

        pd.testing.assert_frame_equal(n.links[["p_nom", "p_nom_extendable"]], before)

    def test_disabled_retrofit_keeps_the_legacy_behaviour(self, tmp_path):
        """Without H2 retrofitting the legs are resized up to the threshold year."""
        n = self.network()

        restore_asymmetric_pipeline_capacities(
            n,
            self.snakemake(
                self.clustered_gas_network(tmp_path),
                planning_horizons="2040",
                retrofit_start=2030,
                h2_retrofit=False,
            ),
        )

        leg = n.links.loc["gas pipeline AT225 <-> AT213-reversed"]
        assert leg["p_nom"] == pytest.approx(6015.0)
        assert not leg["p_nom_extendable"]

    def test_unsplit_network_changes_nothing(self, tmp_path):
        """Nothing changes when pipelines are not split into legs."""
        n = self.network(split=False)
        before = n.links["p_nom"].copy()

        restore_asymmetric_pipeline_capacities(
            n, self.snakemake(self.clustered_gas_network(tmp_path))
        )

        pd.testing.assert_series_equal(n.links["p_nom"], before)

    def test_missing_reverse_leg_raises(self, tmp_path):
        """A corridor without its reverse leg raises."""
        n = self.network(drop="gas pipeline AT225 <-> AT213-reversed")

        with pytest.raises(ValueError, match="without a reverse leg"):
            restore_asymmetric_pipeline_capacities(
                n, self.snakemake(self.clustered_gas_network(tmp_path))
            )


class TestRetrofitStartYear:
    """Tests for retrofit_start_year."""

    def test_reads_the_first_occurrence_entry(self):
        """The retrofit start year is the first occurrence of the carrier."""
        config = {
            "sector": {"H2_retrofit": True},
            "first_technology_occurrence": {
                "Link": {"H2 pipeline retrofitted": 2030, "H2 pipeline": 2025}
            },
        }

        assert retrofit_start_year(config) == 2030

    def test_disabled_retrofit_never_starts(self):
        """Without H2 retrofitting the start year is infinite."""
        config = {
            "sector": {"H2_retrofit": False},
            "first_technology_occurrence": {"Link": {"H2 pipeline retrofitted": 2030}},
        }

        assert retrofit_start_year(config) == float("inf")

    @pytest.mark.parametrize(
        "config",
        [
            {"sector": {"H2_retrofit": True}},
            {"sector": {"H2_retrofit": True}, "first_technology_occurrence": None},
            {"sector": {"H2_retrofit": True}, "first_technology_occurrence": {}},
            {
                "sector": {"H2_retrofit": True},
                "first_technology_occurrence": {"Link": {"H2 pipeline": 2025}},
            },
        ],
    )
    def test_missing_entry_allows_retrofitting_from_the_start(self, config):
        """Without the entry retrofitting is allowed in every horizon."""
        assert retrofit_start_year(config) == 0


class TestMakeGasPipelinesUnextendable:
    """Tests for fix_gas_grid_capacity."""

    @staticmethod
    def snakemake(
        enabled: bool = True,
        planning_horizons: str = "2025",
        threshold_year: int = 2040,
        retrofit_start: int = 2030,
        h2_retrofit: bool = True,
    ) -> SimpleNamespace:
        """Minimal Snakemake stand-in."""
        return SimpleNamespace(
            params=SimpleNamespace(
                mods={
                    "modify_brownfield_gas_network_AT": {
                        "enable": enabled,
                        "threshold_year": threshold_year,
                    },
                },
                sector={"H2_retrofit": h2_retrofit},
                technology_occurrence={
                    "Link": {"H2 pipeline retrofitted": retrofit_start}
                },
            ),
            wildcards=SimpleNamespace(horizon=planning_horizons),
        )

    @staticmethod
    def network(
        corridors: tuple[str, ...] = ("AT225 <-> AT213",),
        candidates: tuple[str, ...] | None = None,
        candidates_extendable: bool = True,
    ) -> pypsa.Network:
        """
        Pre-network with existing corridors, their retrofit candidates,
        a candidate for a new gas pipeline and an H2 pipeline.
        """
        if candidates is None:
            candidates = corridors
        n = pypsa.Network()
        buses = {b for c in corridors for b in c.split(" <-> ")}
        n.add("Bus", [f"{b} gas" for b in buses] + [f"{b} H2" for b in buses])
        for corridor in corridors:
            bus0, bus1 = corridor.split(" <-> ")
            for leg, (b0, b1) in {"": (bus0, bus1), "-reversed": (bus1, bus0)}.items():
                n.add(
                    "Link",
                    f"gas pipeline {corridor}{leg}",
                    bus0=f"{b0} gas",
                    bus1=f"{b1} gas",
                    p_nom=16672.0,
                    p_nom_min=0.0,
                    p_nom_max=16672.0,
                    p_nom_extendable=True,
                    carrier="gas pipeline",
                    reversed=leg != "",
                )
        for corridor in candidates:
            bus0, bus1 = corridor.split(" <-> ")
            for leg, (b0, b1) in {"": (bus0, bus1), "-reversed": (bus1, bus0)}.items():
                n.add(
                    "Link",
                    f"H2 pipeline retrofitted {corridor}{leg}-2030",
                    bus0=f"{b0} H2",
                    bus1=f"{b1} H2",
                    p_nom_max=0.6 * 16672.0,
                    p_nom_extendable=candidates_extendable,
                    build_year=2030,
                    carrier="H2 pipeline retrofitted",
                    reversed=leg != "",
                )
        n.add(
            "Link",
            "gas pipeline new AT225 <-> AT213",
            bus0="AT225 gas",
            bus1="AT213 gas",
            p_nom_extendable=True,
            carrier="gas pipeline new",
        )
        n.add(
            "Link",
            "H2 pipeline AT225 <-> AT213",
            bus0="AT225 H2",
            bus1="AT213 H2",
            p_nom_extendable=True,
            carrier="H2 pipeline",
        )
        return n

    def extendable(self, n: pypsa.Network) -> dict[str, bool]:
        """Extendability per carrier."""
        return n.links.groupby("carrier")["p_nom_extendable"].all().to_dict()

    def test_base_year_fixes_both_carriers(self):
        """Before the retrofit start year existing and new pipelines are fixed."""
        n = self.network(candidates=())

        fix_gas_grid_capacity(n, self.snakemake(planning_horizons="2025"))

        assert self.extendable(n) == {
            "gas pipeline": False,
            "gas pipeline new": False,
            "H2 pipeline": True,
        }

    @pytest.mark.parametrize("planning_horizons", ["2030", "2040"])
    def test_retrofit_years_fix_only_new_pipelines(self, planning_horizons):
        """From the retrofit start year up to the threshold only candidates are fixed."""
        n = self.network()

        fix_gas_grid_capacity(n, self.snakemake(planning_horizons=planning_horizons))

        assert self.extendable(n) == {
            "gas pipeline": True,
            "gas pipeline new": False,
            "H2 pipeline": True,
            "H2 pipeline retrofitted": True,
        }

    def test_gas_pipeline_with_a_fixed_candidate_is_fixed(self):
        """A gas pipeline whose retrofit candidate is fixed cannot be retrofitted."""
        n = self.network(candidates_extendable=False)

        fix_gas_grid_capacity(n, self.snakemake(planning_horizons="2030"))

        assert not n.links.loc[
            n.links["carrier"] == "gas pipeline", "p_nom_extendable"
        ].any()

    def test_gas_pipeline_without_a_candidate_is_fixed(self):
        """Only gas pipelines with an extendable candidate stay extendable."""
        n = self.network(
            corridors=("AT225 <-> AT213", "DE1 <-> DE2"),
            candidates=("AT225 <-> AT213",),
        )

        fix_gas_grid_capacity(n, self.snakemake(planning_horizons="2030"))

        gas_pipes = n.links[n.links["carrier"] == "gas pipeline"]
        assert gas_pipes["p_nom_extendable"].to_dict() == {
            "gas pipeline AT225 <-> AT213": True,
            "gas pipeline AT225 <-> AT213-reversed": True,
            "gas pipeline DE1 <-> DE2": False,
            "gas pipeline DE1 <-> DE2-reversed": False,
        }

    def test_misordered_candidates_fail_the_pairing_check(self):
        """Candidates in a different order than the gas pipelines fail the guard."""
        n = self.network(
            corridors=("AT225 <-> AT213", "DE1 <-> DE2"),
            candidates=("DE1 <-> DE2", "AT225 <-> AT213"),
        )
        fix_gas_grid_capacity(n, self.snakemake(planning_horizons="2030"))

        with pytest.raises(ValueError, match="not paired one to one"):
            check_retrofit_pairing(n)

    def test_fixed_pipelines_pass_the_pairing_check(self):
        """Fixing the gas pipelines without a candidate restores the pairing."""
        n = self.network(
            corridors=("AT225 <-> AT213", "DE1 <-> DE2"),
            candidates=("AT225 <-> AT213",),
        )
        fix_gas_grid_capacity(n, self.snakemake(planning_horizons="2030"))

        assert check_retrofit_pairing(n) is None

    def test_retrofit_years_cap_existing_pipelines_at_their_capacity(self):
        """Existing pipelines may shrink but not grow in the retrofit years."""
        n = self.network()
        n.links.loc[n.links["carrier"] == "gas pipeline", "p_nom_min"] = 16672.0
        n.links.loc[n.links["carrier"] == "gas pipeline", "p_nom_max"] = np.inf

        fix_gas_grid_capacity(n, self.snakemake(planning_horizons="2030"))

        legs = n.links[n.links["carrier"] == "gas pipeline"]
        assert legs["p_nom_min"].to_numpy() == pytest.approx(0.0)
        assert legs["p_nom_max"].to_numpy() == pytest.approx(legs["p_nom"].to_numpy())

    def test_expansion_horizon_changes_nothing(self):
        """After the threshold year nothing is fixed."""
        n = self.network()
        before = n.links["p_nom_extendable"].copy()

        fix_gas_grid_capacity(n, self.snakemake(planning_horizons="2050"))

        pd.testing.assert_series_equal(n.links["p_nom_extendable"], before)

    def test_disabled_feature_changes_nothing(self):
        """Nothing changes when the AGGM gas network is disabled."""
        n = self.network()
        before = n.links["p_nom_extendable"].copy()

        fix_gas_grid_capacity(n, self.snakemake(enabled=False))

        pd.testing.assert_series_equal(n.links["p_nom_extendable"], before)

    def test_disabled_retrofit_keeps_the_legacy_behaviour(self):
        """Without H2 retrofitting both carriers are fixed up to the threshold year."""
        n = self.network(candidates=())

        fix_gas_grid_capacity(
            n, self.snakemake(planning_horizons="2040", h2_retrofit=False)
        )

        assert self.extendable(n) == {
            "gas pipeline": False,
            "gas pipeline new": False,
            "H2 pipeline": True,
        }


class TestCheckRetrofitPairing:
    """Tests for check_retrofit_pairing."""

    @staticmethod
    def network(gas: list[tuple[str, bool]], h2: list[tuple[str, bool]]):
        """Forward legs only, given as (corridor, extendable) pairs."""
        n = pypsa.Network()
        n.add("Bus", ["a gas", "b gas", "a H2", "b H2"])
        for corridor, extendable in gas:
            n.add(
                "Link",
                f"gas pipeline {corridor}",
                bus0="a gas",
                bus1="b gas",
                p_nom_extendable=extendable,
                carrier="gas pipeline",
            )
        for corridor, extendable in h2:
            n.add(
                "Link",
                f"H2 pipeline retrofitted {corridor}-2030",
                bus0="a H2",
                bus1="b H2",
                p_nom_extendable=extendable,
                carrier="H2 pipeline retrofitted",
            )
        return n

    def test_paired_sets_pass(self):
        """Equal sets in the same order pass."""
        n = self.network([("A", True), ("B", True)], [("A", True), ("B", True)])

        assert check_retrofit_pairing(n) is None

    def test_fixed_links_are_ignored(self):
        """Fixed gas pipelines and candidates do not take part in the pairing."""
        n = self.network([("A", True), ("B", False)], [("A", True), ("B", False)])

        assert check_retrofit_pairing(n) is None

    def test_inactive_links_are_ignored(self):
        """An inactive gas pipeline does not take part in the pairing, as upstream."""
        n = self.network([("A", True), ("B", True)], [("A", True), ("B", False)])
        n.links.loc["gas pipeline B", "active"] = False

        assert check_retrofit_pairing(n) is None

    def test_without_candidates_passes(self):
        """Without extendable candidates there is nothing to pair."""
        n = self.network([("A", True)], [("A", False)])

        assert check_retrofit_pairing(n) is None

    def test_unequal_counts_raise(self):
        """A gas pipeline without an extendable candidate raises."""
        n = self.network([("A", True), ("B", True)], [("A", True), ("B", False)])

        with pytest.raises(ValueError, match="2 gas pipelines, 1 candidates"):
            check_retrofit_pairing(n)

    def test_different_order_raises(self):
        """The same sets in a different order raise."""
        n = self.network([("A", True), ("B", True)], [("B", True), ("A", True)])

        with pytest.raises(ValueError, match="not paired one to one"):
            check_retrofit_pairing(n)


class TestDeductRetrofittedGasCapacity:
    """Tests for deduct_retrofitted_gas_capacity."""

    TARGET = {
        "gas pipeline AT225 <-> AT213": 16672.0,
        "gas pipeline DE2 -> AT342": 1269.0,
        "gas pipeline SK -> HU": 8000.0,
    }

    @staticmethod
    def clustered_gas_network(tmp_path, drop: str | None = None) -> str:
        """Clustered gas network holding the target capacity of every corridor."""
        path = tmp_path / "gas_network.csv"
        target = pd.Series(TestDeductRetrofittedGasCapacity.TARGET, name="p_nom")
        target.drop(drop or []).to_frame().to_csv(path)
        return str(path)

    @staticmethod
    def snakemake(
        path: str,
        planning_horizons: str = "2040",
        h2_retrofit: bool = True,
        capacity_per_ch4: float = 0.6,
    ) -> SimpleNamespace:
        """Minimal Snakemake stand-in."""
        return SimpleNamespace(
            params=SimpleNamespace(
                sector={
                    "H2_retrofit": h2_retrofit,
                    "H2_retrofit_capacity_per_CH4": capacity_per_ch4,
                }
            ),
            input=SimpleNamespace(clustered_gas_network=path),
            wildcards=SimpleNamespace(horizon=planning_horizons),
        )

    @classmethod
    def network(cls, retrofits: dict[str, tuple[float, int]] | None = None):
        """
        Pre-network in 2040 with both legs of every corridor.

        The forward leg of the Austrian corridor carries 900 MW of retrofitted
        H2 from two earlier horizons, its reverse leg 600 MW; the German
        corridor carries none and the foreign one only this year's candidate.
        """
        n = pypsa.Network()
        buses = ["AT225", "AT213", "DE2", "AT342", "SK", "HU"]
        n.add("Bus", [f"{b} gas" for b in buses] + [f"{b} H2" for b in buses])

        for corridor, p_nom in cls.TARGET.items():
            bus0, _, bus1 = corridor.removeprefix("gas pipeline ").split(" ")
            for leg, (b0, b1) in {
                corridor: (bus0, bus1),
                f"{corridor}-reversed": (bus1, bus0),
            }.items():
                n.add(
                    "Link",
                    leg,
                    bus0=f"{b0} gas",
                    bus1=f"{b1} gas",
                    p_nom=p_nom,
                    p_nom_max=p_nom,
                    p_nom_extendable=True,
                    carrier="gas pipeline",
                )

        if retrofits is None:
            retrofits = {
                "H2 pipeline retrofitted AT225 <-> AT213-2025": (300.0, 2025),
                "H2 pipeline retrofitted AT225 <-> AT213-reversed-2025": (0.0, 2025),
                "H2 pipeline retrofitted AT225 <-> AT213-2030": (600.0, 2030),
                "H2 pipeline retrofitted AT225 <-> AT213-reversed-2030": (600.0, 2030),
                "H2 pipeline retrofitted SK -> HU-2040": (0.0, 2040),
                "H2 pipeline retrofitted SK -> HU-reversed-2040": (0.0, 2040),
            }
        for name, (p_nom, build_year) in retrofits.items():
            n.add(
                "Link",
                name,
                bus0="AT225 H2",
                bus1="AT213 H2",
                p_nom=p_nom,
                build_year=build_year,
                p_nom_extendable=build_year == 2040,
                carrier="H2 pipeline retrofitted",
            )
        return n

    @pytest.fixture
    def deducted(self, tmp_path) -> pypsa.Network:
        """Network after deduct_retrofitted_gas_capacity."""
        n = self.network()
        deduct_retrofitted_gas_capacity(
            n, self.snakemake(self.clustered_gas_network(tmp_path))
        )
        return n

    def test_forward_leg_is_reduced_by_the_carried_over_capacity(self, deducted):
        """The forward leg loses the carried-over H2 capacity divided by the ratio."""
        leg = deducted.links.loc["gas pipeline AT225 <-> AT213"]

        assert leg["p_nom"] == pytest.approx(16672.0 - 900.0 / 0.6)

    def test_reverse_leg_is_reduced_by_its_own_carried_over_capacity(self, deducted):
        """The reverse leg is mapped and reduced on its own."""
        leg = deducted.links.loc["gas pipeline AT225 <-> AT213-reversed"]

        assert leg["p_nom"] == pytest.approx(16672.0 - 600.0 / 0.6)

    @pytest.mark.parametrize(
        "leg", ["gas pipeline AT225 <-> AT213", "gas pipeline AT225 <-> AT213-reversed"]
    )
    def test_upper_bound_follows_the_capacity(self, deducted, leg):
        """p_nom_max follows p_nom."""
        assert deducted.links.at[leg, "p_nom_max"] == pytest.approx(
            deducted.links.at[leg, "p_nom"]
        )

    @pytest.mark.parametrize(
        "leg",
        [
            "gas pipeline DE2 -> AT342",
            "gas pipeline DE2 -> AT342-reversed",
            "gas pipeline SK -> HU",
            "gas pipeline SK -> HU-reversed",
        ],
    )
    def test_corridors_without_carried_over_retrofits_are_untouched(
        self, deducted, leg
    ):
        """Corridors without earlier retrofits, or only this year's candidate, keep their capacity."""
        corridor = leg.removesuffix("-reversed")

        assert deducted.links.at[leg, "p_nom"] == pytest.approx(self.TARGET[corridor])
        assert deducted.links.at[leg, "p_nom_max"] == pytest.approx(
            self.TARGET[corridor]
        )

    def test_extendability_is_untouched(self, deducted):
        """Only capacities change."""
        assert deducted.links.loc[
            deducted.links["carrier"] == "gas pipeline", "p_nom_extendable"
        ].all()

    def test_capacity_is_clipped_at_zero(self, tmp_path):
        """Carried-over retrofits beyond the target close the corridor."""
        n = self.network(
            {"H2 pipeline retrofitted DE2 -> AT342-2030": (1269.0, 2030)},
        )

        deduct_retrofitted_gas_capacity(
            n, self.snakemake(self.clustered_gas_network(tmp_path))
        )

        leg = n.links.loc["gas pipeline DE2 -> AT342"]
        assert leg["p_nom"] == pytest.approx(0.0)
        assert leg["p_nom_max"] == pytest.approx(0.0)

    def test_is_idempotent(self, tmp_path, deducted):
        """Running twice deducts once."""
        before = deducted.links[["p_nom", "p_nom_max"]].copy()

        deduct_retrofitted_gas_capacity(
            deducted, self.snakemake(self.clustered_gas_network(tmp_path))
        )

        pd.testing.assert_frame_equal(deducted.links[["p_nom", "p_nom_max"]], before)

    def test_already_deducted_network_is_unchanged(self, tmp_path):
        """If upstream deducts the carried-over capacity itself, nothing changes."""
        n = self.network()
        n.links.loc["gas pipeline AT225 <-> AT213", ["p_nom", "p_nom_max"]] = (
            16672.0 - 900.0 / 0.6
        )
        n.links.loc["gas pipeline AT225 <-> AT213-reversed", ["p_nom", "p_nom_max"]] = (
            16672.0 - 600.0 / 0.6
        )
        before = n.links[["p_nom", "p_nom_max"]].copy()

        deduct_retrofitted_gas_capacity(
            n, self.snakemake(self.clustered_gas_network(tmp_path))
        )

        pd.testing.assert_frame_equal(n.links[["p_nom", "p_nom_max"]], before)

    def test_stronger_upstream_reduction_is_kept(self, tmp_path):
        """A capacity already below the deducted target is kept."""
        n = self.network()
        n.links.loc["gas pipeline AT225 <-> AT213", ["p_nom", "p_nom_max"]] = 1000.0

        deduct_retrofitted_gas_capacity(
            n, self.snakemake(self.clustered_gas_network(tmp_path))
        )

        leg = n.links.loc["gas pipeline AT225 <-> AT213"]
        assert leg["p_nom"] == pytest.approx(1000.0)
        assert leg["p_nom_max"] == pytest.approx(1000.0)

    def test_ratio_is_read_from_the_config(self, tmp_path):
        """The H2 to CH4 capacity ratio scales the deduction."""
        n = self.network()

        deduct_retrofitted_gas_capacity(
            n,
            self.snakemake(self.clustered_gas_network(tmp_path), capacity_per_ch4=0.5),
        )

        assert n.links.at["gas pipeline AT225 <-> AT213", "p_nom"] == pytest.approx(
            16672.0 - 900.0 / 0.5
        )

    def test_nothing_carried_over_changes_nothing(self, tmp_path):
        """Only this year's candidates leave the gas grid untouched."""
        n = self.network()
        before = n.links[["p_nom", "p_nom_max"]].copy()

        deduct_retrofitted_gas_capacity(
            n,
            self.snakemake(
                self.clustered_gas_network(tmp_path), planning_horizons="2025"
            ),
        )

        pd.testing.assert_frame_equal(n.links[["p_nom", "p_nom_max"]], before)

    def test_disabled_retrofit_changes_nothing(self, tmp_path):
        """Nothing changes without H2 retrofitting."""
        n = self.network()
        before = n.links[["p_nom", "p_nom_max"]].copy()

        deduct_retrofitted_gas_capacity(
            n, self.snakemake(self.clustered_gas_network(tmp_path), h2_retrofit=False)
        )

        pd.testing.assert_frame_equal(n.links[["p_nom", "p_nom_max"]], before)

    def test_unmapped_retrofit_raises(self, tmp_path):
        """A carried-over retrofit without a gas pipeline leg raises."""
        n = self.network({"H2 pipeline retrofitted AT225 <-> AT999-2030": (1.0, 2030)})

        with pytest.raises(ValueError, match="without a gas pipeline leg"):
            deduct_retrofitted_gas_capacity(
                n, self.snakemake(self.clustered_gas_network(tmp_path))
            )

    def test_missing_target_capacity_raises(self, tmp_path):
        """A gas pipeline missing from the clustered gas network raises."""
        n = self.network()
        path = self.clustered_gas_network(tmp_path, drop="gas pipeline AT225 <-> AT213")

        with pytest.raises(ValueError, match="without a target capacity"):
            deduct_retrofitted_gas_capacity(n, self.snakemake(path))


class TestAsymmetricGasPipelineCapacitiesInNetwork:
    """AGGM flow asymmetries in the solved networks."""

    @pytest.fixture(scope="class")
    def brownfield_network(self, nc) -> pypsa.Network:
        """Solved 2025 network."""
        return nc.networks["2025"]

    @pytest.fixture(scope="class")
    def asymmetric_corridors(self, brownfield_network, run_resource) -> pd.DataFrame:
        """Built corridors whose two flow directions differ."""
        merged = run_resource(
            brownfield_network, "gas_network_clustered.csv", index_col=0
        )
        asymmetric = merged[merged["p_min_pu"].between(-1, 0, inclusive="neither")]
        built = asymmetric[asymmetric.index.isin(brownfield_network.links.index)]
        if built.empty:
            pytest.skip("No asymmetric gas pipeline corridors in this run.")
        return built

    def test_forward_legs_keep_the_full_capacity(
        self, brownfield_network, asymmetric_corridors
    ):
        """Forward legs keep their full capacity (F-GG-08-REQ-01)."""
        built = brownfield_network.links.loc[asymmetric_corridors.index, "p_nom"]

        pd.testing.assert_series_equal(
            built,
            asymmetric_corridors["p_nom"],
            check_names=False,
            check_dtype=False,
            check_index_type=False,
        )

    def test_reverse_legs_carry_the_reverse_capacity(
        self, brownfield_network, asymmetric_corridors
    ):
        """Reverse legs carry the reverse capacity (F-GG-08-REQ-01)."""
        expected = -asymmetric_corridors["p_min_pu"] * asymmetric_corridors["p_nom"]
        reverse_legs = asymmetric_corridors.index + "-reversed"

        missing = set(reverse_legs) - set(brownfield_network.links.index)
        assert not missing, f"Asymmetric corridors without a reverse leg: {missing}"

        built = brownfield_network.links.loc[reverse_legs, "p_nom"]
        assert built.to_numpy() == pytest.approx(expected.to_numpy())

    def test_reverse_legs_are_smaller_than_forward_legs(
        self, brownfield_network, asymmetric_corridors
    ):
        """Reverse legs are smaller than forward legs (F-GG-08-REQ-01)."""
        forward = brownfield_network.links.loc[asymmetric_corridors.index, "p_nom"]
        reverse = brownfield_network.links.loc[
            asymmetric_corridors.index + "-reversed", "p_nom"
        ]

        assert (reverse.to_numpy() < forward.to_numpy()).all()

    def test_reverse_legs_are_fixed(self, brownfield_network, asymmetric_corridors):
        """Reverse legs are fixed (F-GG-08-REQ-01)."""
        reverse_legs = asymmetric_corridors.index + "-reversed"

        assert not brownfield_network.links.loc[reverse_legs, "p_nom_extendable"].any()

    def test_corridor_is_billed_once(self, brownfield_network, asymmetric_corridors):
        """
        Reverse legs have no capital cost, so a corridor is billed once.

        Verifies F-GG-08-REQ-01.
        """
        reverse_legs = asymmetric_corridors.index + "-reversed"
        costs = brownfield_network.links.loc[reverse_legs, "capital_cost"]

        # noisy_costs adds a small length-proportional perturbation at solve time,
        # and the reverse legs carry length 0, so their cost stays exactly zero
        assert (costs == 0).all()

    @pytest.fixture(scope="class")
    def one_way_corridors(self, brownfield_network, run_resource) -> pd.DataFrame:
        """Built Austrian one-way corridors."""
        merged = run_resource(
            brownfield_network, "gas_network_clustered.csv", index_col=0
        )
        austrian = merged["bus0"].str.startswith("AT") | merged["bus1"].str.startswith(
            "AT"
        )
        one_way = merged[austrian & (merged["p_min_pu"] == 0)]
        built = one_way[one_way.index.isin(brownfield_network.links.index)]
        if built.empty:
            pytest.skip("No one-way Austrian gas pipeline corridors in this run.")
        return built

    def test_one_way_reverse_legs_carry_no_capacity(
        self, nc, brownfield_network, one_way_corridors
    ):
        """One-way reverse legs have zero capacity (F-GG-08-REQ-01)."""
        require_config(nc, "mods", "modify_brownfield_gas_network_AT", enable=False)
        reverse_legs = one_way_corridors.index + "-reversed"

        missing = set(reverse_legs) - set(brownfield_network.links.index)
        assert not missing, f"One-way corridors without a reverse leg: {missing}"

        built = brownfield_network.links.loc[reverse_legs, "p_nom"]
        assert built.to_numpy() == pytest.approx(0.0)
        assert not np.signbit(built.to_numpy()).any(), "Reverse legs hold -0.0"

    def test_one_way_corridors_carry_no_reverse_flow(
        self, nc, brownfield_network, one_way_corridors
    ):
        """One-way corridors carry no reverse flow (F-GG-08-REQ-01)."""
        require_config(nc, "mods", "modify_brownfield_gas_network_AT", enable=False)
        reverse_legs = one_way_corridors.index + "-reversed"
        flow = brownfield_network.links_t.p0[reverse_legs]

        assert flow.to_numpy() == pytest.approx(0.0, abs=1e-3)


class TestGasPipelineDirectionsAfterExpansionThreshold:
    """Gas pipeline legs after the expansion threshold year."""

    @pytest.fixture(scope="class")
    def expansion_network(self, nc) -> pypsa.Network:
        """First solved horizon after the threshold year."""
        gas_network = require_config(nc, "mods", "modify_brownfield_gas_network_AT")
        threshold = int(gas_network["threshold_year"])
        horizons = sorted(y for y in nc.networks.index if int(y) > threshold)
        if not horizons:
            pytest.skip(f"No planning horizon past the threshold year {threshold}.")
        return nc.networks[horizons[0]]

    @pytest.fixture(scope="class")
    def gas_pipeline_legs(self, expansion_network) -> tuple[pd.Index, pd.Index]:
        """Forward and matching reverse legs of the gas pipelines."""
        links = expansion_network.links
        gas_pipes = links[links["carrier"] == "gas pipeline"]
        is_reversed = gas_pipes["reversed"].fillna(False).astype(bool)

        forward = gas_pipes.index[~is_reversed]
        reverse = forward + "-reversed"
        paired = reverse.isin(gas_pipes.index[is_reversed])
        return forward[paired], reverse[paired]

    def test_both_legs_are_extendable(self, expansion_network, gas_pipeline_legs):
        """Both legs are extendable (F-GG-08-REQ-01)."""
        forward, reverse = gas_pipeline_legs
        extendable = expansion_network.links.loc[
            forward.append(reverse), "p_nom_extendable"
        ]

        assert extendable.all(), (
            f"Fixed gas pipeline legs past the expansion threshold: "
            f"{list(extendable[~extendable].index)}"
        )

    def test_flow_directions_are_synchronised(
        self, expansion_network, gas_pipeline_legs
    ):
        """Both legs are built with equal capacity (F-GG-08-REQ-01)."""
        forward, reverse = gas_pipeline_legs
        built_forward = expansion_network.links.loc[forward, "p_nom_opt"]
        built_reverse = expansion_network.links.loc[reverse, "p_nom_opt"]

        assert built_reverse.to_numpy() == pytest.approx(built_forward.to_numpy())


class TestH2RetrofitAgainstTheFixedGasGrid:
    """Endogenous H2 retrofitting against the fixed AGGM gas grid in the solved networks."""

    @pytest.fixture(scope="class")
    def ratio(self, nc) -> float:
        """H2 capacity per retrofitted CH4 capacity."""
        sector = require_config(nc, "sector", H2_retrofit=False)
        return float(sector["H2_retrofit_capacity_per_CH4"])

    @pytest.fixture(scope="class")
    def horizons(self, nc) -> dict[str, list[str]]:
        """Solved horizons before the retrofit start, in the retrofit window and with carry-over."""
        gas_network = require_config(
            nc, "mods", "modify_brownfield_gas_network_AT", enable=False
        )
        threshold = int(gas_network["threshold_year"])
        starts = {
            year: retrofit_start_year(network_config(n))
            for year, n in nc.networks.items()
        }
        assert len(set(starts.values())) == 1, (
            f"Retrofit start year differs across networks: {starts}"
        )
        start = next(iter(starts.values()))

        years = sorted(nc.networks.keys(), key=int)
        carried = [
            year
            for year in years
            if not self.retrofits(nc.networks[year], before=int(year)).empty
        ]
        return {
            "base": [y for y in years if int(y) < start],
            "retrofit": [y for y in years if start <= int(y) <= threshold],
            "carried": carried,
        }

    @staticmethod
    def retrofits(n: pypsa.Network, before: int | None = None) -> pd.DataFrame:
        """Retrofitted H2 pipeline links, optionally only those built before a year."""
        links = n.links[n.links["carrier"] == "H2 pipeline retrofitted"]
        if before is not None:
            links = links[links["build_year"] < before]
        return links

    @staticmethod
    def austrian_targets(n: pypsa.Network, run_resource) -> pd.Series:
        """AGGM target capacity per built Austrian gas pipeline corridor."""
        merged = run_resource(n, "gas_network_clustered.csv", index_col=0)
        austrian = merged["bus0"].str.startswith("AT") | merged["bus1"].str.startswith(
            "AT"
        )
        target = merged.loc[austrian, "p_nom"]
        return target[target.index.isin(n.links.index)]

    @staticmethod
    def retrofit_capacity(
        n: pypsa.Network, corridors: pd.Index, attribute: str, before: int | None = None
    ) -> pd.Series:
        """Sum of a retrofit attribute per gas pipeline leg, for the given corridor legs."""
        links = TestH2RetrofitAgainstTheFixedGasGrid.retrofits(n, before)
        legs = links.index.str.replace(r"-\d{4}$", "", regex=True).str.replace(
            "H2 pipeline retrofitted", "gas pipeline", regex=False
        )
        per_leg = links[attribute].groupby(legs.to_numpy()).sum()
        return per_leg.reindex(corridors).fillna(0.0)

    def test_no_retrofit_candidates_before_the_retrofit_start(self, nc, horizons):
        """
        Before the retrofit start year no retrofitted H2 pipelines exist.

        Verifies F-GG-08-REQ-02.
        """
        if not horizons["base"]:
            pytest.skip("No planning horizon before the retrofit start year.")

        for year in horizons["base"]:
            assert self.retrofits(nc.networks[year]).empty, (
                f"Retrofitted H2 pipelines in {year}, before the retrofit start year."
            )

    def test_gas_pipelines_are_fixed_before_the_retrofit_start(self, nc, horizons):
        """
        Before the retrofit start year every gas pipeline leg is fixed.

        Verifies F-GG-02-REQ-01.
        """
        if not horizons["base"]:
            pytest.skip("No planning horizon before the retrofit start year.")

        for year in horizons["base"]:
            links = nc.networks[year].links
            gas_pipes = links[
                links["carrier"].isin(["gas pipeline", "gas pipeline new"])
            ]
            extendable = gas_pipes.index[gas_pipes["p_nom_extendable"]]
            assert extendable.empty, (
                f"Extendable gas pipelines in {year}: {list(extendable)}"
            )

    def test_no_new_gas_pipelines_in_the_retrofit_years(self, nc, horizons):
        """Up to the threshold year no new gas pipeline is built (F-GG-02-REQ-01)."""
        if not horizons["retrofit"]:
            pytest.skip("No planning horizon in the retrofit window.")

        for year in horizons["retrofit"]:
            links = nc.networks[year].links
            new = links[links["carrier"] == "gas pipeline new"]
            assert not new["p_nom_extendable"].any(), (
                f"Extendable new gas pipelines in {year}"
            )
            assert new["p_nom_opt"].to_numpy() == pytest.approx(0.0), (
                f"New gas pipelines built in {year}"
            )

    def test_reverse_legs_follow_the_forward_legs_in_the_retrofit_years(
        self, nc, horizons, run_resource
    ):
        """
        In the retrofit window both gas pipeline legs are extendable and synced.

        Verifies F-GG-08-REQ-02.
        """
        if not horizons["retrofit"]:
            pytest.skip("No planning horizon in the retrofit window.")

        for year in horizons["retrofit"]:
            n = nc.networks[year]
            forward = self.austrian_targets(n, run_resource).index
            reverse = forward + "-reversed"
            missing = reverse.difference(n.links.index)
            assert missing.empty, (
                f"Corridors without a reverse leg in {year}: {list(missing)}"
            )

            legs = n.links.loc[forward.append(reverse)]
            assert legs["p_nom_extendable"].all(), f"Fixed gas pipeline legs in {year}"
            assert n.links.loc[reverse, "p_nom_opt"].to_numpy() == pytest.approx(
                n.links.loc[forward, "p_nom_opt"].to_numpy(), rel=1e-4, abs=1.0
            ), f"Reverse legs not synced to the forward legs in {year}"

    def test_gas_and_retrofitted_capacity_sum_to_the_target(
        self, nc, horizons, ratio, run_resource
    ):
        """
        Per Austrian corridor, gas capacity plus retrofitted H2 over the ratio is the target.

        Verifies F-GG-08-REQ-02.
        """
        if not horizons["retrofit"]:
            pytest.skip("No planning horizon in the retrofit window.")

        for year in horizons["retrofit"]:
            n = nc.networks[year]
            target = self.austrian_targets(n, run_resource)
            gas = n.links.loc[target.index, "p_nom_opt"]
            retrofitted = self.retrofit_capacity(n, target.index, "p_nom_opt")
            total = gas + retrofitted / ratio

            assert total.to_numpy() == pytest.approx(
                target.to_numpy(), rel=1e-4, abs=1.0
            ), f"Gas plus retrofitted capacity misses the target in {year}"

    def test_gas_capacity_is_lowered_by_carried_over_retrofits(
        self, nc, horizons, ratio, run_resource
    ):
        """
        With carried-over retrofits both gas legs start at the target minus the carry-over.

        Verifies F-GG-08-REQ-02.
        """
        if not horizons["carried"]:
            pytest.skip("No planning horizon with carried-over retrofits.")

        for year in horizons["carried"]:
            n = nc.networks[year]
            target = self.austrian_targets(n, run_resource)
            forward = target.index
            legs = forward.append(forward + "-reversed")
            carried = self.retrofit_capacity(n, legs, "p_nom", before=int(year))
            expected = (
                pd.Series(target.to_numpy(), index=forward)
                .reindex(legs)
                .fillna(pd.Series(target.to_numpy(), index=forward + "-reversed"))
                - carried / ratio
            ).clip(lower=0)

            assert n.links.loc[legs, "p_nom"].to_numpy() == pytest.approx(
                expected.to_numpy(), rel=1e-6, abs=1e-3
            ), f"Carried-over retrofits not deducted from the gas grid in {year}"


@pytest.mark.parametrize(
    ("clustering", "bus0", "bus1"),
    [
        ("AT10DE5", "AT34", "DEJ"),
        ("AT10DE16", "AT34", "DE2"),
        ("AT35DE5", "AT342", "DEJ"),
        ("AT35DE16", "AT342", "DE2"),
    ],
)
def test_aggm_corridors_reach_the_regions_of_every_clustering(
    tmp_path, clustering, bus0, bus1
):
    """
    One AGGM file with NUTS3 and NUTS1 codes serves the four clusterings.

    Verifies F-SP-07-REQ-01.
    """
    file = tmp_path / "gas.csv"
    corridor_frame([("DE2", "AT342", 1269.0, None, 0)]).to_csv(file, index=False)
    out = corridors_of_clustering(read_aggm_gas_network(file), clustering)
    assert {out["bus0"].item(), out["bus1"].item()} == {bus0, bus1}
    assert out.index.item() == f"gas pipeline {bus1} -> {bus0}"
