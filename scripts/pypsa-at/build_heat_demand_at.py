# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Build annual Austrian NUTS3 heat demand from raster heatmaps.

Rule
----
build_heat_demand_at

Input
-----
nuts3_shapes : geojson
    NUTS3 regions with the clustering levels, from ``modify_nuts3_shapes_at``.
heatmaps : list of tif
    Heat demand rasters of the Austrian Heat Map for 2021, 2030 and 2050, from
    ``retrieve_heat_demand_at``.

Params
------
planning_horizons : list of int
    Horizons of the run.
base_year : int
    Year of the NEA; built even when it is no horizon.
admin_levels : dict
    Administrative levels per country, which select the clustering.

Output
------
heat_demand : csv
    Heat demand in MWh per region and year. Read by
    ``recalibrate_heat_demand_at``.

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


def build_target_heat_demand(
    source_demands: pd.DataFrame, target_years: list[int]
) -> pd.DataFrame:
    """
    Create target-year demand using year-weighted linear interpolation.

    Parameters
    ----------
    source_demands : pd.DataFrame
        Heat demand indexed by region and labelled by source year columns.
    target_years : list[int]
        Years for which heat demand is returned.

    Returns
    -------
    :
        Long-form heat demand with region, year, and value columns.

    Raises
    ------
    ValueError
        If a target year is outside the source years.
    """
    first, last = source_demands.columns.min(), source_demands.columns.max()
    if outside := [year for year in target_years if not first <= year <= last]:
        raise ValueError(
            f"The Austrian Heat Map has no heat demand for {outside}; "
            f"its rasters cover {first} to {last}."
        )
    demands = source_demands.reindex(
        columns=sorted({*source_demands.columns, *target_years})
    )
    demands = (
        demands.interpolate(axis=1, method="index")[target_years].stack().reset_index()
    )
    demands.columns = ["region", "year", "value"]
    return demands


def main(snakemake: Snakemake) -> None:
    """
    Build Austrian regional heat demand from raster heatmaps.

    Parameters
    ----------
    snakemake : Snakemake
        Snakemake input, output, and parameter collections.

    Returns
    -------
    :
        None. Writes the regional heat demand CSV.
    """
    polygons = gpd.read_file(snakemake.input.nuts3_shapes)
    level = (
        "level2"
        if clustering_name(snakemake.params.admin_levels).startswith("AT10")
        else "level3"
    )
    polygons = polygons.loc[polygons["country"].eq("AT"), [level, "geometry"]]
    polygons = polygons.dissolve(by=level)

    source_demands = pd.DataFrame(
        {
            int(path.split("_")[-1].split(".")[0]): aggregate_heatmap(polygons, path)
            for path in snakemake.input.heatmaps
        }
    )
    result = build_target_heat_demand(
        source_demands,
        # the recalibration needs the base year also when it is no horizon
        sorted(
            {
                int(snakemake.params.base_year),
                *(int(year) for year in snakemake.params.planning_horizons),
            }
        ),
    )
    result.to_csv(snakemake.output.heat_demand, index=False)
    logger.info("Wrote %d regional annual heat demand values", len(result))


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake(
            "build_heat_demand_at", run="AT_KN2040", cluster="adm"
        )
    configure_logging(snakemake)
    main(snakemake)
