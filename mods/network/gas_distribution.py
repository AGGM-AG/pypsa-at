# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Austrian low-pressure gas distribution grid.

Every Austrian region with a gas distribution grid gets a low-pressure gas bus.
Decentral gas heating draws from it and biomethane upgrading feeds it; industry,
power plants and district heating plants stay on the regional gas bus. A Link
with regional vintages supplies the bus, and a compressor Link feeds surplus
biomethane back to the regional gas bus.

The base year has the existing grid only. ``add_brownfield`` carries the vintages
into later horizons and retires them via ``build_year`` + ``lifetime``; there the
optimiser decides on reinvestment.
"""

from logging import getLogger

import pandas as pd
import pypsa
from pypsa.costs import annuity
from snakemake.script import Snakemake

from mods.clustering.utils import clustering_name, combine_regions_by_clustering
from mods.constants import GAS_LOW_PRESSURE

logger = getLogger(__name__)

# Carrier of the supplying Links and their row in the technology data
GAS_DISTRIBUTION_GRID = "gas distribution grid"

# Carrier of the feed-back Links and their row in the technology data
GAS_DISTRIBUTION_COMPRESSOR = "gas distribution compressor"

# Links that draw from the low-pressure grid. Upstream names micro-CHP per heat system
_CONSUMERS = (
    "carrier in ['rural gas boiler', 'urban decentral gas boiler']"
    " | carrier.str.contains('micro gas')"
)

_BIOMETHANE = ["biogas to gas", "biogas to gas CC"]


def grid_vintages(
    capacity: pd.DataFrame, base_year: int, lifetime: int, bin_years: int
) -> pd.DataFrame:
    """
    Group the grid capacity into vintages that are in operation in the base year.

    A pipe older than its lifetime is still in operation in the base year,
    because the data lists operating capacity only. It therefore joins the
    oldest vintage that survives the base year and retires with it.

    Parameters
    ----------
    capacity
        One row per region and build year with ``region``, ``build_year`` and
        ``capacity_mw``.
    base_year
        First planning horizon; the last vintage ends in it.
    lifetime
        Lifetime of the grid in years.
    bin_years
        Length of a vintage in years. A vintage carries its last year.

    Returns
    -------
    :
        One row per region and vintage with the columns of ``capacity``.

    Raises
    ------
    ValueError
        If a build year is later than the base year.
    """
    if (capacity["build_year"] > base_year).any():
        raise ValueError(
            f"Gas distribution grid built after the base year {base_year}."
        )
    oldest = base_year - lifetime + 1
    age = base_year - capacity["build_year"].clip(lower=oldest)
    vintage = base_year - age // bin_years * bin_years
    return (
        capacity.assign(build_year=vintage)
        .groupby(["region", "build_year"], as_index=False)["capacity_mw"]
        .sum()
        .query("capacity_mw > 0")
    )


def grid_costs(
    costs: pd.DataFrame, lifetime: int, nyears: float
) -> tuple[float, float]:
    """
    Fixed costs of the existing and of the replaced grid.

    The existing grid is a sunk investment, so it pays operation and maintenance
    only. Replaced capacity also pays the annuity of its investment.

    Parameters
    ----------
    costs
        Processed technology data for the planning horizon.
    lifetime
        Lifetime of the grid in years.
    nyears
        Length of the modelled period in years.

    Returns
    -------
    :
        Cost of existing and of replaced capacity in EUR per MW and period.
    """
    grid = costs.loc[GAS_DISTRIBUTION_GRID]
    maintenance = grid["FOM"] / 100 * grid["investment"] * nyears
    replacement = annuity(grid["discount rate"], lifetime) * grid["investment"] * nyears
    return maintenance, maintenance + replacement


def add_low_pressure_buses(n: pypsa.Network, regions: pd.Index) -> None:
    """
    Add one low-pressure gas bus per region.

    Parameters
    ----------
    n
        The pre-network to modify in place.
    regions
        Regions with a gas distribution grid.
    """
    regional = n.buses.loc[regions + " gas"]
    n.add(
        "Bus",
        regions + f" {GAS_LOW_PRESSURE}",
        location=regions,
        carrier=GAS_LOW_PRESSURE,
        unit="MWh_LHV",
        country=regional["country"].to_numpy(),
        x=regional["x"].to_numpy(),
        y=regional["y"].to_numpy(),
    )


def connect_to_low_pressure(n: pypsa.Network, regions: pd.Index) -> None:
    """
    Move decentral gas heating and biomethane upgrading to the low-pressure buses.

    Links carried over from the previous horizon are already connected and keep
    their bus.

    Parameters
    ----------
    n
        The pre-network to modify in place.
    regions
        Regions with a gas distribution grid.
    """
    low_pressure = dict(zip(regions + " gas", regions + f" {GAS_LOW_PRESSURE}"))
    consumers = n.links.query(_CONSUMERS).index
    n.links.loc[consumers, "bus0"] = n.links.loc[consumers, "bus0"].replace(
        low_pressure
    )
    biomethane = n.links.query("carrier in @_BIOMETHANE").index
    n.links.loc[biomethane, "bus1"] = n.links.loc[biomethane, "bus1"].replace(
        low_pressure
    )


def remove_stand_in(n: pypsa.Network, year: int, stand_in: float) -> None:
    """
    Take the upstream stand-in cost off the consumers of the low-pressure buses.

    Upstream adds the electricity distribution grid cost to decentral gas
    heating, but only to the expandable Links of a horizon: existing Links of the
    base year are added later, and carried-over Links are already corrected.

    Parameters
    ----------
    n
        The pre-network to modify in place.
    year
        Planning horizon.
    stand_in
        Cost that upstream added, in EUR per MW and period.

    Raises
    ------
    ValueError
        If a Link costs less than the stand-in, so upstream did not add it.
    """
    low_pressure = n.buses.query("carrier == @GAS_LOW_PRESSURE").index  # noqa: F841
    new = n.links.query(
        f"bus0 in @low_pressure & build_year == @year & p_nom_extendable & ({_CONSUMERS})"
    )
    if (new["capital_cost"] < stand_in).any():
        raise ValueError(
            "Decentral gas heating costs less than the distribution grid stand-in. "
            "Check insert_gas_distribution_costs in prepare_sector_network."
        )
    n.links.loc[new.index, "capital_cost"] -= stand_in


def add_grid_links(
    n: pypsa.Network, table: pd.DataFrame, capital_cost: float, lifetime: int
) -> None:
    """
    Add Links from the regional gas bus to the low-pressure bus.

    Parameters
    ----------
    n
        The pre-network to modify in place.
    table
        One row per Link with ``region``, ``build_year`` and ``capacity_mw``. A
        missing capacity makes the Link expandable.
    capital_cost
        Fixed cost in EUR per MW and period.
    lifetime
        Lifetime of the grid in years.
    """
    region = pd.Index(table["region"])
    names = region + f" {GAS_DISTRIBUTION_GRID}-" + table["build_year"].astype(str)
    n.add(
        "Link",
        names,
        bus0=region + " gas",
        bus1=region + f" {GAS_LOW_PRESSURE}",
        carrier=GAS_DISTRIBUTION_GRID,
        location=region,
        p_nom=table["capacity_mw"].fillna(0).to_numpy(),
        p_nom_extendable=table["capacity_mw"].isna().to_numpy(),
        capital_cost=capital_cost,
        build_year=table["build_year"].to_numpy(),
        lifetime=lifetime,
        # custom attribute of PyPSA-Eur; NaN would break the solve constraints
        reversed=False,
    )


def add_compressor_links(
    n: pypsa.Network, regions: pd.Index, costs: pd.DataFrame, year: int
) -> None:
    """
    Add expandable compressor Links from the low-pressure to the regional gas bus.

    Parameters
    ----------
    n
        The pre-network to modify in place.
    regions
        Regions with a gas distribution grid.
    costs
        Processed technology data for the planning horizon.
    year
        Planning horizon.
    """
    compressor = costs.loc[GAS_DISTRIBUTION_COMPRESSOR]
    n.add(
        "Link",
        regions + f" {GAS_DISTRIBUTION_COMPRESSOR}-{year}",
        bus0=regions + f" {GAS_LOW_PRESSURE}",
        bus1=regions + " gas",
        bus2=regions,
        efficiency2=-compressor["electricity-input"],
        carrier=GAS_DISTRIBUTION_COMPRESSOR,
        location=regions,
        p_nom_extendable=True,
        capital_cost=compressor["capital_cost"],
        build_year=year,
        lifetime=compressor["lifetime"],
        reversed=False,
    )


def _read_grid(snakemake: Snakemake) -> pd.DataFrame:
    """Read the grid capacity per region and build year at the model regions."""
    grid = pd.read_csv(snakemake.input.gas_distribution_grid, comment="#")
    clustering = clustering_name(snakemake.params.admin_levels)
    return pd.concat(
        combine_regions_by_clustering(
            vintage.set_index("region")[["capacity_mw"]], clustering
        )
        .rename_axis("region")
        .reset_index()
        .assign(build_year=build_year)
        for build_year, vintage in grid.groupby("build_year")
    )


def add_gas_distribution_grid(
    n: pypsa.Network, snakemake: Snakemake, costs: pd.DataFrame
) -> None:
    """
    Add the Austrian gas distribution grid.

    Regions without a distribution grid in the data keep the upstream connection
    and its stand-in cost. With ``mods: gas_distribution_grid_AT: enable: false``
    the network stays as upstream builds it.

    Parameters
    ----------
    n
        The pre-network to modify in place.
    snakemake
        The Snakemake workflow object providing the grid data, the params and the
        planning horizon.
    costs
        Processed technology data for the planning horizon.
    """
    config = snakemake.params.mods["gas_distribution_grid_AT"]
    if not config["enable"]:
        logger.info("Skipping the Austrian gas distribution grid (disabled in config).")
        return

    year = int(snakemake.wildcards.horizon)
    base_year = min(int(h) for h in snakemake.params.planning_horizons)
    lifetime = config["lifetime"]
    nyears = n.snapshot_weightings["objective"].sum() / 8760
    existing_cost, new_cost = grid_costs(costs, lifetime, nyears)

    grid = _read_grid(snakemake)
    regions = pd.Index(grid["region"].unique(), name="region")

    add_low_pressure_buses(n, regions)
    connect_to_low_pressure(n, regions)

    sector = snakemake.params.sector
    if sector["gas_distribution_grid"]:
        stand_in = (
            costs.at["electricity distribution grid", "capital_cost"]
            * sector["gas_distribution_grid_cost_factor"]
        )
        remove_stand_in(n, year, stand_in)

    if year == base_year:
        vintages = grid_vintages(grid, base_year, lifetime, config["vintage_years"])
        add_grid_links(n, vintages, existing_cost, lifetime)
        logger.info(
            f"Added {vintages['capacity_mw'].sum():.0f} MW gas distribution grid in "
            f"{len(regions)} Austrian regions."
        )
        return

    reinvestment = pd.DataFrame(
        {"region": regions, "build_year": year, "capacity_mw": float("nan")}
    )
    add_grid_links(n, reinvestment, new_cost, lifetime)
    add_compressor_links(n, regions, costs, year)
