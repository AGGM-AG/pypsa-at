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

    The prepared CSV is filtered to the current planning year, mapped to Load
    carriers, aggregated by region and carrier, and written to static or
    dynamic ``p_set`` depending on how the matching Load is represented.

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
        If a carrier has no Load mapping, a positive target has no Load or a
        Load without energy in its profile, or a target matches several Loads.
    """
    cfg = snakemake.params.annual_demand_overrides
    year = int(snakemake.wildcards.horizon)
    if not cfg["enable"] or year not in cfg["target_years"]:
        return

    totals = pd.read_csv(snakemake.input.annual_demand_overrides)
    totals = totals[totals["year"].eq(year)]
    mapping = snakemake.params.carrier_to_load_mapping

    pairs = set(zip(totals["sector"], totals["carrier"]))
    unmapped = sorted(p for p in pairs if p[1] not in mapping.get(p[0], {}))
    if unmapped:
        raise ValueError(
            f"No demand.carrier_to_load_mapping entry for {unmapped} "
            "(F-IN-01-REQ-04 criterion 1)."
        )
    totals["load_carrier"] = [
        mapping[sector][carrier]
        for sector, carrier in zip(totals["sector"], totals["carrier"])
    ]

    targets = totals.groupby(
        ["region", "load_carrier"],
        as_index=False,
    )["value_TWh"].sum()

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
