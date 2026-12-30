# SPDX-FileCopyrightText: 2025-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Aggregate the TYNDP NTC of the extract per border, direction and planning horizon.

The NTC table of the TYNDP extract (F-OT-02-REQ-03) holds per border the
reference NTC of 2025 and, per TYNDP year, the summary NTC that includes the
grid projects of that year. A planning horizon before the first TYNDP year
takes the 2025 reference, any later horizon the summary of the latest TYNDP
year up to it. A border of Austria takes the 2025 reference plus the increase of
every TYNDP project that is commissioned by the horizon and has an included
status, and at least the 2030 summary from 2030 on (F-EG-05-REQ-01 criterion 4,
F-EG-06-REQ-01 criterion 2). Market nodes map to model locations through the zone table
(F-OT-02-REQ-01); a border inside one location is dropped, a border with a
node outside the run is dropped.

Rule
----
build_tyndp_transmission_trajectories_at

Input
-----
ntc : parquet
    NTC table of the TYNDP extract, from ``retrieve_tyndp_extract_at``.
ntc_projects : csv
    NTC increase per project, from ``build_tyndp_projects_at``; empty if the
    TYNDP projects are off.
network : nc
    Clustered network, from ``cluster_network``.
tyndp_zones : csv
    TYNDP market nodes and their model regions.

Params
------
tyndp : dict
    Settings of ``mods.tyndp``.
countries : list of str
    Countries of the run.
planning_horizons : list of int
    Horizons of the run.
admin_levels : dict
    Administrative levels per country, which select the regions of the run.
projects : dict
    Settings of ``mods.projects``, which name the included project statuses.

Output
------
tyndp_transmission_trajectories : csv
    NTC per border, direction and horizon. Read by ``compose_network_at`` and
    ``solve_network_at``.

See Also
--------
mods.constraints.project_register.included_statuses
mods.utils.get_relevant_links_and_lines
mods.utils.read_tyndp_zones
mods.utils.resolve_tyndp_locations
mods.utils.sanity_check_links_and_lines
mods.utils.select_tyndp
"""

import logging

import pandas as pd
import pypsa

from mods import (
    get_relevant_links_and_lines,
    included_statuses,
    read_tyndp_zones,
    resolve_tyndp_locations,
    sanity_check_links_and_lines,
    select_tyndp,
)
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)

CAPACITY_COLUMNS = ["direct_capacity", "indirect_capacity"]
AUSTRIA = "AT00"  # market node
REFERENCE_YEAR = 2025  # year of the reference NTC


def sort_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalise border direction and sort rows for consistent aggregation.

    Drops rows with NaN values and self-loops, then canonicalises border
    direction so that ``from_node < to_node`` lexicographically (swapping
    direct/indirect capacities where needed). Finally sorts by
    ``from_node``, ``to_node``.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame containing at least the columns ``from_node``,
        ``to_node``, ``direct_capacity``, and ``indirect_capacity``.

    Returns
    -------
    pd.DataFrame
        Cleaned and sorted DataFrame with a canonical border direction.
    """
    df = df.dropna()
    df = df[df["from_node"] != df["to_node"]]
    mask = df["from_node"] > df["to_node"]
    canonical = df.loc[~mask]
    flipped = df.loc[mask].rename(
        columns={
            "from_node": "to_node",
            "to_node": "from_node",
            "direct_capacity": "indirect_capacity",
            "indirect_capacity": "direct_capacity",
        }
    )
    df = pd.concat([canonical, flipped])
    df = df.sort_values(["from_node", "to_node"])
    return df


def map_tyndp_nodes(df: pd.DataFrame, mapping: dict) -> pd.DataFrame:
    """
    Validate TYNDP node codes and add slugified PyPSA location columns.

    Checks that every value in ``FROM NODE`` and ``TO NODE`` is a key in
    *mapping*, then creates lower-snake-case columns ``from_node`` and
    ``to_node`` by applying the mapping.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame containing ``FROM NODE`` and ``TO NODE`` columns
        with TYNDP node codes (e.g. ``"AT00"``).
    mapping : dict
        Dict mapping TYNDP node codes to PyPSA location strings
        (e.g. ``{"AT00": "AT"}``). Codes not modelled in PyPSA may
        map to ``None``.

    Returns
    -------
    pd.DataFrame
        The input DataFrame with two new columns: ``from_node`` and
        ``to_node``.

    Raises
    ------
    ValueError
        If any TYNDP node code in ``FROM NODE`` or ``TO NODE``
        is not present in *mapping*.
    """
    for col in ["FROM NODE", "TO NODE"]:
        if not df[col].isin(mapping.keys()).all():
            raise ValueError(
                f"Unknown TYNDP node code in column '{col}'. "
                "Add it to data/pypsa-at/tyndp_zones.csv."
            )
        df[col.lower().replace(" ", "_")] = df[col].map(mapping)
    return df


def ntc_per_horizon(ntc: pd.DataFrame, horizons: list[int]) -> pd.DataFrame:
    """
    The NTC rows that apply in each planning horizon.

    Parameters
    ----------
    ntc
        The NTC table of the TYNDP extract.
    horizons
        The planning horizons of the run.

    Returns
    -------
    :
        Columns ``FROM NODE, TO NODE, direct_capacity, indirect_capacity,
        year``.
    """
    years = sorted(ntc["year"].unique())
    reference = ntc[(ntc["item"] == "reference") & (ntc["year"] == years[0])]
    summary = ntc[ntc["item"] == "summary"]
    frames = []
    for horizon in horizons:
        earlier = [year for year in years if year <= horizon]
        rows = summary[summary["year"] == earlier[-1]] if earlier else reference
        frames.append(rows.assign(year=horizon))
    return pd.concat(frames, ignore_index=True).rename(
        columns={
            "from_node": "FROM NODE",
            "to_node": "TO NODE",
            "direct": "direct_capacity",
            "indirect": "indirect_capacity",
        }
    )[["FROM NODE", "TO NODE", *CAPACITY_COLUMNS, "year"]]


def austrian_ntc_per_horizon(
    ntc: pd.DataFrame, projects: pd.DataFrame, statuses: set[str], horizons: list[int]
) -> pd.DataFrame:
    """
    NTC of the Austrian borders from the reference and the TYNDP projects.

    Parameters
    ----------
    ntc
        The NTC table of the TYNDP extract.
    projects
        The NTC increases of ``build_tyndp_projects_at``, from Austria to the
        neighbour.
    statuses
        Normalized statuses of the projects that count.
    horizons
        The planning horizons of the run.

    Returns
    -------
    :
        The columns of :func:`ntc_per_horizon`, every border from Austria to
        the neighbour.

    Raises
    ------
    ValueError
        If a project raises a border without a reference NTC.
    """
    ntc = ntc[(ntc["from_node"] == AUSTRIA) | (ntc["to_node"] == AUSTRIA)]
    outward = ntc["from_node"] == AUSTRIA
    ntc = ntc.assign(
        neighbour=ntc["to_node"].where(outward, ntc["from_node"]),
        out=ntc["direct"].where(outward, ntc["indirect"]),
        into=ntc["indirect"].where(outward, ntc["direct"]),
    )
    first = ntc[ntc["year"] == ntc["year"].min()].set_index("neighbour")
    reference = first.loc[first["item"] == "reference", ["out", "into"]]
    floor = first.loc[first["item"] == "summary", ["out", "into"]]
    if unknown := set(projects["to_node"]) - set(reference.index):
        raise ValueError(
            f"TYNDP projects raise borders without a reference NTC: {sorted(unknown)}"
        )
    projects = projects[
        projects["status"].isin(statuses)
        & (projects["commissioning_year"] > REFERENCE_YEAR)
    ]
    frames = []
    for horizon in horizons:
        due = projects[projects["commissioning_year"] <= horizon]
        increase = due.groupby("to_node")[["direct", "indirect"]].sum()
        value = reference.add(
            increase.set_axis(["out", "into"], axis=1), fill_value=0.0
        )
        if horizon >= ntc["year"].min():
            value = value.where(value >= floor.reindex(value.index).fillna(0.0), floor)
        frames.append(value.rename_axis("TO NODE").reset_index().assign(year=horizon))
    return (
        pd.concat(frames, ignore_index=True)
        .rename(columns=dict(zip(["out", "into"], CAPACITY_COLUMNS)))
        .assign(**{"FROM NODE": AUSTRIA})[
            ["FROM NODE", "TO NODE", *CAPACITY_COLUMNS, "year"]
        ]
    )


def build_tyndp_transmission_trajectories_at(
    ntc: pd.DataFrame,
    location_mapping: dict,
    horizons: list[int],
    projects: pd.DataFrame | None = None,
    statuses: set[str] | None = None,
) -> pd.DataFrame:
    """
    NTC per pair of model locations, direction and planning horizon.

    Parameters
    ----------
    ntc
        The NTC table of the TYNDP extract.
    location_mapping
        The resolved TYNDP location mapping of the run.
    horizons
        The planning horizons of the run.
    projects
        The NTC increases of ``build_tyndp_projects_at``; ``None`` (project
        register off) gives the Austrian borders the TYNDP summary as well.
    statuses
        Normalized statuses of the projects that count.

    Returns
    -------
    :
        DataFrame indexed by ``(from_node, to_node)`` with columns
        ``direct_capacity``, ``indirect_capacity`` and ``year``, sorted by
        ``year``, ``from_node``, ``to_node``.
    """
    rows = ntc_per_horizon(ntc, horizons)
    if projects is not None:
        austrian = rows[["FROM NODE", "TO NODE"]].eq(AUSTRIA).any(axis=1)
        rows = pd.concat(
            [
                rows[~austrian],
                austrian_ntc_per_horizon(ntc, projects, statuses, horizons),
            ],
            ignore_index=True,
        )
    rows = map_tyndp_nodes(rows, location_mapping)
    rows = sort_data(rows[["from_node", "to_node", *CAPACITY_COLUMNS, "year"]])
    return (
        rows.groupby(["year", "from_node", "to_node"])[CAPACITY_COLUMNS]
        .sum()
        .reset_index("year")
        .sort_values(["year", "from_node", "to_node"])
    )[[*CAPACITY_COLUMNS, "year"]]


def check_ntc_complete(
    n: pypsa.Network, zones: pd.DataFrame, trajectories: pd.DataFrame
) -> None:
    """
    Fail if a connected zone pair of the network lacks an NTC row in any horizon.

    Parameters
    ----------
    n
        The clustered network; its AC lines and DC links connect the zones.
    zones
        The zone table.
    trajectories
        The NTC trajectories, indexed by ``(from_node, to_node)`` with a
        ``year`` column.

    Raises
    ------
    ValueError
        Naming the horizon and the zone pairs without a row (F-OT-02-REQ-01
        criterion 3).
    """
    links, lines = get_relevant_links_and_lines(n, zones)
    rows = trajectories.reset_index()
    errors = []
    for year, group in rows.groupby("year"):
        try:
            sanity_check_links_and_lines(links, lines, group)
        except ValueError as error:
            errors.append(f"{year}: {error}")
    if errors:
        raise ValueError(
            "Connected zone pairs without a TYNDP NTC: " + "; ".join(errors)
        )


def main(snakemake) -> None:
    """Write the TYNDP transmission trajectories CSV from the Snakemake inputs."""
    zones = read_tyndp_zones(snakemake.input.tyndp_zones)
    location_mapping = resolve_tyndp_locations(
        snakemake.params.admin_levels,
        zones,
        countries=snakemake.params.countries,
    )
    config = snakemake.params.projects
    projects = statuses = None
    if config["enable"]:
        projects = pd.read_csv(snakemake.input.ntc_projects)
        statuses = included_statuses(config, "electricity")
    tyndp_transmission = build_tyndp_transmission_trajectories_at(
        select_tyndp(
            pd.read_parquet(snakemake.input.ntc), snakemake.params.tyndp, "ntc"
        ),
        location_mapping,
        [int(year) for year in snakemake.params.planning_horizons],
        projects,
        statuses,
    )
    check_ntc_complete(
        pypsa.Network(snakemake.input.network), zones, tyndp_transmission
    )
    out_path = snakemake.output.tyndp_transmission_trajectories
    tyndp_transmission.to_csv(out_path)
    logger.info(f"Wrote tyndp transmission limits to '{out_path}'")


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_tyndp_transmission_trajectories_at")
    configure_logging(snakemake)
    set_scenario_config(snakemake)
    main(snakemake)
