# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Build the shared infrastructure project register (F-SC-06-REQ-01).

Joins the project records of every source, fills commissioning years from the
sourced overrides, checks and normalizes them (:mod:`mods.constraints.project_register`)
and writes the non-grid projects as ``additions`` rows of the corridor register
(F-SC-06-REQ-03).

Outputs
-------

- ``resources/<prefix>/<run>/projects.csv``: the project register.
- ``resources/<prefix>/<run>/corridors/projects.csv``: its corridor register rows.
"""

import logging

import pandas as pd
from snakemake.script import Snakemake

from mods.constraints.project_register import (
    build_register,
    empty_register,
    project_corridor_rows,
)
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)


def main(snakemake: Snakemake) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Build the project register and its corridor rows.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object.

    Returns
    -------
    :
        The register and its corridor register rows.
    """
    config = snakemake.params.projects
    horizons = sorted(int(year) for year in snakemake.params.planning_horizons)
    if config["enable"]:
        parts = [pd.read_csv(path) for path in snakemake.input.projects]
        overrides = pd.read_csv(snakemake.input.overrides)
        register = build_register(parts, overrides, base_year=horizons[0])
    else:
        logger.info("Project register disabled (mods.projects.enable: false).")
        register = empty_register()
    rows = project_corridor_rows(register, horizons, config)
    logger.info(
        f"Project register: {len(register)} projects, "
        f"{int(register['brownfield'].sum()) if len(register) else 0} brownfield, "
        f"{len(rows)} corridor rows."
    )
    return register, rows


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_project_register_at", run="AT_KN2040")

    configure_logging(snakemake)
    set_scenario_config(snakemake)
    register, rows = main(snakemake)
    register.to_csv(snakemake.output.projects, index=False)
    rows.to_csv(snakemake.output.corridors, index=False)
