# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Apply recalibrated heat-demand totals to network Loads."""

import logging
from collections.abc import Iterable

import pandas as pd
import pypsa
from snakemake.script import Snakemake

from mods.constants import (  # noqa: F401  (used in queries)
    AGRICULTURE_HEAT,
    DISTRICT_HEAT,
    INDUSTRY_HEAT,
)
from mods.demand.annual import region_by_load

logger = logging.getLogger(__name__)

HOURS_PER_YEAR = 8760


def boiler_efficiencies(
    heating_efficiencies: pd.Series, cluster_heat_buses: bool
) -> dict[str, dict[str, float]]:
    """
    Efficiencies of the existing Austrian boilers per heat sector.

    These are the efficiencies upstream gives the existing decentral boilers:
    the JRC-IDEES space-heating efficiency of the sector. With clustered heat
    buses the merged boilers carry the residential value.

    Parameters
    ----------
    heating_efficiencies
        Austrian heating efficiencies of the energy totals year.
    cluster_heat_buses
        Whether residential and services heat buses are merged.

    Returns
    -------
    :
        ``{sector: {boiler: efficiency}}`` for gas, oil and biomass.
    """
    names = {
        "households": "residential",
        "services": "residential" if cluster_heat_buses else "services",
    }
    return {
        sector: {
            boiler: float(heating_efficiencies[f"{boiler} {name} space efficiency"])
            for boiler in ("gas", "oil", "biomass")
        }
        for sector, name in names.items()
    }


def degree_day_ratio(
    degree_days: dict[int, float], base_year: int, weather_years: Iterable[int]
) -> float:
    """
    Heating degree days of the weather year relative to the NEA year.

    Parameters
    ----------
    degree_days
        Austrian heating degree days per year, all from one source.
    base_year
        NEA year.
    weather_years
        Weather years of the snapshots.

    Returns
    -------
    :
        The ratio; the mean of the weather years if there are several.

    Raises
    ------
    ValueError
        If a year has no degree days.
    """
    degree_days = {int(year): float(value) for year, value in degree_days.items()}
    weather_years = [int(year) for year in weather_years]
    if missing := sorted({base_year, *weather_years} - set(degree_days)):
        raise ValueError(
            f"mods.demand.update_heat_nea.degree_days has no value for {missing}. Add the "
            "Austrian heating degree days of Eurostat nrg_chdd_a."
        )
    weather = sum(degree_days[year] for year in weather_years) / len(weather_years)
    return weather / degree_days[base_year]


def heat_profiles(n: pypsa.Network, loads: pd.Index, heat: pd.Index) -> pd.DataFrame:
    """
    Hourly shape of every heat Load, normalised to an annual sum of one.

    A Load without an upstream profile (flat or all zero) takes the profile of
    the heat Load on its bus, and without one the summed profile of the heat
    Loads of its region. Upstream builds all heat Loads of a region from the same
    temperature and demand and only splits them between the heat systems, so the
    sum has the shape the upstream calculation gives the missing Load.

    Parameters
    ----------
    n
        Network with the upstream heat Loads.
    loads
        Loads that need a profile.
    heat
        Upstream Loads of the heat systems.

    Returns
    -------
    :
        Profiles with one column per Load.

    Raises
    ------
    ValueError
        If a region has no heat profile at all.
    """
    weights = n.snapshot_weightings.generators
    regions = region_by_load(n)
    p_set = n.loads_t.p_set.reindex(columns=heat).fillna(0.0)
    by_bus = p_set.T.groupby(n.loads.bus[heat]).sum().T
    by_region = p_set.T.groupby(regions[heat]).sum().T

    profiles = {}
    for load in loads:
        candidates = [
            p_set.get(load),
            by_bus.get(n.loads.at[load, "bus"]),
            by_region.get(regions[load]),
        ]
        for profile in candidates:
            if profile is not None and (energy := (profile * weights).sum()) > 0:
                profiles[load] = profile / energy
                break
        else:
            raise ValueError(f"No heat profile for Load {load!r} in its region.")
    return pd.DataFrame(profiles, index=n.snapshots, columns=loads)


def update_new_boiler_profiles(n: pypsa.Network, loads: pd.Index) -> None:
    """
    Rebuild the dispatch profiles of new decentral boilers from the final Loads.

    PyPSA-DE ``fix_new_boiler_profiles`` ties new decentral boilers to the heat
    Load of their bus before the Austrian Loads are set. A Load without upstream
    demand gives an all-zero profile there, and the boiler could never run.

    Parameters
    ----------
    n
        Network, modified in place.
    loads
        Heat Loads whose boilers are updated; a heat Load is named like its bus.
    """
    boilers = n.links.query(
        "carrier.str.contains('boiler') and not carrier.str.contains('urban central') "
        "and p_nom_extendable and bus1 in @loads"
    ).index
    for attr in ("p_min_pu", "p_max_pu"):
        columns = boilers.intersection(n.links_t[attr].columns)
        if columns.empty:
            continue
        demand = n.loads_t.p_set.reindex(columns=n.links.bus1[columns], fill_value=0.0)
        demand.columns = columns
        peak = demand.max()
        n.links_t[attr][columns] = demand.div(peak.where(peak > 0, 1.0))


def add_district_heating_losses(
    n: pypsa.Network, regions: Iterable[str], loss: float
) -> None:
    """
    Raise the Austrian district-heat Loads by the network losses.

    Every Load on an ``urban central heat`` bus, buildings and low-temperature
    heat for industry, becomes delivered heat divided by one minus the loss.

    Parameters
    ----------
    n
        Network, modified in place.
    regions
        Austrian model regions.
    loss
        Share of the district-heat supply lost in the network.
    """
    if not 0 <= loss < 1:
        raise ValueError(
            f"mods.demand.update_heat_nea.district_heating_loss is {loss}, "
            "not in [0, 1)."
        )
    loads = (
        n.loads.assign(
            region=region_by_load(n), bus_carrier=n.loads.bus.map(n.buses.carrier)
        )
        .query(
            "region in @regions and bus_carrier == @DISTRICT_HEAT "
            "and carrier in [@DISTRICT_HEAT, @INDUSTRY_HEAT]"
        )
        .index
    )
    dynamic = loads.intersection(n.loads_t.p_set.columns)
    n.loads.loc[loads, "p_set"] /= 1 - loss
    n.loads_t.p_set[dynamic] /= 1 - loss


def attach_heat_to_network_meta(
    n: pypsa.Network, snakemake: Snakemake, shares: pd.DataFrame
) -> None:
    """
    Record the inputs of the Austrian heat demand in ``n.meta["heat"]``.

    Parameters
    ----------
    n
        Network, modified in place.
    snakemake
        The Snakemake workflow object providing inputs and params.
    shares
        District-heat shares of this horizon with the columns ``region`` and
        ``district``.
    """
    params = snakemake.params
    settings = params.mods["demand"]["update_heat_nea"]
    efficiencies = pd.read_csv(
        snakemake.input.heating_efficiencies, index_col=[1, 0]
    ).loc[(int(params.energy_totals_year), "AT")]
    n.meta["heat"] = {
        "enable": True,
        "nea": {
            "version": str(params.nea_at_version),
            "year": int(settings["base_year"]),
        },
        "heat_map": {
            "version": str(params.heat_map_version),
            "scenario": settings["scenario"],
        },
        "boiler_efficiencies": boiler_efficiencies(
            efficiencies, params.sector["cluster_heat_buses"]
        ),
        "degree_days": {
            str(year): float(value) for year, value in settings["degree_days"].items()
        },
        "district_heating_loss": float(settings["district_heating_loss"]),
        "agriculture_scenario": settings["agriculture_scenario"],
        "district_heat": {
            "version": str(params.district_heat_version),
            "national_share": {
                str(year): float(share)
                for year, share in settings["district_heat_share"][
                    settings["scenario"]
                ].items()
            },
            "regional_share": shares.set_index("region")["district"].to_dict(),
        },
    }


def apply_heat_demand(n: pypsa.Network, snakemake: Snakemake) -> None:
    """
    Apply recalibrated annual heat demand to matching network Loads.

    The annual sum of the Austrian Loads comes from the table alone, so
    upstream reductions, losses and district-heat shares do not change it. The
    hourly shape stays the upstream one.

    Parameters
    ----------
    n
        The pre-network to be modified in place.
    snakemake
        The Snakemake workflow object providing inputs, params, and config.

    Returns
    -------
    :
        Modifies the network in place.

    Raises
    ------
    ValueError
        If the network lacks a Load for a demand above zero.
    """
    updates = snakemake.params.mods["demand"]
    settings = updates["update_heat_nea"]
    if not (updates["enable"] and settings["enable"]):
        n.meta["heat"] = {"enable": False}
        return
    year = int(snakemake.wildcards.horizon)
    shares = pd.read_csv(snakemake.input.district_heat_share_at)
    attach_heat_to_network_meta(n, snakemake, shares.query("year == @year"))
    demand = pd.read_csv(snakemake.input.heat_demand_nea_at)
    demand = demand.query("year == @year")
    if demand.empty:
        raise ValueError(f"The Austrian heat demand has no values for {year}.")
    regions = demand["region"].unique()

    names = n.loads.assign(region=region_by_load(n)).query(
        "region in @regions and carrier in @demand.carrier"
    )[["carrier", "region"]]
    demand = demand.merge(
        names.reset_index(),
        on=["carrier", "region"],
        how="left",
        validate="one_to_many",
    )
    missing = demand.query("value > 0 and name.isna()")
    if not missing.empty:
        raise ValueError(f"Non zero heat nodes {missing} missing from network")
    targets = demand.groupby("name")["value"].sum().reindex(names.index).fillna(0.0)
    # part of a year gets its share of the annual demand
    targets *= n.snapshot_weightings.generators.sum() / HOURS_PER_YEAR

    heat = names.query("carrier != @AGRICULTURE_HEAT").index
    supplied = targets.index[targets > 0]
    p_set = heat_profiles(n, supplied, heat).mul(targets[supplied], axis=1)
    # A Load without demand stays static: the PyPSA-DE profile constraint of the
    # existing boilers divides by the peak of every hourly Load.
    others = n.loads_t.p_set.drop(columns=names.index, errors="ignore")
    n.loads_t.p_set = pd.concat([others, p_set], axis=1)
    n.loads.loc[names.index, "p_set"] = 0.0

    add_district_heating_losses(n, regions, float(settings["district_heating_loss"]))
    update_new_boiler_profiles(n, heat)
    logger.info(
        f"Applied {targets.sum() / 1e6:.2f} TWh of Austrian heat demand for {year}, "
        f"district-heat losses of {settings['district_heating_loss']:.1%} on top."
    )
