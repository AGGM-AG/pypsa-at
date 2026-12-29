# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Read the TYNDP transmission projects that concern Austria (F-EG-05-REQ-01).

The project list of the pinned TYNDP edition gives per project the status, the
commissioning year, the cost and the transfer capacity increase per border and
direction. It has no open licence, so it is downloaded from the pinned mirror
and neither tracked nor archived by PyPSA-AT.

Two tables come out of it, because a project can raise the NTC of an Austrian
border without crossing it:

- **Register records** of the projects that cross the Austrian border. A
  project lies between the regions of its substations
  (``data/pypsa-at/tyndp_project_locations.csv``). Its line capacity is the
  larger directional increase divided by ``lines.s_max_pu``, so that the line
  can carry the NTC it adds; a DC link has the increase itself.
- **NTC increases** of every project whose border entry names an Austrian
  border. Domestic lines that the clustering hides, and lines inside Germany,
  are built in reality and raise the NTC although the model has no component
  for them.

A row that concerns Austria with a missing value fails the build naming the
project; a sourced row in ``data/pypsa-at/project_overrides.csv`` supplies it.

Outputs
-------

- ``resources/<prefix>/<run>/tyndp_projects.csv``: project register records.
- ``resources/<prefix>/<run>/tyndp_ntc_projects.csv``: NTC increases.
"""

import logging

import pandas as pd
from pandas.api.typing import SeriesGroupBy
from snakemake.script import Snakemake

from mods import (
    PROJECT_REGISTER_COLUMNS,
    PROJECT_STATUS_MAP,
    TYNDP_PREFIX,
    apply_overrides,
    split_overrides,
)
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)

AUSTRIA = "AT00"  # market node
PROJECT_COLUMNS = {
    "Project ID": "project_id",
    "Project Name": "name",
    "Country": "country",
    "Commissioning Year estimated by the promoter": "commissioning_year",
    "Status": "source_status",
    "Is the project cross-border?": "cross_border",
    "Border": "border",
    "Transfer capacity increase A-B (MW)": "direct",
    "Transfer capacity increase B-A (MW)": "indirect",
    "Estimated CAPEX (Meuro)": "cost",
}
# main investment of a project -> technology and component of the register
ELEMENTS = {
    "ACTransmissionLine": ("AC", "Line"),
    "OnshoreACTransmissionCable": ("AC", "Line"),
    "DCTransmissionLine": ("DC", "Link"),
}
NTC_COLUMNS = [
    "project_id",
    "name",
    "from_node",
    "to_node",
    "direct",
    "indirect",
    "commissioning_year",
    "source_status",
    "status",
]


def read_projects(sheet: pd.DataFrame) -> pd.DataFrame:
    """
    The projects of the list that concern Austria, with register column names.

    Parameters
    ----------
    sheet
        The sheet ``Trans.Projects`` with its second row as header.

    Returns
    -------
    :
        One row per project that lies in Austria or names an Austrian border,
        and every project without a border entry, which cannot be judged.

    Raises
    ------
    ValueError
        If the sheet lacks a column, as after a change of the source layout.
    """
    sheet = sheet.rename(columns=lambda c: str(c).strip())
    if missing := [c for c in PROJECT_COLUMNS if c not in sheet.columns]:
        raise ValueError(f"The TYNDP project list lacks the columns {missing}.")
    projects = sheet[list(PROJECT_COLUMNS)].rename(columns=PROJECT_COLUMNS)
    austrian = projects["country"].fillna("").str.split(r"\W+").map(lambda c: "AT" in c)
    border = projects["border"].fillna("").str.contains(AUSTRIA)
    projects = projects[austrian | border | projects["border"].isna()].copy()
    projects["project_id"] = TYNDP_PREFIX + projects["project_id"].astype(str)
    return projects.reset_index(drop=True)


def check_projects(projects: pd.DataFrame) -> pd.DataFrame:
    """
    Fail for a missing value, an unknown status or an unclear border flag.

    Parameters
    ----------
    projects
        The projects of :func:`read_projects`, after the overrides.

    Returns
    -------
    :
        The projects with ``cross_border`` as booleans; an override supplies
        text, and every non-empty text is true in Python.

    Raises
    ------
    ValueError
        Naming the projects and their columns.
    """
    empty = projects.isna() | projects.astype(str).apply(lambda c: c.str.strip() == "")
    if empty.any(axis=None):
        gaps = {
            projects.at[idx, "project_id"]: row.index[row].tolist()
            for idx, row in empty[empty.any(axis=1)].iterrows()
        }
        raise ValueError(
            f"TYNDP projects with missing values (project: columns): {gaps}; add "
            "sourced rows to data/pypsa-at/project_overrides.csv"
        )
    unknown = ~projects["source_status"].isin(PROJECT_STATUS_MAP)
    if unknown.any():
        raise ValueError(
            "TYNDP projects with a status that is not in "
            "mods.constants.PROJECT_STATUS_MAP: "
            f"{projects.loc[unknown, ['project_id', 'source_status']].values.tolist()}"
        )
    text = projects["cross_border"].astype(str).str.strip().str.lower()
    unclear = ~text.isin(["true", "false"])
    if unclear.any():
        raise ValueError(
            "TYNDP projects whose cross_border is neither True nor False: "
            f"{projects.loc[unclear, ['project_id', 'cross_border']].values.tolist()}"
        )
    return projects.assign(cross_border=text == "true")


def ntc_increases(projects: pd.DataFrame) -> pd.DataFrame:
    """
    NTC increase per project and Austrian border.

    A project lists its borders and their increases as parallel, line-separated
    entries. Every border is written from Austria to the neighbour.

    Parameters
    ----------
    projects
        Checked projects.

    Returns
    -------
    :
        Rows with an increase above zero in at least one direction, in the
        columns ``NTC_COLUMNS``; ``direct`` is the increase out of Austria.

    Raises
    ------
    ValueError
        If the entries of a project do not match in number.
    """
    rows = []
    for project in projects.to_dict("records"):
        entries = [str(project[c]).split() for c in ("border", "direct", "indirect")]
        if len({len(entry) for entry in entries}) != 1:
            raise ValueError(
                f"{project['project_id']}: borders and increases differ in number: "
                f"{entries}"
            )
        for border, direct, indirect in zip(*entries):
            nodes = border.split("-")
            if AUSTRIA not in nodes:
                continue
            direct, indirect = float(direct), float(indirect)
            if nodes[0] != AUSTRIA:
                nodes, direct, indirect = nodes[::-1], indirect, direct
            if max(direct, indirect) <= 0:
                continue
            rows.append(
                project
                | {
                    "from_node": nodes[0],
                    "to_node": nodes[1],
                    "direct": direct,
                    "indirect": indirect,
                    "commissioning_year": int(float(project["commissioning_year"])),
                    "status": PROJECT_STATUS_MAP[project["source_status"]],
                }
            )
    return pd.DataFrame(rows, columns=NTC_COLUMNS)


def _line_technology(elements: SeriesGroupBy, pid: str) -> tuple[str, str]:
    """
    Return the technology and the component of a project's line.

    Parameters
    ----------
    elements
        Element types of the main investments, grouped by project ID.
    pid
        The project ID.

    Returns
    -------
    :
        Technology and PyPSA component.

    Raises
    ------
    ValueError
        If the elements hold no line or both AC and DC lines.
    """
    found = set(elements.get_group(pid)) if pid in elements.groups else set()
    technologies = {ELEMENTS[e] for e in found if e in ELEMENTS}
    if len(technologies) != 1:
        raise ValueError(f"{pid}: no single AC or DC line among {sorted(found)}.")
    return technologies.pop()


def register_records(
    projects: pd.DataFrame,
    investments: pd.DataFrame,
    increases: pd.DataFrame,
    locations: pd.DataFrame,
    s_max_pu: float,
    edition: str,
    countries: list[str],
) -> pd.DataFrame:
    """
    Register records of the projects that cross the Austrian border.

    Parameters
    ----------
    projects
        Checked projects.
    investments
        The sheet ``Trans.Investments`` with its second row as header.
    increases
        The table of :func:`ntc_increases`.
    locations
        Regions of the substations: ``project_id``, ``location0``,
        ``location1``, ``reference``.
    s_max_pu
        Share of its capacity a line may carry (``lines.s_max_pu``).
    edition
        The TYNDP edition.
    countries
        Countries of the run; a project that ends in another one is left out,
        as its border is.

    Returns
    -------
    :
        Records in the register schema.

    Raises
    ------
    ValueError
        If a project has no location row, not exactly one Austrian border or
        no single technology.
    """
    owner = next(c for c in investments.columns if "belongs to project" in str(c))
    main = investments[investments["Is Main Investment(s)"].astype(bool)]
    elements = main.groupby(TYNDP_PREFIX + main[owner].astype(str))["Type of Element"]
    located = locations.set_index("project_id")
    records = []
    for project in projects[projects["cross_border"]].to_dict("records"):
        pid = project["project_id"]
        border = increases[increases["project_id"] == pid]
        if len(border) != 1:
            raise ValueError(f"{pid}: {len(border)} Austrian borders instead of one.")
        if pid not in located.index:
            raise ValueError(
                f"{pid} ({project['name']}): no substation regions; add a row to "
                "data/pypsa-at/tyndp_project_locations.csv"
            )
        ends = [located.at[pid, "location0"], located.at[pid, "location1"]]
        if outside := {end[:2] for end in ends} - set(countries):
            logger.info(f"{pid} left out: {sorted(outside)} not in the run.")
            continue
        technology, component = _line_technology(elements, pid)
        increase = float(border[["direct", "indirect"]].max(axis=None))
        records.append(
            {
                "project_id": pid,
                "name": project["name"],
                "class": "grid",
                "technology": technology,
                "component": component,
                "location0": ends[0],
                "location1": ends[1],
                "capacity": increase / (s_max_pu if component == "Line" else 1.0),
                "unit": "MW",
                "commissioning_year": int(float(project["commissioning_year"])),
                "cost": float(project["cost"]) * 1e6,
                "source": "TYNDP",
                "edition": edition,
                "source_status": project["source_status"],
            }
        )
    return pd.DataFrame(records, columns=PROJECT_REGISTER_COLUMNS)


def main(snakemake: Snakemake) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Build the register records and the NTC increases.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object.

    Returns
    -------
    :
        The register records and the NTC increases.
    """
    sheets = pd.read_excel(
        snakemake.input.project_list,
        sheet_name=["Trans.Projects", "Trans.Investments"],
        header=1,
    )
    overrides, _ = split_overrides(pd.read_csv(snakemake.input.overrides))
    projects = apply_overrides(read_projects(sheets["Trans.Projects"]), overrides)
    projects = check_projects(projects)
    increases = ntc_increases(projects)
    records = register_records(
        projects,
        sheets["Trans.Investments"],
        increases,
        pd.read_csv(snakemake.input.locations),
        float(snakemake.params.s_max_pu),
        str(snakemake.params.edition),
        list(snakemake.params.countries),
    )
    logger.info(
        f"TYNDP {snakemake.params.edition}: {len(records)} projects cross the "
        f"Austrian border, {increases['project_id'].nunique()} raise its NTC."
    )
    return records, increases


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_tyndp_projects_at", run="AT_KN2040")

    configure_logging(snakemake)
    set_scenario_config(snakemake)
    records, increases = main(snakemake)
    records.to_csv(snakemake.output.projects, index=False)
    increases.to_csv(snakemake.output.ntc, index=False)
