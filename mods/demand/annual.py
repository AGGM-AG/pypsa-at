# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Apply prepared annual demand totals to network Loads."""

import numpy as np
import pandas as pd
import pypsa
from snakemake.script import Snakemake


def region_by_load(n: pypsa.Network) -> pd.Series:
    """
    Return the model region belonging to each Load.

    Parameters
    ----------
    n
        Network containing the Loads and their buses.

    Returns
    -------
    :
        Model region indexed by Load name.
    """
    location = n.loads.bus.map(n.buses.location)
    return location.fillna(n.loads.bus)


def apply_annual_demand_overrides(n: pypsa.Network, snakemake: Snakemake) -> None:
    """
    Apply configured TWh/a totals as flat weighted Load power.

    The prepared CSV holds every planning horizon. It is filtered to the current
    one, mapped to Load carriers, aggregated by region and carrier, and written
    to static or dynamic ``p_set`` depending on how the matching Load is
    represented.

    Parameters
    ----------
    n
        The pre-network to be modified in place.
    snakemake
        The Snakemake workflow object providing inputs, params, wildcards, and
        configuration.

    Returns
    -------
    :
        Updates the network in place.

    Raises
    ------
    ValueError
        If the horizon has no totals, a carrier has no Load mapping, a positive
        target has no Load or a Load without energy in its profile, or a target
        matches several Loads.
    """
    updates = snakemake.params.mods["demand"]
    settings = updates["annual_demand_overrides"]
    if not (updates["enable"] and settings["enable"]):
        return

    totals = pd.read_csv(snakemake.input.annual_demand_overrides)
    targets = load_targets(
        totals, int(snakemake.wildcards.horizon), settings["carrier_to_load_mapping"]
    )

    load_regions = region_by_load(n)
    total_weight = n.snapshot_weightings["generators"].sum()
    # Targets are annual; a run over part of a year gets its share, as in
    # upstream add_industry (nyears = nhours / 8760).
    nyears = total_weight / 8760
    for row in targets.itertuples(index=False):
        names = n.loads.index[
            load_regions.eq(row.region) & n.loads.carrier.eq(row.load_carrier)
        ]
        check_target_loads(names, row.region, row.load_carrier, row.value_TWh)
        value = row.value_TWh * 1e6 * nyears
        dynamic_names = names.intersection(n.loads_t.p_set.columns)
        annual_dynamic_energy = (
            n.loads_t.p_set.loc[:, dynamic_names]
            .mul(n.snapshot_weightings.generators, axis=0)
            .sum()
        )
        if value > 0 and (annual_dynamic_energy <= 0).any():
            raise ValueError(
                f"The profile of Load {list(dynamic_names)} has no energy, so the "
                f"target of {row.value_TWh:.4f} TWh would set it to zero."
            )
        factor = np.where(annual_dynamic_energy > 0, value / annual_dynamic_energy, 0)
        n.loads_t.p_set.loc[:, dynamic_names] *= factor
        n.loads.loc[dynamic_names, "p_set"] = 0.0
        n.loads.loc[names.difference(dynamic_names), "p_set"] = value / total_weight


def load_targets(totals: pd.DataFrame, year: int, mapping: dict) -> pd.DataFrame:
    """
    Return the annual target of every region and Load carrier in one horizon.

    Parameters
    ----------
    totals
        Annual totals per year, region and demand carrier.
    year
        Planning horizon.
    mapping
        Demand carrier -> Load carrier.

    Returns
    -------
    :
        Columns region, load_carrier and value_TWh.

    Raises
    ------
    ValueError
        If the horizon has no totals or a carrier has no Load mapping.
    """
    totals = totals.query("year == @year")
    if totals.empty:
        raise ValueError(f"The annual demand totals have no rows for {year}.")
    if unmapped := sorted(set(totals["carrier"]) - set(mapping)):
        raise ValueError(
            "No mods.demand.annual_demand_overrides.carrier_to_load_mapping entry "
            f"for {unmapped} (F-IN-01-REQ-04 criterion 1)."
        )
    totals = totals.assign(load_carrier=totals["carrier"].map(mapping))
    return totals.groupby(["region", "load_carrier"], as_index=False)["value_TWh"].sum()


def check_target_loads(
    names: pd.Index, region: str, load_carrier: str, value_twh: float
) -> None:
    """
    Stop unless exactly one Load receives a positive target.

    A zero target needs no Load: the statistic reports no use of the carrier
    in the region. A positive target without Load would be lost, and a target
    shared by several Loads would be counted more than once
    (F-IN-01-REQ-04 criterion 3).

    Parameters
    ----------
    names
        Loads of the target's region and carrier.
    region
        Region of the target.
    load_carrier
        Load carrier of the target.
    value_twh
        Annual target in TWh.

    Raises
    ------
    ValueError
        If a positive target has no Load, or any target has several Loads.
    """
    if len(names) > 1:
        raise ValueError(
            f"Several Loads {list(names)} match the target of {region} "
            f"{load_carrier!r}."
        )
    if len(names) == 0 and value_twh > 0:
        raise ValueError(
            f"No Load {load_carrier!r} in {region} for the target of "
            f"{value_twh:.4f} TWh."
        )
