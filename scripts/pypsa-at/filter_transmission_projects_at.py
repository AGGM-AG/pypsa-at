# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Remove the upstream transmission projects with an Austrian endpoint.

Thin Snakemake wrapper around :func:`mods.filter_transmission_projects`. The
upstream rule ``build_transmission_projects`` writes its tables as ``*-raw``
files; this rule writes the tables that ``add_transmission_projects_and_dlr``
reads, without projects touching Austria (F-EG-05-REQ-01 criterion 5), and
fails when the base grid holds entities under construction while grid projects
are enabled (decision Q13 A on PR #283).

Outputs
-------

- ``resources/<prefix>/<run>/transmission_projects/<table>.csv``: the
  filtered tables.
- ``resources/<prefix>/<run>/transmission_projects/removed_at.csv``: one row
  per removed project.
"""

import logging
import shutil

import pandas as pd
import pypsa

from mods import filter_transmission_projects
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)

if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("filter_transmission_projects_at", run="AT_KN2040")

    configure_logging(snakemake)
    set_scenario_config(snakemake)

    n = pypsa.Network(snakemake.input.base_network)
    names = ("new_buses", "new_lines", "new_links", "adjust_lines", "adjust_links")
    tables = {
        name: pd.read_csv(
            snakemake.input[name], index_col=0, dtype={"bus0": str, "bus1": str}
        )
        for name in names
    }
    filtered, report = filter_transmission_projects(
        tables, n, snakemake.params.projects["enable"]
    )
    for name in names:
        if tables[name].empty:
            # keep the upstream form of an empty table
            shutil.copyfile(snakemake.input[name], snakemake.output[name])
        else:
            filtered[name].to_csv(snakemake.output[name])
    report.to_csv(snakemake.output.removed, index=False)
    logger.info(f"Removed {len(report)} upstream projects with an Austrian endpoint.")
