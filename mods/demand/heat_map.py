# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Read the rasters of the Austrian Heat Map."""

import geopandas as gpd
import pandas as pd
import rasterio
from rasterstats import zonal_stats


def aggregate_heatmap(polygons: gpd.GeoDataFrame, raster_path: str) -> pd.Series:
    """
    Sum raster heat-density values, converted from MWh/ha to MWh, by region.

    Parameters
    ----------
    polygons : gpd.GeoDataFrame
        Regions for which heat demand is aggregated.
    raster_path : str
        Path to the heat-density raster.

    Returns
    -------
    :
        Heat demand in MWh indexed by region.
    """
    with rasterio.open(raster_path) as src:
        projected_polygons = polygons.to_crs(src.crs)
        density_mwh_per_ha = src.read(1, masked=True)
        pixel_area_ha = abs(src.res[0] * src.res[1]) / 10_000
        stats = zonal_stats(
            projected_polygons,
            density_mwh_per_ha * pixel_area_ha,
            affine=src.transform,
            nodata=src.nodata,
            stats=["sum"],
            all_touched=False,
        )

    return pd.Series(
        [0.0 if item["sum"] is None else item["sum"] for item in stats],
        index=polygons.index,
        dtype=float,
    )
