# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Verify every corridor register row on the solved network (F-SC-02-REQ-03 crit. 6).

Each row with a value in the horizon is evaluated with ``n.statistics`` on the
solved network, with the same selection the constraint used. The table is
written next to the solved network; a value beyond its bound by more than
``mods.corridors.tol`` fails the rule and names the row. Base-year rows that
build no bound are evaluated as calibration checks (F-SC-02-REQ-01 crit. 3).

Outputs
-------

- ``results/.../networks/corridors_check_{horizon}.csv``: row key, horizon,
  method, bound, value, slack, dual, violated.
"""

import logging

import pypsa
from snakemake.script import Snakemake

from mods.constraints.corridor_register import read_register
from mods.constraints.corridors import check_corridors
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)


def main(snakemake: Snakemake):
    """
    Evaluate the register on the solved network and fail on a violation.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object.

    Returns
    -------
    :
        The check table.

    Raises
    ------
    ValueError
        If an applied row is violated by more than the tolerance.
    """
    horizons = [int(year) for year in snakemake.params.planning_horizons]
    horizon = int(snakemake.wildcards.horizon)
    tol = snakemake.params.corridors["tol"]
    register = read_register(snakemake.input.corridors, horizons)
    n = pypsa.Network(snakemake.input.network)
    check = check_corridors(n, register, horizon, min(horizons), tol)
    check.to_csv(snakemake.output.check, index=False)
    violated = check[check["violated"]]
    if not violated.empty:
        raise ValueError(
            f"Corridor register rows violated by more than {tol} in {horizon}:\n"
            f"{violated.to_string()}"
        )
    calibration = check[check["method"] == "calibration"]
    logger.info(
        f"{len(check) - len(calibration)} corridor rows hold in {horizon}; "
        f"{len(calibration)} base-year calibration rows reported."
    )
    return check


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("check_corridors_at", run="AT_KN2040", horizon=2030)

    configure_logging(snakemake)
    set_scenario_config(snakemake)
    main(snakemake)
