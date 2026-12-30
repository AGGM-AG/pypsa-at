# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Unit tests for mods/network/pemmdb.py — PEMMDB band aggregation and KLIEN regional mapping."""

import re

import geopandas as gpd
import pandas as pd
import pypsa
import pytest
from build_klien_nuts3_potentials_at import (
    map_to_nuts3_weighted,
    process_potential_file,
)
from shapely.geometry import box

from mods.constraints.corridor_register import validate_register
from mods.constraints.corridors import prepare_corridors
from mods.network.pemmdb import (
    aggregate_by_cluster_and_country,
    register_extendable_nuclear,
)
from mods.utils import read_tyndp_zones, resolve_tyndp_locations
from test.conftest import TYNDP_ZONES_CSV

# ---------------------------------------------------------------------------
# PEMMDB band aggregation
# ---------------------------------------------------------------------------


TYNDP_LOCATIONS = resolve_tyndp_locations(
    {"DK": 1, "ES": 1, "FR": 1, "GB": 1, "IT": 1},
    read_tyndp_zones(TYNDP_ZONES_CSV),
)


def _make_bands(rows: list[dict]) -> pd.DataFrame:
    return pd.DataFrame(
        rows, columns=["bus", "pypsa_eur_carrier", "p_nom_min", "p_nom_max"]
    )


def test_basic_aggregation():
    df = _make_bands(
        [
            {
                "bus": "BE00",
                "pypsa_eur_carrier": "onwind",
                "p_nom_min": 10.0,
                "p_nom_max": 50.0,
            },
        ]
    )
    result = aggregate_by_cluster_and_country(df, TYNDP_LOCATIONS)
    assert ("BE", "onwind") in result.index
    assert result.loc[("BE", "onwind"), "p_nom_min"] == 10.0
    assert result.loc[("BE", "onwind"), "p_nom_max"] == 50.0


def test_multiple_tyndp_buses_sum_to_location():
    # NO has three TYNDP nodes: NOS1, NOM1, NON1 → all map to "NO"
    df = _make_bands(
        [
            {
                "bus": "NOS1",
                "pypsa_eur_carrier": "onwind",
                "p_nom_min": 100.0,
                "p_nom_max": 200.0,
            },
            {
                "bus": "NOM1",
                "pypsa_eur_carrier": "onwind",
                "p_nom_min": 50.0,
                "p_nom_max": 100.0,
            },
            {
                "bus": "NON1",
                "pypsa_eur_carrier": "onwind",
                "p_nom_min": 30.0,
                "p_nom_max": 60.0,
            },
        ]
    )
    result = aggregate_by_cluster_and_country(df, TYNDP_LOCATIONS)
    assert result.loc[("NO", "onwind"), "p_nom_min"] == 180.0
    assert result.loc[("NO", "onwind"), "p_nom_max"] == 360.0


def test_sub_national_locations_kept_separate():
    # DK has DKW1 → DK0 and DKE1 → DK1; the locations stay separate — no
    # country-level ("DK") roll-up is produced.
    df = _make_bands(
        [
            {
                "bus": "DKW1",
                "pypsa_eur_carrier": "onwind",
                "p_nom_min": 40.0,
                "p_nom_max": 80.0,
            },
            {
                "bus": "DKE1",
                "pypsa_eur_carrier": "onwind",
                "p_nom_min": 20.0,
                "p_nom_max": 40.0,
            },
        ]
    )
    result = aggregate_by_cluster_and_country(df, TYNDP_LOCATIONS)
    assert ("DK0", "onwind") in result.index
    assert ("DK1", "onwind") in result.index
    assert ("DK", "onwind") not in result.index
    assert result.loc[("DK0", "onwind"), "p_nom_min"] == 40.0
    assert result.loc[("DK1", "onwind"), "p_nom_min"] == 20.0


def test_skip_countries_filters_locations():
    df = _make_bands(
        [
            {
                "bus": "BE00",
                "pypsa_eur_carrier": "onwind",
                "p_nom_min": 10.0,
                "p_nom_max": 50.0,
            },
            {
                "bus": "FR00",
                "pypsa_eur_carrier": "onwind",
                "p_nom_min": 20.0,
                "p_nom_max": 80.0,
            },
        ]
    )
    result = aggregate_by_cluster_and_country(
        df, TYNDP_LOCATIONS, skip_countries=["FR"]
    )
    assert ("BE", "onwind") in result.index
    assert ("FR", "onwind") not in result.index


def test_unmapped_bus_raises():
    df = _make_bands(
        [
            {
                "bus": "XX99",
                "pypsa_eur_carrier": "onwind",
                "p_nom_min": 0.0,
                "p_nom_max": 0.0,
            },
        ]
    )
    with pytest.raises(ValueError, match="TYNDP bus codes not in"):
        aggregate_by_cluster_and_country(df, TYNDP_LOCATIONS)


def test_multiple_carriers():
    df = _make_bands(
        [
            {
                "bus": "PL00",
                "pypsa_eur_carrier": "onwind",
                "p_nom_min": 10.0,
                "p_nom_max": 50.0,
            },
            {
                "bus": "PL00",
                "pypsa_eur_carrier": "solar rooftop",
                "p_nom_min": 5.0,
                "p_nom_max": 20.0,
            },
        ]
    )
    result = aggregate_by_cluster_and_country(df, TYNDP_LOCATIONS)
    assert ("PL", "onwind") in result.index
    assert ("PL", "solar rooftop") in result.index


def test_result_index_names():
    df = _make_bands(
        [
            {
                "bus": "CH00",
                "pypsa_eur_carrier": "onwind",
                "p_nom_min": 1.0,
                "p_nom_max": 5.0,
            },
        ]
    )
    result = aggregate_by_cluster_and_country(df, TYNDP_LOCATIONS)
    assert result.index.names == ["location", "pypsa_eur_carrier"]


# ---------------------------------------------------------------------------
# register_extendable_nuclear — conventional nuclear path
# ---------------------------------------------------------------------------

_NUCLEAR_EFF = 0.326
_NUCLEAR_CC = 245733.65  # vintage capital_cost; left untouched on the vintages

# Processed costs CSV slice consumed by register_extendable_nuclear. The new
# extendable Link draws its cost attributes from here, not from the vintage.
_COSTS = pd.DataFrame(
    {
        "efficiency": [_NUCLEAR_EFF, float("nan")],
        "capital_cost": [_NUCLEAR_CC, float("nan")],
        "VOM": [0.0, float("nan")],
        "lifetime": [60.0, float("nan")],
        "CO2 intensity": [0.0, 0.0],
    },
    index=["nuclear", "uranium"],
)


def _nuclear_network(vintages: dict[str, list[float]]) -> pypsa.Network:
    """
    Network with non-extendable nuclear vintage Links per location.

    *vintages* maps a location code to a list of vintage ``p_nom`` values
    (MW_th, bus0/uranium reference). All vintages share ``bus0="EU uranium"``,
    ``bus2="co2 atmosphere"`` and ``efficiency=0.326``, mirroring the real model.
    """
    n = pypsa.Network()
    n.add("Carrier", ["AC", "uranium", "co2", "nuclear"])
    n.add("Bus", "EU uranium", carrier="uranium", location="EU")
    n.add("Bus", "co2 atmosphere", carrier="co2", location="EU")
    for loc, caps in vintages.items():
        n.add("Bus", loc, carrier="AC", location=loc)
        for i, p_nom in enumerate(caps):
            n.add(
                "Link",
                f"{loc} nuclear-{1980 + i}",
                bus0="EU uranium",
                bus1=loc,
                bus2="co2 atmosphere",
                carrier="nuclear",
                efficiency=_NUCLEAR_EFF,
                efficiency2=0.0,
                capital_cost=_NUCLEAR_CC,
                p_nom=p_nom,
                p_nom_extendable=False,
                build_year=1980 + i,
                lifetime=60,
            )
    return n


def _nuclear_traj(p_nom_min: float, p_nom_max: float, loc: str = "CZ") -> pd.DataFrame:
    return pd.DataFrame(
        {"p_nom_min": [p_nom_min], "p_nom_max": [p_nom_max]},
        index=pd.MultiIndex.from_tuples(
            [(loc, "nuclear")], names=["location", "pypsa_eur_carrier"]
        ),
    )


def _extendable_nuclear(n: pypsa.Network) -> pd.DataFrame:
    return n.links.query("carrier == 'nuclear' & p_nom_extendable")


# --- register_extendable_nuclear (component creation) -----------------------


def test_registers_single_extendable_link_per_location():
    """One extendable nuclear Link is created; vintages stay non-extendable."""
    n = _nuclear_network({"CZ": [1000.0]})
    traj = _nuclear_traj(3500.0, 9000.0)

    register_extendable_nuclear(n, traj, 2030, _COSTS)

    assert len(_extendable_nuclear(n)) == 1
    assert not n.links.at["CZ nuclear-1980", "p_nom_extendable"]


def test_registered_link_copies_buses_and_takes_costs_from_csv():
    """The new Link inherits carrier/buses from the vintage; costs come from the CSV."""
    n = _nuclear_network({"CZ": [1000.0]})
    traj = _nuclear_traj(3500.0, 9000.0)

    register_extendable_nuclear(n, traj, 2030, _COSTS)

    link = _extendable_nuclear(n).iloc[0]
    assert link["carrier"] == "nuclear"
    assert link["bus0"] == "EU uranium"
    assert link["bus1"] == "CZ"
    assert link["bus2"] == "co2 atmosphere"
    # cost attributes are taken from the costs CSV, not copied from the vintage
    assert link["efficiency"] == pytest.approx(_NUCLEAR_EFF)
    assert link["capital_cost"] == pytest.approx(_NUCLEAR_EFF * _NUCLEAR_CC)


def test_existing_zero_pnom_link_on_target_name_raises():
    """
    A pre-existing pyear-named nuclear Link with zero p_nom is an unexpected state.

    register_extendable_nuclear would otherwise create a duplicate, so it fails fast.
    """
    n = _nuclear_network({"CZ": [1000.0]})
    # an empty (p_nom == 0) Link already occupies the name the new extendable Link
    # would take for pyear 2030
    n.add(
        "Link",
        "CZ nuclear-2030",
        bus0="EU uranium",
        bus1="CZ",
        bus2="co2 atmosphere",
        carrier="nuclear",
        p_nom=0.0,
    )
    traj = _nuclear_traj(3500.0, 9000.0)

    with pytest.raises(ValueError, match="Unexpected empty vintage"):
        register_extendable_nuclear(n, traj, 2030, _COSTS)


def test_existing_brownfield_link_on_target_name_is_left_untouched():
    """A pyear-named vintage with p_nom > 0 is brownfield: no duplicate is added."""
    n = _nuclear_network({"CZ": [1000.0]})
    # rename the vintage so it occupies the name the new extendable Link would take
    n.links = n.links.rename(index={"CZ nuclear-1980": "CZ nuclear-2030"})
    traj = _nuclear_traj(3500.0, 9000.0)

    register_extendable_nuclear(n, traj, 2030, _COSTS)

    # the brownfield vintage stays the only nuclear Link; none added
    assert _extendable_nuclear(n).empty
    assert (n.links.carrier == "nuclear").sum() == 1


# --- the corridor register bounds every vintage at the AC port ----------------


def _nuclear_row(location: str, value: float) -> pd.DataFrame:
    row = {
        "location": location,
        "component": "Link",
        "carrier": "nuclear",
        "bus_carrier": "AC",
        "accessor": "capacity",
        "basis": "total",
        "scope": "horizon",
        "sense": "max",
        "origin": "pemmdb",
        "2025": value,
        "2040": value,
    }
    return validate_register(pd.DataFrame([row]), [2025, 2040])


def test_nuclear_row_counts_every_vintage_in_electrical_units():
    """The FR/FI case: all vintages and the registered Link count at the AC port."""
    caps = [9570.55, 9576.69, 5061.35]
    n = _nuclear_network({"FR": caps})
    register_extendable_nuclear(n, _nuclear_traj(0.0, 30000.0, loc="FR"), 2040, _COSTS)

    report = prepare_corridors(n, _nuclear_row("FR", 30000.0), 2040, 2025, 0.1)

    assert report.loc[0, "existing"] == pytest.approx(sum(caps) * _NUCLEAR_EFF)
    assert report.loc[0, "extendable"] == 1
    assert report.loc[0, "method"] == "constraint"


def test_nuclear_corridor_below_the_fleet_keeps_the_fleet():
    n = _nuclear_network({"CZ": [12000.0]})  # 3912 MW_el
    register_extendable_nuclear(n, _nuclear_traj(0.0, 3000.0), 2040, _COSTS)

    report = prepare_corridors(n, _nuclear_row("CZ", 3000.0), 2040, 2025, 0.1)

    assert report.loc[0, "bound"] == pytest.approx(12000.0 * _NUCLEAR_EFF)
    assert report.loc[0, "raised_by"] == "fleet_above_corridor"


# ---------------------------------------------------------------------------
# KLIEN regional potential mapping (scripts/pypsa-at/build_klien_nuts3_potentials_at.py)
# ---------------------------------------------------------------------------


def _make_nuts3_shapes(level2, level3, geometries, crs="EPSG:4326"):
    """Build a minimal NUTS3 shapes GeoDataFrame for test fixtures."""
    return gpd.GeoDataFrame(
        {"level2": level2, "level3": level3, "geometry": geometries},
        crs=crs,
    )


def test_map_to_nuts3_weighted_basic():
    """Municipalities fully inside known NUTS3 polygons receive correct nuts3 labels."""
    nuts3_shapes = _make_nuts3_shapes(
        level2=["AT11", "AT12"],
        level3=["AT111", "AT121"],
        geometries=[box(0, 0, 1, 1), box(1, 0, 2, 1)],
    )
    muni_gdf = gpd.GeoDataFrame(
        {
            "C_energy": [100.0, 200.0],
            "geometry": [box(0.1, 0.1, 0.9, 0.9), box(1.1, 0.1, 1.9, 0.9)],
        },
        crs="EPSG:4326",
    )

    result = map_to_nuts3_weighted(muni_gdf, nuts3_shapes)

    # After weighting and grouping, each municipality should map to its NUTS3 region.
    nuts3_agg = result.groupby("nuts3")["C_energy"].sum()

    assert set(nuts3_agg.index) == {"AT111", "AT121"}


@pytest.mark.parametrize(
    "geometry",
    [box(10, 10, 11, 11), box(0.5, 0.5, 10, 10)],
    ids=["zero_overlap", "partial_overlap_below_threshold"],
)
def test_map_to_nuts3_weighted_raises_value_error_for_insufficient_coverage(geometry):
    """map_to_nuts3_weighted raises ValueError when a municipality has insufficient overlap with any NUTS3 shape."""
    nuts3_shapes = _make_nuts3_shapes(
        level2=["AT11"], level3=["AT111"], geometries=[box(0, 0, 1, 1)]
    )
    muni_gdf = gpd.GeoDataFrame(
        {"C_energy": [75.0], "geometry": [geometry]}, crs="EPSG:4326"
    )
    # No match= because the error message differs between cases (missing overlap vs threshold).
    with pytest.raises(ValueError):
        map_to_nuts3_weighted(muni_gdf, nuts3_shapes)


def test_map_to_nuts3_weighted_single_region():
    """A polygon fully inside one NUTS3 region receives a weight of 1.0 (capacity unchanged)."""
    nuts3_shapes = _make_nuts3_shapes(
        level2=["AT11", "AT12"],
        level3=["AT111", "AT121"],
        geometries=[box(0, 0, 2, 2), box(2, 0, 4, 2)],
    )
    muni_gdf = gpd.GeoDataFrame(
        {
            "C_energy": [300.0],
            "geometry": [box(0.5, 0.5, 1.5, 1.5)],
        },
        crs="EPSG:4326",
    )

    result = map_to_nuts3_weighted(muni_gdf, nuts3_shapes)
    nuts3_agg = result.groupby("nuts3")["C_energy"].sum()

    assert nuts3_agg["AT111"] == pytest.approx(300.0, rel=0.01)
    assert "AT121" not in nuts3_agg or nuts3_agg.get("AT121", 0.0) == pytest.approx(
        0.0, abs=1e-6
    )


def test_map_to_nuts3_weighted_equal_split():
    """A polygon straddling two NUTS3 regions 50/50 splits capacity exactly in half."""
    nuts3_shapes = _make_nuts3_shapes(
        level2=["AT11", "AT12"],
        level3=["AT111", "AT121"],
        geometries=[box(0, 0, 1, 2), box(1, 0, 2, 2)],
    )
    muni_gdf = gpd.GeoDataFrame(
        {
            "C_energy": [200.0],
            "geometry": [box(0, 0, 2, 2)],
        },
        crs="EPSG:4326",
    )

    result = map_to_nuts3_weighted(muni_gdf, nuts3_shapes)
    nuts3_agg = result.groupby("nuts3")["C_energy"].sum()

    assert nuts3_agg["AT111"] == pytest.approx(100.0, rel=0.01)
    assert nuts3_agg["AT121"] == pytest.approx(100.0, rel=0.01)


def test_map_to_nuts3_weighted_unequal_split():
    """A polygon covering 1/1.3 of AT111 and 0.3/1.3 of AT121 splits proportionally."""
    nuts3_shapes = _make_nuts3_shapes(
        level2=["AT11", "AT12"],
        level3=["AT111", "AT121"],
        geometries=[box(0, 0, 1, 2), box(1, 0, 2, 2)],
    )
    muni_gdf = gpd.GeoDataFrame(
        {
            "C_energy": [100.0],
            "geometry": [box(0, 0, 1.3, 2)],
        },
        crs="EPSG:4326",
    )

    result = map_to_nuts3_weighted(muni_gdf, nuts3_shapes)
    nuts3_agg = result.groupby("nuts3")["C_energy"].sum()

    assert nuts3_agg["AT111"] == pytest.approx(100 * 1.0 / 1.3, rel=0.02)
    assert nuts3_agg["AT121"] == pytest.approx(100 * 0.3 / 1.3, rel=0.02)


def test_map_to_nuts3_weighted_almost_entirely_inside_does_not_raise():
    """A municipality whose overlapping area covers ≥ the minimum weight threshold must not raise — polygon just inside a single NUTS3 shape."""
    nuts3_shapes = _make_nuts3_shapes(
        level2=["AT11"],
        level3=["AT111"],
        geometries=[box(0, 0, 1, 1)],
    )
    muni_gdf = gpd.GeoDataFrame(
        {
            "C_energy": [42.0],
            "geometry": [box(0.01, 0.01, 0.99, 0.99)],
        },
        crs="EPSG:4326",
    )

    # Should not raise; polygon is strictly inside the single NUTS3 shape.
    result = map_to_nuts3_weighted(muni_gdf, nuts3_shapes)
    nuts3_agg = result.groupby("nuts3")["C_energy"].sum()
    assert nuts3_agg["AT111"] == pytest.approx(42.0, rel=0.01)


def test_process_potential_file_aggregates_multiple_municipalities_into_nuts3(
    tmp_path,
):
    """process_potential_file sums multiple municipalities within the same NUTS3 region."""
    nuts3_shapes = _make_nuts3_shapes(
        level2=["AT11", "AT12"],
        level3=["AT111", "AT121"],
        geometries=[box(0, 0, 1, 1), box(1, 0, 2, 1)],
    )
    muni_gdf = gpd.GeoDataFrame(
        {
            "C_energy": [100.0, 200.0, 300.0],
            "geometry": [
                box(0.1, 0.1, 0.9, 0.9),
                box(1.1, 0.1, 1.4, 0.9),
                box(1.5, 0.1, 1.9, 0.9),
            ],
        },
        crs="EPSG:4326",
    )
    potential_path = tmp_path / "muni.parquet"
    muni_gdf.to_parquet(potential_path)

    nuts3_df = process_potential_file(str(potential_path), nuts3_shapes)

    assert nuts3_df.index.name == "nuts3"
    assert nuts3_df.loc["AT111", "C_energy"] == pytest.approx(100.0, rel=0.01)
    assert nuts3_df.loc["AT121", "C_energy"] == pytest.approx(500.0, rel=0.01)


def test_map_to_nuts3_weighted_non_at_fragment_redirected():
    """
    Non-AT overlay fragments are redirected to the nearest AT NUTS3 region — full input capacity is conserved.

    A municipality straddling an AT/non-AT boundary (50 % in each) must have its
    non-AT fragment reassigned to the nearest AT region so that:
    - No non-AT code appears in the result.
    - The full input capacity is conserved in AT111.
    """
    nuts3_shapes = _make_nuts3_shapes(
        level2=["AT11", "DE12"],
        level3=["AT111", "DE123"],
        geometries=[box(0, 0, 2, 2), box(2, 0, 4, 2)],
    )
    # Polygon spans x=[1,3], crossing the AT/DE boundary at x=2; 50 % in each region.
    muni_gdf = gpd.GeoDataFrame(
        {
            "C_energy": [200.0],
            "geometry": [box(1, 0, 3, 2)],
        },
        crs="EPSG:4326",
    )

    result = map_to_nuts3_weighted(muni_gdf, nuts3_shapes)
    nuts3_agg = result.groupby("nuts3")["C_energy"].sum()

    # The non-AT fragment must have been redirected; DE123 must not appear.
    assert "DE123" not in nuts3_agg.index
    # All capacity (both the native AT fragment and the redirected DE fragment) ends up in AT111.
    assert nuts3_agg["AT111"] == pytest.approx(200.0, rel=0.01)


def test_map_to_nuts3_weighted_non_at_fragment_redirected_to_nearest():
    """
    A non-AT fragment is redirected to the geometrically nearest AT NUTS3 region using nearest-neighbour selection.

    Two AT regions exist at different distances from the non-AT fragment centroid.
    The redirect must choose AT121 (adjacent, boundary at x=2) over AT111 (farther,
    boundary at x=1) — confirming nearest-neighbour logic, not arbitrary assignment.
    """
    nuts3_shapes = _make_nuts3_shapes(
        level2=["AT11", "AT12", "DE12"],
        level3=["AT111", "AT121", "DE123"],
        geometries=[box(0, 0, 1, 2), box(1, 0, 2, 2), box(2, 0, 4, 2)],
    )
    # Polygon lies entirely inside DE123; weight sum ≈ 1.0 so the sanity check passes,
    # then the single fragment (level3="DE123") is redirected to the nearest AT region.
    # Fragment centroid x≈2.5; AT121 boundary at x=2 (distance ≈0.5) vs AT111 at x=1 (≈1.5).
    muni_gdf = gpd.GeoDataFrame(
        {
            "C_energy": [100.0],
            "geometry": [box(2, 0, 3, 2)],
        },
        crs="EPSG:4326",
    )

    result = map_to_nuts3_weighted(muni_gdf, nuts3_shapes)
    nuts3_agg = result.groupby("nuts3")["C_energy"].sum()

    assert "DE123" not in nuts3_agg.index
    assert "AT111" not in nuts3_agg.index
    assert nuts3_agg["AT121"] == pytest.approx(100.0, rel=0.01)


def test_process_potential_file_raises_when_no_c_prefix_columns(tmp_path):
    """process_potential_file raises ValueError naming the file path when no C_ columns exist."""
    nuts3_shapes = _make_nuts3_shapes(
        level2=["AT11", "AT12"],
        level3=["AT111", "AT121"],
        geometries=[box(0, 0, 1, 1), box(1, 0, 2, 1)],
    )
    muni_gdf = gpd.GeoDataFrame(
        {
            "name": ["Muni A", "Muni B"],
            "geometry": [box(0.1, 0.1, 0.9, 0.9), box(1.1, 0.1, 1.9, 0.9)],
        },
        crs="EPSG:4326",
    )
    potential_path = tmp_path / "no_c_cols.parquet"
    muni_gdf.to_parquet(potential_path)

    with pytest.raises(ValueError, match=re.escape(str(potential_path))):
        process_potential_file(str(potential_path), nuts3_shapes)


def test_map_to_nuts3_weighted_multiple_c_columns():
    """map_to_nuts3_weighted distributes all C_ columns independently by area weight."""
    nuts3_shapes = _make_nuts3_shapes(
        level2=["AT11", "AT12"],
        level3=["AT111", "AT121"],
        geometries=[box(0, 0, 1, 1), box(1, 0, 2, 1)],
    )
    muni_gdf = gpd.GeoDataFrame(
        {
            "C_2030_low_wocc": [100.0, 300.0],
            "C_2040_high_stcc": [200.0, 400.0],
            "geometry": [box(0.1, 0.1, 0.9, 0.9), box(1.1, 0.1, 1.9, 0.9)],
        },
        crs="EPSG:4326",
    )

    result = map_to_nuts3_weighted(muni_gdf, nuts3_shapes)

    nuts3_agg = result.groupby("nuts3")[["C_2030_low_wocc", "C_2040_high_stcc"]].sum()

    assert nuts3_agg.loc["AT111", "C_2030_low_wocc"] == pytest.approx(100.0, rel=0.01)
    assert nuts3_agg.loc["AT111", "C_2040_high_stcc"] == pytest.approx(200.0, rel=0.01)
    assert nuts3_agg.loc["AT121", "C_2030_low_wocc"] == pytest.approx(300.0, rel=0.01)
    assert nuts3_agg.loc["AT121", "C_2040_high_stcc"] == pytest.approx(400.0, rel=0.01)


def test_map_to_nuts3_weighted_error_names_offending_index():
    """ValueError message contains the offending original index when weight sum < threshold."""
    nuts3_shapes = _make_nuts3_shapes(
        level2=["AT11"],
        level3=["AT111"],
        geometries=[box(0, 0, 1, 1)],
    )
    # Polygon entirely outside the single NUTS3 shape → weight sum = 0.
    muni_gdf = gpd.GeoDataFrame(
        {
            "C_energy": [50.0],
            "geometry": [box(10, 10, 11, 11)],
        },
        crs="EPSG:4326",
    )

    with pytest.raises(ValueError, match=r"municipality index.*\[0\]"):
        map_to_nuts3_weighted(muni_gdf, nuts3_shapes)


# ---------------------------------------------------------------------------
# technical potentials below the PEMMDB upper corridor are raised to it
# ---------------------------------------------------------------------------


def test_potential_below_the_corridor_is_scaled_up():
    from mods.network.pemmdb import raise_potentials_to_corridors

    out = raise_potentials_to_corridors(
        pd.Series([10.0, 30.0], index=["a", "b"]), corridor=100.0, existing=20.0
    )
    assert out.sum() == pytest.approx(80.0)
    assert out["b"] / out["a"] == pytest.approx(3.0)


def test_potential_above_the_corridor_is_kept():
    from mods.network.pemmdb import raise_potentials_to_corridors

    potentials = pd.Series([60.0, 60.0], index=["a", "b"])
    out = raise_potentials_to_corridors(potentials, corridor=100.0, existing=0.0)
    pd.testing.assert_series_equal(out, potentials)


def test_zero_potentials_get_equal_shares():
    from mods.network.pemmdb import raise_potentials_to_corridors

    out = raise_potentials_to_corridors(
        pd.Series([0.0, 0.0], index=["a", "b"]), corridor=50.0
    )
    assert list(out) == [25.0, 25.0]


def _potential_network() -> pypsa.Network:
    n = pypsa.Network()
    n.add("Carrier", ["AC", "solar rooftop", "onwind"])
    for bus in ["NL0 0", "DE1 0"]:
        n.add("Bus", bus, carrier="AC", location=bus.split(" ")[0])
    n.add(
        "Generator",
        "NL0 0 solar rooftop-2025",
        bus="NL0 0",
        carrier="solar rooftop",
        p_nom=34000.0,
    )
    n.add(
        "Generator",
        "NL0 0 solar rooftop-2040",
        bus="NL0 0",
        carrier="solar rooftop",
        p_nom_extendable=True,
        p_nom_max=8.0,
    )
    n.add(
        "Generator",
        "DE1 0 onwind-2040",
        bus="DE1 0",
        carrier="onwind",
        p_nom_extendable=True,
        p_nom_max=5.0,
    )
    return n


def _potential_snakemake(tmp_path, enable=True):
    from types import SimpleNamespace

    rows = [
        {
            "location": loc,
            "component": "Generator",
            "carrier": carrier,
            "bus_carrier": "",
            "accessor": "capacity",
            "basis": "total",
            "scope": "horizon",
            "sense": "max",
            "2025": value,
            "2040": value,
        }
        for loc, carrier, value in [
            ("NL", "solar rooftop", 50000.0),
            ("DE", "onwind", 9000.0),
        ]
    ]
    path = tmp_path / "corridors.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    return SimpleNamespace(
        input=SimpleNamespace(corridors=str(path)),
        params=SimpleNamespace(
            mods={
                "tyndp": {"enable": True},
                "PEMMDB_corridors": {"enable": enable, "skip_countries": ["AT", "DE"]},
            }
        ),
        wildcards=SimpleNamespace(horizon="2040"),
    )


def test_apply_pemmdb_potentials_lifts_the_potential_to_the_corridor(tmp_path):
    from mods.network.pemmdb import apply_pemmdb_potentials
    from mods.network.potentials import deduct_existing_capacities

    n = _potential_network()
    apply_pemmdb_potentials(n, _potential_snakemake(tmp_path))

    # 50 GW corridor minus 34 GW existing leaves 16 GW to add; the value is
    # written as total potential, from which the existing capacity is deducted
    assert n.generators.at["NL0 0 solar rooftop-2040", "p_nom_max"] == pytest.approx(
        50000.0
    )
    before = n.generators.p_nom_max.copy()
    before["NL0 0 solar rooftop-2040"] = 8.0
    deduct_existing_capacities(n, before, 2040)
    assert n.generators.at["NL0 0 solar rooftop-2040", "p_nom_max"] == pytest.approx(
        16000.0
    )
    # Germany keeps its own potential
    assert n.generators.at["DE1 0 onwind-2040", "p_nom_max"] == 5.0


def test_apply_pemmdb_potentials_disabled_is_a_no_op(tmp_path):
    from mods.network.pemmdb import apply_pemmdb_potentials

    n = _potential_network()
    apply_pemmdb_potentials(n, _potential_snakemake(tmp_path, enable=False))
    assert n.generators.at["NL0 0 solar rooftop-2040", "p_nom_max"] == 8.0
