# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Shared infrastructure project register (F-SC-06-REQ-01, F-SC-06-REQ-03).

The register ``resources/<prefix>/<run>/projects.csv`` holds every known
infrastructure project of every asset class with a normalized status. It has
no planning horizons: non-grid projects reach the model as ``additions`` rows of
the corridor register (:func:`project_corridor_rows`) and, when they have an
FID, as fixed vintages (:mod:`mods.network.projects`); grid projects become
their own ``Line`` or ``Link`` (F-SC-06-REQ-02).

Preparation workflow
--------------------
1. Every project source delivers records in the schema below. The AT project
   data ``data/pypsa-at/projects.csv`` is one such source; each domain feature
   that adds a project source adds its file to the rule
   ``build_project_register_at``.
   ``build_tyndp_projects_at`` delivers the TYNDP projects at the Austrian
   border (F-EG-05-REQ-01).
2. :func:`apply_overrides` sets single values from the sourced override rows
   ``data/pypsa-at/project_overrides.csv`` (``project_id``, ``field``,
   ``value``, ``reference``).
3. :func:`build_register` checks the records, normalizes the status with
   :data:`mods.constants.PROJECT_STATUS_MAP`, drops identical duplicates and
   marks projects commissioned at or before the base year as brownfield. A
   grid project is brownfield up to the snapshot year of the pinned grid
   dataset instead, because the OSM grid already holds what was built by then
   (decision Q13 A on PR #283); :func:`projects_in_grid_snapshot` lists them.

Schema
------
``project_id``
    Stable identity, unique across sources.
``name``
    Readable project name.
``class``
    ``grid`` (becomes a ``Line`` or ``Link`` between two model buses: power
    lines, interconnectors, methane, hydrogen and CO2 pipelines including
    repurposing) or ``non-grid`` (every project at one site).
``technology``
    Carrier of the model component, e.g. ``nuclear``, ``PHS discharger``,
    ``H2 pipeline``; it selects the sector (:data:`mods.constants.PROJECT_SECTORS`).
``component``
    PyPSA component class: ``Generator``, ``Link``, ``Store``,
    ``StorageUnit`` (non-grid) or ``Line``, ``Link`` (grid).
``location``
    Bus location prefix of a non-grid project, e.g. ``AT33``.
``location0``, ``location1``
    End locations of a grid project as NUTS codes (NUTS 3 in Austria, NUTS 1
    or finer in Germany, the country code elsewhere) or the node label of an
    island split; :func:`mods.network.grid_projects.resolve_location` maps
    them to the buses of every supported clustering.
``capacity``, ``unit``
    Capacity in a unit of :data:`mods.constants.UNITS` (power for ``p_nom``
    and ``s_nom``, energy for ``e_nom`` of a ``Store``).
``commissioning_year``
    First year of operation.
``cost``
    Published total cost of a grid project in EUR; empty takes the per-km cost
    of its class (F-SC-06-REQ-02 criterion 8).
``source``, ``edition``
    Publisher and edition of the source, e.g. ``TYNDP`` and ``2024``.
``source_status``
    The status as the source publishes it; kept unchanged.
``status``
    Written by :func:`build_register`: ``FID``, ``planned`` or
    ``under_discussion`` (F-SC-06-REQ-01 criterion 2).
``brownfield``
    Written by :func:`build_register`: commissioned at or before the base year,
    for grid projects at or before the grid snapshot year (criterion 6).
"""

import logging
from collections.abc import Iterable

import numpy as np
import pandas as pd

from mods.constants import (
    PROJECT_BOUND_EVERY_HORIZON,
    PROJECT_SECTORS,
    PROJECT_STATUS_MAP,
    PROJECT_UNBOUNDED,
    UNITS,
)
from mods.constraints.corridor_register import KEY_COLUMNS, validate_register

logger = logging.getLogger(__name__)

PROJECT_REGISTER_COLUMNS = [
    "project_id",
    "name",
    "class",
    "technology",
    "component",
    "location",
    "location0",
    "location1",
    "capacity",
    "unit",
    "commissioning_year",
    "cost",
    "source",
    "edition",
    "source_status",
]
CLASSES = {"grid", "non-grid"}
STATUSES = ("FID", "planned", "under_discussion")
NON_GRID_COMPONENTS = {"Generator", "Link", "Store", "StorageUnit"}
GRID_COMPONENTS = {"Line", "Link"}
ENERGY_UNITS = {unit for unit in UNITS if unit.endswith("Wh")}
POWER_UNITS = {unit for unit in UNITS if unit.endswith("W")}
ORIGIN = "mods.projects"
TYNDP_PREFIX = "TYNDP-"  # project_id prefix of the TYNDP project list
NUCLEAR = "nuclear"


def empty_register() -> pd.DataFrame:
    """
    A register without records, with every column of the schema.

    Returns
    -------
    :
        Empty frame with the input columns plus ``status`` and ``brownfield``.
    """
    return pd.DataFrame(columns=PROJECT_REGISTER_COLUMNS + ["status", "brownfield"])


def split_overrides(overrides: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Split the override rows by the rule that applies them.

    Parameters
    ----------
    overrides
        All rows of ``data/pypsa-at/project_overrides.csv``.

    Returns
    -------
    :
        The rows of TYNDP projects, which ``build_tyndp_projects_at`` applies to
        the source list, and the rows of all other projects.
    """
    tyndp = overrides["project_id"].astype(str).str.startswith(TYNDP_PREFIX)
    return overrides[tyndp], overrides[~tyndp]


def included_statuses(config: dict, sector: str) -> set[str]:
    """
    Normalized statuses of the projects a sector includes.

    Parameters
    ----------
    config
        ``mods.projects``.
    sector
        A key of ``mods.projects.sectors``.

    Returns
    -------
    :
        ``FID`` and ``planned``, and ``under_discussion`` if the sector
        includes it.
    """
    discussed = config["sectors"][sector]["under_discussion"]
    return {"FID", "planned"} | ({"under_discussion"} if discussed else set())


def apply_overrides(records: pd.DataFrame, overrides: pd.DataFrame) -> pd.DataFrame:
    """
    Set single values of project records from the sourced override rows.

    Parameters
    ----------
    records
        Project records with a ``project_id`` column.
    overrides
        Rows with ``project_id``, ``field`` (a column of the records),
        ``value`` and ``reference``.

    Returns
    -------
    :
        The records with the override values set.

    Raises
    ------
    ValueError
        If an override has no reference, sets a value twice, or names a
        project or a field that is not in the records.
    """
    records = records.copy()
    if overrides.empty:
        return records
    unsourced = overrides[
        overrides["reference"].fillna("").astype(str).str.strip() == ""
    ]
    if not unsourced.empty:
        raise ValueError(
            "Project overrides need a reference: "
            f"{sorted(unsourced['project_id'].astype(str))}"
        )
    twice = overrides[overrides.duplicated(["project_id", "field"], keep=False)]
    if not twice.empty:
        raise ValueError(
            f"Projects overridden twice: {sorted(set(twice['project_id'].astype(str)))}"
        )
    unknown = set(overrides["project_id"]) - set(records["project_id"])
    if unknown:
        raise ValueError(f"Overrides for unknown projects: {sorted(map(str, unknown))}")
    fields = set(overrides["field"]) - (set(records.columns) - {"project_id"})
    if fields:
        raise ValueError(f"Overrides for unknown fields: {sorted(map(str, fields))}")
    for field, rows in overrides.groupby("field"):
        values = rows.set_index("project_id")["value"]
        hit = records["project_id"].isin(values.index)
        records[field] = records[field].astype(object)
        records.loc[hit, field] = records.loc[hit, "project_id"].map(values)
    return records


def _fail_rows(records: pd.DataFrame, mask: pd.Series, reason: str) -> None:
    """
    Raise naming the projects selected by ``mask``.

    Parameters
    ----------
    records
        The project records.
    mask
        Boolean selection of the broken records.
    reason
        What is wrong with them.

    Raises
    ------
    ValueError
        If ``mask`` selects any record.
    """
    if mask.any():
        names = sorted(records.loc[mask, "project_id"].astype(str))
        raise ValueError(f"Project register: {reason}: {names}")


def _check_records(records: pd.DataFrame) -> None:
    """
    Raise for records that break the schema (F-SC-06-REQ-01 criteria 1, 5).

    Parameters
    ----------
    records
        Project records with every schema column.

    Raises
    ------
    ValueError
        Naming the projects and the broken rule.
    """
    text = records.fillna("").astype(str).apply(lambda col: col.str.strip())
    _fail_rows(records, text["project_id"] == "", "records without project_id")
    _fail_rows(records, ~text["class"].isin(CLASSES), f"class not in {sorted(CLASSES)}")
    _fail_rows(
        records,
        ~text["technology"].isin(PROJECT_SECTORS),
        "technology without a sector in mods.constants.PROJECT_SECTORS",
    )
    grid = text["class"] == "grid"
    _fail_rows(
        records,
        grid & ~text["component"].isin(GRID_COMPONENTS),
        f"grid projects need a component in {sorted(GRID_COMPONENTS)}",
    )
    _fail_rows(
        records,
        ~grid & ~text["component"].isin(NON_GRID_COMPONENTS),
        f"non-grid projects need a component in {sorted(NON_GRID_COMPONENTS)}",
    )
    _fail_rows(
        records,
        grid & ((text["location0"] == "") | (text["location1"] == "")),
        "grid projects need location0 and location1",
    )
    _fail_rows(
        records,
        grid & (text["location0"] == text["location1"]),
        "grid projects need two different end locations",
    )
    _fail_rows(
        records, ~grid & (text["location"] == ""), "non-grid projects need a location"
    )
    store = text["component"] == "Store"
    _fail_rows(
        records,
        store & ~text["unit"].isin(ENERGY_UNITS),
        f"Store projects need an energy unit in {sorted(ENERGY_UNITS)}",
    )
    _fail_rows(
        records,
        ~store & ~text["unit"].isin(POWER_UNITS),
        f"projects other than Store need a power unit in {sorted(POWER_UNITS)}",
    )
    capacity = pd.to_numeric(records["capacity"], errors="coerce")
    _fail_rows(records, ~(capacity > 0), "capacity must be a positive number")
    year = pd.to_numeric(records["commissioning_year"], errors="coerce")
    _fail_rows(
        records,
        year.isna(),
        "no commissioning year; add a sourced row to data/pypsa-at/project_overrides.csv",
    )
    for column in ("source", "edition", "source_status"):
        _fail_rows(records, text[column] == "", f"records without {column}")
    _fail_rows(
        records,
        ~text["source_status"].isin(PROJECT_STATUS_MAP),
        "source status without a mapping in mods.constants.PROJECT_STATUS_MAP",
    )


def _drop_duplicates(records: pd.DataFrame) -> pd.DataFrame:
    """
    Drop identical records and fail for conflicting ones (criterion 4).

    Parameters
    ----------
    records
        Checked project records.

    Returns
    -------
    :
        One record per ``project_id``.

    Raises
    ------
    ValueError
        If two records of one project differ in any column, naming the
        project and the columns.
    """
    unique = records.drop_duplicates()
    conflicts = unique[unique["project_id"].duplicated(keep=False)]
    if not conflicts.empty:
        details = {
            str(pid): sorted(
                col
                for col in PROJECT_REGISTER_COLUMNS
                if group[col].astype(str).nunique() > 1
            )
            for pid, group in conflicts.groupby("project_id")
        }
        raise ValueError(
            f"Project register: conflicting records (project: columns): {details}"
        )
    return unique.reset_index(drop=True)


def _check_one_source(records: pd.DataFrame) -> None:
    """
    Fail when one corridor takes projects from two sources (criterion 7).

    A non-grid corridor is a technology at a location, a grid corridor a
    technology between two locations in either orientation.

    Parameters
    ----------
    records
        Project records without duplicates.

    Raises
    ------
    ValueError
        Naming the corridor and its sources.
    """
    endpoints = records[["location0", "location1"]].astype(str)
    pair = endpoints.min(axis=1) + "<->" + endpoints.max(axis=1)
    site = records["location"].astype(str).where(records["class"] != "grid", pair)
    corridor = records["technology"] + " " + site
    sources = records.groupby(corridor)["source"].unique()
    shared = sources[sources.map(len) > 1]
    if not shared.empty:
        details = {key: sorted(value) for key, value in shared.items()}
        raise ValueError(
            "Project register: corridors with projects from more than one source "
            f"(corridor: sources): {details}"
        )


def build_register(
    parts: Iterable[pd.DataFrame],
    overrides: pd.DataFrame,
    base_year: int,
    grid_snapshot_year: int | None = None,
) -> pd.DataFrame:
    """
    Join, check and normalize the project records of every source.

    Parameters
    ----------
    parts
        Project records per source, in the schema of this module.
    overrides
        Sourced override rows of :func:`apply_overrides`.
    base_year
        The first planning horizon of the run.
    grid_snapshot_year
        Year of the snapshot of the pinned grid dataset; grid projects
        commissioned at or before it are brownfield. ``None`` uses the base
        year.

    Returns
    -------
    :
        The register: schema columns plus ``status`` and ``brownfield``.

    Raises
    ------
    ValueError
        For missing columns, broken or conflicting records, a missing
        commissioning year or a corridor with two sources.
    """
    frames = []
    for part in parts:
        if missing := [
            col for col in PROJECT_REGISTER_COLUMNS if col not in part.columns
        ]:
            raise ValueError(f"Project records lack the columns {missing}.")
        frames.append(part[PROJECT_REGISTER_COLUMNS])
    records = pd.concat(
        [empty_register()[PROJECT_REGISTER_COLUMNS]] + frames, ignore_index=True
    )
    if records.empty:
        return empty_register()
    records = apply_overrides(records, overrides)
    _check_records(records)
    records["capacity"] = records["capacity"].astype(float)
    records["commissioning_year"] = (
        records["commissioning_year"].astype(float).astype(int)
    )
    records = _drop_duplicates(records)
    _check_one_source(records)
    records["status"] = records["source_status"].map(PROJECT_STATUS_MAP)
    cutoff = pd.Series(base_year, index=records.index)
    if grid_snapshot_year is not None:
        cutoff[records["class"] == "grid"] = max(base_year, grid_snapshot_year)
    records["brownfield"] = records["commissioning_year"] <= cutoff
    for idx, row in records[records["brownfield"]].iterrows():
        logger.info(
            f"Project {row['project_id']} ({row['technology']}, "
            f"{row['commissioning_year']}) is commissioned at or before "
            f"{cutoff[idx]}: brownfield of its domain, not a project."
        )
    return records


def projects_in_grid_snapshot(register: pd.DataFrame, base_year: int) -> pd.DataFrame:
    """
    Grid projects that the snapshot-year cutoff assigns to the grid dataset.

    These are commissioned after the base year but at or before the snapshot
    year, so the register expects them in the OSM grid; a human checks them
    against the map of the archive (decision Q13 A on PR #283).

    Parameters
    ----------
    register
        The register of :func:`build_register`.
    base_year
        The first planning horizon of the run.

    Returns
    -------
    :
        The matching register rows.
    """
    if register.empty:
        return register
    selected = (
        (register["class"] == "grid")
        & register["brownfield"].astype(bool)
        & (register["commissioning_year"] > base_year)
    )
    return register[selected]


def _matches(technology: str, location: str, rules: Iterable[tuple[str, str]]) -> bool:
    """
    Whether a technology at a location matches one of ``(technology, prefix)``.

    Parameters
    ----------
    technology
        The carrier.
    location
        The bus location.
    rules
        Pairs of technology and location prefix; an empty prefix matches all.

    Returns
    -------
    :
        ``True`` if any rule matches.
    """
    return any(
        technology == tech and str(location).startswith(prefix)
        for tech, prefix in rules
    )


def capacity_in_model_units(records: pd.DataFrame) -> pd.Series:
    """
    Capacity of each record in MW or MWh.

    Parameters
    ----------
    records
        Register records with ``capacity`` and ``unit``.

    Returns
    -------
    :
        Capacity in the model base unit, indexed like ``records``.
    """
    return records["capacity"].astype(float) * records["unit"].map(UNITS)


def _nuclear_row(projects: pd.DataFrame, horizons: list[int]) -> dict:
    """
    The one nuclear row: FID capacity of the register in every horizon.

    Nuclear expands only through its FID projects (F-PP-07-REQ-01,
    F-SC-06-REQ-03 criteria 6, 7). The projects are fixed vintages, so one
    ``All`` row with their capacity leaves no room for other additions;
    planned projects raise no bound, and the row applies in every horizon.

    Parameters
    ----------
    projects
        Nuclear register records after the base year, with ``value`` in MW.
    horizons
        The planning horizons of the run.

    Returns
    -------
    :
        A corridor register row; 0 in every horizon without FID projects.
    """
    fid = projects[projects["status"] == "FID"]
    row = {
        "location": "All",
        "component": "Link",
        "carrier": NUCLEAR,
        "bus_carrier": "",
        "accessor": "capacity",
        "basis": "additions",
        "scope": "horizon",
        "sense": "max",
        "origin": f"{ORIGIN}.nuclear_from_projects",
    }
    for year in horizons:
        row[str(year)] = fid.loc[fid["commissioning_year"] <= year, "value"].sum()
    return row


def project_corridor_rows(
    register: pd.DataFrame, horizons: Iterable[int], config: dict
) -> pd.DataFrame:
    """
    Non-grid projects as ``additions`` upper-bound rows (F-SC-06-REQ-03).

    Per technology, component and location the row value of a horizon is the
    capacity of the included projects commissioned after the base year and at
    or before the horizon (criterion 1). FID and planned projects count, and
    ``under_discussion`` ones only when their sector includes them (criteria
    3, 4); the FID vintages need no lower bound (criterion 2). A horizon after
    the last restricted year of the sector has no bound, except for the
    corridors of :data:`mods.constants.PROJECT_BOUND_EVERY_HORIZON`
    (criterion 5). Sectors with ``bounds: false`` and the corridors of
    :data:`mods.constants.PROJECT_UNBOUNDED` get no row. Nuclear gets the row
    of :func:`_nuclear_row` when ``nuclear_from_projects`` is on, and no row
    otherwise, so the PEMMDB band stays its only bound (owner decision D7).

    Parameters
    ----------
    register
        The register of :func:`build_register`.
    horizons
        The planning horizons of the run; the first is the base year.
    config
        ``mods.projects``.

    Returns
    -------
    :
        Validated corridor register rows with origin ``mods.projects``.
    """
    horizons = sorted(int(year) for year in horizons)
    columns = KEY_COLUMNS + [str(year) for year in horizons]
    if not config["enable"]:
        return validate_register(pd.DataFrame(columns=columns), horizons)
    projects = register[(register["class"] == "non-grid") & ~register["brownfield"]]
    projects = projects.assign(
        sector=projects["technology"].map(PROJECT_SECTORS),
        value=capacity_in_model_units(projects),
    )
    sectors = config["sectors"]
    included = pd.Series(
        [
            status in included_statuses(config, sector)
            for status, sector in zip(projects["status"], projects["sector"])
        ],
        index=projects.index,
        dtype=bool,
    )
    bounded = projects["sector"].map(lambda s: sectors[s]["bounds"]).astype(bool)
    rows = []
    nuclear = projects["technology"] == NUCLEAR
    if config["nuclear_from_projects"]:
        rows.append(_nuclear_row(projects[nuclear], horizons))
    projects = projects[included & bounded & ~nuclear]
    for (technology, component, location), group in projects.groupby(
        ["technology", "component", "location"]
    ):
        if _matches(technology, location, PROJECT_UNBOUNDED):
            continue
        sector = PROJECT_SECTORS[technology]
        if _matches(technology, location, PROJECT_BOUND_EVERY_HORIZON):
            last = max(horizons)
        elif sector == "co2":
            last = int(config["last_restricted_year_co2"])
        else:
            last = int(config["last_restricted_year"])
        row = {
            "location": location,
            "component": component,
            "carrier": technology,
            "bus_carrier": "",
            "accessor": "capacity",
            "basis": "additions",
            "scope": "horizon",
            "sense": "max",
            "origin": ORIGIN,
        }
        for year in horizons:
            committed = group.loc[group["commissioning_year"] <= year, "value"].sum()
            row[str(year)] = committed if year <= last else np.nan
        rows.append(row)
    return validate_register(pd.DataFrame(rows, columns=columns), horizons)
