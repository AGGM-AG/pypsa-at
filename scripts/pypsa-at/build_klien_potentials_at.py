# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Build the archived form of the KLIEN potentials from the raw GTIF Austria files.

Converts the municipality layers of PV on buildings, ground-mounted PV (sealed and
unsealed), wind and the hydropower river sections from GeoJSON to parquet, and
copies the hydropower pathway table unchanged. Every feature and column is kept;
the column names lose the stray ``" ,"`` of the source. The parquet files are the
archive of the dataset ``klien_potentials`` (F-DA-02, F-DA-07); the NUTS3
aggregation per scenario reads them (``build_klien_nuts3_potentials_at``).
"""

import logging
from shutil import copy2

import geopandas as gpd
from snakemake.script import Snakemake

from scripts._helpers import configure_logging

logger = logging.getLogger(__name__)

LAYERS = ["pv_buildings", "pv_ground_sealed", "pv_ground_unsealed", "wind"]


def convert_layer(source: str, target: str) -> gpd.GeoDataFrame:
    """
    Convert one KLIEN GeoJSON layer to parquet.

    Parameters
    ----------
    source
        Path of the raw GeoJSON file.
    target
        Path of the parquet file to write.

    Returns
    -------
    :
        The layer as written.
    """
    layer = gpd.read_file(source)
    layer.columns = layer.columns.str.strip(" ,")
    if layer.columns.duplicated().any():
        raise ValueError(f"Duplicate column names after cleaning in {source!r}.")
    layer.to_parquet(target, compression="zstd")
    logger.info(f"{source}: {len(layer)} features, {layer.shape[1]} columns")
    return layer


def main(snakemake: Snakemake) -> None:
    """
    Write the parquet layers and the hydropower pathway table.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object providing inputs and outputs.

    Returns
    -------
    :
        Results are written to the snakemake outputs
    """
    for name in [*LAYERS, "hydro_catchments"]:
        convert_layer(snakemake.input[name], snakemake.output[name])
    copy2(snakemake.input.hydro_pathway, snakemake.output.hydro_pathway)


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_klien_potentials_at")
    configure_logging(snakemake)
    main(snakemake)
