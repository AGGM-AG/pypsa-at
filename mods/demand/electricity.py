# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Electricity demand update module."""

import logging
import zipfile
from pathlib import Path
from typing import Any

import pandas as pd
import pypsa
from snakemake.script import Snakemake

from mods.clustering.utils import map_at_nuts3_to_nuts2
from mods.constants import (
    NEA_BASE_LOAD_SECTORS,
    NEA_ELECTRICITY,  # noqa: F401  (used in a query)
    NEA_HEAT_USE,
    NEA_PROCESS_HEAT_USES,
)
from mods.demand.annual import region_by_load

logger = logging.getLogger(__name__)


#: Last load year whose measured load holds no relevant EV charging.
LAST_LOAD_YEAR_WITHOUT_EVS = 2018


def base_load_year(n: pypsa.Network, load: dict[str, Any]) -> int:
    """
    Return the calendar year of the measured electricity load.

    Parameters
    ----------
    n
        The network, whose snapshots are in the weather year.
    load
        The ``load`` block of the configuration.

    Returns
    -------
    :
        ``load: fixed_year`` if it is set, otherwise the snapshot year.
    """
    return int(load["fixed_year"] or n.snapshots[0].year)


def _sectoral_energies(pwet: pd.DataFrame) -> pd.DataFrame:
    """
    Compose the annual electricity per node and base-load carrier.

    Parameters
    ----------
    pwet
        The population weighted energy totals in TWh.

    Returns
    -------
    :
        Electricity in TWh per node (index) and base-load carrier (columns).

    Raises
    ------
    ValueError
        If a sectoral energy is negative beyond numerical errors, because the
        source data are then inconsistent.
    """
    energies = pd.DataFrame(
        {
            "electricity for residential": (
                pwet["electricity residential"]
                - pwet["electricity residential space"]  # heat already deducted
                - pwet["electricity residential water"]  # heat already deducted
            ),
            "electricity for services": (
                pwet["electricity services"]
                - pwet["electricity services space"]  # heat already deducted
                - pwet["electricity services water"]  # heat already deducted
            ),
            "electricity for road": pwet["electricity road"],
            "electricity for rail": pwet["electricity rail"],
            "agriculture electricity": pwet["total agriculture electricity"],
        }
    )
    # deducting the heat can leave numerical errors, far below 1 MWh (1e-6 TWh)
    negative = energies.stack().loc[lambda energy: energy < -1e-6]
    if not negative.empty:
        amounts = ", ".join(
            f"{node} '{carrier}' {energy:.3f} TWh"
            for (node, carrier), energy in negative.items()
        )
        raise ValueError(f"Negative sectoral electricity in the base load: {amounts}")
    return energies.clip(lower=0)


def road_electricity_of_load_year(
    pop_weighted_energy_totals: pd.DataFrame,
    energy_totals: pd.DataFrame,
    pop_layout: pd.DataFrame,
    load_year: int,
    nyears: float,
) -> pd.DataFrame:
    """
    Set the road electricity to the statistical value of the load year.

    The energy totals of one reference year serve every load year. EV charging
    grew about fivefold from 2019 to 2023, so the reference year would deduct
    far too much from an earlier load. Up to 2018 nothing is deducted and the
    totals stay as they are, so all sector shares are from the same year.

    Parameters
    ----------
    pop_weighted_energy_totals
        The energy totals per node in TWh of the modelled period.
    energy_totals
        The annual energy totals in TWh, indexed by ``country`` and ``year``.
    pop_layout
        The country ``ct`` and its population share ``fraction`` per node.
    load_year
        The calendar year of the measured load, see :func:`base_load_year`.
    nyears
        The number of modelled years.

    Returns
    -------
    :
        The energy totals with the road electricity of the load year. Nodes
        of countries without data for that year keep the reference year.
    """
    if load_year <= LAST_LOAD_YEAR_WITHOUT_EVS:
        return pop_weighted_energy_totals

    by_country = energy_totals.query("year == @load_year")["electricity road"]
    by_country = by_country.droplevel("year").dropna()
    road = pop_layout["ct"].map(by_country) * pop_layout["fraction"] * nyears
    if (missing := pop_layout.loc[road.isna(), "ct"].unique()).size:
        logger.warning(
            f"No road electricity for the load year {load_year} in {list(missing)}, "
            "using the reference year of the energy totals."
        )
    reference = pop_weighted_energy_totals["electricity road"]
    return pop_weighted_energy_totals.assign(
        **{"electricity road": road.reindex(reference.index).fillna(reference)}
    )


def _deduct_road_electricity(
    base_load: pd.DataFrame, road: pd.Series, weightings: pd.Series
) -> pd.DataFrame:
    """
    Remove measured EV charging from the base load.

    The EV Loads carry this energy. The statistical energy is deducted, not the
    road share of the measured load, because the shares are scaled up to the
    measured load and would remove demand of other sectors too.

    Parameters
    ----------
    base_load
        The base load per snapshot and node in MW.
    road
        The road electricity per node in TWh.
    weightings
        The snapshot weightings in hours.

    Returns
    -------
    :
        The reduced base load, with an unchanged profile.

    Raises
    ------
    ValueError
        If the road electricity of a node exceeds its base load.
    """
    share = road * 1e6 / base_load.mul(weightings, axis="index").sum()
    if not (exceeding := share[share > 1]).empty:
        raise ValueError(
            f"Road electricity exceeds the base load of {exceeding.index.to_list()}."
        )
    logger.info(f"Deducted {road.sum():.2f} TWh road electricity from the base load.")
    return base_load.mul(1 - share, axis="columns")


def base_load_load_splitting(
    n: pypsa.Network, pop_weighted_energy_totals: pd.DataFrame, load_year: int
) -> None:
    """
    Split the electricity base load into sectoral components.

    The base load time series of every node is distributed without
    remainder into sectoral Loads, using weights normalised over the
    sectoral energies from the JRC-IDEES based energy totals. All parts
    keep the measured ENTSO-E profile shape and sum up to the original
    base load, so grid losses and the statistical gap between measured
    load and the JRC-IDEES bottom-up totals are distributed across
    the sectors.

    The sectoral energies are composed as follows:

    - ``electricity for residential`` and ``electricity for services``
      exclude the space and water heating amounts, because those are
      already deducted from the base load in ``build_heat_demand()``.
    - ``electricity for road`` uses the aggregate ``electricity road``
      column, which includes the PHEV electricity share missing from
      the granular vehicle-class columns.
    - ``electricity for rail`` covers rail passenger and freight.
    - the ``total agriculture electricity`` share replaces the flat
      ``agriculture electricity`` Loads added in ``add_agriculture()``
      with a profiled time series. This avoids double counting the
      demand, which would occur if the amount stayed in the base load
      next to the flat Loads.

    A load year after 2018 contains relevant EV charging, which the EV Loads
    carry already. Its road electricity is deducted from the base load and no
    ``electricity for road`` Load is added. Up to 2018 the road Load is a
    label for a part of the measured load.

    The original base load components are removed from the network,
    because their demand is fully distributed to the sectoral Loads.

    Parameters
    ----------
    n
        The Network during ``prepare_sector_network``.
    pop_weighted_energy_totals
        The population weighted energy totals in TWh of the modelled period.
    load_year
        The calendar year of the measured load, see :func:`base_load_year`.

    Returns
    -------
    :
        Updates the network in place.

    Raises
    ------
    ValueError
        If the nodes of the base load and the energy totals differ, if a node
        has no or a negative sectoral energy, or if a node has no agriculture
        Load.
    """
    pwet = pop_weighted_energy_totals
    nodes = pwet.index

    base_load_idx = n.loads.query("carrier == 'electricity'").index
    base_load = n.loads_t["p_set"][base_load_idx]

    # sanity check: both indices contain the same entries
    if not (differences := base_load.columns.symmetric_difference(nodes)).empty:
        raise ValueError(
            f"Electricity base load and energy totals indices are not identical: {differences}"
        )

    # n.add requires p_set columns to match the passed names positionally
    base_load = base_load[nodes]

    weightings = n.snapshot_weightings.generators
    sector_energies = _sectoral_energies(pwet)
    if load_year > LAST_LOAD_YEAR_WITHOUT_EVS:
        road = sector_energies.pop("electricity for road")
        base_load = _deduct_road_electricity(base_load, road, weightings)

    weights = sector_energies.div(sector_energies.sum(axis="columns"), axis="index")

    # sanity check: 0/0 yields NaN weights for nodes without any sectoral energy
    if not (invalid := weights[weights.isna().any(axis="columns")]).empty:
        raise ValueError(
            f"Nodes without any sectoral energy: {invalid.index.to_list()}"
        )

    # distribute the base load without remainder: all parts keep the ENTSO-E
    # profile. No need to register the new carriers because
    # add_missing_carriers() runs at the end of prepare_sector_network.py.
    new_load_carriers = weights.columns.drop("agriculture electricity")
    for carrier in new_load_carriers:
        n.add(
            "Load",
            nodes,
            suffix=f" {carrier}",
            bus=n.loads.loc[nodes, "bus"],
            carrier=carrier,
            p_set=base_load.mul(weights[carrier], axis="columns"),
        )

    # the agriculture share replaces the flat Loads from add_agriculture():
    # a time-varying p_set takes precedence over the static value
    agriculture_loads = nodes + " agriculture electricity"
    if not (missing := agriculture_loads.difference(n.loads.index)).empty:
        raise ValueError(f"Missing agriculture electricity Loads: {missing}")
    agriculture_profile = base_load.mul(
        weights["agriculture electricity"], axis="columns"
    )
    agriculture_profile.columns = agriculture_loads

    # the profiled shares intentionally rescale the agriculture demand to the
    # measured base load: factor = measured base energy / JRC bottom-up total
    profile_energy = agriculture_profile.mul(weightings, axis="index").sum()
    flat_energy = n.loads.loc[agriculture_loads, "p_set"] * weightings.sum()
    rescaling = (profile_energy / flat_energy).round(2)
    logger.info(
        "Replaced flat agriculture electricity Loads with profiled shares; "
        f"energy rescaling factors (measured/JRC): min {rescaling.min()}, "
        f"median {rescaling.median()}, max {rescaling.max()}"
    )

    n.loads_t["p_set"][agriculture_loads] = agriculture_profile
    n.loads.loc[agriculture_loads, "p_set"] = 0.0

    # the base load is fully distributed to the sectoral Loads; skipped
    # nodes keep their base load Load components
    n.remove("Load", nodes)

    logger.info(
        f"Split the electricity base load into sectoral Loads {list(new_load_carriers)}"
        " and moved the 'agriculture electricity' share onto the existing Loads."
    )


# =============================================================================
# Austrian base load regionalisation (issue pypsa-at-planning#300)
# =============================================================================

#: NEA categories excluded from the target of a carrier, because the heat Loads
#: contain them and heat pumps and resistive heaters supply them. Process heat of
#: households and services is no heat Load, so its electricity stays in the base
#: load; the agriculture heat Load includes process heat. Cooling inside
#: "Raumklima und Warmwasser" is a known gap.
NEA_HEAT_EXCLUDED_USES = {
    "electricity for residential": (NEA_HEAT_USE,),
    "electricity for services": (NEA_HEAT_USE,),
    "agriculture electricity": (NEA_HEAT_USE, *NEA_PROCESS_HEAT_USES),
}

#: CSV inside the Energiemosaik data package with energy use by purpose
#: and sector per municipality.
ENERGIEMOSAIK_FILE = "7_AT_EVnachVZETDetailNutz.csv"

#: Energiemosaik columns used as the NUTS3 distribution key of a carrier.
#: The "Motoren / Elektrogeräte" purpose is the closest proxy for
#: non-heating electricity, since the package has no carrier split.
ENERGIEMOSAIK_COLUMNS = {
    "electricity for residential": "Energieverbrauch Motoren / Elektrogeräte Wohnen (MWh / a)",
    "electricity for services": "Energieverbrauch Motoren / Elektrogeräte Dienstleistungen (MWh / a)",
    "agriculture electricity": "Energieverbrauch Motoren / Elektrogeräte Land- und Forstwirtschaft (MWh / a)",
}


def nea_parent(region: str) -> str:
    """
    Return the NEA Bundesland (NUTS2) code of an Austrian model region.

    Parameters
    ----------
    region
        Austrian NUTS2 or NUTS3 model region code, e.g. ``"AT125"`` or
        ``"AT12"``. Osttirol (``"AT333"``) belongs to Tirol (``"AT33"``).

    Returns
    -------
    :
        The NUTS2 code used in the NEA dataset.

    Raises
    ------
    ValueError
        If the region is not an Austrian region.
    """
    if not region.startswith("AT"):
        raise ValueError(f"Cannot determine the NEA Bundesland for region {region!r}.")
    return region[:4]


def nea_base_load_targets(nea: pd.DataFrame, source_year: int) -> pd.DataFrame:
    """
    Aggregate the NEA electricity demand per Bundesland and base-load carrier.

    Parameters
    ----------
    nea
        Stacked NEA data in long format (``build_nea_at`` output).
    source_year
        NEA year to use.

    Returns
    -------
    :
        Electricity demand in TWh per year, indexed by NUTS2 code with one
        column per base-load carrier. Space heating, hot water and cooling
        electricity is excluded for households and services, all electricity
        for heat for agriculture.

    Raises
    ------
    ValueError
        If the NEA dataset has no electricity rows for the source year.
    """
    electricity = nea.query(
        "Energieträger == @NEA_ELECTRICITY and year == @source_year"
    )
    if electricity.empty:
        raise ValueError(
            f"The NEA dataset has no electricity demand for source year {source_year}. "
            f"Available years: {sorted(nea['year'].unique())}."
        )
    targets = {}
    for carrier, sector in NEA_BASE_LOAD_SECTORS.items():
        excluded = NEA_HEAT_EXCLUDED_USES.get(carrier, ())  # noqa: F841
        rows = electricity.query(
            "Bereich == @sector and Nutzenergiekategorie not in @excluded"
        )
        targets[carrier] = rows.groupby("NUTS-2 Code")["value_TWh"].sum()
    targets = pd.DataFrame(targets).fillna(0.0)
    targets.index.name = "parent"
    return targets


def read_energiemosaik(archive: str | Path) -> pd.DataFrame:
    """
    Read the municipality electricity proxies from the Energiemosaik package.

    Parameters
    ----------
    archive
        Path to ``Energiemosaik_Datenpaket_AT.zip``.

    Returns
    -------
    :
        Annual energy in MWh indexed by municipality code (``Gemeindecode``)
        with one column per carrier in :data:`ENERGIEMOSAIK_COLUMNS`, plus
        the ``district`` code used as mapping fallback.
    """
    with zipfile.ZipFile(archive) as package, package.open(ENERGIEMOSAIK_FILE) as csv:
        data = pd.read_csv(csv, sep=";", encoding="cp1252", index_col=0)
    if missing := set(ENERGIEMOSAIK_COLUMNS.values()) - set(data.columns):
        raise ValueError(
            f"Energiemosaik file {ENERGIEMOSAIK_FILE} lacks columns {missing}."
        )
    data = data.set_index(data["Gemeindecode"].astype(int))
    proxies = data[list(ENERGIEMOSAIK_COLUMNS.values())].rename(
        columns={v: k for k, v in ENERGIEMOSAIK_COLUMNS.items()}
    )
    return proxies.assign(district=data["Bezirkscode"].astype(int))


def municipality_regions(register: pd.DataFrame, nuts3_regions: bool) -> pd.Series:
    """
    Map Austrian municipality codes to model regions.

    Parameters
    ----------
    register
        Statistik Austria municipality register (``build_statistik_at_regions_at``
        output) with ``municipality_code`` and ``nuts3_code`` columns.
    nuts3_regions
        ``True`` if the Austrian model regions are NUTS3 regions, ``False``
        for NUTS2 regions (AT10 clustering, Osttirol kept separate).

    Returns
    -------
    :
        Model region indexed by integer municipality code.
    """
    rows = register.dropna(subset=["municipality_code"]).drop_duplicates(
        "municipality_code"
    )
    regions = rows.set_index(rows["municipality_code"].astype(int))["nuts3_code"]
    if not nuts3_regions:
        regions = regions.map(map_at_nuts3_to_nuts2)
    return regions.rename("region")


def district_regions(register: pd.DataFrame, nuts3_regions: bool) -> pd.Series:
    """
    Map Austrian district codes to the model region holding most of their population.

    Municipalities merged or renamed after the Energiemosaik data year are
    missing from the current register; their district still identifies the
    model region.

    Parameters
    ----------
    register
        Statistik Austria municipality register with ``district_code``,
        ``nuts3_code`` and ``population`` columns.
    nuts3_regions
        ``True`` for NUTS3 model regions, ``False`` for NUTS2 regions.

    Returns
    -------
    :
        Model region indexed by integer district code.
    """
    rows = register.dropna(subset=["district_code"])
    population = (
        rows.groupby([rows["district_code"].astype(int), "nuts3_code"])["population"]
        .sum()
        .reset_index()
        # nuts3_code as secondary key keeps the choice deterministic on ties
        .sort_values(["population", "nuts3_code"])
        .drop_duplicates("district_code", keep="last")
    )
    regions = population.set_index("district_code")["nuts3_code"]
    if not nuts3_regions:
        regions = regions.map(map_at_nuts3_to_nuts2)
    return regions.rename("region")


def aggregate_energiemosaik(
    energiemosaik: pd.DataFrame,
    regions: pd.Series,
    fallback_regions: pd.Series | None = None,
) -> pd.DataFrame:
    """
    Sum the municipality electricity proxies per model region.

    Parameters
    ----------
    energiemosaik
        Output of :func:`read_energiemosaik`.
    regions
        Output of :func:`municipality_regions`.
    fallback_regions
        Output of :func:`district_regions`, used for municipalities that are
        missing from ``regions``.

    Returns
    -------
    :
        Annual energy in MWh per model region and carrier.

    Raises
    ------
    ValueError
        If municipalities cannot be mapped to a model region.
    """
    region = pd.Series(energiemosaik.index.map(regions), index=energiemosaik.index)
    if (
        unmapped := energiemosaik.index[region.isna()]
    ).size and fallback_regions is not None:
        region[unmapped] = energiemosaik.loc[unmapped, "district"].map(fallback_regions)
        logger.warning(
            f"Mapped {unmapped.size} Energiemosaik municipalities missing from the "
            f"register via their district: {unmapped.to_list()[:10]}"
        )
    if (unmapped := energiemosaik.index[region.isna()]).size:
        raise ValueError(
            f"{unmapped.size} Energiemosaik municipalities have no model region: "
            f"{unmapped.to_list()[:10]}"
        )
    return energiemosaik.drop(columns="district").groupby(region.to_numpy()).sum()


def build_base_load_table(targets: pd.DataFrame, keys: pd.DataFrame) -> pd.DataFrame:
    """
    Distribute the Bundesland targets to model regions with the given keys.

    Parameters
    ----------
    targets
        Output of :func:`nea_base_load_targets`.
    keys
        Distribution key values per Austrian model region (index) and
        carrier (columns). Keys are normalised inside each Bundesland, so
        any positive quantity works (energy, population).

    Returns
    -------
    :
        Long table with ``region``, ``carrier`` and ``value_TWh`` columns.
        The values of every carrier sum to the NEA target.

    Raises
    ------
    ValueError
        If keys or targets do not cover the same Bundesländer and carriers.
    """
    keys = keys.reindex(columns=targets.columns)
    if keys.isna().any().any():
        raise ValueError(
            f"Distribution keys are missing for {keys.columns[keys.isna().any()].to_list()}."
        )
    parents = keys.index.map(nea_parent)
    if missing := set(parents) - set(targets.index):
        raise ValueError(
            f"No NEA target for the Bundesland of regions {sorted(missing)}."
        )
    if missing := set(targets.index) - set(parents):
        raise ValueError(f"No model region for NEA Bundesländer {sorted(missing)}.")
    weights = keys.div(keys.groupby(parents).transform("sum"))
    if weights.isna().any().any():
        raise ValueError(
            "A Bundesland has zero distribution key for at least one carrier."
        )
    values = weights.mul(targets.reindex(parents).to_numpy())
    table = (
        values.rename_axis(index="region", columns="carrier")
        .stack()
        .rename("value_TWh")
    )
    return table.reset_index().sort_values(["carrier", "region"], ignore_index=True)


def remove_austrian_road_electricity(n: pypsa.Network, snakemake: Snakemake) -> None:
    """
    Remove the Austrian road Loads when the EV Loads carry the NEA road demand.

    Without the NEA transport demand the road Loads stay: the NEA counts more
    road electricity (2.5 TWh in 2025, trams and metro included) than the road
    and EV Loads hold together.

    Parameters
    ----------
    n
        The pre-network to be modified in place.
    snakemake
        The Snakemake workflow object providing params.

    Returns
    -------
    :
        Updates the network in place.
    """
    if not snakemake.params.use_nea_transport_demand:
        return

    is_at = region_by_load(n).str.startswith("AT")  # noqa: F841  (used in a query)
    road = n.loads.query("@is_at and carrier == 'electricity for road'").index
    energy = n.loads_t.p_set[road].mul(n.snapshot_weightings.generators, axis=0).sum()
    n.remove("Load", road)
    logger.info(
        f"Removed {len(road)} Austrian 'electricity for road' Loads "
        f"({energy.sum() / 1e6:.2f} TWh); the EV Loads carry the NEA road electricity."
    )


def apply_electricity_base_load(n: pypsa.Network, snakemake: Snakemake) -> None:
    """
    Rebuild the Austrian base electricity Loads from NEA and regional keys.

    Every base-load carrier keeps the Austrian aggregate profile of its
    Loads, i.e. the measured ENTSO-E shape after the upstream deductions.
    The regional series are rebuilt as ``profile shape × regional NEA
    target × horizon factor``, so the national energy is calibrated to the
    NEA base year and the regions follow the prepared distribution table.
    The NEA target is a calendar-year value and is scaled to the modelled
    period with the snapshot weightings (``nyears``), like the annual
    quantities in ``prepare_sector_network``.
    The rebuild removes the negative hours that the population-weighted
    heat deduction produced in regions with a small base load.

    Non-Austrian Loads and the ``electricity for road`` Loads are not touched,
    see :func:`remove_austrian_road_electricity`.

    Parameters
    ----------
    n
        The pre-network to be modified in place.
    snakemake
        The Snakemake workflow object providing inputs, params, config,
        and wildcards.

    Returns
    -------
    :
        Updates the network in place.

    Raises
    ------
    ValueError
        If the horizon has no scaling factor, or the table and the network
        disagree on the Austrian regions.
    """
    cfg = snakemake.params.electricity_base_load
    if not cfg["enable"]:
        return

    year = int(snakemake.wildcards.horizon)
    try:
        factor = cfg["scaling_factors"][year]
    except KeyError as err:
        raise ValueError(
            f"No base load scaling factor for {year} in "
            f"'mods: electricity_base_load: scaling_factors:' ({cfg['scaling_factors']})."
        ) from err

    table = pd.read_csv(snakemake.input.electricity_base_load_at)
    weightings = n.snapshot_weightings.generators
    nyears = weightings.sum() / 8760.0  # NEA targets are per calendar year

    regions = region_by_load(n)
    is_at = regions.str.startswith("AT")
    for carrier, group in table.groupby("carrier"):
        loads = n.loads.index[is_at & n.loads.carrier.eq(carrier)]
        targets = group.set_index("region")["value_TWh"]
        if (differences := targets.index.symmetric_difference(regions[loads])).size:
            raise ValueError(
                f"Regions of the base load table and the '{carrier}' Loads differ: "
                f"{differences.to_list()}"
            )

        profile = n.loads_t.p_set[loads].sum(axis="columns")
        energy = profile.mul(weightings).sum()
        if energy <= 0:
            raise ValueError(f"The Austrian '{carrier}' Loads have no positive energy.")
        shape = profile / energy  # 1/h, integrates to one over the year

        new_energy = targets.reindex(regions[loads]) * 1e6 * factor * nyears  # MWh
        new_energy.index = loads
        n.loads_t.p_set[loads] = pd.DataFrame(
            shape.to_numpy()[:, None] * new_energy.to_numpy()[None, :],
            index=n.snapshots,
            columns=loads,
        )
        n.loads.loc[loads, "p_set"] = 0.0
        logger.info(
            f"Rebuilt {len(loads)} Austrian '{carrier}' Loads: {energy / 1e6:.2f} TWh -> "
            f"{new_energy.sum() / 1e6:.2f} TWh (NEA target x factor {factor} x "
            f"{nyears:.3f} years)."
        )
