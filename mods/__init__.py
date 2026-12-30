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
    "aggregate_by_cluster_and_country": "mods.network.pemmdb",
    "aggregate_energiemosaik": "mods.demand.electricity",
    "aggregate_heatmap": "mods.demand.heat_map",
    "AGRICULTURE_HEAT": "mods.constants",
    "allocate_grid_projects": "mods.network.grid_projects",
    "apply_annual_demand_overrides": "mods.demand.annual",
    "apply_custom_clustering": "mods.clustering.custom",
    "apply_electricity_base_load": "mods.demand.electricity",
    "apply_industrial_demand_profiles": "mods.demand.industrial_demand",
    "apply_overrides": "mods.constraints.project_register",
    "boiler_efficiencies": "mods.demand.heat_demand",
    "build_base_load_table": "mods.demand.electricity",
    "build_register": "mods.constraints.project_register",
    "check_complete": "mods.utils",
    "check_corridors": "mods.constraints.corridors",
    "clustering_name": "mods.clustering.utils",
    "concat_registers": "mods.constraints.corridor_register",
    "constraint_corridors": "mods.constraints.corridors",
    "constraint_domestic_fuels": "mods.constraints.eag",
    "constraint_national_co2_budgets": "mods.constraints.co2_budget",
    "constraint_ntc_flow_limits": "mods.constraints.tyndp",
    "constraint_renewable_balance": "mods.constraints.eag",
    "corridor_rows": "mods.constraints.corridor_register",
    "degree_day_ratio": "mods.demand.heat_demand",
    "DISTRICT_HEAT": "mods.constants",
    "district_regions": "mods.demand.electricity",
    "edition_year": "mods.utils",
    "empty_register": "mods.constraints.project_register",
    "filter_inter_regional_lines": "mods.network.osm_lines",
    "filter_transmission_projects": "mods.network.upstream_projects",
    "get_relevant_links_and_lines": "mods.utils",
    "HYDRO_CARRIER_MAPPING": "mods.constants",
    "included_statuses": "mods.constraints.project_register",
    "KEY_COLUMNS": "mods.constraints.corridor_register",
    "lossy_bidirectional_links": "mods.network.pypsa_de",
    "map_at_nuts3_to_nuts2": "mods.clustering.utils",
    "map_to_clustering": "mods.clustering.utils",
    "mean_load_power": "mods.network.pypsa_de",
    "modify_prenetwork": "mods.network.common",
    "municipality_regions": "mods.demand.electricity",
    "NEA_AGRICULTURE": "mods.constants",
    "NEA_BASE_LOAD_SECTORS": "mods.constants",
    "NEA_BOILERS": "mods.constants",
    "NEA_COOLING_TWH": "mods.constants",
    "nea_base_load_targets": "mods.demand.electricity",
    "NEA_ELECTRICITY": "mods.constants",
    "NEA_HEAT_SECTORS": "mods.constants",
    "NEA_HEAT_USE": "mods.constants",
    "NEA_OTHER_USES": "mods.constants",
    "NEA_PROCESS_HEAT_USES": "mods.constants",
    "NUCLEAR": "mods.constraints.project_register",
    "NUTS2_CODES": "mods.constants",
    "ORIGIN": "mods.constraints.project_register",
    "prepare_sector_network": "mods.network.common",
    "prepare_solve": "mods.solve",
    "PROJECT_REGISTER_COLUMNS": "mods.constraints.project_register",
    "project_corridor_rows": "mods.constraints.project_register",
    "PROJECT_STATUS_MAP": "mods.constants",
    "projects_in_grid_snapshot": "mods.constraints.project_register",
    "read_energiemosaik": "mods.demand.electricity",
    "read_register": "mods.constraints.corridor_register",
    "read_tyndp_zones": "mods.utils",
    "regulatory_rows": "mods.constraints.regulatory",
    "require_110_kv": "mods.network.osm_lines",
    "resolve_tyndp_locations": "mods.utils",
    "result_licence": "mods.data_licences",
    "round_grid_projects": "mods.network.grid_projects",
    "sanity_check_links_and_lines": "mods.utils",
    "scale_loads": "mods.network.pypsa_de",
    "select_tyndp": "mods.utils",
    "split_overrides": "mods.constraints.project_register",
    "state_table": "mods.network.grid_projects",
    "TJ_PER_TWH": "mods.constants",
    "TRANSMISSION_KV": "mods.network.osm_lines",
    "TYNDP_NO_SCENARIO": "mods.utils",
    "TYNDP_PREFIX": "mods.constraints.project_register",
    "tyndp_proxies": "mods.utils",
    "UNITS": "mods.constants",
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
