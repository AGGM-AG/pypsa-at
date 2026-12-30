# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Write the clustering of PyPSA-AT into the NUTS3 shapes.

Rule
----
modify_nuts3_shapes_at

Input
-----
nuts3_shapes : geojson
    NUTS3 regions as upstream builds them, from ``build_nuts3_shapes_at``.

Params
------
clustering : str
    Clustering mode; only ``administrative`` is supported.
admin_levels : dict
    Administrative levels per country, which select the clustering.
full_network : bool
    Whether all regions are modelled, so that their number is checked.
removed_key : dict or None
    The former block ``mods.modify_nuts3_shapes``; the rule fails if it is set.

Output
------
nuts3_shapes : geojson
    NUTS3 regions with the region codes of the clustering in ``level1`` to
    ``level3``. Read by every rule that reads ``nuts3_shapes.geojson``, such as
    ``build_shapes`` and ``cluster_network``.

See Also
--------
mods.clustering.custom.apply_custom_clustering
"""

import logging

import geopandas as gpd
from snakemake.script import Snakemake

from mods import apply_custom_clustering
from scripts._helpers import configure_logging

logger = logging.getLogger(__name__)


def main(snakemake: Snakemake) -> None:
    """
    Write the NUTS3 shapes with the region codes of the clustering.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object providing inputs, params and outputs.

    Raises
    ------
    ValueError
        If the configuration sets the removed key, or selects a clustering
        PyPSA-AT does not support.
    """
    params = snakemake.params
    if params.removed_key is not None:
        raise ValueError(
            "mods.modify_nuts3_shapes was removed. Set the clustering only with "
            "clustering.administrative and delete the key."
        )
    if params.clustering != "administrative":
        raise ValueError(
            f"Clustering mode {params.clustering!r} is not supported; "
            "use 'administrative'."
        )
    if (base_level := params.admin_levels["level"]) != 0:
        raise ValueError(
            f"Base clustering level is {base_level!r}, but only 0 is supported."
        )

    nuts3_regions = gpd.read_file(snakemake.input.nuts3_shapes).set_index("index")
    nuts3_regions = apply_custom_clustering(
        nuts3_regions,
        admin_levels=params.admin_levels,
        full_network=params.full_network,
    )
    nuts3_regions.to_file(snakemake.output.nuts3_shapes)


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake(
            "modify_nuts3_shapes_at",
            run="AT_KN2040",
        )

    configure_logging(snakemake)
    main(snakemake)
