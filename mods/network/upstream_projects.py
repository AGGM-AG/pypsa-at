# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Upstream transmission-project lists without Austrian corridors.

Austrian corridors, domestic and at the border, take their grid projects from
the project register only (F-EG-05-REQ-01 criterion 5, F-SC-06-REQ-01
criterion 7). This module removes every project of the PyPSA-Eur lists
(``transmission_projects``: ``nep``, ``manual``, ``tyndp2020``) that has an
endpoint in Austria. It also guards the base grid: entities that OSM tags as
under construction are not allowed while grid projects are enabled, because an
FID project after the snapshot year could otherwise enter twice (decision
Q13 A on PR #283).
"""

import logging

import pandas as pd
import pypsa

logger = logging.getLogger(__name__)

COUNTRY = "AT"
# the outputs of build_transmission_projects
TABLES = ("new_buses", "new_lines", "new_links", "adjust_lines", "adjust_links")


def check_base_grid_not_under_construction(n: pypsa.Network) -> None:
    """
    Fail when the base grid holds entities under construction (Q13 A).

    Parameters
    ----------
    n
        The base network, before the upstream project lists are added.

    Raises
    ------
    ValueError
        Naming the lines and links tagged as under construction.
    """
    flagged = {}
    for c in ("Line", "Link"):
        static = n.components[c].static
        if "under_construction" in static.columns:
            mask = static["under_construction"].astype(bool)
            flagged[c] = static.index[mask].tolist()
    if any(flagged.values()):
        raise ValueError(
            "The pinned OSM grid holds entities under construction while grid "
            "projects are enabled; an FID project could enter twice. Decide how to "
            f"treat them before using this archive: {flagged}"
        )


def austrian_projects(
    tables: dict[str, pd.DataFrame], n: pypsa.Network
) -> dict[str, pd.Index]:
    """
    Projects of the upstream lists with an endpoint in Austria.

    Parameters
    ----------
    tables
        The outputs of ``build_transmission_projects`` by name.
    n
        The base network.

    Returns
    -------
    :
        Per table, the index of the projects to remove.
    """
    country = n.buses["country"].copy()
    new_buses = tables.get("new_buses", pd.DataFrame())
    if "country" in new_buses.columns:
        country = pd.concat([country, new_buses["country"]])
    country = country[~country.index.duplicated(keep="last")]
    removed = {}
    for name, table in tables.items():
        if name == "new_buses" or table.empty:
            removed[name] = table.index[:0]
            continue
        if name.startswith("adjust_"):
            existing = n.lines if name == "adjust_lines" else n.links
            buses = existing.reindex(table.index)[["bus0", "bus1"]]
        else:
            buses = table[["bus0", "bus1"]]
        touches = buses.apply(lambda col: col.map(country)).eq(COUNTRY).any(axis=1)
        removed[name] = table.index[touches.to_numpy()]
    return removed


def filter_upstream_projects(
    tables: dict[str, pd.DataFrame], n: pypsa.Network
) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    """
    Remove the upstream projects with an Austrian endpoint.

    New buses that only the removed projects used are removed as well.

    Parameters
    ----------
    tables
        The outputs of ``build_transmission_projects`` by name.
    n
        The base network.

    Returns
    -------
    :
        The filtered tables and a report with one row per removed project
        (``table``, ``project``, ``project_status``, ``build_year``).
    """
    removed = austrian_projects(tables, n)
    filtered = {name: table.drop(removed[name]) for name, table in tables.items()}
    used = pd.concat(
        [
            filtered[name][["bus0", "bus1"]].stack()
            for name in ("new_lines", "new_links")
            if not filtered[name].empty
        ]
        or [pd.Series(dtype=str)]
    )
    if not filtered["new_buses"].empty:
        filtered["new_buses"] = filtered["new_buses"][
            filtered["new_buses"].index.isin(set(used))
        ]
    rows = [
        {
            "table": name,
            "project": project,
            "project_status": tables[name]
            .get("project_status", pd.Series())
            .get(project),
            "build_year": tables[name].get("build_year", pd.Series()).get(project),
        }
        for name, index in removed.items()
        for project in index
    ]
    report = pd.DataFrame(
        rows, columns=["table", "project", "project_status", "build_year"]
    )
    for row in rows:
        logger.info(
            f"Upstream project {row['project']} ({row['table']}) has an Austrian "
            "endpoint: removed, Austrian corridors take projects from the register."
        )
    return filtered, report


def filter_transmission_projects(
    tables: dict[str, pd.DataFrame], n: pypsa.Network, grid_projects: bool
) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    """
    Orchestrate the AT treatment of the upstream project lists.

    Parameters
    ----------
    tables
        The outputs of ``build_transmission_projects`` by name.
    n
        The base network.
    grid_projects
        ``mods.projects.enable``: the register's grid projects are on, so
        the base grid is checked for entities under construction.

    Returns
    -------
    :
        The filtered tables and the report of removed projects.
    """
    if grid_projects:
        check_base_grid_not_under_construction(n)
    return filter_upstream_projects(tables, n)
