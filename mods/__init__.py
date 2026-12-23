# SPDX-FileCopyrightText: 2023-2025 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
All used modifications for PyPSA-AT.

The names are loaded lazily (PEP 562): ``from mods import X`` imports only the
submodule that defines ``X``. A rule therefore loads, and declares as code
input, only the modules it uses, so a change to one module reruns only the
rules that load it (F-WF-07). The ``Snakefile`` helper ``at_code`` reads
``_SUBMODULES`` to follow these imports.
"""

from importlib import import_module
from typing import Any

# public name -> submodule that defines it
_SUBMODULES = {
    "TYNDP_TO_PYPSA_LOCATION_TRANSMISSION": "mods.constants",
    "apply_annual_demand_overrides": "mods.demand.annual",
    "apply_custom_clustering": "mods.clustering.custom",
    "apply_electricity_base_load": "mods.demand.electricity",
    "apply_industrial_demand_profiles": "mods.demand.industrial_demand",
    "constraint_corridors": "mods.constraints.corridors",
    "constraint_domestic_fuels": "mods.constraints.eag",
    "constraint_national_co2_budgets": "mods.constraints.co2_budget",
    "constraint_ntc_flow_limits": "mods.constraints.tyndp",
    "constraint_renewable_balance": "mods.constraints.eag",
    "filter_inter_regional_lines": "mods.network.osm_lines",
    "filter_transmission_projects": "mods.network.upstream_projects",
    "modify_prenetwork": "mods.network.common",
    "prepare_sector_network": "mods.network.common",
    "regulatory_rows": "mods.constraints.regulatory",
    "check_project_rounding": "mods.network.grid_projects",
    "round_grid_projects": "mods.network.grid_projects",
}

__all__ = sorted(_SUBMODULES)


def __getattr__(name: str) -> Any:
    """
    Import the submodule that defines a public name and return the name.

    Parameters
    ----------
    name
        A name from ``__all__``.

    Returns
    -------
    :
        The object the submodule defines under ``name``; cached in the
        module globals, so later lookups skip this function.

    Raises
    ------
    AttributeError
        If ``name`` is not a public name of ``mods``.
    """
    if name not in _SUBMODULES:
        raise AttributeError(f"module 'mods' has no attribute {name!r}")
    value = getattr(import_module(_SUBMODULES[name]), name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    """
    List the loaded and the lazily available names of ``mods``.

    Returns
    -------
    :
        The sorted module globals and public names.
    """
    return sorted(set(globals()) | set(__all__))
