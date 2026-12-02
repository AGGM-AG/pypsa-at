# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Year-dependent transport settings that PyPSA-Eur only supports as constants.

PyPSA-DE patched upstream to accept per-year values for
``sector: aviation_demand_factor`` and a start year for ``sector: bev_dsm``.
PyPSA-AT keeps both settings as mods instead of patching upstream code.
"""

from logging import getLogger

import pypsa
from snakemake.script import Snakemake

logger = getLogger(__name__)

AVIATION_CARRIER = "kerosene for aviation"
EV_DSM_COMPONENTS = {"Store": "EV battery", "Link": "V2G"}


def apply_aviation_demand_factor(n: pypsa.Network, snakemake: Snakemake) -> None:
    """
    Scale the aviation kerosene demand by a per-horizon factor.

    Multiplies ``p_set`` of all ``kerosene for aviation`` Loads with the
    factor of the current planning horizon. Upstream's scalar
    ``sector: aviation_demand_factor`` is applied before and stacks with it.

    Parameters
    ----------
    n
        The network to be modified in place.
    snakemake
        The Snakemake workflow object providing params and wildcards.

    Returns
    -------
    :
        Updates the network in place.

    Raises
    ------
    ValueError
        If the factor table has no entry for the current horizon.
    """
    cfg = snakemake.params.aviation_demand_factor
    if not cfg["enable"]:
        return

    year = int(snakemake.wildcards.horizon)
    if year not in cfg["factor"]:
        raise ValueError(
            f"mods.aviation_demand_factor.factor has no value for {year}; "
            f"given years: {sorted(cfg['factor'])}."
        )
    factor = cfg["factor"][year]
    if factor == 1:
        return

    loads = n.loads.index[n.loads.carrier == AVIATION_CARRIER]
    logger.info(f"Changing aviation demand by {factor * 100 - 100:+.2f}% in {year}.")
    n.loads.loc[loads, "p_set"] *= factor
    dynamic = n.loads_t.p_set.columns.intersection(loads)
    n.loads_t.p_set[dynamic] *= factor


def apply_bev_dsm_start_year(n: pypsa.Network, snakemake: Snakemake) -> None:
    """
    Remove BEV demand-side management before its start year.

    Upstream ``sector: bev_dsm`` only switches EV demand-side management on
    or off for all horizons. Before the configured start year this removes
    the ``EV battery`` Stores and the ``V2G`` Links, so the BEV chargers
    follow the charging demand directly.

    Parameters
    ----------
    n
        The network to be modified in place.
    snakemake
        The Snakemake workflow object providing params and wildcards.

    Returns
    -------
    :
        Updates the network in place.
    """
    cfg = snakemake.params.bev_dsm_start_year
    if not cfg["enable"]:
        return

    year = int(snakemake.wildcards.horizon)
    if year >= cfg["year"]:
        return

    for component, carrier in EV_DSM_COMPONENTS.items():
        static = n.static(component)
        to_remove = static.index[static.carrier == carrier]
        if not to_remove.empty:
            logger.info(
                f"Removing {len(to_remove)} {carrier} {component}s, "
                f"BEV demand-side management starts in {cfg['year']}."
            )
            n.remove(component, to_remove)
