# SPDX-FileCopyrightText: Contributors to PyPSA-DE <https://github.com/pypsa/pypsa-de>
# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Existing German CHP plants from MaStR as brownfield links.

PyPSA-DE adds them in its patch of ``scripts/add_existing_baseyear.py``.
PyPSA-AT keeps that PyPSA-Eur file unpatched and adds them here.
"""

from logging import getLogger
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pypsa
from snakemake.script import Snakemake

from scripts.prepare_sector_network import define_spatial

logger = getLogger(__name__)

RENAME_FUEL = {
    "Hard Coal": "coal",
    "Coal": "coal",
    "Lignite": "lignite",
    "Natural Gas": "gas",
    "Biomasse": "solid biomass",
    "Biogas": "biogas",
    "Oil": "oil",
}
DROP_FUELTYPES = ["Hydro", "Other", "Waste", "nicht biogener Abfall"]
# lignite CHPs are not in the DEA database: coal CHP parameters
COST_KEYS = {
    "coal": "central coal CHP",
    "gas": "central gas CHP",
    "waste": "waste CHP",
    "oil": "central gas CHP",
    "lignite": "central coal CHP",
}
# also for biogas CHPs
BIOMASS_CHP = "central solid biomass CHP"


def check_no_german_ppm_chps(ppl: pd.DataFrame) -> None:
    """
    Fail when powerplantmatching still delivers German CHPs.

    Parameters
    ----------
    ppl
        The power plants of ``powerplants.csv``.

    Raises
    ------
    ValueError
        If a German plant of the set ``CHP`` exists, which would be counted
        twice.
    """
    if not ppl.query("Country == 'DE' and Set == 'CHP'").empty:
        raise ValueError(
            "PyPSA-DE reads in German CHPs from MaStR, not from the "
            "powerplantmatching database. Please use `powerplants_filter` to "
            "remove DE CHPs from the powerplants.csv file."
        )


def select_chps(
    ppl: pd.DataFrame,
    grouping_years: list[int],
    baseyear: int,
    lifetime: float,
    lifetime_gas: float,
    industry: bool,
) -> pd.DataFrame:
    """
    Select the CHPs that operate in the base year and group them by build year.

    Parameters
    ----------
    ppl
        The German CHP table of ``build_existing_chp_de``.
    grouping_years
        Upper ends of the build-year groups.
    baseyear
        First planning horizon.
    lifetime
        Lifetime of plants without a decommissioning year.
    lifetime_gas
        The same for gas CHPs.
    industry
        Whether the model has an industry sector; without it industrial CHPs
        are left out.

    Returns
    -------
    :
        The CHPs with ``grouping_year``, ``lifetime`` and model fuel names.
    """
    limit = np.max(grouping_years)  # noqa: F841
    chp = ppl.query(
        "Set == 'CHP' and (DateOut >= @baseyear or DateOut != DateOut) "
        "and (DateIn <= @limit or DateIn != DateIn) "
        "and Fueltype not in @DROP_FUELTYPES"
    ).copy()
    chp["Fueltype"] = chp["Fueltype"].map(RENAME_FUEL)
    chp["DateIn"] = chp.groupby("Fueltype")["DateIn"].transform(
        lambda x: x.fillna(x.mean() // 1)
    )
    missing = chp.index[chp["DateIn"].isna()]
    if not missing.empty:
        logger.info(f"Dropping {len(missing)} CHP plants with missing DateIn.")
    chp = chp.drop(missing)

    chp["grouping_year"] = pd.cut(
        chp["DateIn"],
        bins=grouping_years,
        labels=grouping_years[1:],
        right=True,
        include_lowest=True,
    ).astype(int)
    # +1 because the phase-out is assumed at the end of the year
    remaining = chp["DateOut"] - chp["grouping_year"] + 1
    default = np.where(chp["Fueltype"] == "gas", lifetime_gas, lifetime)
    chp["lifetime"] = remaining.fillna(pd.Series(default, index=chp.index))
    # add_brownfield drops build_year + lifetime <= baseyear
    chp = chp.query("grouping_year + lifetime > @baseyear")
    if not industry:
        chp = chp.query("Industry == False")
    if chp["Capacity_thermal"].isna().any():
        raise ValueError("German CHP plants without a thermal capacity in MaStR.")
    return chp


def add_efficiencies(chp: pd.DataFrame, costs: pd.DataFrame) -> pd.DataFrame:
    """
    Derive the fuel input capacity and the efficiencies of each CHP.

    Parameters
    ----------
    chp
        Result of :func:`select_chps`.
    costs
        Processed cost table.

    Returns
    -------
    :
        The CHPs above 500 kW (biogas: all) with ``p_nom``, ``Efficiency`` and
        ``efficiency-heat``.
    """
    # biogas CHPs are often small
    chp = chp.query(
        "(Capacity > 0.5) or (Capacity_thermal > 0.5) or (Fueltype == 'biogas')"
    )
    # the ratio gives reasonable backpressure coefficients c_b
    power = chp.query("Capacity > 0.5 * Capacity_thermal").copy()
    heat = chp.query("Capacity <= 0.5 * Capacity_thermal").copy()

    power["p_nom"] = power.eval("Capacity / Efficiency")
    # the upper limit excludes outliers
    c_b = power.eval("Capacity / Capacity_thermal").clip(upper=costs.at["CCGT", "c_b"])
    power["efficiency-heat"] = power["Efficiency"] / c_b

    # mainly biomass CHPs
    biomass = costs.loc[BIOMASS_CHP]
    heat["efficiency-heat"] = biomass["efficiency-heat"]
    heat["p_nom"] = heat["Capacity_thermal"] / heat["efficiency-heat"]
    eff_total_max = biomass["efficiency-heat"] + biomass["efficiency"]
    heat["Efficiency"] = heat.eval("Capacity / p_nom").clip(
        upper=eff_total_max - heat["efficiency-heat"]
    )
    return pd.concat([power, heat])


def aggregate_chps(chp: pd.DataFrame, capacity_threshold: float) -> pd.DataFrame:
    """
    Aggregate the CHPs per build-year group, fuel and bus.

    Parameters
    ----------
    chp
        Result of :func:`add_efficiencies`.
    capacity_threshold
        Groups up to this fuel input capacity in MW are left out.

    Returns
    -------
    :
        One row per group with ``grouping_year``, ``Fueltype``, ``bus``,
        ``p_nom`` and the capacity-weighted ``efficiency``,
        ``efficiency_heat`` and ``lifetime``.
    """
    columns = {
        "Efficiency": "efficiency",
        "efficiency-heat": "efficiency_heat",
        "lifetime": "lifetime",
    }
    keys = ["grouping_year", "Fueltype", "bus"]
    grouped = chp.groupby(keys)
    weights = chp["p_nom"]
    table = pd.DataFrame({"p_nom": grouped["p_nom"].sum()})
    for source, name in columns.items():
        table[name] = grouped[source].agg(
            lambda x: np.average(x, weights=weights.loc[x.index])
        )
    return table.query("p_nom > @capacity_threshold").reset_index()


def chp_link(
    chp: SimpleNamespace, costs: pd.DataFrame, spatial: SimpleNamespace
) -> tuple[str, dict[str, str | float]]:
    """
    Name and attributes of the link of one CHP group.

    Parameters
    ----------
    chp
        One row of :func:`aggregate_chps`.
    costs
        Processed cost table.
    spatial
        Bus names of :func:`scripts.prepare_sector_network.define_spatial`.

    Returns
    -------
    :
        The link name and the attributes for ``n.add``.
    """
    fuel, bus = chp.Fueltype, chp.bus
    electricity_bus = " ".join(bus.split()[:2])
    key = COST_KEYS.get(fuel, BIOMASS_CHP)
    link = {
        "bus1": electricity_bus,
        "bus2": f"{bus} urban central heat",
        "p_nom": chp.p_nom,
        "capital_cost": costs.at[key, "capital_cost"] * costs.at[key, "efficiency"],
        "marginal_cost": costs.at[key, "VOM"],
        "efficiency": chp.efficiency,
        "efficiency2": chp.efficiency_heat,
        "build_year": chp.grouping_year,
        "lifetime": chp.lifetime,
    }
    name = f"{bus} urban central {fuel} CHP-{chp.grouping_year}"
    if fuel == "biogas":
        nodes = pd.Index(spatial.gas.biogas)
        own = f"{electricity_bus} biogas"
        link |= {
            "bus0": own if own in nodes else nodes[0],
            "bus2": f"{bus} rural heat",
            "carrier": "biogas CHP",
            # assuming 50% of the produced heat is used outside the biogas plant, roughly
            # based on https://www.unendlich-viel-energie.de/erneuerbare/bioenergie/fachverband-biogas-praesentiert-aktuelle-branchenzahlen
            "efficiency2": chp.efficiency_heat * 0.5,
        }
        return f"{bus} biogas CHP-{chp.grouping_year}", link
    if fuel == "solid biomass":
        link |= {
            "bus0": spatial.biomass.df.loc[electricity_bus, "nodes"],
            "carrier": fuel,
        }
        return name, link
    buses = vars(spatial)[fuel]
    regional = "EU" not in buses.locations
    link |= {
        "bus0": buses.df.loc[bus, "nodes"] if regional else buses.nodes[0],
        "bus3": "co2 atmosphere",
        "carrier": f"urban central {fuel} CHP",
        "efficiency3": costs.at[fuel, "CO2 intensity"],
    }
    return name, link


def add_chp_links(
    n: pypsa.Network,
    chps: pd.DataFrame,
    costs: pd.DataFrame,
    spatial: SimpleNamespace,
) -> None:
    """
    Add one link per CHP group, or set the capacity of an existing one.

    Parameters
    ----------
    n
        The network; changed in place.
    chps
        Result of :func:`aggregate_chps`.
    costs
        Processed cost table.
    spatial
        Bus names of :func:`scripts.prepare_sector_network.define_spatial`.
    """
    for chp in chps.itertuples(index=False):
        name, link = chp_link(chp, costs, spatial)
        if name in n.links.index:
            values = [chp.p_nom, chp.p_nom, chp.efficiency, chp.efficiency_heat]
            columns = ["p_nom_min", "p_nom", "efficiency", "efficiency2"]
            n.links.loc[name, columns] = values
        else:
            n.add("Link", name, **link)


def add_german_chp_plants(
    n: pypsa.Network, snakemake: Snakemake, costs: pd.DataFrame
) -> None:
    """
    Add existing German CHPs from MaStR as brownfield links.

    They replace the powerplantmatching CHPs, which ``powerplants_filter``
    removes from ``powerplants.csv``. Runs for the first planning horizon;
    later horizons inherit the links through ``add_brownfield``.

    Parameters
    ----------
    n
        The composed network; changed in place.
    snakemake
        The Snakemake workflow object of the ``compose_network`` rule.
    costs
        Processed cost table of the planning horizon.
    """
    params = snakemake.params
    horizon = int(snakemake.wildcards.horizon)
    enabled = params.pypsa_de_enabled and params.sector["enabled"]
    if not enabled or horizon != params.planning_horizons[0]:
        return

    check_no_german_ppm_chps(pd.read_csv(snakemake.input.powerplants, index_col=0))
    existing = params.existing_capacities
    chps = select_chps(
        pd.read_csv(snakemake.input.german_chps, dtype={"bus": "str"}),
        existing["grouping_years_power"],
        horizon,
        params.costs["fill_values"]["lifetime"],
        existing["fill_value_gas_chp_lifetime"],
        params.sector["industry"],
    )
    chps = aggregate_chps(add_efficiencies(chps, costs), existing["threshold_capacity"])
    if "biogas" in set(chps["Fueltype"]) and "biogas CHP" not in n.carriers.index:
        n.add("Carrier", "biogas CHP")
    spatial = define_spatial(n.buses.query("carrier == 'AC'").index, params.sector)
    add_chp_links(n, chps, costs, spatial)
