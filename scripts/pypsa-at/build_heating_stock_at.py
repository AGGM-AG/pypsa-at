# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Build the shares and the build years of the Austrian decentral heating stock.

Boilers take their share of the useful heat of a Bundesland from the NEA. All
existing boilers follow the profile of the heat Load, so this share is also
their share of the peak Load. Heat pumps and direct electric heaters have other
full-load hours, so the rest of the peak is split by the number of dwellings
with that main heating system. The heat of solar collectors stays in the total:
they add no secure capacity at the peak.

Rule
----
build_heating_stock_at

Input
-----
nea_at : csv
    Nutzenergieanalyse of Statistik Austria, from ``retrieve_nea_at``.
heating_efficiencies : csv
    Efficiencies of the existing boilers, from ``build_energy_totals``.
heat_demand : csv
    Heat demand per year, region and carrier, from ``recalibrate_heat_demand_at``.
dwellings : csv
    Dwellings by main heating system per Bundesland, in the repository.
build_years : csv
    Share of the stock per technology and build year, in the repository.

Params
------
planning_horizons : list of int
    Horizons of the run; the first one is the base year.
cluster_heat_buses : bool
    Whether residential and services heat share their buses.
nea_year : int
    Year of the NEA data.
energy_totals_year : int
    Year of the efficiencies.
vintage_years : int
    Length of a vintage in years.

Output
------
shares : csv
    Share of the peak heat Load per region, heat system and technology. Read by
    ``compose_network_at``.
solar_area : csv
    Collector area in 1000 m² per region and heat system. Read by
    ``compose_network_at``.
vintages : csv
    Share of the stock per technology and vintage. Read by
    ``compose_network_at``.

See Also
--------
mods.demand.heat_demand.boiler_efficiencies
"""

import logging

import pandas as pd
from snakemake.script import Snakemake

from mods import (
    AGRICULTURE_HEAT,
    NEA_AGRICULTURE,
    NEA_BOILERS,
    NEA_COOLING_TWH,
    NEA_ELECTRICITY,  # noqa: F401  (used in a query)
    NEA_HEAT_SECTORS,
    NEA_HEAT_USE,  # noqa: F401  (used in a query)
    NEA_PROCESS_HEAT_USES,
    boiler_efficiencies,
)
from scripts._helpers import configure_logging

logger = logging.getLogger(__name__)

# Decentral heat Loads of buildings and the heat system they belong to
HEAT_SYSTEMS = {"rural heat": "rural", "urban decentral heat": "urban decentral"}

# Share of water, brine and direct-evaporation systems in the Austrian heating
# heat pumps in operation in 2024: Marktstatistik 2024 (BMIMI), Fig. 63, read
# from the chart, retrieved 2026-12-30
GROUND_SHARE = 0.30

# Collectors in operation in 2024 in 1000 m²: glazed flat-plate and vacuum tube,
# without the unglazed ones of swimming pools. Marktstatistik 2024 (BMIMI),
# Tab. 38, 2000-2024, retrieved 2026-12-30
SOLAR_AREA = 4219.1


def boiler_shares(
    nea: pd.DataFrame,
    year: int,
    efficiencies: dict[str, dict[str, float]],
    cooling: dict[str, float],
) -> pd.DataFrame:
    """
    Share of each boiler in the decentral useful heat per Bundesland.

    Parameters
    ----------
    nea
        NEA data in long format.
    year
        NEA year.
    efficiencies
        Boiler efficiencies per sector and boiler.
    cooling
        Austrian cooling electricity per sector in TWh, which the NEA reports
        with the electricity for heat.

    Returns
    -------
    :
        Shares of ``gas boiler``, ``oil boiler`` and ``biomass boiler`` by
        ``use`` (``buildings`` or ``agriculture``) and ``nuts2``.
    """
    names = {**NEA_HEAT_SECTORS, NEA_AGRICULTURE: "agriculture"}
    process = [*NEA_PROCESS_HEAT_USES]  # noqa: F841
    rows = nea.query(
        "year == @year and Bereich in @names and Energieträger != 'Fernwärme' and "
        "(Nutzenergiekategorie == @NEA_HEAT_USE or "
        "(Bereich == @NEA_AGRICULTURE and Nutzenergiekategorie in @process))"
    )
    rows = rows.assign(
        sector=rows["Bereich"].map(names),
        boiler=rows["Energieträger"].map(NEA_BOILERS).fillna("other"),
        heat=rows["value_TWh"],
    )
    for sector, energy in cooling.items():
        electric = rows.query("sector == @sector and Energieträger == @NEA_ELECTRICITY")
        rows.loc[electric.index, "heat"] *= 1 - energy / electric["heat"].sum()

    # agriculture has the boilers of the services sector, as in the heat Loads
    factors = {**efficiencies, "agriculture": efficiencies["services"]}
    rows["heat"] *= [
        factors[sector].get(boiler, 1.0)
        for sector, boiler in zip(rows["sector"], rows["boiler"])
    ]
    rows["use"] = rows["sector"].where(rows["sector"] == "agriculture", "buildings")
    heat = rows.pivot_table(
        index=["use", "NUTS-2 Code"],
        columns="boiler",
        values="heat",
        aggfunc="sum",
        fill_value=0.0,
    ).rename_axis(index=["use", "nuts2"])
    shares = heat.div(heat.sum(axis=1), axis=0)
    return shares[["gas", "oil", "biomass"]].add_suffix(" boiler")


def system_heat(demand: pd.DataFrame, year: int) -> pd.DataFrame:
    """
    Decentral heat per region, heat system and use in the base year.

    Agriculture heat is on the rural heat bus.

    Parameters
    ----------
    demand
        Heat demand in MWh with ``year``, ``region``, ``carrier`` and ``value``.
    year
        Base year of the run.

    Returns
    -------
    :
        Columns ``region``, ``nuts2``, ``heat_system``, ``use`` and ``value``.
    """
    systems = {**HEAT_SYSTEMS, AGRICULTURE_HEAT: "rural"}
    rows = demand.query("year == @year and carrier in @systems")
    is_agriculture = rows["carrier"].eq(AGRICULTURE_HEAT)
    return rows.assign(
        nuts2=rows["region"].str[:4],
        heat_system=rows["carrier"].map(systems),
        use=is_agriculture.map({True: "agriculture", False: "buildings"}),
    )[["region", "nuts2", "heat_system", "use", "value"]]


def split_heat_pumps(shares: pd.DataFrame, heat: pd.Series) -> pd.DataFrame:
    """
    Split the heat pumps into air and ground source.

    Ground-source heat pumps exist in rural areas only, as in PyPSA-Eur, so the
    rural share carries the ground-source heat pumps of the whole Bundesland.

    Parameters
    ----------
    shares
        Shares by ``nuts2`` and ``heat_system`` with a column ``heat pump``.
    heat
        Heat by ``nuts2`` and ``heat_system``.

    Returns
    -------
    :
        ``shares`` with ``air heat pump`` and ``ground heat pump`` instead.
    """
    pumps = shares["heat pump"] * heat
    rural = shares.index.get_level_values("heat_system") == "rural"
    total = pumps.groupby("nuts2").transform("sum")
    ground = (GROUND_SHARE * total / pumps).clip(upper=1.0).where(rural, 0.0)
    return shares.drop(columns="heat pump").assign(
        **{
            "air heat pump": shares["heat pump"] * (1 - ground),
            "ground heat pump": shares["heat pump"] * ground,
        }
    )


def stock_shares(
    boilers: pd.DataFrame, dwellings: pd.DataFrame, heat: pd.DataFrame
) -> pd.DataFrame:
    """
    Share of each technology in the peak heat Load.

    Parameters
    ----------
    boilers
        Output of :func:`boiler_shares`.
    dwellings
        Dwellings per ``nuts2`` with ``heat pump`` and ``resistive heater``.
    heat
        Output of :func:`system_heat`.

    Returns
    -------
    :
        Columns ``region``, ``heat_system``, ``technology`` and ``share``; the
        shares of a region and heat system sum to one.
    """
    keys = ["nuts2", "heat_system"]
    by_use = heat.groupby([*keys, "use"])["value"].sum()
    by_use = by_use[by_use > 0].reset_index()
    values = boilers.loc[pd.MultiIndex.from_frame(by_use[["use", "nuts2"]])]
    burnt = values.reset_index(drop=True).mul(by_use["value"], axis=0)
    total = by_use.groupby(keys)["value"].sum()
    shares = burnt.groupby([by_use[key] for key in keys]).sum().div(total, axis=0)

    electric = dwellings.div(dwellings.sum(axis=1), axis=0)
    rest = 1 - shares.sum(axis=1)
    for technology in electric:
        nuts2 = shares.index.get_level_values("nuts2")
        shares[technology] = rest * electric[technology].loc[nuts2].to_numpy()
    shares = split_heat_pumps(shares, total)

    regions = heat[["region", *keys]].drop_duplicates()
    table = shares.rename_axis(columns="technology").stack().rename("share")
    return regions.merge(table.reset_index(), on=keys)[
        ["region", "heat_system", "technology", "share"]
    ]


def solar_area(heat: pd.DataFrame) -> pd.DataFrame:
    """
    Distribute the collector area by the decentral heat of buildings.

    Parameters
    ----------
    heat
        Output of :func:`system_heat`.

    Returns
    -------
    :
        Columns ``region``, ``heat_system`` and ``area`` in 1000 m².
    """
    buildings = heat.query("use == 'buildings' and value > 0")
    area = SOLAR_AREA * buildings["value"] / buildings["value"].sum()
    return buildings.assign(area=area)[["region", "heat_system", "area"]]


def bin_build_years(
    build_years: pd.DataFrame, base_year: int, bin_years: int
) -> pd.DataFrame:
    """
    Group the build years into vintages that end in the base year.

    Parameters
    ----------
    build_years
        ``share`` per ``technology`` and ``build_year``.
    base_year
        First planning horizon.
    bin_years
        Length of a vintage in years. A vintage carries its last year.

    Returns
    -------
    :
        ``share`` per ``technology`` and ``build_year``; the shares of a
        technology sum to one.

    Raises
    ------
    ValueError
        If the stock is younger than the base year.
    """
    if (build_years["build_year"] > base_year).any():
        raise ValueError(f"Heating stock built after the base year {base_year}.")
    age = base_year - build_years["build_year"]
    vintages = (
        build_years.assign(build_year=base_year - age // bin_years * bin_years)
        .groupby(["technology", "build_year"])["share"]
        .sum()
    )
    # the shares of the data file are rounded
    return (vintages / vintages.groupby("technology").transform("sum")).reset_index()


def main(snakemake: Snakemake) -> None:
    """
    Read the statistics and write the shares, the collectors and the vintages.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object.

    Raises
    ------
    NotImplementedError
        If residential and services heat have separate buses.
    """
    params = snakemake.params
    if not params.cluster_heat_buses:
        raise NotImplementedError(
            "mods.demand.heating_stock needs sector.cluster_heat_buses."
        )
    base_year = min(int(year) for year in params.planning_horizons)
    efficiencies = pd.read_csv(
        snakemake.input.heating_efficiencies, index_col=[1, 0]
    ).loc[(int(params.energy_totals_year), "AT")]
    boilers = boiler_shares(
        pd.read_csv(snakemake.input.nea_at),
        int(params.nea_year),
        boiler_efficiencies(efficiencies, params.cluster_heat_buses),
        NEA_COOLING_TWH,
    )
    heat = system_heat(pd.read_csv(snakemake.input.heat_demand), base_year)
    dwellings = pd.read_csv(snakemake.input.dwellings, comment="#", index_col="nuts2")
    shares = stock_shares(boilers, dwellings, heat)
    shares.to_csv(snakemake.output.shares, index=False)
    solar_area(heat).to_csv(snakemake.output.solar_area, index=False)
    bin_build_years(
        pd.read_csv(snakemake.input.build_years, comment="#"),
        base_year,
        int(params.vintage_years),
    ).to_csv(snakemake.output.vintages, index=False)
    logger.info(f"Boiler shares per Bundesland:\n{boilers.round(3)}")


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_heating_stock_at", run="AT_KN2040")
    configure_logging(snakemake)
    main(snakemake)
