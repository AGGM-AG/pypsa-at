# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
FID non-grid projects as fixed vintages (F-SC-06-REQ-03 criterion 2).

One generic step for every asset class: an FID project of the register becomes
a copy of the technology's extendable component at the project's location,
with the project capacity, ``build_year`` equal to the commissioning year and
no extendability. The copy is added in the first planning horizon at or after
commissioning; ``add_brownfield`` carries it into later horizons like any
other fixed vintage. The vintage capacity is deducted from the template's
``p_nom_max`` (``e_nom_max``), as upstream does for existing capacity. The copy keeps the technology-data capital cost, so the
reported cost includes it (owner decision D3 on PR #279); excluding existing
capacity from the objective is F-SC-07.
"""

import logging

import pandas as pd
import pypsa
from snakemake.script import Snakemake

from mods.constraints.project_register import capacity_in_model_units

logger = logging.getLogger(__name__)

NOMINAL = {
    "Generator": "p_nom",
    "Link": "p_nom",
    "StorageUnit": "p_nom",
    "Store": "e_nom",
}
PORT = {"Generator": "bus", "Link": "bus0", "StorageUnit": "bus", "Store": "bus"}


def due_projects(
    register: pd.DataFrame, horizon: int, previous: int | None
) -> pd.DataFrame:
    """
    FID non-grid projects whose vintage enters in ``horizon``.

    Parameters
    ----------
    register
        The project register.
    horizon
        The planning horizon being composed.
    previous
        The planning horizon before it, ``None`` in the base year.

    Returns
    -------
    :
        Projects commissioned after ``previous`` and at or before ``horizon``;
        brownfield projects never enter.
    """
    selected = (
        (register["class"] == "non-grid")
        & (register["status"] == "FID")
        & ~register["brownfield"].astype(bool)
        & (register["commissioning_year"] <= horizon)
    )
    if previous is not None:
        selected &= register["commissioning_year"] > previous
    return register[selected]


def template_component(n: pypsa.Network, project: pd.Series) -> str:
    """
    Name of the extendable component a project vintage copies.

    Parameters
    ----------
    n
        The pre-network.
    project
        A register record.

    Returns
    -------
    :
        The single extendable component of the project's class and technology
        whose port bus has a location starting with the project location.

    Raises
    ------
    ValueError
        If no such component or more than one exists, naming the project.
    """
    c = project["component"]
    static = n.components[c].static
    nominal = NOMINAL[c]
    location = n.buses["location"].reindex(static[PORT[c]]).fillna("").to_numpy()
    candidates = static.index[
        (static["carrier"] == project["technology"])
        & static[f"{nominal}_extendable"]
        & pd.Series(location, index=static.index).str.startswith(
            str(project["location"])
        )
    ]
    if len(candidates) != 1:
        raise ValueError(
            f"FID project {project['project_id']}: needs exactly one extendable "
            f"{c} of carrier {project['technology']!r} at location "
            f"{project['location']!r} as template, found {list(candidates)}."
        )
    return candidates[0]


def add_project_vintages(
    n: pypsa.Network, register: pd.DataFrame, horizon: int, previous: int | None
) -> pd.Index:
    """
    Add the fixed vintages of the FID projects due in ``horizon``.

    Parameters
    ----------
    n
        The pre-network, modified in place.
    register
        The project register.
    horizon
        The planning horizon being composed.
    previous
        The planning horizon before it, ``None`` in the base year.

    Returns
    -------
    :
        Names of the added components.

    Raises
    ------
    ValueError
        If a project has no unique template or its vintage name exists.
    """
    projects = due_projects(register, horizon, previous)
    capacity = capacity_in_model_units(projects)
    added = []
    for idx, project in projects.iterrows():
        c = project["component"]
        nominal = NOMINAL[c]
        template = template_component(n, project)
        name = f"{template} {project['project_id']}"
        if name in n.components[c].static.index:
            raise ValueError(
                f"FID project {project['project_id']}: {c} {name!r} exists."
            )
        vintage = n.components[c].static.loc[[template]].copy()
        vintage.index = [name]
        vintage[nominal] = capacity[idx]
        vintage[f"{nominal}_min"] = 0.0
        vintage[f"{nominal}_max"] = capacity[idx]
        vintage[f"{nominal}_extendable"] = False
        vintage["build_year"] = int(project["commissioning_year"])
        n.add(c, vintage.index, **vintage.to_dict("list"))
        # the vintage uses up potential of its template, as upstream deducts
        # existing capacity from p_nom_max
        static = n.components[c].static
        static.loc[template, f"{nominal}_max"] = max(
            static.at[template, f"{nominal}_max"] - capacity[idx],
            static.at[template, f"{nominal}_min"],
        )
        for attr, series in n.components[c].dynamic.items():
            if template in series.columns:
                series[name] = series[template]
        added.append(name)
        logger.info(
            f"FID project {project['project_id']}: fixed {c} {name!r} with "
            f"{nominal}={capacity[idx]:.1f}, build_year {vintage['build_year'].iat[0]}."
        )
    return pd.Index(added)


def add_fid_vintages(n: pypsa.Network, snakemake: Snakemake) -> None:
    """
    Add the FID non-grid projects of the register as fixed vintages.

    Runs in every horizon, also when the bounds of a sector are disabled
    (F-SC-06-REQ-03 criterion 5); returns early when
    ``mods.projects.enable`` is false.

    Parameters
    ----------
    n
        The pre-network, modified in place.
    snakemake
        The Snakemake object; reads ``input.projects``,
        ``params.mods["projects"]``, ``params.planning_horizons`` and
        ``wildcards.horizon``.
    """
    if not snakemake.params.mods["projects"]["enable"]:
        logger.info("Skipping project vintages: mods.projects.enable is false.")
        return
    horizon = int(snakemake.wildcards.horizon)
    horizons = sorted(int(year) for year in snakemake.params.planning_horizons)
    earlier = [year for year in horizons if year < horizon]
    previous = earlier[-1] if earlier else None
    register = pd.read_csv(snakemake.input.projects)
    added = add_project_vintages(n, register, horizon, previous)
    logger.info(f"Added {len(added)} FID project vintages in {horizon}.")
