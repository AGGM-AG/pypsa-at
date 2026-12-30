# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Build the district-heat potential per Austrian model region.

The Austrian Heat Map publishes the areas in which district heat is economic,
with the heat demand of each area and the part that district heat can supply.
Both are summed per region and divided by the heat demand of the raster of the
same year and scenario. The network list of the Heat Map says which regions have
district heat today.

Rule
----
build_district_heat_potential_at

Input
-----
nuts3_shapes : geojson
    NUTS3 regions with the clustering levels, from ``modify_nuts3_shapes_at``.
heatmap : tif
    Heat demand raster of 2050, from ``retrieve_heat_demand_at``.
areas : gml
    Economic district-heat areas of 2050, from
    ``retrieve_district_heat_areas_<layer>_at``.
networks : csv
    Existing district-heat networks, from ``retrieve_district_heat_networks_at``.

Params
------
admin_levels : dict
    Administrative levels per country, which select the clustering.

Output
------
potential : csv
    Potential and heat demand of the areas as shares of the heat demand, and
    ``has_network``, per region. Read by ``recalibrate_heat_demand_at``.

See Also
--------
mods.demand.heat_map.aggregate_heatmap
"""

import logging

import geopandas as gpd
import pandas as pd
from snakemake.script import Snakemake

from mods import aggregate_heatmap, clustering_name
from scripts._helpers import configure_logging

logger = logging.getLogger(__name__)

EQUAL_AREA_CRS = 3035
#: Columns of the Heat Map areas in GWh per year -> name in the output
AREA_COLUMNS = {"dh_potGW": "potential_share", "demandGW": "area_demand_share"}
#: Largest share of the potential that may lie outside of all model regions
MAX_LOSS = 0.01


def potential_per_region(
    areas: gpd.GeoDataFrame, regions: gpd.GeoDataFrame
) -> pd.DataFrame:
    """
    Sum the district-heat areas per region.

    An area across a border is split in proportion to its surface.

    Parameters
    ----------
    areas
        District-heat areas with the columns of :data:`AREA_COLUMNS`.
    regions
        Model regions, indexed by region code.

    Returns
    -------
    :
        ``dh_potGW`` and ``demandGW`` in GWh per region; 0 without an area.

    Raises
    ------
    ValueError
        If more than :data:`MAX_LOSS` of the potential is in no region.
    """
    columns = list(AREA_COLUMNS)
    areas = areas[[*columns, "geometry"]].to_crs(EQUAL_AREA_CRS)
    areas[columns] = areas[columns].astype(float)
    # some published areas touch themselves
    areas["geometry"] = areas.buffer(0)
    areas["surface"] = areas.area
    regions = regions[["geometry"]].to_crs(EQUAL_AREA_CRS).rename_axis("region")

    parts = gpd.overlay(areas, regions.reset_index(), how="intersection")
    parts[columns] = parts[columns].mul(parts.area / parts["surface"], axis=0)
    result = parts.groupby("region")[columns].sum()
    lost = 1 - result["dh_potGW"].sum() / areas["dh_potGW"].sum()
    if lost > MAX_LOSS:
        raise ValueError(
            f"{lost:.1%} of the Austrian district-heat potential is in no model region."
        )
    return result.reindex(regions.index, fill_value=0.0)


def regions_with_network(networks: pd.DataFrame, regions: gpd.GeoDataFrame) -> pd.Index:
    """
    Regions with at least one district-heat network.

    Parameters
    ----------
    networks
        Network list with the coordinates ``Coord_LG`` and ``Coord_BG``.
    regions
        Model regions, indexed by region code.

    Returns
    -------
    :
        Region codes.
    """
    points = gpd.GeoDataFrame(
        geometry=gpd.points_from_xy(networks["Coord_LG"], networks["Coord_BG"]),
        crs="EPSG:4326",
    ).to_crs(EQUAL_AREA_CRS)
    regions = regions[["geometry"]].to_crs(EQUAL_AREA_CRS).rename_axis("region")
    inside = points.sjoin(regions.reset_index(), predicate="within")
    if len(inside) < len(points):
        logger.warning(
            f"{len(points) - len(inside)} district-heat networks are in no model region."
        )
    return pd.Index(inside["region"].unique())


def main(snakemake: Snakemake) -> None:
    """
    Write the district-heat potential per Austrian region.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object providing inputs, params and outputs.
    """
    shapes = gpd.read_file(snakemake.input.nuts3_shapes)
    level = (
        "level2"
        if clustering_name(snakemake.params.admin_levels).startswith("AT10")
        else "level3"
    )
    regions = shapes.loc[shapes["country"].eq("AT"), [level, "geometry"]]
    regions = regions.dissolve(by=level)

    demand = aggregate_heatmap(regions, snakemake.input.heatmap) / 1e3
    potential = potential_per_region(gpd.read_file(snakemake.input.areas), regions)
    result = potential.div(demand, axis=0).rename(columns=AREA_COLUMNS)
    networks = pd.read_csv(snakemake.input.networks, encoding="utf-8-sig")
    result["has_network"] = result.index.isin(regions_with_network(networks, regions))
    result.rename_axis("region").to_csv(snakemake.output.potential)
    logger.info(
        f"District-heat potential {potential['dh_potGW'].sum() / 1e3:.1f} TWh, "
        f"{potential['dh_potGW'].sum() / demand.sum():.1%} of the heat demand; "
        f"{result['has_network'].sum()} of {len(result)} regions have a network."
    )


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_district_heat_potential_at", run="AT_KN2040")
    configure_logging(snakemake)
    main(snakemake)
