# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Join the rows of every source into the corridor register (F-SC-02-REQ-01).

The register ``resources/<prefix>/<run>/corridors.csv`` is built once per scenario from its
effective configuration and is the only file of bounds the solve step reads.
Sources write register rows themselves; this step joins them, rejects rows with
the same key from two sources, and fails when the ``adjustments`` block of
PyPSA-Eur is enabled next to the register (criterion 7).

Outputs
-------

- ``resources/<prefix>/<run>/corridors.csv``: the corridor register.
"""

import logging

import pandas as pd
from snakemake.script import Snakemake

from mods.constraints.corridor_register import concat_registers
from mods.constraints.project_register import NUCLEAR, ORIGIN
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)


def enabled_adjustments(adjustments: dict) -> list[str]:
    """
    The enabled blocks of the PyPSA-Eur ``adjustments`` configuration.

    Parameters
    ----------
    adjustments
        ``config["adjustments"]``.

    Returns
    -------
    :
        Names of the blocks whose value is neither ``false`` nor empty.
    """
    return [key for key, value in (adjustments or {}).items() if value]


def check_nuclear_bound_once(register: pd.DataFrame) -> None:
    """
    Fail when a row other than the project row bounds nuclear.

    With ``mods.projects.nuclear_from_projects`` nuclear follows its projects
    alone (F-SC-06-REQ-03 criterion 7, F-SC-01-REQ-01 criterion 4).

    Parameters
    ----------
    register
        The joined corridor register.

    Raises
    ------
    ValueError
        Naming the origins of the other nuclear rows.
    """
    carriers = register["carrier"].str.split("+")
    nuclear = carriers.map(lambda names: NUCLEAR in names)
    others = register[
        nuclear & (register["origin"] != f"{ORIGIN}.nuclear_from_projects")
    ]
    if not others.empty:
        raise ValueError(
            "mods.projects.nuclear_from_projects bounds nuclear by its projects, but "
            f"the rows of {sorted(set(others['origin']))} bound nuclear too. Disable "
            "their nuclear rows (e.g. the PEMMDB nuclear band) or the switch."
        )


def main(snakemake: Snakemake) -> pd.DataFrame:
    """
    Build the corridor register.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object.

    Returns
    -------
    :
        The register.

    Raises
    ------
    ValueError
        If ``adjustments`` is enabled while the register is enabled.
    """
    if snakemake.params.corridors["enable"] and (
        blocks := enabled_adjustments(snakemake.params.adjustments)
    ):
        raise ValueError(
            f"The adjustments block(s) {blocks} change costs and potentials next to "
            "the corridor register (mods.corridors). Bounds come from the register "
            "and costs from the cost files: set adjustments.<block>: false."
        )
    horizons = [int(year) for year in snakemake.params.planning_horizons]
    paths = [
        snakemake.input.hydro,
        snakemake.input.regulatory,
        snakemake.input.projects,
    ]
    if snakemake.params.tyndp_enable and snakemake.params.pemmdb_enable:
        paths.append(snakemake.input.pemmdb)
    parts = [pd.read_csv(path) for path in paths]
    register = concat_registers(parts, horizons)
    if snakemake.params.projects["nuclear_from_projects"]:
        check_nuclear_bound_once(register)
    logger.info(f"Corridor register: {len(register)} rows from {len(parts)} sources.")
    return register


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_corridors_at", run="AT_KN2040")

    configure_logging(snakemake)
    set_scenario_config(snakemake)
    main(snakemake).to_csv(snakemake.output.corridors, index=False)
