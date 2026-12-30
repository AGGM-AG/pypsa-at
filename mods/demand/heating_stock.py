# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Existing decentral heating stock of Austria in the base year.

The stock replaces the vintages of the 2012 EU study. It is sized here and not
in a rule, because the peak heat Load depends on the time resolution and on the
final heat Loads. Later horizons inherit the vintages from ``add_brownfield``,
which retires them by build year and lifetime.
"""

import logging

import pandas as pd
import pypsa
from snakemake.script import Snakemake

from mods.network.gas_free_regions import gas_free_regions

logger = logging.getLogger(__name__)

# Buses of decentral heat
DECENTRAL_HEAT = ["rural heat", "urban decentral heat"]

# Decentral heat supply and heat storage: existing stock and expansion options
_HEATING_LINKS = (
    "(carrier.str.startswith('rural ') | carrier.str.startswith('urban decentral ')) & "
    "carrier.str.contains('boiler|heat pump|resistive heater|water tanks|micro gas')"
)

# Capacity above the peak heat Load. The solver needs a little room: with exactly
# the peak, rounding alone would make the coldest hour infeasible. The margin is
# smaller than the smallest vintage, so none of them is dispensable at the peak.
PEAK_MARGIN = 1.00001


def peak_heat(n: pypsa.Network, buses: pd.Index) -> pd.Series:
    """
    Peak of all heat Loads per bus.

    Parameters
    ----------
    n
        Network with the final heat Loads.
    buses
        Heat buses.

    Returns
    -------
    :
        Peak in MW per bus.
    """
    loads = n.loads.query("bus in @buses")
    p_set = n.get_switchable_as_dense("Load", "p_set")[loads.index]
    return p_set.T.groupby(loads["bus"]).sum().T.max().reindex(buses, fill_value=0.0)


def make_empty_loads_static(n: pypsa.Network) -> None:
    """
    Store Austrian heat Loads that are zero in every hour as static zeros.

    The solve constraint of the existing boilers divides the profile of the heat
    Load by its peak, which is undefined for a Load without demand. It leaves out
    static Loads. In Vienna the rural heat bus supplies agriculture only, so the
    boilers on it dispatch freely.

    Parameters
    ----------
    n
        Network, modified in place.
    """
    loads = n.loads.query("index.str.startswith('AT') & carrier in @DECENTRAL_HEAT")
    profiles = n.loads_t.p_set
    series = profiles[profiles.columns.intersection(loads.index)]
    empty = series.columns[series.eq(0).all()]
    n.loads.loc[empty, "p_set"] = 0.0
    n.loads_t.p_set = profiles.drop(columns=empty)


def stock_heat_capacity(shares: pd.DataFrame, peak: pd.Series) -> pd.DataFrame:
    """
    Heat capacity per region, heat system and technology.

    Parameters
    ----------
    shares
        ``share`` per ``region``, ``heat_system`` and ``technology``.
    peak
        Peak heat Load in MW per heat bus.

    Returns
    -------
    :
        Heat capacity in MW by ``region`` and ``heat_system`` (index) and
        technology (columns).
    """
    table = shares.pivot(
        index=["region", "heat_system"], columns="technology", values="share"
    )
    buses = [f"{region} {system} heat" for region, system in table.index]
    return table.mul(peak.reindex(buses).fillna(0.0).to_numpy(), axis=0) * PEAK_MARGIN


def move_gas_boilers(capacity: pd.DataFrame, gas_free: list[str]) -> pd.DataFrame:
    """
    Exchange the gas boilers of gas-free regions for biomass boilers.

    The other regions of the same Bundesland and heat system take the gas
    boilers in proportion to their own and give biomass boilers of the same
    capacity, so the capacity per region and the total per technology stay.

    Parameters
    ----------
    capacity
        Output of :func:`stock_heat_capacity`.
    gas_free
        Regions without a gas grid.

    Returns
    -------
    :
        The capacities after the exchange.

    Raises
    ------
    ValueError
        If the other regions have too few boilers for the exchange.
    """
    capacity = capacity.copy()
    region = capacity.index.get_level_values("region")
    target = capacity["gas boiler"].where(~region.isin(gas_free), 0.0)
    keys = [region.str[:4], capacity.index.get_level_values("heat_system")]
    moved = capacity["gas boiler"].where(region.isin(gas_free), 0.0)
    weight = target / target.groupby(keys).transform("sum")
    received = weight.fillna(0.0) * moved.groupby(keys).transform("sum")
    if abs(received.sum() - moved.sum()) > 1e-6 * max(moved.sum(), 1.0):
        raise ValueError(f"No region can take the gas boilers of {gas_free}.")
    capacity["gas boiler"] += received - moved
    capacity["biomass boiler"] += moved - received
    if capacity["biomass boiler"].lt(0).any():
        raise ValueError(f"Too few biomass boilers to replace gas in {gas_free}.")
    return capacity


def _templates(n: pypsa.Network, technology: str) -> pd.DataFrame:
    """
    Expansion options of a technology, indexed by region and heat system.

    PyPSA-Eur has no option for new oil boilers, so they start from the gas boiler.
    """
    source = "gas boiler" if technology == "oil boiler" else technology
    carriers = [f"rural {source}", f"urban decentral {source}"]  # noqa: F841
    options = n.links.query("carrier in @carriers & p_nom_extendable")
    heat_bus = options["bus0" if "heat pump" in source else "bus1"]
    keys = heat_bus.str.extract(r"^(\S+) (rural|urban decentral) heat$")
    return options.reset_index(names="option").set_index(
        pd.MultiIndex.from_frame(keys, names=["region", "heat_system"])
    )


def _oil_boilers(links: pd.DataFrame, costs: pd.DataFrame) -> pd.DataFrame:
    """Turn gas boilers into oil boilers."""
    boiler = costs.loc["decentral oil boiler"]
    return links.assign(
        bus0="EU oil",
        carrier=links["carrier"].str.replace("gas boiler", "oil boiler"),
        efficiency2=costs.at["oil", "CO2 intensity"],
        capital_cost=boiler["efficiency"] * boiler["capital_cost"],
        # technology data has no lifetime of oil boilers
        lifetime=costs.at["decentral gas boiler", "lifetime"],
    )


def stock_links(
    n: pypsa.Network,
    technology: str,
    capacity: pd.Series,
    vintages: pd.Series,
    costs: pd.DataFrame,
    efficiencies: dict[str, float],
) -> pd.DataFrame:
    """
    Links of one technology of the stock, one per region, heat system and vintage.

    Parameters
    ----------
    n
        Network with the expansion options, which provide buses and costs.
    technology
        Technology as in the shares.
    capacity
        Heat capacity in MW by region and heat system.
    vintages
        Share of the stock per build year.
    costs
        Processed technology data.
    efficiencies
        Efficiency of the existing boilers per fuel.

    Returns
    -------
    :
        Static attributes per new Link, and the name of its ``option``.
    """
    capacity = capacity[capacity > 0]
    links = _templates(n, technology).loc[capacity.index]
    if technology == "oil boiler":
        links = _oil_boilers(links, costs)
    if fuel := technology.partition(" boiler")[0] if "boiler" in technology else "":
        links = links.assign(efficiency=efficiencies[fuel])
    # a heat pump is a Link from heat to electricity, so its size is the heat
    fuel_per_heat = 1.0 if "heat pump" in technology else 1 / links["efficiency"]
    size = capacity * fuel_per_heat
    parts = []
    for build_year, share in vintages.items():
        names = [f"{r} {s} {technology}-{build_year}" for r, s in links.index]
        part = links.assign(
            name=names,
            p_nom=size * share,
            p_nom_extendable=False,
            build_year=build_year,
            # the fuel price already covers pellets in the existing stock
            marginal_cost=0.0,
        )
        parts.append(part.set_index("name"))
    return pd.concat(parts)


def remove_decentral_heating(n: pypsa.Network) -> None:
    """
    Remove the Austrian decentral heating stock and every expansion option.

    Parameters
    ----------
    n
        Network, modified in place.
    """
    at = "index.str.startswith('AT')"
    n.remove("Link", n.links.query(f"{at} & {_HEATING_LINKS}").index)
    # upstream has no existing solar collectors
    solar = ["rural solar thermal", "urban decentral solar thermal"]  # noqa: F841
    n.remove("Generator", n.generators.query(f"{at} & carrier in @solar").index)
    tanks = ["rural water tanks", "urban decentral water tanks"]  # noqa: F841
    n.remove("Store", n.stores.query(f"{at} & carrier in @tanks").index)
    n.remove("Bus", n.buses.query(f"{at} & carrier in @tanks").index)


def solar_collectors(
    n: pypsa.Network, area: pd.DataFrame, vintages: pd.Series
) -> pd.DataFrame:
    """
    Existing solar collectors, one per region, heat system and vintage.

    Parameters
    ----------
    n
        Network with the expansion options, which provide the costs.
    area
        ``area`` in 1000 m² per ``region`` and ``heat_system``. The capacity of
        collectors has this unit in PyPSA-Eur.
    vintages
        Share of the collectors per build year.

    Returns
    -------
    :
        Static attributes per Generator, and the name of its ``option``.
    """
    solar = ["rural solar thermal", "urban decentral solar thermal"]  # noqa: F841
    options = n.generators.query("carrier in @solar & p_nom_extendable")
    options = options.reset_index(names="option").set_index("bus", drop=False)
    buses = area["region"] + " " + area["heat_system"] + " heat"
    size = area.set_index(buses)["area"]
    parts = []
    for build_year, share in vintages.items():
        part = options.loc[size.index].assign(
            p_nom=size * share, p_nom_extendable=False, build_year=build_year
        )
        names = part["option"].str.replace(r"-\d{4}$", "", regex=True)
        parts.append(part.set_index(names + f"-{build_year}"))
    return pd.concat(parts)


def _add_with_profiles(
    n: pypsa.Network,
    component: str,
    static: pd.DataFrame,
    profiles: dict[str, pd.DataFrame],
) -> None:
    """Add components and give them the time series of their options."""
    option = static.pop("option")
    # empty strings and NaN of unused ports are the defaults
    n.add(component, static.index, **static)
    for attribute, data in profiles.items():
        names = option.index[option.isin(data.columns)]
        if names.empty:
            continue
        series = data[option[names]].set_axis(names, axis=1)
        n.dynamic(component)[attribute] = pd.concat(
            [n.dynamic(component)[attribute], series], axis=1
        )


def retiring_capacity(n: pypsa.Network, horizons: list[int]) -> dict:
    """
    Heat capacity of the stock that leaves the model per horizon.

    Parameters
    ----------
    n
        Network with the stock.
    horizons
        Planning horizons; the first one is the base year.

    Returns
    -------
    :
        ``{technology: {horizon: MW}}``, only horizons after the base year.
    """
    links = n.links.query(
        f"index.str.startswith('AT') & {_HEATING_LINKS} & not p_nom_extendable"
    )
    is_pump = links["carrier"].str.contains("heat pump")
    heat = links["p_nom"] * links["efficiency"].where(~is_pump, 1.0)
    technology = links["carrier"].str.replace(
        "^(rural|urban decentral) ", "", regex=True
    )
    end = links["build_year"] + links["lifetime"]
    result: dict[str, dict[str, float]] = {}
    previous = horizons[0]
    for horizon in horizons[1:]:
        leaving = heat[(end > previous) & (end <= horizon)]
        for name, value in leaving.groupby(technology).sum().items():
            result.setdefault(str(name), {})[str(horizon)] = round(float(value), 1)
        previous = horizon
    return result


def apply_heating_stock(
    n: pypsa.Network, snakemake: Snakemake, costs: pd.DataFrame
) -> None:
    """
    Set the Austrian decentral heating stock of the base year.

    Later horizons only get their empty heat Loads cleaned, for the inherited
    boilers. In the base year the stock covers the peak heat Load alone: the options for
    new decentral heating and heat storage are removed. Needs the Austrian heat
    Loads of ``update_heat_nea``.

    Parameters
    ----------
    n
        The pre-network to be modified in place.
    snakemake
        The Snakemake workflow object providing inputs, params and wildcards.
    costs
        Processed technology data for the planning horizon.
    """
    demand = snakemake.params.mods["demand"]
    if not (
        demand["enable"]
        and demand["update_heat_nea"]["enable"]
        and demand["heating_stock"]["enable"]
    ):
        logger.info("Skipping the Austrian heating stock (disabled in config).")
        return
    make_empty_loads_static(n)
    horizons = sorted(int(h) for h in snakemake.params.planning_horizons)
    if int(snakemake.wildcards.horizon) != horizons[0]:
        return

    shares = pd.read_csv(snakemake.input.heating_stock_shares)
    vintages = pd.read_csv(snakemake.input.heating_stock_vintages)
    vintages = vintages.set_index(["technology", "build_year"])["share"]
    buses = n.buses.query(
        "index.str.startswith('AT') & carrier in @DECENTRAL_HEAT"
    ).index
    capacity = move_gas_boilers(
        stock_heat_capacity(shares, peak_heat(n, buses)),
        gas_free_regions(snakemake.input.clustered_gas_network, shares["region"]),
    )
    efficiencies = n.meta["heat"]["boiler_efficiencies"]["households"]
    links = pd.concat(
        stock_links(n, tech, capacity[tech], vintages[tech], costs, efficiencies)
        for tech in capacity
    )
    solar = solar_collectors(
        n, pd.read_csv(snakemake.input.heating_stock_solar), vintages["solar thermal"]
    )
    # boilers follow the heat Load by the solve constraint of the existing boilers
    boilers = links["carrier"].str.contains("boiler")
    options = links.loc[~boilers, "option"].unique()
    pump_series = {
        attribute: data[data.columns.intersection(options)].copy()
        for attribute, data in n.links_t.items()
    }
    solar_series = {"p_max_pu": n.generators_t.p_max_pu[solar["option"].unique()]}

    remove_decentral_heating(n)
    _add_with_profiles(n, "Link", links, pump_series)
    _add_with_profiles(n, "Generator", solar, solar_series)
    n.meta["heating_stock"] = {
        "heat_capacity_mw": capacity.sum().round(1).to_dict(),
        "retiring_mw": retiring_capacity(n, horizons),
    }
    logger.info(f"Austrian heating stock: {n.meta['heating_stock']}")
