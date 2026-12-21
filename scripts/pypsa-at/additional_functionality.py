# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
PyPSA-AT entry point for ``solving.options.custom_extra_functionality``.

Delegates to the upstream PyPSA-DE ``additional_functionality`` first, then
appends PyPSA-AT specific constraints via :func:`mods.pypsa_at_constraints`.

The function name must equal the module basename — ``scripts/solve_network.py``
loads the configured script with ``getattr(module, module_name)``.
"""

import logging
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pandas as pd
import pypsa
from snakemake.script import Snakemake

from mods import (
    constraint_corridors,
    constraint_domestic_fuels,
    constraint_national_co2_budgets,
    constraint_ntc_flow_limits,
    constraint_renewable_balance,
)

logger = logging.getLogger(__name__)

# Load the upstream PyPSA-DE module via spec to avoid mutating sys.path and
# to sidestep the hyphenated ``scripts/pypsa-de/`` directory not being a valid
# Python package name.
_scripts_dir = Path(__file__).resolve().parent.parent
_UPSTREAM_PATH = _scripts_dir / "pypsa-de" / "additional_functionality.py"
_spec = spec_from_file_location("pypsa_de_additional_functionality", _UPSTREAM_PATH)
_pypsa_de_additional_functionality = module_from_spec(_spec)
_spec.loader.exec_module(_pypsa_de_additional_functionality)


def additional_functionality(
    n: pypsa.Network, snapshots: pd.Index, snakemake: Snakemake
) -> None:
    """Run upstream PyPSA-DE additional functionality, then PyPSA-AT constraints."""
    _pypsa_de_additional_functionality.additional_functionality(n, snapshots, snakemake)

    investment_year = int(snakemake.wildcards.horizon)
    constraint_national_co2_budgets(n, snakemake, investment_year)
    constraint_ntc_flow_limits(n, snakemake, investment_year)
    constraint_renewable_balance(n, snakemake, investment_year)
    constraint_domestic_fuels(n, snakemake, investment_year)
    constraint_corridors(n, snakemake, investment_year)
