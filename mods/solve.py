# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Orchestrator of the PyPSA-AT steps in the solve script."""

from typing import TYPE_CHECKING

import pypsa

from mods.data_licences import attach_licence_to_network_meta
from mods.network.grid_projects import check_project_rounding
from mods.utils import (
    attach_provenance_to_network_meta,
    attach_resources_to_network_meta,
)

if TYPE_CHECKING:
    from snakemake.script import Snakemake


def prepare_solve(n: pypsa.Network, snakemake: "Snakemake") -> None:
    """
    Apply all PyPSA-AT specific steps between network preparation and solve.

    This is the single entry point for AT code that runs before the solve in
    ``scripts/solve_network.py``; register new steps here. Changes of network
    components belong in ``modify_prenetwork``. A step that fails stops the run
    before a network is written.

    Parameters
    ----------
    n
        The prepared network, modified in place.
    snakemake
        The Snakemake object of the solve rule.

    Returns
    -------
    :
        Modifies the network in place.
    """
    params = snakemake.params

    # project rounding and upstream post_discretization exclude each other
    check_project_rounding(params.mods["projects"], params.solving["options"])

    attach_provenance_to_network_meta(n)
    attach_licence_to_network_meta(n, params.result_licence)
    attach_resources_to_network_meta(n, snakemake)
