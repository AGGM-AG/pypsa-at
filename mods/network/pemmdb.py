# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
TYNDP PEMMDB bands for the ``modify_prenetwork`` step.

The bands bound capacity through the corridor register (F-SC-02,
``build_pemmdb_corridors_at``); this module only adds the components the bands
need and the network lacks:

* :func:`register_pemmdb_nuclear` — entry point called from
  :func:`mods.network.modify_prenetwork`; adds one extendable nuclear Link per
  location with a non-zero band in every horizon after the base year.
* :func:`aggregate_by_cluster_and_country` — sums the bands of the TYNDP nodes
  per model location, shared with the register writer.
"""

from logging import getLogger

import pandas as pd
import pypsa
from snakemake.script import Snakemake

from mods.constraints.corridors import select
from mods.utils import read_tyndp_zones, resolve_tyndp_locations

logger = getLogger(__name__)


def aggregate_by_cluster_and_country(
    bands: pd.DataFrame,
    location_mapping: dict,
    skip_countries: tuple[str] | None = None,
) -> pd.DataFrame:
    """
    Aggregate TYNDP PEMMDB bands to PyPSA-AT cluster regions and country codes.

    Maps raw TYNDP bus codes to PyPSA-AT location codes via the resolved
    location mapping, sums ``p_nom_min`` / ``p_nom_max`` per
    ``(location, pypsa_eur_carrier)`` pair.

    Parameters
    ----------
    bands:
        Raw PEMMDB band DataFrame with at minimum the columns ``bus``,
        ``pypsa_eur_carrier``, ``p_nom_min``, and ``p_nom_max``.
    location_mapping:
        The TYNDP location mapping resolved for the clustering
        configuration, see
        :func:`mods.utils.resolve_tyndp_locations`.
    skip_countries:
        Two-letter ISO country codes (e.g. ``["AT", "DE"]``) whose locations
        are excluded from the output.  ``None`` skips no countries.

    Returns
    -------
    pd.DataFrame
        MultiIndex DataFrame indexed by ``(location, pypsa_eur_carrier)`` with
        columns ``p_nom_min`` and ``p_nom_max``.

    Raises
    ------
    ValueError
        If any ``bus`` value in *bands* is absent from
        the location mapping.
    """
    df = bands.copy()  # to prevent mutating input
    df["location"] = df["bus"].map(location_mapping)

    # make sure clustering is as expected
    unmapped = df.loc[df["location"].isna(), "bus"].unique()
    if len(unmapped):
        raise ValueError(
            f"TYNDP bus codes not in the location mapping: {sorted(unmapped)}"
        )

    if skip_countries:
        df = df[~df["location"].str[:2].isin(skip_countries)]

    # sum p_nom_min/max per cluster region
    result = df.groupby(["location", "pypsa_eur_carrier"])[
        ["p_nom_min", "p_nom_max"]
    ].sum()

    return result


def register_extendable_nuclear(
    n: pypsa.Network,
    traj: pd.DataFrame,
    pyear: int,
    costs: pd.DataFrame,
) -> None:
    """
    Add one extendable nuclear Link per location so the corridor register can bound it.

    Nuclear is a conventional carrier represented by one or more non-extendable
    *vintage* Links per location (``bus0="EU uranium"``, ``bus1`` = electricity
    bus, ``bus2="co2 atmosphere"``), all created by ``add_existing_baseyear``.
    Because no extendable variant exists, the corridor rows would have nothing
    to attach to.  This function creates that missing component — a single
    extendable Link per location that carries a non-zero nuclear PEMMDB band.
    An arbitrary existing nuclear Link acts as the schema donor (buses, ramp
    limits, custom PyPSA-Eur columns, ...), while the meaningful attributes
    (``efficiency``, ``capital_cost``, ``marginal_cost``, ``lifetime``) are taken
    from *costs*, ``p_nom`` is reset to zero and ``build_year`` set to *pyear*.
    The vintages are left untouched and carry the brownfield as a fixed floor;
    the band bounds all vintages together through the corridor register.

    Locations whose nuclear bands are all zero (or absent) receive no extendable
    Link.  If a Link named ``{location} nuclear-{pyear}`` already exists with
    ``p_nom > 0``, it is an existing brownfield vintage and no extendable Link
    is added for that location.

    Parameters
    ----------
    n:
        The PyPSA network object to modify in-place.  Must contain at least one
        nuclear Link to act as the schema donor.
    traj:
        Aggregated band DataFrame as returned by
        :func:`aggregate_by_cluster_and_country`, indexed by
        ``(location, pypsa_eur_carrier)``.
    pyear:
        Current planning horizon, used as the new Link's build year and name suffix.
    costs:
        The processed costs CSV data.

    Raises
    ------
    ValueError
        If a Link named ``{location} nuclear-{pyear}`` already exists with
        ``p_nom == 0``.
    IndexError
        If the network contains no nuclear Links at all (no schema donor).
    """
    carrier = "nuclear"

    where_carrier_non_zero = (
        "pypsa_eur_carrier == @carrier & (p_nom_min > 0 | p_nom_max > 0)"
    )
    nuclear_bands = traj.query(where_carrier_non_zero).droplevel("pypsa_eur_carrier")

    # Schema donor: an existing nuclear Link whose row supplies valid defaults
    # for all (incl. custom PyPSA-Eur) columns. All meaningful attributes are
    # overwritten below, so any nuclear Link is an equivalent donor.
    efficiency = costs.at[carrier, "efficiency"]
    template = n.links[n.links.carrier == carrier].iloc[0].copy()
    template["bus0"] = "EU uranium"
    template["bus2"] = "co2 atmosphere"
    template["p_nom"] = 0.0
    template["p_nom_extendable"] = True
    template["build_year"] = pyear
    template["efficiency"] = efficiency
    template["efficiency2"] = costs.at["uranium", "CO2 intensity"]
    template["capital_cost"] = efficiency * costs.at[carrier, "capital_cost"]
    template["marginal_cost"] = efficiency * costs.at[carrier, "VOM"]
    template["lifetime"] = costs.at[carrier, "lifetime"]
    template["reversed"] = False  # keep the custom column bool-clean (pandas 3)

    for loc in nuclear_bands.index:
        name = f"{loc} {carrier}-{pyear}"
        if name in n.links.index:
            if n.links.at[name, "p_nom"] == 0:
                raise ValueError(
                    f"Unexpected empty vintage detected for {name} "
                    f"with p_nom {n.links.at[name, 'p_nom']:.2f}."
                )
            continue  # The brownfield asset already exists with a p_nom larger zero.

        link = template.copy()
        link["bus1"] = loc  # AC bus
        n.add("Link", name, **link)
        logger.info(f"Registered extendable nuclear Link: {name}.")


def register_pemmdb_nuclear(n: pypsa.Network, snakemake: Snakemake, costs) -> None:
    """
    Add the extendable nuclear Links the PEMMDB nuclear bands bound.

    Entry point called from :func:`mods.network.modify_prenetwork`. Reads the
    bands of the current planning horizon, aggregates them to model locations
    and adds an extendable nuclear Link where a band is non-zero
    (:func:`register_extendable_nuclear`). Nuclear stays non-extendable in the
    base year. The bands themselves reach the model as rows of the corridor
    register. A no-op when ``mods.tyndp.enable`` or
    ``mods.PEMMDB_corridors.enable`` is ``false``.

    Parameters
    ----------
    n:
        The PyPSA network object to modify in-place.
    snakemake:
        Snakemake proxy object providing ``params``, ``input`` and
        ``wildcards.horizon``.
    costs:
        The processed costs of the horizon.

    Raises
    ------
    ValueError
        If the PEMMDB band CSV contains no rows for the current planning horizon.
    """
    cfg = snakemake.params.mods["PEMMDB_corridors"]
    if not (snakemake.params.mods["tyndp"]["enable"] and cfg["enable"]):
        logger.info("PEMMDB bands disabled. Skipping.")
        return

    pyear = int(snakemake.wildcards.horizon)
    if pyear == min(snakemake.params.planning_horizons):
        # nuclear capacity that does not exist in the base year is not added
        return

    bands = pd.read_csv(snakemake.input.tyndp_trajectories).query("pyear == @pyear")
    if bands.empty:
        raise ValueError(f"No PEMMDB bands for horizon {pyear}.")

    location_mapping = resolve_tyndp_locations(
        snakemake.params.admin_levels,
        snakemake.params.custom_clustering,
        read_tyndp_zones(snakemake.input.tyndp_zones),
    )
    traj_clustered = aggregate_by_cluster_and_country(
        bands, location_mapping, tuple(cfg["skip_countries"])
    )
    # only locations the network models (a reduced test network models fewer)
    model_locations = n.buses.location.unique()
    traj_clustered = traj_clustered[
        traj_clustered.index.get_level_values("location").isin(model_locations)
    ]
    register_extendable_nuclear(n, traj_clustered, pyear, costs)


# Generators whose p_nom_max is a PyPSA-Eur technical (land) potential.
POTENTIAL_CARRIERS = {"onwind", "solar rooftop", "solar", "solar-hsat"}


def raise_potentials_to_corridors(
    potentials: pd.Series, corridor: float, existing: float = 0.0
) -> pd.Series:
    """
    Raise technical potentials whose sum lies below the PEMMDB upper corridor.

    The PyPSA-Eur technical potential and the PEMMDB band answer different
    questions: the potential is what the land allows, the band what the TSOs
    expect to realise. Where the potential of a location is smaller than the
    band, it is scaled up to the band, in proportion to the potential of each
    component so that the split across buses and resource classes is kept
    (equal shares where every potential is zero). The register row itself still
    bounds the growth.

    Parameters
    ----------
    potentials
        ``p_nom_max`` of the extendable generators of one register row.
    corridor
        The upper corridor of the horizon.
    existing
        Capacity outside ``potentials`` that counts against the corridor.

    Returns
    -------
    :
        The new ``p_nom_max``; unchanged where the potential suffices.
    """
    target = corridor - existing
    total = potentials.sum()
    if potentials.empty or total >= target:
        return potentials
    if total > 0:
        return potentials * target / total
    return pd.Series(target / len(potentials), index=potentials.index)


def _existing_per_generator(gens: pd.DataFrame, names: pd.Index) -> pd.Series:
    """
    Existing capacity of the bus and carrier of each extendable generator.

    Grouped as :func:`mods.network.potentials.deduct_existing_capacities`
    groups it: by the name prefix before the carrier.
    """
    existing = pd.Series(0.0, index=names)
    for name in names:
        carrier = gens.at[name, "carrier"]
        prefix = name.split(f" {carrier}")[0]
        same = (
            (gens["carrier"] == carrier)
            & ~gens["p_nom_extendable"]
            & gens.index.str.startswith(f"{prefix} {carrier}")
        )
        existing[name] = gens.loc[same, "p_nom"].sum()
    return existing


def apply_pemmdb_potentials(n: pypsa.Network, snakemake: Snakemake) -> None:
    """
    Lift technical potentials below the PEMMDB upper corridors outside AT and DE.

    For every upper ``capacity`` row of the corridor register on an onwind or
    solar generator outside ``skip_countries``, the ``p_nom_max`` of the
    extendable generators it selects is raised where their sum lies below the
    row (:func:`raise_potentials_to_corridors`). The new values are total
    potentials; :func:`mods.network.potentials.deduct_existing_capacities`
    subtracts the existing capacity afterwards, as for every AT potential. A
    no-op when ``mods.tyndp.enable`` or ``mods.PEMMDB_corridors.enable`` is
    ``false``.

    Parameters
    ----------
    n
        The network of the horizon, modified in place.
    snakemake
        Reads ``input.corridors``, ``params.mods`` and ``wildcards.horizon``.
    """
    cfg = snakemake.params.mods["PEMMDB_corridors"]
    if not (snakemake.params.mods["tyndp"]["enable"] and cfg["enable"]):
        return
    column = str(snakemake.wildcards.horizon)
    corridors = pd.read_csv(
        snakemake.input.corridors, dtype={"bus_carrier": str}, keep_default_na=False
    )
    corridors[column] = pd.to_numeric(corridors[column], errors="coerce")
    rows = corridors[
        (corridors["component"] == "Generator")
        & (corridors["accessor"] == "capacity")
        & (corridors["basis"] == "total")
        & (corridors["sense"] == "max")
        & corridors[column].notna()
        & ~corridors["location"].str.startswith(tuple(cfg["skip_countries"]))
        & corridors["carrier"].map(
            lambda cell: set(cell.split("+")) <= POTENTIAL_CARRIERS
        )
    ]
    gens = n.generators
    raised = []
    for _, row in rows.iterrows():
        names = select(n, row).ports.get("Generator", pd.Series(dtype=object)).index
        if names.empty:
            continue
        extendable = gens.loc[names].query("p_nom_extendable")
        existing = gens.loc[names].query("~p_nom_extendable")["p_nom"].sum()
        # upstream has already deducted the existing capacity from the
        # extendable potential, so the row leaves corridor - existing to add
        before = extendable["p_nom_max"]
        after = raise_potentials_to_corridors(before, float(row[column]), existing)
        if (after > before).any():
            # AT modifications write total potentials, from which
            # deduct_existing_capacities subtracts the existing capacity again
            gens.loc[after.index, "p_nom_max"] = after + _existing_per_generator(
                gens, after.index
            )
            raised.append(
                f"{row['location']} {row['carrier']}: {before.sum():.0f} -> "
                f"{after.sum():.0f} MW to add"
            )
    if raised:
        logger.info(
            f"Technical potential raised to the PEMMDB corridor: {'; '.join(raised)}"
        )
