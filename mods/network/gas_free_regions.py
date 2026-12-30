# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Austrian regions without a gas grid use and produce no methane.

A region is gas-free when no existing gas pipeline reaches it: with NUTS3
regions Lungau (AT321) and Osttirol (AT333). Their industrial gas demand moves
to the other regions of the same Bundesland. This has no switch: without a pipe
there is no supply. Later pipeline options stay, but the regions stay gas-free.
"""

import logging
from collections.abc import Iterable

import pandas as pd
import pypsa
from snakemake.script import Snakemake

logger = logging.getLogger(__name__)

GAS_FOR_INDUSTRY = "gas for industry"


def gas_free_regions(path: str, regions: Iterable[str]) -> list[str]:
    """
    Austrian regions that no existing gas pipeline reaches.

    Parameters
    ----------
    path
        Table of the existing gas pipelines between the model regions with
        ``bus0``, ``bus1`` and ``p_nom``.
    regions
        Model regions; others than the Austrian ones are ignored.

    Returns
    -------
    :
        The gas-free regions, sorted.
    """
    pipelines = pd.read_csv(path, index_col=0).query("p_nom > 0")
    ends = pd.concat([pipelines["bus0"], pipelines["bus1"]])
    connected = set(ends.str.removesuffix(" gas"))
    austrian = {region for region in regions if region.startswith("AT")}
    return sorted(austrian - connected)


def move_industrial_gas(n: pypsa.Network, gas_free: list[str]) -> list[dict]:
    """
    Move the industrial gas demand of gas-free regions inside the Bundesland.

    The other regions take it in proportion to their own demand, hour by hour.

    Parameters
    ----------
    n
        Network, modified in place.
    gas_free
        Regions without a gas grid.

    Returns
    -------
    :
        ``source``, ``target`` and ``twh`` per move.

    Raises
    ------
    ValueError
        If no other region of the Bundesland has industrial gas demand.
    """
    loads = n.loads.query(
        "index.str.startswith('AT') & carrier == @GAS_FOR_INDUSTRY"
    ).index
    regions = pd.Series(loads.str.split().str[0], index=loads)
    p_set = n.get_switchable_as_dense("Load", "p_set")[loads]
    energy = p_set.mul(n.snapshot_weightings.generators, axis=0).sum() / 1e6
    moves = []
    for source in regions.index[regions.isin(gas_free)]:
        if energy[source] == 0:
            continue
        same_state = regions.str[:4] == regions[source][:4]
        weight = energy[same_state & ~regions.isin(gas_free)]
        if weight.sum() == 0:
            raise ValueError(f"No region can take the {source} demand.")
        weight = weight / weight.sum()
        for target, share in weight[weight > 0].items():
            _add_demand(n, str(target), p_set[source] * share)
            moves.append(
                {
                    "source": regions[source],
                    "target": regions[target],
                    "twh": round(float(energy[source] * share), 6),
                }
            )
    n.remove("Load", regions.index[regions.isin(gas_free)])
    return moves


def _add_demand(n: pypsa.Network, load: str, demand: pd.Series) -> None:
    """Add a demand to a Load; a constant one keeps the Load static."""
    if load in n.loads_t.p_set:
        n.loads_t.p_set[load] += demand
    elif demand.nunique() == 1:
        n.loads.at[load, "p_set"] += demand.iloc[0]
    else:
        n.loads_t.p_set[load] = n.loads.at[load, "p_set"] + demand


def remove_gas_components(n: pypsa.Network, gas_free: list[str]) -> list[str]:
    """
    Remove everything on the gas buses except the pipelines.

    Parameters
    ----------
    n
        Network, modified in place.
    gas_free
        Regions without a gas grid.

    Returns
    -------
    :
        Names of the removed components that had a fixed capacity.
    """
    buses = [f"{region} gas" for region in gas_free]
    industry = [f"{region} {GAS_FOR_INDUSTRY}" for region in gas_free]
    ports = n.links.filter(regex=r"^bus\d+$")
    # bus2 and later ports of a pipeline are not used for gas
    on_gas = ports.isin([*buses, *industry]).any(axis=1)
    links = n.links[on_gas].query("not carrier.str.contains('pipeline')")
    existing = links.query("not p_nom_extendable & 0 < p_nom < inf").index.to_list()
    n.remove("Link", links.index)
    for component in ("Generator", "Store"):
        static = n.static(component)
        n.remove(component, static.query("bus in @buses").index)
    n.remove("Bus", n.buses.index.intersection(industry))
    return existing


def release_biogas(n: pypsa.Network, gas_free: list[str]) -> float:
    """
    Lift the minimum use of biogas in gas-free regions.

    PyPSA-Eur makes every region use its present biogas. Upgrading to methane is
    the only use in regions without a biogas CHP, so without a gas grid the
    minimum would make the model infeasible. The biogas stays available.

    Parameters
    ----------
    n
        Network, modified in place.
    gas_free
        Regions without a gas grid.

    Returns
    -------
    :
        Biogas in TWh that no longer has to be used.
    """
    buses = [f"{region} biogas" for region in gas_free]  # noqa: F841
    biogas = n.generators.query("bus in @buses & e_sum_min > 0")
    n.generators.loc[biogas.index, "e_sum_min"] = 0.0
    return round(float(biogas["e_sum_min"].sum()) / 1e6, 6)


def clear_gas_free_regions(n: pypsa.Network, snakemake: Snakemake) -> None:
    """
    Take gas demand, consumers and methane production out of gas-free regions.

    Runs in every horizon, after all components are added.

    Parameters
    ----------
    n
        The pre-network to be modified in place.
    snakemake
        The Snakemake workflow object providing the gas network.
    """
    regions = n.buses.query("carrier == 'gas'").index.str.removesuffix(" gas")
    gas_free = gas_free_regions(snakemake.input.clustered_gas_network, regions)
    moves = move_industrial_gas(n, gas_free)
    existing = remove_gas_components(n, gas_free)
    if existing:
        logger.warning(f"Removed existing plants in gas-free regions: {existing}.")
    n.meta["gas_free_regions"] = {
        "regions": gas_free,
        "moved_industrial_gas": moves,
        "released_biogas_twh": release_biogas(n, gas_free),
    }
    logger.info(f"Gas-free regions: {n.meta['gas_free_regions']}")
