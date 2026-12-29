"""Hydro power: capacities, storage volumes, inflows and run-of-river vintages."""

from logging import getLogger
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr
from pypsa import Network
from snakemake.script import Snakemake

from mods.utils import inflow_turbine_weights
from scripts.add_electricity import add_missing_carriers, load_and_aggregate_powerplants

logger = getLogger(__name__)

# Lifetime of a run-of-river vintage added by the optimiser. The existing fleet
# keeps the upstream infinite lifetime and is recreated in every horizon.
ROR_VINTAGE_LIFETIME = 100


def process_hydro(n: Network, snakemake: Snakemake, costs: pd.DataFrame):
    """
    Entry point for all hydro related mods.

    Parameters
    ----------
    n
        The pre-network to be modified in place.
    snakemake
        The Snakemake workflow object providing inputs, params, and config.
    costs
        Processed cost DataFrame for the current planning horizon.

    Returns
    -------
    :
        Modifies the network in place.
    """
    ppl = load_and_aggregate_powerplants(
        snakemake.input.powerplants,
        costs,
        snakemake.params.consider_efficiency_classes,
        snakemake.params.aggregation_strategies,
        snakemake.params.exclude_carriers,
    )
    add_phs_hydro(n, snakemake, costs, ppl)
    hydro_config = snakemake.params.update_hydro_capacities_AT
    if hydro_config.get("enable") and hydro_config.get("fix_store_volumes"):
        fix_store_volumes(n, ["AT"])
    ror_yield = add_ror_vintages(n, snakemake, costs)
    patch_inflows(n, snakemake, ppl, ror_yield)


def fix_store_volumes(n: Network, countries: list[str]) -> None:
    """
    Forbid new reservoir and pumped-storage volume in the given countries.

    The store components of both hydro technologies are extendable, so that
    the PEMMDB corridors can bound their growth. Where the storage sites are
    known to be built out, as in Austria, the assumption should not depend on
    the corridor data: the stores get ``e_nom_max`` equal to ``e_nom_min``,
    which is the existing volume in the base year and zero for the new
    vintages of later horizons. Turbine and pump links are not touched.

    Parameters
    ----------
    n
        The pre-network to be modified in place.
    countries
        Two-letter country codes whose store volumes are fixed.
    """
    stores = n.stores[
        n.stores.carrier.isin(["hydro store", "PHS store"])
        & n.stores.bus.str[:2].isin(countries)
    ]
    n.stores.loc[stores.index, "e_nom_max"] = stores["e_nom_min"]
    logger.info(
        f"Fixed the volume of {len(stores)} reservoir and pumped-storage stores "
        f"in {countries} at the existing capacity (e_nom_max = e_nom_min)."
    )


def add_phs_hydro(
    n: Network, snakemake: Snakemake, costs: pd.DataFrame, ppl: pd.DataFrame
):
    """
    Add PHS components as links, bus, store and generator.

    Parameters
    ----------
    n
        The pre-network to be modified in place.
    snakemake
        The Snakemake workflow object providing inputs, params, and config.
    costs
        Processed cost DataFrame for the current planning horizon.
    ppl
        Aggregated powerplants data

    Returns
    -------
    :
        Modifies the network in place.
    """
    phs = ppl.query('carrier == "PHS"')
    hydro = ppl.query('carrier == "hydro"')
    p = snakemake.params.renewable["hydro"].copy()
    renewable_carriers = set(snakemake.params.electricity["renewable_carriers"])
    carriers = p.pop("carriers", [])
    year = int(snakemake.wildcards.horizon)
    is_base_year = year == min(snakemake.params.planning_horizons)

    if "hydro" in renewable_carriers:
        if not phs.empty:
            # fill missing max hours to params value and
            # assume no natural inflow due to lack of data
            max_hours = p["PHS_max_hours"]
            phs = phs.replace({"max_hours": {0: max_hours, np.nan: max_hours}})
            add_missing_carriers(
                n, ["PHS charger", "PHS discharger", "PHS store", "PHS inflow"]
            )

            n.add(
                "Bus",
                phs.index + " bus",
                carrier="PHS",
                location=n.buses.loc[phs["bus"], "location"].values,
                unit="MWh_el",
            )

            phs_pump = phs.copy()
            phs_pump.index += " charger"

            phs_turbine = phs.copy()
            phs_turbine.index += " discharger"

            phs_store = phs.copy()
            phs_store.index += " store"

            n.add(
                "Link",
                phs_pump.index,
                carrier="PHS charger",
                bus0=phs_pump["bus"],
                bus1=phs.index + " bus",
                p_nom_min=phs_pump["p_nom"] if is_base_year else 0,
                p_nom_extendable=True,
                lifetime=100,
                capital_cost=costs.at["PHS", "capital_cost"] / 2,
                efficiency=np.sqrt(costs.at["PHS", "efficiency"]),
                reversed=False,
            )

            n.add(
                "Link",
                phs_turbine.index,
                carrier="PHS discharger",
                bus0=phs.index + " bus",
                bus1=phs_turbine["bus"],
                p_nom_min=(
                    phs_turbine["p_nom"] / np.sqrt(costs.at["PHS", "efficiency"])
                )
                if is_base_year
                else 0,
                p_nom_extendable=True,
                lifetime=100,
                capital_cost=costs.at["PHS", "capital_cost"]
                * np.sqrt(costs.at["PHS", "efficiency"])
                / 2,
                efficiency=np.sqrt(costs.at["PHS", "efficiency"]),
                reversed=False,
            )

            n.add(
                "Store",
                phs_store.index,
                carrier="PHS store",
                bus=phs.index + " bus",
                e_nom_min=(phs_store["p_nom"] * phs_store["max_hours"])
                if is_base_year
                else 0,
                e_nom_extendable=True,
                lifetime=100,
                capital_cost=costs.at["Pumped-Storage-Hydro-store", "capital_cost"],
                e_cyclic=True,
            )

            n.add(
                "Generator",
                phs.index + " inflow",
                carrier="PHS inflow",
                bus=phs.index + " bus",
                p_nom=0,
                p_nom_extendable=False,
            )

        if not hydro.empty:
            hydro_max_hours = p.get("hydro_max_hours")
            max_hours = p["PHS_max_hours"]
            if snakemake.input.hydro_capacities is None:
                raise ValueError("No path for hydro capacities given.")

            hydro_stats = pd.read_csv(
                snakemake.input.hydro_capacities,
                comment="#",
                na_values="-",
                index_col=0,
            )
            e_target = hydro_stats["E_store[TWh]"].clip(lower=0.2) * 1e6
            e_installed = hydro.eval("p_nom * max_hours").groupby(hydro.country).sum()
            e_missing = e_target - e_installed
            missing_mh_i = hydro.query("max_hours.isnull() or max_hours == 0").index
            # some countries may have missing storage capacity but only one plant
            # which needs to be scaled to the target storage capacity
            missing_mh_single_i = hydro.index[
                ~hydro.country.duplicated()
                & hydro.country.isin(e_missing.dropna().index)
            ]
            missing_mh_i = missing_mh_i.union(missing_mh_single_i)

            if hydro_max_hours == "energy_capacity_totals_by_country":
                # watch out some p_nom values like IE's are totally underrepresented
                max_hours_country = (
                    e_missing / hydro.loc[missing_mh_i].groupby("country").p_nom.sum()
                )

            elif hydro_max_hours == "estimate_by_large_installations":
                max_hours_country = (
                    hydro_stats["E_store[TWh]"]
                    * 1e3
                    / hydro_stats["p_nom_discharge[GW]"]
                )
            else:
                raise ValueError(f"Unknown hydro_max_hours method: {hydro_max_hours}")

            max_hours_country.clip(0, inplace=True)

            missing_countries = pd.Index(hydro["country"].unique()).difference(
                max_hours_country.dropna().index
            )
            if not missing_countries.empty:
                logger.warning(
                    f"Assuming max_hours=6 for hydro reservoirs in the countries: {', '.join(missing_countries)}"
                )
            hydro_max_hours = hydro.max_hours.where(
                (hydro.max_hours > 0) & ~hydro.index.isin(missing_mh_single_i),
                hydro.country.map(max_hours_country),
            ).fillna(max_hours)

            add_missing_carriers(n, ["hydro discharger", "hydro store", "hydro inflow"])

            n.add(
                "Bus",
                hydro.index + " bus",
                carrier="hydro",
                location=n.buses.loc[hydro["bus"], "location"].values,
                unit="MWh_el",
            )

            hydro_turbine = hydro.copy()
            hydro_turbine.index += " discharger"

            hydro_store = hydro.copy()
            hydro_store.index += " store"

            n.add(
                "Link",
                hydro_turbine.index,
                carrier="hydro discharger",
                bus0=hydro.index + " bus",
                bus1=hydro_turbine["bus"],
                p_nom_min=hydro_turbine["p_nom"] if is_base_year else 0,
                p_nom_extendable=True,
                lifetime=100,
                capital_cost=costs.at["PHS", "capital_cost"] / 2,
                marginal_cost=costs.at["hydro", "marginal_cost"],
                efficiency=costs.at["hydro", "efficiency"],
                reversed=False,
            )

            n.add(
                "Store",
                hydro_store.index,
                carrier="hydro store",
                bus=hydro.index + " bus",
                e_nom_min=(hydro_store["p_nom"] * hydro_max_hours.values)
                if is_base_year
                else 0,
                e_nom_extendable=True,
                lifetime=100,
                capital_cost=costs.at["Pumped-Storage-Hydro-store", "capital_cost"],
                e_cyclic=True,
            )

            n.add(
                "Generator",
                hydro.index + " inflow",
                carrier="hydro inflow",
                bus=hydro.index + " bus",
                p_nom=0,
                p_nom_extendable=False,
            )

        if "ror" in carriers:
            # the existing run-of-river fleet is fixed at its capacity in every
            # horizon (upstream semantics: infinite lifetime, recreated from the
            # electricity network each horizon, never carried by add_brownfield);
            # buildout happens in separate vintages, see ``add_ror_vintages``
            ror_idx = n.generators.query('carrier == "ror"').index
            n.generators.loc[ror_idx, "p_nom_extendable"] = False
            n.generators.loc[ror_idx, "lifetime"] = np.inf


def ror_expansion_headroom(
    fleet: pd.DataFrame, corridors: pd.DataFrame, year: int
) -> pd.Series:
    """
    Run-of-river capacity that may be added per bus in a planning horizon.

    The ``ror`` upper bounds of the corridor register give, per location, the
    capacity the location may hold in ``year``. The headroom above the existing
    fleet of that location is distributed over its buses in proportion to their
    existing run-of-river capacity: a regional row (the KLIEN corridor of an
    Austrian NUTS3 region) maps to one bus and gets the whole headroom; a
    national PEMMDB row is shared by the country's nodes, so every node,
    Kosovo included, is bounded by its own share (F-HY-03-REQ-01 criterion 3).

    Parameters
    ----------
    fleet
        Static frame of the existing (non-extendable) ``ror`` generators with
        ``bus`` and ``p_nom``.
    corridors
        The corridor register (``corridors.csv``).
    year
        Planning horizon.

    Returns
    -------
    :
        Headroom in MW indexed like ``fleet``; zero where nothing may be added.
    """
    column = str(year)
    headroom = pd.Series(0.0, index=fleet.index)
    if column not in corridors or fleet.empty:
        return headroom
    rows = corridors[
        (corridors["component"] == "Generator")
        & (corridors["carrier"] == "ror")
        & (corridors["accessor"] == "capacity")
        & (corridors["basis"] == "total")
        & (corridors["sense"] == "max")
        & corridors[column].notna()
    ]
    for row in rows.itertuples():
        prefixes = tuple(part.strip() for part in row.location.split("+"))
        members = fleet[fleet["bus"].str.startswith(prefixes)]
        existing = members["p_nom"].sum()
        room = max(float(rows.at[row.Index, column]) - existing, 0.0)
        if room <= 0 or existing <= 0:
            continue
        headroom[members.index] += room * members["p_nom"] / existing
    return headroom


def add_ror_vintages(
    n: Network, snakemake: Snakemake, costs: pd.DataFrame
) -> pd.Series:
    """
    Add an extendable run-of-river vintage per bus with corridor headroom.

    Every bus whose region may add run-of-river capacity in this horizon gets
    a generator ``{bus} ror-{year}`` with ``p_nom = 0`` (headroom see
    :func:`ror_expansion_headroom`). The
    vintage has a finite lifetime and an explicit build year, so
    ``add_brownfield`` carries it into the next horizon at its optimised
    capacity, while the existing fleet stays fixed. The cumulative bound over
    all vintages of a region is a row of the corridor register (F-SC-02); the
    vintage is bounded by its bus's share of the headroom.

    For Austrian buses the KLIEN corridor also states a yield factor: the
    energy per added megawatt the study attributes to the region relative to
    the existing fleet, capped at one. The vintage's availability is the
    existing profile times that factor (applied in :func:`patch_inflows`).

    Parameters
    ----------
    n
        The pre-network to be modified in place.
    snakemake
        The Snakemake workflow object; ``input.corridors`` and
        ``input.klien_ror_corridor`` are read, ``wildcards.horizon``
        gives the year.
    costs
        Processed cost DataFrame for the current planning horizon.

    Returns
    -------
    :
        Yield factor per added vintage, indexed by generator name; empty when
        no vintage was added.
    """
    year = int(snakemake.wildcards.horizon)
    fleet = n.generators[
        (n.generators.carrier == "ror") & ~n.generators.p_nom_extendable
    ]
    corridors = pd.read_csv(snakemake.input.corridors)
    headroom = ror_expansion_headroom(fleet, corridors, year)
    headroom = headroom[headroom > 0]
    if headroom.empty:
        logger.info(f"No run-of-river corridor headroom in {year}; no vintage added.")
        return pd.Series(dtype=float)

    vintages = fleet.loc[headroom.index].copy()
    vintages.index = vintages.index + f"-{year}"
    vintages["p_nom"] = 0.0
    vintages["p_nom_min"] = 0.0
    vintages["p_nom_opt"] = 0.0
    vintages["p_nom_max"] = headroom.to_numpy()
    vintages["p_nom_extendable"] = True
    vintages["lifetime"] = ROR_VINTAGE_LIFETIME
    vintages["build_year"] = year
    vintages["capital_cost"] = costs.at["ror", "capital_cost"]
    n.add("Generator", vintages.index, **vintages)

    ror_yield = pd.Series(1.0, index=vintages.index)
    if snakemake.params.update_hydro_capacities_AT["enable"]:
        corridor = pd.read_csv(snakemake.input.klien_ror_corridor)
        factors = corridor[corridor["year"].astype(int) == year].set_index("region")[
            "yield_factor"
        ]
        ror_yield[:] = factors.reindex(vintages["bus"]).fillna(1.0).to_numpy()
    logger.info(
        f"Added {len(vintages)} run-of-river vintages for {year} with "
        f"{headroom.sum():.0f} MW of corridor headroom; yield factor below one "
        f"for {ror_yield.index[ror_yield < 1].tolist()}."
    )
    return ror_yield


def _modify_inflow_snapshots(n: Network, inflow: xr.DataArray) -> xr.DataArray:
    """
    Aggregate inflow timeseries for the snapshots in the network.

    Parameters
    ----------
    n
       The pre-network.
    inflow
        The inflow DataArray

    Returns
    -------
    :
        The aggregated inflow DataArray
    """
    time = pd.DatetimeIndex(inflow["time"].values)

    ending_snapshot = time[-1] + pd.Timedelta(hours=1)
    snapshots = n.snapshots.copy()
    snapshots = snapshots.append(pd.DatetimeIndex([ending_snapshot]))

    time_bins = pd.cut(time, bins=snapshots, labels=snapshots[:-1], right=False)

    snapshot_groups = xr.DataArray(
        time_bins, dims="time", coords={"time": inflow["time"]}, name="snapshot"
    )
    inflow = inflow.groupby(snapshot_groups).mean(dim="time")
    return inflow


def _fill_headroom(
    series: pd.Series, total: float, lower: float, upper: float, eps: float
) -> pd.Series:
    """
    Raise a clipped series to its original total within its limits.

    Parameters
    ----------
    series
        The series, already clipped to the limits.
    total
        The sum to reach.
    lower
        The lower limit.
    upper
        The upper limit.
    eps
        Residual at which the filling stops.

    Returns
    -------
    :
        The filled series.
    """
    residual = total - series.sum()
    while residual > eps:
        headroom = upper - series
        series = (series + residual * headroom / headroom.sum()).clip(lower, upper)
        residual = total - series.sum()
    return series


def _redistribute_peaks(
    df: pd.DataFrame,
    upper: float = 1,
    lower: float = 0,
    eps: float = 0.01,
    max_iter: int = 500,
) -> pd.DataFrame:
    """
    Redistribute peak values (column-wise) in a dataframe.

    Values above ``upper`` are clipped and their surplus re-added
    proportionally to the column profile until the residual falls below
    ``eps`` — energy-conserving as long as a column can absorb its total.
    A column whose sum reaches ``upper * len(df)`` (annual energy at or
    above p_nom x hours) can never absorb the surplus without spillage.
    That should not happen for a correctly calibrated fleet — upstream
    inflow-total calibration (``build_hydro_inflow_targets_at``, including its
    diversion-plant overrides for inter-catchment schemes) is responsible
    for keeping every region's target energy within its p_nom x hours
    envelope. A column violating this bound therefore indicates a data
    problem (missing plant capacity, a missing diversion override, a
    mis-scaled inflow total, ...) rather than an expected physical case, so
    this raises instead of silently spilling energy that would otherwise
    understate delivered generation without a visible signal.

    Parameters
    ----------
    df
        The DataFrame to modify
    upper
        The upper limit to cap
    lower
        The lower limit to cap
    eps
        Values at upper + eps are just capped and not redistributed.
    max_iter
        Iteration bound for the proportional redistribution; columns that
        have not converged by then (stalling close to the feasible
        maximum) fall back to an energy-conserving headroom waterfill.

    Returns
    -------
    :
        The modified DataFrame

    Raises
    ------
    ValueError
        If any column's total exceeds the feasible maximum ``upper *
        len(df)`` (i.e. inflow energy above what ``p_nom`` could deliver
        over the full period even at 100% utilisation every hour).
    """
    df = df.copy()

    feasible_max = upper * len(df)
    totals = df.sum()
    infeasible = df.columns[totals >= feasible_max]
    if len(infeasible):
        _surplus = (totals[infeasible] - feasible_max).round(2)
        raise ValueError(
            f"{len(infeasible)} inflow column(s) exceed the feasible maximum "
            f"of {feasible_max:.1f} (energy above what p_nom could deliver "
            f"over all {len(df)} hours) and cannot be redistributed without "
            f"spillage: surplus per column {_surplus.to_dict()}. This "
            "indicates a capacity/energy mismatch upstream (missing plant "
            "capacity, a missing diversion override in "
            "scripts/pypsa-at/build_hydro_inflow_targets_at.py, or a mis-scaled "
            "inflow total) — fix the underlying data rather than suppressing "
            "this error."
        )

    # redistribution is column-independent: iterate per column so converged
    # columns exit immediately and only near-bound columns iterate long
    waterfilled = []
    for column in df.columns.difference(infeasible):
        series = df[column]
        weights = series / total if (total := series.sum()) > 0 else 0.0
        diff = series - series.clip(lower, upper)
        iteration = 0
        while diff.sum() > eps and iteration < max_iter:
            series = series.clip(lower, upper) + diff.sum() * weights
            diff = series - series.clip(lower, upper)
            iteration += 1
        series = series.clip(lower, upper)
        if diff.sum() > eps:
            # proportional redistribution stalls for columns close to the
            # feasible maximum (nearly every hour saturated); fall back to
            # an energy-conserving waterfill of the remaining headroom
            waterfilled.append(column)
            series = _fill_headroom(series, total, lower, upper, eps)
        df[column] = series
    if waterfilled:
        logger.info(
            f"Peak redistribution fell back to headroom waterfill after "
            f"{max_iter} iterations for near-bound columns {waterfilled}."
        )
    return df


def _patch_component_inflows(
    n: Network,
    inflow: xr.DataArray,
    inflow_carrier: str,
    model_carrier: str,
    partial: bool = False,
) -> tuple[pd.Index, pd.DataFrame]:
    """
    Patch inflow values for a given carrier.

    Parameters
    ----------
    n
        The pypsa network to patch
    inflow
        Timeseries of inflow values for all carriers
    inflow_carrier
        Name of the carrier in the inflow DataArray
    model_carrier
        Name of the carrier in the model
    partial
        Patch only the components the inflow data covers; every other
        component keeps its upstream inflow. Used without TYNDP data
        (``mods.tyndp.enable: false``), when only the Austrian regions have
        calibrated inflows.

    Returns
    -------
    :
        Return a tuple of the changed index and inflows for the carrier. For
        the store carriers the inflows are the grossed-up values fed into
        the store, i.e. calibrated energy divided by the turbine efficiency.
    """
    component_name = "generators"
    static = n.components[component_name].static
    idx = static.index[static["carrier"] == model_carrier]
    if model_carrier == "ror":
        # the extendable vintages of ``add_ror_vintages`` have no inflow of
        # their own; they receive the fleet's profile in ``patch_inflows``
        idx = idx[~static.loc[idx, "p_nom_extendable"]]
    if partial and inflow_carrier not in inflow.coords["carrier"]:
        logger.info(f"No {inflow_carrier} inflow data: upstream inflows kept.")
        return (idx[:0], pd.DataFrame(index=n.snapshots))
    inflows = (
        inflow.sel(carrier=inflow_carrier)
        .to_dataframe(name="inflow")
        .fillna(0)["inflow"]
        .unstack()
        .rename(columns=lambda x: f"{x} {model_carrier}")
    )
    if partial:
        kept = idx.difference(inflows.columns)
        idx = idx.intersection(inflows.columns)
        logger.info(
            f"Patched {len(idx)} {model_carrier} inflows; {len(kept)} keep the "
            "upstream inflow."
        )
    match inflow_carrier:
        case "hydro" | "PHS":
            # The inflow energy is calibrated to generation (PEMMDB energy
            # inflow, KLIEN Regelarbeitsvermögen and E-Control all report
            # electricity at the terminals), but it is fed into the store and
            # leaves through the turbine link, which applies its efficiency
            # again. Grossing the inflow up by that efficiency makes the
            # delivered electricity equal to the calibrated energy.
            efficiency = inflow_turbine_weights(n, idx)
            inflows[idx] = inflows[idx].div(efficiency, axis="columns")
            logger.info(
                f"Grossed up the {model_carrier} inflow by the turbine efficiency "
                f"({efficiency.min():.3f}-{efficiency.max():.3f}) so that the "
                "delivered electricity matches the calibrated inflow energy."
            )
            n.components[component_name].dynamic.p_max_pu[idx] = np.where(
                inflows[idx].max() > 0, inflows[idx] / inflows[idx].max(), 0
            )
            n.components[component_name].static.loc[idx, "p_nom"] = inflows[idx].max()
        case "ror":
            p_nom = n.components[component_name].static.loc[idx, "p_nom"]
            ror_p_max_pu = (
                inflows[idx].div(p_nom.where(p_nom > 0), axis="columns").fillna(0.0)
            )
            ror_p_max_pu = _redistribute_peaks(ror_p_max_pu)
            n.components[component_name].dynamic.p_max_pu[idx] = ror_p_max_pu
        case _:
            raise ValueError(f"Unknown inflow carrier {inflow_carrier}")

    missed_inflow_regions = list(set(inflows.columns) - set(idx))
    if inflows[missed_inflow_regions].sum().sum() > 0:
        logger.warning(
            f"Left out non-zero {model_carrier} data due to missing network components for {missed_inflow_regions}"
        )
    return (idx, inflows)


def _apply_ror_vintage_profiles(n: Network, ror_yield: pd.Series) -> None:
    """
    Give every run-of-river vintage the profile of the fleet at its bus.

    Parameters
    ----------
    n
        The pre-network with the fleet's ``p_max_pu`` already patched.
    ror_yield
        Yield factor per vintage name (``{bus} ror-{year}``); the vintage's
        availability is the fleet generator's (``{bus} ror``) times the factor.

    Raises
    ------
    ValueError
        If a vintage has no fleet profile to inherit.
    """
    if ror_yield.empty:
        return
    base = pd.Series(ror_yield.index.str.rsplit("-", n=1).str[0], index=ror_yield.index)
    missing = base[~base.isin(n.generators_t.p_max_pu.columns)]
    if not missing.empty:
        raise ValueError(
            f"Run-of-river vintages {missing.index.tolist()} have no fleet "
            "profile to inherit; the inflow data lacks their region."
        )
    profiles = n.generators_t.p_max_pu[base.to_numpy()].mul(
        ror_yield.to_numpy(), axis="columns"
    )
    profiles.columns = ror_yield.index
    n.generators_t.p_max_pu[ror_yield.index] = profiles


def patch_inflows(
    n: Network,
    snakemake: Snakemake,
    ppl: pd.DataFrame,
    ror_yield: pd.Series | None = None,
) -> None:
    """
    Apply inflows to hydro components in the network.

    Parameters
    ----------
    n
        The pre-network to be modified in place.
    snakemake
        The Snakemake workflow object providing inputs, params, and config.
    ppl
        Aggregated powerplants data
    ror_yield
        Yield factor per run-of-river vintage from :func:`add_ror_vintages`;
        the vintages inherit the fleet profile times this factor.

    Returns
    -------
    :
        Modifies the network in place.
    """
    # Load inflow (time, name, carrier)
    inflow = xr.open_dataarray(Path(snakemake.input.inflow))
    inflow = _modify_inflow_snapshots(n, inflow)

    # Patch inflows; without TYNDP data only the regions with calibrated
    # inflows (Austria) are patched
    partial = not snakemake.params.mods["tyndp"]["enable"]
    hydro_idx, hydro_inflows = _patch_component_inflows(
        n, inflow, "hydro", "hydro inflow", partial
    )
    _patch_component_inflows(n, inflow, "PHS", "PHS inflow", partial)
    _patch_component_inflows(n, inflow, "ror", "ror", partial)
    if ror_yield is not None:
        _apply_ror_vintage_profiles(n, ror_yield)

    # modify average capacity factor for hydro
    p = snakemake.params.renewable["hydro"].copy()
    hydro = ppl.query('carrier == "hydro"')
    renewable_carriers = set(snakemake.params.electricity["renewable_carriers"])
    if p.get("flatten_dispatch", False) and "hydro" in renewable_carriers:
        buffer = p.get("flatten_dispatch_buffer", 0.2)
        hydro_p_nom = hydro["p_nom"]
        # only the patched reservoirs; the others keep the upstream p_max_pu
        hydro_p_nom = hydro_p_nom[(hydro_p_nom.index + " inflow").isin(hydro_idx)]
        link_idx = hydro_p_nom.index + " discharger"
        hydro_p_nom.index += " inflow"
        average_capacity_factor = hydro_inflows[hydro_idx].mean() / hydro_p_nom
        average_capacity_factor.index = link_idx
        n.links.loc[link_idx, "p_max_pu"] = (average_capacity_factor + buffer).clip(
            upper=1
        )
