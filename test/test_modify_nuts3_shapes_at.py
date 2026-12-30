# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests of the rule ``modify_nuts3_shapes_at``: the script runs on mocked inputs."""

from types import SimpleNamespace

import geopandas as gpd
import pandas as pd
import pypsa
import pytest
from base_network import build_admin_shapes
from cluster_network import busmap_for_admin_regions
from modify_nuts3_shapes_at import main
from shapely.geometry import box

from test.reference_values import AT10, AT35, DE16, MACRO_REGIONS

# island and mainland nodes, and countries with one node
OTHER_REGIONS = {
    "DK031": "DK0",
    "DK011": "DK1",
    "DK021": "DK1",
    "FR101": "FR0",
    "FRM01": "FR1",
    "GBC11": "GB0",
    "GBN06": "GB1",
    "ITC11": "IT0",
    "ITG11": "IT1",
    "ITG25": "IT2",
    "CH011": "CH",
    "CH021": "CH",
    "ES300": "ES",
    "ES531": "ES",
}
NUTS3 = [*sorted(AT35), *(f"{code}11" for code in sorted(DE16)), *OTHER_REGIONS]
COUNTRIES = sorted({code[:2] for code in NUTS3})
SPLITS = {"DK": 1, "FR": 1, "GB": 1, "IT": 1}


@pytest.fixture
def nuts3_shapes(tmp_path):
    """NUTS3 shapes as ``build_nuts3_shapes_at`` writes them, one square each."""
    path = tmp_path / "nuts3_shapes-raw.geojson"
    gpd.GeoDataFrame(
        {
            "index": NUTS3,
            "country": [code[:2] for code in NUTS3],
            "level1": [code[:3] for code in NUTS3],
            "level2": [code[:4] for code in NUTS3],
            "level3": NUTS3,
        },
        geometry=[
            box(i % 10, 40 + i // 10, i % 10 + 1, 41 + i // 10)
            for i in range(len(NUTS3))
        ],
        crs="EPSG:4326",
    ).to_file(path)
    return path


@pytest.fixture
def make_snakemake(tmp_path, nuts3_shapes):
    """The Snakemake object of the rule for the levels of Austria and Germany."""

    def make(at: int, de: int, **params) -> SimpleNamespace:
        levels = {"level": 0, "countries": {}, "AT": at, "DE": de, **SPLITS}
        return SimpleNamespace(
            input=SimpleNamespace(nuts3_shapes=nuts3_shapes),
            output=SimpleNamespace(nuts3_shapes=tmp_path / "nuts3_shapes.geojson"),
            params=SimpleNamespace(
                **{
                    "clustering": "administrative",
                    "admin_levels": levels,
                    "full_network": True,
                    "removed_key": None,
                    **params,
                }
            ),
        )

    return make


def upstream_busmap(snakemake: SimpleNamespace, tmp_path) -> pd.Series:
    """Cluster one bus per NUTS3 region with the upstream functions."""
    shapes = snakemake.output.nuts3_shapes
    centroids = (
        gpd.read_file(shapes).set_index("index").geometry.map(lambda g: g.centroid)
    )
    n = pypsa.Network()
    n.add(
        "Bus",
        centroids.index,
        x=centroids.map(lambda point: point.x),
        y=centroids.map(lambda point: point.y),
        country=centroids.index.str[:2],
    )
    levels = snakemake.params.admin_levels
    admin_shapes = tmp_path / "admin_shapes.geojson"
    build_admin_shapes(
        n, shapes, "administrative", levels, COUNTRIES
    ).reset_index().to_file(admin_shapes)
    return busmap_for_admin_regions(n, admin_shapes, COUNTRIES, levels)


@pytest.mark.parametrize(
    ("at", "de", "austria", "germany"),
    [
        pytest.param(2, 3, AT10, set(MACRO_REGIONS), id="AT10DE5"),
        pytest.param(2, 1, AT10, DE16, id="AT10DE16"),
        pytest.param(3, 3, AT35, set(MACRO_REGIONS), id="AT35DE5"),
        pytest.param(3, 1, AT35, DE16, id="AT35DE16"),
    ],
)
def test_busmap_has_the_regions_of_the_clustering(
    make_snakemake, tmp_path, at, de, austria, germany
):
    """Verifies F-SP-01-REQ-01, F-SP-01-REQ-02, F-SP-03-REQ-01 and F-SP-07-REQ-01."""
    snakemake = make_snakemake(at, de)
    main(snakemake)
    busmap = upstream_busmap(snakemake, tmp_path)

    assert set(busmap[busmap.index.str.startswith("AT")]) == austria
    assert set(busmap[busmap.index.str.startswith("DE")]) == germany
    assert busmap[list(OTHER_REGIONS)].to_dict() == OTHER_REGIONS


def test_macro_regions_hold_their_federal_states(make_snakemake, tmp_path):
    """Verifies F-SP-07-REQ-01."""
    snakemake = make_snakemake(3, 3)
    main(snakemake)
    busmap = upstream_busmap(snakemake, tmp_path)

    german = busmap[busmap.index.str.startswith("DE")]
    states = {
        region: set(buses.str[:3])
        for region, buses in german.groupby(german).groups.items()
    }
    assert states == MACRO_REGIONS


@pytest.mark.parametrize(
    ("levels", "params", "message"),
    [
        ((1, 3), {}, r"Unsupported clustering AT: 1, DE: 3.*AT10DE5"),
        ((3, 2), {}, r"Unsupported clustering AT: 3, DE: 2"),
        ((3, 3), {"clustering": "busmap"}, "'busmap' is not supported"),
        (
            (3, 3),
            {"removed_key": {"enable": True, "clustering": "AT10DE5"}},
            "mods.modify_nuts3_shapes was removed",
        ),
    ],
    ids=["level of Austria", "level of Germany", "mode", "removed key"],
)
def test_unsupported_configuration_fails(make_snakemake, levels, params, message):
    """Verifies F-SP-01-REQ-01."""
    snakemake = make_snakemake(*levels, **params)
    with pytest.raises(ValueError, match=message):
        main(snakemake)
    assert not snakemake.output.nuts3_shapes.exists()
