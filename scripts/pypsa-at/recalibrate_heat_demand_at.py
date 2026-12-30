# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Recalibrate Austrian heat demand to useful heat derived from the NEA.

The NEA reports final energy per carrier. The heat Loads are useful heat:
final energy times the efficiency of the existing boiler of the carrier, so
that boilers and heat pumps convert heat to fuel exactly once. Space heating is
corrected from the weather of the NEA year to the weather year of the run.
After the base year, building heat follows the Austrian Heat Map and
agriculture heat the UBA agriculture path. District heat starts at the NEA value
of each Bundesland and grows towards the economic potential of the Heat Map.

Rule
----
recalibrate_heat_demand_at

Input
-----
heat_demand : csv
    Heat Map demand per region and year, from ``build_heat_demand_at``.
district_heat_potential : csv
    Potential shares and network list per region, from
    ``build_district_heat_potential_at``.
nea_at : csv
    Nutzenergieanalyse of Statistik Austria, from ``retrieve_nea_at``.
nuts3_shapes : geojson
    NUTS3 regions with the clustering levels, from ``modify_nuts3_shapes_at``.
heating_efficiencies : csv
    Efficiencies of the existing boilers, from ``build_energy_totals``.
energy_totals : csv
    Energy totals per region, from ``build_population_weighted_energy_totals``.
heat_totals : csv
    Heat totals per region, from ``build_population_weighted_energy_totals``.
urban_fraction : list of csv
    Urban fractions per horizon, from ``modify_district_heat_share``.

Params
------
planning_horizons : list of int
    Horizons of the run.
cluster_heat_buses : bool
    Whether residential and services heat share their buses.
admin_levels : dict
    Administrative levels per country, which select the clustering.
heat_demand : dict
    Settings of ``mods.demand.update_heat_nea``.
energy_totals_year : int
    Year of the efficiencies.
snapshots : dict
    Time range of the run, which sets the weather years.
drop_leap_day : bool
    Whether 29 February is left out.

Output
------
heat_demand : csv
    Heat demand in MWh per year, region and carrier. Read by
    ``compose_network_at``.
district_heat_share : csv
    District-heat share and urban fraction per region and horizon. Read by
    ``modify_district_heat_share_at`` and ``compose_network_at``.

See Also
--------
mods.demand.heat_demand.boiler_efficiencies
mods.demand.heat_demand.degree_day_ratio
"""

import logging

import geopandas as gpd
import numpy as np
import pandas as pd
from snakemake.script import Snakemake

from mods import (
    AGRICULTURE_HEAT,
    DISTRICT_HEAT,
    NEA_ELECTRICITY,  # noqa: F401  (used in a query)
    NEA_HEAT_USE,
    NEA_OTHER_USES,
    NEA_PROCESS_HEAT_USES,
    boiler_efficiencies,
    clustering_name,
    degree_day_ratio,
)
from scripts._helpers import configure_logging, get_snapshots

logger = logging.getLogger(__name__)

SECTORS = {
    "Private Haushalte": "households",
    "Offentliche und Private Dienstleistungen": "services",
}
AGRICULTURE = "Landwirtschaft"

#: NEA carrier -> existing boiler that burns it; ``None``: delivered 1:1 as heat.
#: A heat pump delivers its electricity plus its ambient heat, so both count 1:1.
NEA_BOILERS = {
    "Elektrische Energie": None,
    "Fernwärme": None,
    "Umgebungswärme etc.": None,
    "Erdgas": "gas",
    "Gichtgas": "gas",
    "Kokereigas": "gas",
    "Benzin": "oil",
    "Diesel": "oil",
    "Flüssiggas": "oil",
    "Gasöl für Heizzwecke": "oil",
    "Heizöl": "oil",
    "Petroleum": "oil",
    # coal counts as oil
    "Braunkohle": "oil",
    "Brenntorf": "oil",
    "Koks": "oil",
    "Petrolkoks": "oil",
    "Steinkohle": "oil",
    "Biogene Brenn- und Treibstoffe": "biomass",
    "Brennbare Abfälle": "biomass",
    "Scheitholz": "biomass",
}

#: Austrian space-cooling electricity in TWh, which the NEA reports inside
#: "Raumklima und Warmwasser". JRC-IDEES 2023, Austria, year 2023.
COOLING_TWH = {"households": 0.007, "services": 0.255}

#: Final energy of Austrian agriculture without offroad in PJ, UBA REP-0995
#: (2025) Tab. 16. UBA publishes whole PJ only.
UBA_AGRICULTURE_PJ = {
    "WAM": {2023: 13.0, 2030: 11.0, 2040: 12.0, 2050: 13.0},
    "WEM": {2023: 13.0, 2030: 12.0, 2040: 12.0, 2050: 12.0},
}


def space_heating_shares(
    energy_totals: pd.DataFrame, heating_efficiencies: pd.Series
) -> dict[str, float]:
    """
    Share of space heating in the Austrian useful heat per sector.

    Uses the totals and efficiencies of the upstream hourly heat profile, so
    the split of the annual sum matches the split inside the profile.

    Parameters
    ----------
    energy_totals
        Population weighted energy totals per region, updated with the heat
        totals of the weather year.
    heating_efficiencies
        Austrian heating efficiencies of the energy totals year.

    Returns
    -------
    :
        Share of space heating for households and services.
    """
    totals = energy_totals.query("index.str.startswith('AT')").sum()
    shares = {}
    for sector, name in {"households": "residential", "services": "services"}.items():
        space, water = (
            totals[f"total {name} {use}"]
            * heating_efficiencies[f"total {name} {use} efficiency"]
            for use in ("space", "water")
        )
        shares[sector] = float(space / (space + water))
    return shares


def _nea_rows(nea: pd.DataFrame, base_year: int) -> pd.DataFrame:
    """NEA rows of the base year; labels unknown to the calibration fail."""
    sectors = [*SECTORS, AGRICULTURE]  # noqa: F841
    rows = nea.query("year == @base_year and Bereich in @sectors")
    heat_uses = {NEA_HEAT_USE, *NEA_PROCESS_HEAT_USES}
    if unknown := set(rows["Nutzenergiekategorie"]) - heat_uses - {*NEA_OTHER_USES}:
        raise ValueError(f"Unknown NEA useful-energy categories: {sorted(unknown)}.")
    rows = rows.query("Nutzenergiekategorie in @heat_uses").reset_index(drop=True)
    if unknown := set(rows["Energieträger"]) - set(NEA_BOILERS):
        raise ValueError(f"Unknown NEA energy carriers: {sorted(unknown)}.")
    return rows


def _efficiency(carriers: pd.Series, efficiencies: dict[str, float]) -> pd.Series:
    """Useful heat per unit of final energy for each NEA carrier."""
    factors = {
        carrier: 1.0 if boiler is None else efficiencies[boiler]
        for carrier, boiler in NEA_BOILERS.items()
    }
    return carriers.map(factors)


def useful_heat(
    nea: pd.DataFrame,
    base_year: int,
    efficiencies: dict[str, dict[str, float]],
    space_shares: dict[str, float],
    ddr: float,
    cooling: dict[str, float],
) -> pd.DataFrame:
    """
    Useful heat of households and services per Bundesland in the base year.

    Parameters
    ----------
    nea
        NEA data in long format.
    base_year
        NEA year.
    efficiencies
        Boiler efficiencies per sector and boiler.
    space_shares
        Share of space heating per sector.
    ddr
        Degree days of the weather year relative to the NEA year.
    cooling
        Austrian cooling electricity per sector in TWh. It is deducted in
        proportion to the electricity of the category per Bundesland.

    Returns
    -------
    :
        ``value_TWh`` by ``NUTS-2 Code``, ``sector`` and ``heating``
        (``central`` for district heat, ``decentral`` otherwise).

    Raises
    ------
    ValueError
        If the NEA has no heat demand for the base year, holds an unknown
        label, or reports less electricity than the cooling to deduct.
    """
    rows = _nea_rows(nea, base_year).query(
        "Bereich in @SECTORS and Nutzenergiekategorie == @NEA_HEAT_USE"
    )
    if rows.empty:
        raise ValueError(
            f"The NEA dataset has no household or service heat demand for {base_year}."
        )
    rows = rows.assign(sector=rows["Bereich"].map(SECTORS))

    for sector, energy in cooling.items():
        electric = rows.query("sector == @sector and Energieträger == @NEA_ELECTRICITY")
        total = electric["value_TWh"].sum()
        if energy > total:
            raise ValueError(
                f"Cooling of {sector} ({energy} TWh) exceeds the NEA electricity "
                f"for heat and cooling ({total} TWh)."
            )
        if energy:
            rows.loc[electric.index, "value_TWh"] *= 1 - energy / total

    for sector in rows["sector"].unique():
        carriers = rows.query("sector == @sector")["Energieträger"]
        share = space_shares[sector]
        rows.loc[carriers.index, "value_TWh"] *= _efficiency(
            carriers, efficiencies[sector]
        ) * (share * ddr + 1 - share)

    rows["heating"] = np.where(
        rows["Energieträger"].eq("Fernwärme"), "central", "decentral"
    )
    return rows.groupby(["NUTS-2 Code", "sector", "heating"], as_index=False)[
        "value_TWh"
    ].sum()


def agriculture_path(scenario: str, base_year: int, years: list[int]) -> pd.Series:
    """
    UBA agriculture energy demand per year relative to the base year.

    Parameters
    ----------
    scenario
        UBA scenario, ``WAM`` or ``WEM``.
    base_year
        Year of the reference value.
    years
        Years to return.

    Returns
    -------
    :
        Ratio to the base year, linearly interpolated between the UBA years.

    Raises
    ------
    ValueError
        If the scenario is unknown or a year is outside the UBA years.
    """
    if scenario not in UBA_AGRICULTURE_PJ:
        raise ValueError(
            f"Unknown mods.demand.update_heat_nea.agriculture_scenario {scenario!r}; "
            f"use one of {sorted(UBA_AGRICULTURE_PJ)}."
        )
    path = pd.Series(UBA_AGRICULTURE_PJ[scenario])
    outside = [
        y for y in [base_year, *years] if not path.index[0] <= y <= path.index[-1]
    ]
    if outside:
        raise ValueError(f"The UBA agriculture path has no value for {outside}.")
    values = np.interp([base_year, *years], path.index, path)
    return pd.Series(values[1:] / values[0], index=years)


def agriculture_heat(
    nea: pd.DataFrame,
    base_year: int,
    efficiencies: dict[str, float],
    space_share: float,
    ddr: float,
    key: pd.Series,
    region_to_nuts2: pd.Series,
    path: pd.Series,
) -> pd.DataFrame:
    """
    Useful heat of agriculture per region and year.

    Parameters
    ----------
    nea
        NEA data in long format.
    base_year
        NEA year.
    efficiencies
        Boiler efficiencies per boiler.
    space_share
        Share of space heating in *Raumklima und Warmwasser*.
    ddr
        Degree days of the weather year relative to the NEA year; process heat
        does not depend on the weather.
    key
        Distribution key per region, applied inside each Bundesland.
    region_to_nuts2
        Mapping from region codes to NUTS2 codes.
    path
        Demand per year relative to the base year.

    Returns
    -------
    :
        ``value`` in MWh by ``year``, ``region`` and ``carrier``.
    """
    rows = _nea_rows(nea, base_year).query("Bereich == @AGRICULTURE")
    weather = np.where(
        rows["Nutzenergiekategorie"].eq(NEA_HEAT_USE),
        space_share * ddr + 1 - space_share,
        1.0,
    )
    useful = (
        rows["value_TWh"] * _efficiency(rows["Energieträger"], efficiencies) * weather
    )
    useful = useful.groupby(rows["NUTS-2 Code"]).sum()

    key = key.reindex(region_to_nuts2.index)
    if key.isna().any():
        raise ValueError(
            f"No agriculture heat key for {key.index[key.isna()].to_list()}."
        )
    share = key / key.groupby(region_to_nuts2).transform("sum")
    base = share * region_to_nuts2.map(useful).fillna(0.0) * 1e6
    result = pd.concat({year: base * ratio for year, ratio in path.items()})
    result = result.rename_axis(["year", "region"]).rename("value").reset_index()
    return result.assign(carrier=AGRICULTURE_HEAT)[
        ["year", "region", "carrier", "value"]
    ]


def recalibrate_heat_demand(
    useful: pd.DataFrame,
    heat_demand: pd.DataFrame,
    region_to_nuts2: pd.Series,
    base_year: int,
) -> pd.DataFrame:
    """
    Scale regional heat demand to the useful heat of households and services.

    Parameters
    ----------
    useful
        Output of :func:`useful_heat`.
    heat_demand
        Unsplit regional heat-demand data in MWh, the base year included.
    region_to_nuts2
        Mapping from NUTS3 region codes to NUTS2 codes.
    base_year
        Year of the useful heat, used to calculate the scaling factors.

    Returns
    -------
    :
        Recalibrated demand by year, NUTS-2 region, region, sector, and
        heating type.

    Raises
    ------
    ValueError
        If the regional heat demand has no values for the base year.
    """
    demand = heat_demand.copy()
    demand["NUTS-2 Code"] = demand["region"].map(region_to_nuts2)
    base = demand.query("year == @base_year")
    if base.empty:
        raise ValueError(f"The regional heat demand has no values for {base_year}.")
    base_demand = base.groupby("NUTS-2 Code")["value"].sum().rename("base_value")

    factors = useful.merge(base_demand, on="NUTS-2 Code")
    factors["factor"] = factors["value_TWh"] * 1e6 / factors["base_value"]

    result = demand.merge(
        factors[["NUTS-2 Code", "sector", "heating", "factor"]],
        on="NUTS-2 Code",
    )
    result["value"] *= result["factor"]
    return result[
        ["year", "NUTS-2 Code", "region", "sector", "heating", "value"]
    ].sort_values(["year", "NUTS-2 Code", "region", "sector", "heating"])


def base_year_shares(
    demand: pd.DataFrame, potential: pd.Series, base_year: int
) -> pd.DataFrame:
    """
    District-heat share per region and sector in the base year.

    The district heat of a Bundesland is distributed to its regions in
    proportion to their district-heat potential.

    Parameters
    ----------
    demand
        Output of :func:`recalibrate_heat_demand`.
    potential
        Potential share of district heat in the heat demand per region; 0 for a
        region without a network.
    base_year
        Year of the useful heat.

    Returns
    -------
    :
        Shares by region (index) and sector (columns).

    Raises
    ------
    ValueError
        If a Bundesland has district heat but no region with a potential, or a
        region would get more district heat than it needs heat.
    """
    keys = ["NUTS-2 Code", "region", "sector"]
    base = demand.query("year == @base_year")
    total = base.groupby(keys)["value"].sum()
    central = base.query("heating == 'central'").groupby(keys)["value"].sum()
    group = ["NUTS-2 Code", "sector"]
    # the Heat Map demand has the same regional distribution in both sectors
    weight = total * total.index.get_level_values("region").map(potential)
    supply = central.reindex(total.index, fill_value=0.0).groupby(group).sum()
    reachable = weight.groupby(group).sum()
    if (missing := supply[(supply > 0) & (reachable == 0)]).size:
        raise ValueError(
            "The NEA reports district heat, but no region has a network and a "
            f"potential: {missing.index.to_list()}."
        )
    scale = supply.div(reachable.where(reachable > 0)).fillna(0.0)
    share = weight.mul(scale).div(total)
    if (above := share[share >= 1]).size:
        raise ValueError(f"District heat exceeds the heat demand: {above.to_dict()}.")
    return share.droplevel("NUTS-2 Code").unstack("sector").fillna(0.0)


def national_shares(
    path: dict[int, float], base_year: int, base_share: float, years: list[int]
) -> pd.Series:
    """
    National district-heat share per year.

    Parameters
    ----------
    path
        Configured share per source year after the base year.
    base_year
        First year of the path.
    base_share
        Share in the base year.
    years
        Years to return.

    Returns
    -------
    :
        Share per year, linear between the source years.

    Raises
    ------
    ValueError
        If a year is outside the path or the path falls.
    """
    points = pd.Series({int(year): float(share) for year, share in path.items()})
    points = pd.concat([pd.Series({base_year: base_share}), points]).sort_index()
    if points.index[0] != base_year or not points.index.is_unique:
        raise ValueError(
            "mods.demand.update_heat_nea.district_heat_share must start after the "
            f"base year {base_year}."
        )
    first, last = points.index[0], points.index[-1]
    if outside := [year for year in years if not first <= year <= last]:
        raise ValueError(
            "mods.demand.update_heat_nea.district_heat_share has no value for "
            f"{outside}; it covers {first} to {last}."
        )
    if not points.is_monotonic_increasing:
        raise ValueError(
            f"The Austrian district-heat share must not fall: {points.to_dict()}."
        )
    return pd.Series(np.interp(years, points.index, points), index=years)


def regional_shares(
    total: pd.DataFrame,
    base_share: pd.Series,
    potential: pd.DataFrame,
    national: pd.Series,
) -> pd.DataFrame:
    """
    District-heat share per region and year.

    Every region moves from its share in the base year towards its potential, at
    one common rate per year that meets the national share.

    Parameters
    ----------
    total
        Heat demand by region (index) and year (columns).
    base_share
        Share per region in the base year.
    potential
        ``potential_share`` and ``area_demand_share`` per region.
    national
        National share per year.

    Returns
    -------
    :
        Shares by region (index) and year (columns).

    Raises
    ------
    ValueError
        If a share would fall or exceed the heat demand of the areas in which
        district heat is economic.
    """
    room = (potential["potential_share"] - base_share).clip(lower=0.0)
    demand = total[national.index]
    growth = national * demand.sum() - demand.mul(base_share, axis=0).sum()
    # rounding of the base share is no growth
    growth = growth.where(growth.abs() > 1e-9 * demand.sum(), 0.0)
    reachable = demand.mul(room, axis=0).sum()
    if (growth[reachable == 0] > 0).any():
        raise ValueError("No Austrian region has room for more district heat.")
    rate = (growth / reachable.where(reachable > 0)).fillna(0.0).sort_index()
    if rate.lt(0).any() or not rate.is_monotonic_increasing:
        raise ValueError(
            f"The district-heat share of a region would fall: {rate.to_dict()}."
        )
    shares = pd.DataFrame({y: base_share + r * room for y, r in rate.items()})
    limit = potential["area_demand_share"].where(room > 0, 1.0)
    above = shares.gt(limit + 1e-9, axis=0).any(axis=1)
    if above.any():
        raise ValueError(
            "District heat exceeds the heat demand of its economic areas in "
            f"{shares.index[above].to_list()}. Lower "
            "mods.demand.update_heat_nea.district_heat_share."
        )
    return shares


def allocate_heat_demand(
    total: pd.DataFrame,
    sector_shares: pd.DataFrame,
    shares: pd.DataFrame,
    urban_fraction: pd.DataFrame,
    cluster_heat_buses: bool,
) -> pd.DataFrame:
    """
    Split the heat demand into district, urban decentral and rural heat.

    As upstream, rural heat is one minus the urban fraction and urban decentral
    heat the urban fraction minus the district-heat share. New district heat
    replaces the decentral heat of both sectors in the same proportion.

    Parameters
    ----------
    total
        Heat demand with the columns ``year``, ``region``, ``sector``, ``value``.
    sector_shares
        District-heat shares of the base year by region and sector.
    shares
        District-heat shares by region and year; the first column is the base
        year.
    urban_fraction
        Urban fractions by region and year, at least the district-heat share.
    cluster_heat_buses
        Merge residential and services carriers into shared heat carriers.

    Returns
    -------
    :
        Demand by year, region, carrier, and value.
    """
    base = shares.iloc[:, 0]
    lookup = pd.MultiIndex.from_frame(total[["region", "year"]])
    share = shares.rename_axis(columns="year").stack().reindex(lookup).to_numpy()
    urban = urban_fraction.rename_axis(columns="year").stack().reindex(lookup)
    first = total["region"].map(base).to_numpy()
    by_sector = pd.MultiIndex.from_frame(total[["region", "sector"]])
    sector = sector_shares.stack().reindex(by_sector).to_numpy()
    decentral = (1 - sector) * (1 - share) / (1 - first)
    rural = decentral * (1 - urban.to_numpy()) / (1 - share)

    parts = {
        DISTRICT_HEAT: 1 - decentral,
        "urban decentral heat": decentral - rural,
        "rural heat": rural,
    }
    names = total["sector"].map({"households": "residential", "services": "services"})
    frames = []
    for carrier, part in parts.items():
        merged = cluster_heat_buses or carrier == DISTRICT_HEAT
        frames.append(
            total[["year", "region"]].assign(
                carrier=carrier if merged else names + f" {carrier}",
                value=total["value"] * part,
            )
        )
    result = pd.concat(frames, ignore_index=True)
    # a difference of equal numbers may be slightly below zero
    result["value"] = result["value"].clip(lower=0.0)
    keys = ["year", "region", "carrier"]
    return result.groupby(keys, as_index=False)["value"].sum()


def main(snakemake: Snakemake) -> None:
    """
    Read inputs, recalibrate heat demand, and write the output file.

    Parameters
    ----------
    snakemake : Snakemake
        Snakemake input, output, and parameter collections.

    Returns
    -------
    :
        Writes the recalibrated heat demand per carrier, and the Austrian
        district-heat shares and urban fractions.
    """
    shapes = gpd.read_file(snakemake.input.nuts3_shapes)
    clustering = clustering_name(snakemake.params.admin_levels)
    region_idx = "level3" if clustering.startswith("AT35") else "level2"
    shapes[f"{region_idx}_values"] = shapes[region_idx].copy()
    region_to_nuts2 = (
        shapes.query("country == 'AT'")[[region_idx, f"{region_idx}_values"]]
        .drop_duplicates()
        .set_index(region_idx)[f"{region_idx}_values"]
    )
    region_to_nuts2 = region_to_nuts2.map(lambda x: x[:4])

    params = snakemake.params
    settings = params.heat_demand
    base_year = int(settings["base_year"])
    horizons = [int(year) for year in params.planning_horizons]
    weather_years = get_snapshots(params.snapshots, params.drop_leap_day).year.unique()
    ddr = degree_day_ratio(settings["degree_days"], base_year, weather_years)

    all_efficiencies = pd.read_csv(
        snakemake.input.heating_efficiencies, index_col=[1, 0]
    ).loc[(int(params.energy_totals_year), "AT")]
    efficiencies = boiler_efficiencies(all_efficiencies, params.cluster_heat_buses)
    energy_totals = pd.read_csv(snakemake.input.energy_totals, index_col=0)
    # the same update as in the upstream prepare_sector_network
    energy_totals.update(pd.read_csv(snakemake.input.heat_totals, index_col=0))
    space_shares = space_heating_shares(energy_totals, all_efficiencies)
    logger.info(
        f"Useful heat {base_year}: boiler efficiencies {efficiencies}, space heating "
        f"shares {space_shares}, degree-day ratio {ddr:.4f}"
    )

    nea = pd.read_csv(snakemake.input.nea_at)
    result = recalibrate_heat_demand(
        useful_heat(nea, base_year, efficiencies, space_shares, ddr, COOLING_TWH),
        pd.read_csv(snakemake.input.heat_demand),
        region_to_nuts2,
        base_year,
    )
    potential = pd.read_csv(snakemake.input.district_heat_potential, index_col="region")
    # a region without a network today gets no district heat
    potential = potential[["potential_share", "area_demand_share"]].mul(
        potential["has_network"].astype(float), axis=0
    )
    sector_shares = base_year_shares(result, potential["potential_share"], base_year)
    total = result.groupby(["year", "region", "sector"], as_index=False)["value"].sum()
    by_region = total.groupby(["region", "year"])["value"].sum().unstack("year")
    at_base = total.query("year == @base_year").set_index(["region", "sector"])["value"]
    base_heat = (sector_shares.stack() * at_base).groupby("region").sum()
    base_shares = base_heat / by_region[base_year]
    national = national_shares(
        settings["district_heat_share"][settings["scenario"]],
        base_year,
        base_heat.sum() / by_region[base_year].sum(),
        sorted({base_year, *horizons}),
    )
    shares = regional_shares(
        by_region, base_shares, potential.loc[by_region.index], national
    )
    # the base year only sets the level when it is no planning horizon
    total = total.query("year in @horizons").reset_index(drop=True)
    agriculture = agriculture_heat(
        nea,
        base_year,
        efficiencies["services"],
        space_shares["services"],
        ddr,
        energy_totals["total agriculture heat"],
        region_to_nuts2,
        agriculture_path(settings["agriculture_scenario"], base_year, horizons),
    )
    urban_fraction = pd.concat(
        [
            pd.read_csv(path, index_col=0)["urban fraction"]
            for path in snakemake.input.urban_fraction
        ],
        axis=1,
        keys=horizons,
    )
    urban_fraction = urban_fraction.loc[shares.index].clip(lower=shares[horizons])
    result = allocate_heat_demand(
        total, sector_shares, shares, urban_fraction, params.cluster_heat_buses
    )
    pd.concat(
        {"district": shares[horizons], "urban": urban_fraction}, names=["fraction"]
    ).rename_axis(columns="year").stack().unstack("fraction").reset_index().to_csv(
        snakemake.output.district_heat_share, index=False
    )
    logger.info(f"National district-heat shares: {national.round(3).to_dict()}")
    result = pd.concat([result, agriculture], ignore_index=True)
    result.to_csv(snakemake.output.heat_demand, index=False)
    logger.info("Wrote recalibrated heat-demand")


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake(
            "recalibrate_heat_demand_at",
            run="AT_KN2040",
        )
    configure_logging(snakemake)
    main(snakemake)
