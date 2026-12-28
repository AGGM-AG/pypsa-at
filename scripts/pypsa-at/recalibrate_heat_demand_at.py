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
agriculture heat the UBA agriculture path.
"""

import logging

import geopandas as gpd
import numpy as np
import pandas as pd
from snakemake.script import Snakemake

from mods.demand.electricity import (
    NEA_ELECTRICITY,
    NEA_HEAT_USE,
    NEA_OTHER_USES,
    NEA_PROCESS_HEAT_USES,
)
from mods.demand.heat_demand import (
    AGRICULTURE_HEAT,
    boiler_efficiencies,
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
    totals = energy_totals[energy_totals.index.str.startswith("AT")].sum()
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
    rows = nea[
        nea["year"].eq(base_year) & nea["Bereich"].isin([*SECTORS, AGRICULTURE])
    ].copy()
    known_uses = {NEA_HEAT_USE, *NEA_PROCESS_HEAT_USES, *NEA_OTHER_USES}
    if unknown := set(rows["Nutzenergiekategorie"]) - known_uses:
        raise ValueError(f"Unknown NEA useful-energy categories: {sorted(unknown)}.")
    heat = rows["Nutzenergiekategorie"].isin([NEA_HEAT_USE, *NEA_PROCESS_HEAT_USES])
    rows = rows[heat]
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
    rows = _nea_rows(nea, base_year)
    rows = rows[
        rows["Bereich"].isin(SECTORS) & rows["Nutzenergiekategorie"].eq(NEA_HEAT_USE)
    ].copy()
    if rows.empty:
        raise ValueError(
            f"The NEA dataset has no household or service heat demand for {base_year}."
        )
    rows["sector"] = rows["Bereich"].map(SECTORS)
    value = rows["value_TWh"].astype(float)

    for sector, energy in cooling.items():
        electric = rows["sector"].eq(sector) & rows["Energieträger"].eq(NEA_ELECTRICITY)
        total = value[electric].sum()
        if energy > total:
            raise ValueError(
                f"Cooling of {sector} ({energy} TWh) exceeds the NEA electricity "
                f"for heat and cooling ({total} TWh)."
            )
        if energy:
            value[electric] *= 1 - energy / total

    for sector in rows["sector"].unique():
        mask = rows["sector"].eq(sector)
        share = space_shares[sector]
        value[mask] *= _efficiency(rows["Energieträger"][mask], efficiencies[sector])
        value[mask] *= share * ddr + 1 - share

    rows["value_TWh"] = value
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
            f"Unknown mods.heat_demand.agriculture_scenario {scenario!r}; "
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
    rows = _nea_rows(nea, base_year)
    rows = rows[rows["Bereich"].eq(AGRICULTURE)]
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
    base = demand.loc[demand["year"].eq(base_year)]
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


def redistribute_central_heat(
    result: pd.DataFrame,
    urban_fraction: pd.DataFrame,
    region_to_nuts2: pd.Series,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Redistribute central heat by urban-weighted regional demand.

    Central heat is preserved per NUTS2 region and sector. Decentral heat is
    adjusted so total heat demand per region and sector remains unchanged.

    If all urban fractions in a NUTS-2 sector group are zero, the
    central-demand share is used as the fallback allocation fraction.

    Parameters
    ----------
    result
        Recalibrated demand.
    urban_fraction
        Wide urban fractions indexed by region.
    region_to_nuts2
        Mapping from regional codes to NUTS-2 codes.

    Returns
    -------
    :
        Adjusted demand and long urban fractions.
    """
    fractions = urban_fraction.rename_axis(index="region", columns="year")
    fractions = fractions.stack().rename("urban_fraction").reset_index()
    weights = result.groupby(["year", "region", "sector"], as_index=False)[
        "value"
    ].sum()
    weights = weights.rename(columns={"value": "sectoral_totals"})
    weights["NUTS-2 Code"] = weights["region"].map(region_to_nuts2)
    weights["nuts2_totals"] = weights.groupby(
        ["year", "NUTS-2 Code", "sector"], as_index=False
    )["sectoral_totals"].transform("sum")

    weights["share"] = weights["sectoral_totals"] / weights["nuts2_totals"]

    weights = weights.merge(fractions, on=["year", "region"], how="left")

    central_mask = result["heating"].eq("central")
    regional_sector_totals = result.groupby(["year", "region", "sector"])["value"].sum()
    central_totals = (
        result.loc[central_mask]
        .groupby(["year", "NUTS-2 Code", "sector"], as_index=False)["value"]
        .sum()
        .rename(columns={"value": "central_total"})
    )
    central_totals = central_totals.merge(
        weights[
            [
                "year",
                "NUTS-2 Code",
                "region",
                "sector",
                "nuts2_totals",
                "share",
                "urban_fraction",
            ]
        ],
        on=["year", "sector", "NUTS-2 Code"],
    )
    central_totals["nuts2_urban_fraction"] = central_totals.groupby(
        ["year", "NUTS-2 Code", "sector"]
    )["urban_fraction"].transform("sum")
    central_totals.loc[
        central_totals["nuts2_urban_fraction"] == 0, "urban_fraction"
    ] = (
        central_totals.loc[central_totals["nuts2_urban_fraction"] == 0, "central_total"]
        / central_totals.loc[
            central_totals["nuts2_urban_fraction"] == 0, "nuts2_totals"
        ]
    )
    urban_fraction_unstacked = central_totals[
        ["sector", "year", "region", "urban_fraction"]
    ].copy()
    central_totals["weight"] = (
        central_totals["share"] * central_totals["urban_fraction"]
    )
    central_totals["weight"] /= central_totals.groupby(
        ["year", "NUTS-2 Code", "sector"]
    )["weight"].transform("sum")

    central_totals["target_central"] = (
        central_totals["central_total"] * central_totals["weight"]
    )
    central_keys = ["year", "region", "sector"]
    central_totals = central_totals.sort_values(central_keys)
    target_central = central_totals.set_index(central_keys)["target_central"]

    central_rows = result.loc[central_mask, central_keys]
    central_values = target_central.reindex(pd.MultiIndex.from_frame(central_rows))
    result.loc[central_mask, "value"] = central_values.to_numpy()

    target_decentral = regional_sector_totals - target_central.reindex(
        regional_sector_totals.index, fill_value=0
    )
    if (target_decentral < 0).any():
        logger.warning(
            "Clipping below zero decentral heating values resulting in inconsistent demand."
        )
    target_decentral = target_decentral.clip(lower=0)

    decentral_mask = result["heating"].eq("decentral")
    decentral_rows = result.loc[decentral_mask, central_keys]
    decentral_values = target_decentral.reindex(
        pd.MultiIndex.from_frame(decentral_rows)
    )
    result.loc[decentral_mask, "value"] = decentral_values.to_numpy()

    return result.drop(columns="NUTS-2 Code"), urban_fraction_unstacked


def allocate_heat_demand(
    demand: pd.DataFrame,
    urban_fraction: pd.DataFrame,
    cluster_heat_buses: bool,
) -> pd.DataFrame:
    """
    Allocate recalibrated demand to urban, rural, and central heat carriers.

    Parameters
    ----------
    demand
        Recalibrated demand by year, region, sector, and heating type.
    urban_fraction
        Long urban fractions.
    cluster_heat_buses
        Merge residential and services carriers into shared heat carriers.

    Returns
    -------
    :
        Demand by year, region, carrier, and value.
    """
    demand = demand.merge(urban_fraction, on=["region", "year", "sector"])

    central = (
        demand.loc[demand["heating"].eq("central")]
        .groupby(["year", "region"], as_index=False)["value"]
        .sum()
        .assign(carrier="urban central heat")
    )

    decentral = demand.loc[demand["heating"].eq("decentral")].copy()
    urban = decentral.assign(
        value=decentral["value"] * decentral["urban_fraction"],
        carrier=decentral["sector"].map(
            {
                "households": "residential urban decentral heat",
                "services": "services urban decentral heat",
            }
        ),
    )
    rural = decentral.assign(
        value=decentral["value"] * (1 - decentral["urban_fraction"]),
        carrier=decentral["sector"].map(
            {
                "households": "residential rural heat",
                "services": "services rural heat",
            }
        ),
    )

    result = pd.concat([central, urban, rural], ignore_index=True)[
        ["year", "region", "carrier", "value"]
    ]

    if cluster_heat_buses:
        result.loc[:, "carrier"] = result["carrier"].replace(
            {
                "residential rural heat": "rural heat",
                "services rural heat": "rural heat",
                "residential urban decentral heat": "urban decentral heat",
                "services urban decentral heat": "urban decentral heat",
            }
        )
        result = result.groupby(
            ["year", "region", "carrier"], as_index=False
        ).value.sum()
    return result.sort_values(["year", "region", "carrier"])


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
        Writes recalibrated carrier-level heat demand and Austrian urban
        fractions to the configured outputs.
    """
    shapes = gpd.read_file(snakemake.input.nuts3_shapes)
    modify_nuts3_shapes = snakemake.params.modify_nuts3_shapes
    region_idx = "level3" if modify_nuts3_shapes.startswith("AT35") else "level2"
    shapes[f"{region_idx}_values"] = shapes[region_idx].copy()
    region_to_nuts2 = (
        shapes.loc[shapes["country"].eq("AT"), [region_idx, f"{region_idx}_values"]]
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
    # the base year only sets the level when it is no planning horizon
    result = result[result["year"].isin(horizons)].reset_index(drop=True)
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
    result, urban_fraction_unstacked = redistribute_central_heat(
        result, urban_fraction, region_to_nuts2
    )
    result = allocate_heat_demand(
        result,
        urban_fraction_unstacked,
        snakemake.params.cluster_heat_buses,
    )
    urban_fraction_at = (
        urban_fraction_unstacked.groupby(["year", "region"], as_index=False)[
            "urban_fraction"
        ]
        .mean()
        .pivot(index="region", columns="year", values="urban_fraction")
    )
    urban_fraction_at.to_csv(snakemake.output.urban_fraction_at)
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
