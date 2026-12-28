# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Licences of the data sources a run reads (F-DA-09).

The AT registry ``data/pypsa-at/versions.csv`` says for every data source
whether its licence passes on to results and whether commercial use is allowed.
This module derives from it the licence of a result and stops a paid study that
reads a source without commercial use. The ``Snakefile`` imports it while it is
parsed, so it loads no heavy package.
"""

import csv
import logging
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pypsa import Network

logger = logging.getLogger(__name__)

AT_REGISTRY = Path(__file__).resolve().parents[1] / "data" / "pypsa-at" / "versions.csv"

# licence of a result that reads no source whose licence passes on
RESULT_LICENCE = "CC-BY-4.0"


def _reads_energiemosaik(config: dict) -> bool:
    block = config["mods"]["electricity_base_load"]
    return block["enable"] and block["distribution_key"] == "energiemosaik"


def _reads_heat_map(config: dict) -> bool:
    return config["demand"]["heat"]["apply_at_demand"]


def _reads_tyndp_projects(config: dict) -> bool:
    mods = config["mods"]
    return mods["tyndp"]["enable"] and mods["projects"]["enable"]


# Restricted sources that only some configurations read. The conditions repeat
# the switches that select the inputs of the rules; the graph tests in
# test/test_data_licences.py and test/test_feature_toggles.py compare both. A
# source without a condition counts as read, so none is missed.
READ_CONDITIONS: dict[str, Callable[[dict], bool]] = {
    "energiemosaik-at": _reads_energiemosaik,
    "heat_demand_at": _reads_heat_map,
    "tyndp-projects": _reads_tyndp_projects,
}


def read_licences(path: Path = AT_REGISTRY) -> dict[str, dict[str, str]]:
    """
    Read the registry attributes of every data source PyPSA-AT adds.

    Parameters
    ----------
    path
        The AT dataset registry.

    Returns
    -------
    :
        One supported registry row per dataset. The licence columns of the
        supported rows of a dataset agree (``test/test_data_sources_page.py``).
    """
    with path.open(newline="", encoding="utf-8") as file:
        return {
            row["dataset"]: row
            for row in csv.DictReader(file)
            if "supported" in row["tags"].split()
        }


def restricted_sources_read(
    config: dict, licences: dict[str, dict[str, str]] | None = None
) -> list[dict[str, str]]:
    """
    Registry rows of the restricted data sources a configuration reads.

    A source is restricted when its licence passes on to results or when it
    does not allow commercial use.

    Parameters
    ----------
    config
        The configuration of one run, scenario overrides included.
    licences
        Output of :func:`read_licences`; the AT registry by default.

    Returns
    -------
    :
        The rows, sorted by dataset.
    """
    licences = read_licences() if licences is None else licences
    return [
        row
        for dataset, row in sorted(licences.items())
        if (row["licence_passes_on"] == "yes" or row["commercial_use"] != "yes")
        and READ_CONDITIONS.get(dataset, lambda _: True)(config)
    ]


def result_licence(
    config: dict, licences: dict[str, dict[str, str]] | None = None
) -> dict[str, Any]:
    """
    Licence of the results of a run (F-DA-09-REQ-03).

    Parameters
    ----------
    config
        The configuration of one run, scenario overrides included.
    licences
        Output of :func:`read_licences`; the AT registry by default.

    Returns
    -------
    :
        ``licence``: CC-BY-4.0, or the licences that pass on, joined with
        ``AND``; ``sources``: the datasets that caused them, with licence and
        attribution; ``no_commercial_permission``: every dataset read without
        permission for commercial use, also when its licence does not pass on;
        ``paid_study``: the setting of the run.
    """
    rows = restricted_sources_read(config, licences)

    def describe(selected: list[dict[str, str]]) -> list[dict[str, str]]:
        keys = ("dataset", "license", "attribution")
        return [{key: row[key] for key in keys} for row in selected]

    sources = describe([row for row in rows if row["licence_passes_on"] == "yes"])
    not_commercial = describe([row for row in rows if row["commercial_use"] != "yes"])
    names = sorted({source["license"] for source in sources})
    return {
        "licence": " AND ".join(names) or RESULT_LICENCE,
        "sources": sources,
        "no_commercial_permission": not_commercial,
        "paid_study": config["mods"]["paid_study"]["enable"],
    }


def check_paid_study(
    configs: dict[str, dict], licences: dict[str, dict[str, str]] | None = None
) -> None:
    """
    Stop a paid study that reads data without commercial use (F-DA-09-REQ-04).

    Parameters
    ----------
    configs
        Configuration per run name, scenario overrides included.
    licences
        Output of :func:`read_licences`; the AT registry by default.

    Raises
    ------
    ValueError
        If ``mods.paid_study.enable`` is true for a run that reads such a
        source. The message names every run and source.
    """
    blocked = [
        f"  - run '{name}': {row['dataset']} ({row['license']}, {row['owner']})"
        for name, config in configs.items()
        if config["mods"]["paid_study"]["enable"]
        for row in restricted_sources_read(config, licences)
        if row["commercial_use"] != "yes"
    ]
    if blocked:
        raise ValueError(
            "mods.paid_study.enable is true, but data sources without permission "
            "for commercial use are read:\n" + "\n".join(blocked)
        )


def attach_licence_to_network_meta(n: "Network", licence: dict[str, Any]) -> None:
    """
    Write the licence of the result into ``n.meta["licence"]``.

    Called before the solve, next to the code provenance (F-DA-09-REQ-03).

    Parameters
    ----------
    n
        The network, modified in place.
    licence
        Output of :func:`result_licence`.
    """
    n.meta["licence"] = licence
    logger.info(f"Attached result licence {licence} to network meta.")
