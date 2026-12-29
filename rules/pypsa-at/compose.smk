# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
PyPSA-AT patch to the compose_network rule.

Upstream composes the network in a single rule; PyPSA-DE extends it as
``compose_network_de`` (rules/pypsa-de/modifications.smk). The AT inputs and params of
the former ``prepare_sector_network_at``, ``add_existing_baseyear_at`` and
``modify_prenetwork_at`` overrides are merged into it here. The AT hooks in
``scripts/compose_network.py`` consume them.
"""

# Upstream inputs that an AT feature replaces when it is enabled (F-WF-02).
AT_REPLACED_COMPOSE_INPUTS = [
    "transport_demand",
    "transport_data",
    "avail_profile",
    "dsm_profile",
    "district_heat_share",
]


def upstream_compose_input(
    key: str,
) -> "Callable[[snakemake.io.Wildcards], str | list[str]]":
    """Input function for the PyPSA-DE compose input ``key``."""
    return lambda w: get_compose_inputs_de(w).get(key, [])


def get_compose_inputs_at(w):
    """PyPSA-DE compose inputs without the ones AT features replace."""
    inputs = get_compose_inputs_de(w)
    for key in AT_REPLACED_COMPOSE_INPUTS:
        inputs.pop(key, None)
    return inputs


use rule compose_network_de as compose_network_at with:
    input:
        unpack(get_compose_inputs_at),
        # former prepare_sector_network_at: AT replacements of upstream inputs
        transport_demand=branch(
            config_provider("demand", "transport", "use_nea_demand"),
            then=resources("transport_demand_at.csv"),
            otherwise=upstream_compose_input("transport_demand"),
        ),
        transport_data=branch(
            config_provider("demand", "transport", "use_nea_demand"),
            then=resources("transport_data_at.csv"),
            otherwise=upstream_compose_input("transport_data"),
        ),
        avail_profile=branch(
            config_provider("demand", "transport", "use_nea_demand"),
            then=resources("avail_profile_at.csv"),
            otherwise=upstream_compose_input("avail_profile"),
        ),
        dsm_profile=branch(
            config_provider("demand", "transport", "use_nea_demand"),
            then=resources("dsm_profile_at.csv"),
            otherwise=upstream_compose_input("dsm_profile"),
        ),
        district_heat_share=branch(
            demand_update_enabled("update_heat_nea"),
            then=resources("district_heat_share_{horizon}-modified_at.csv"),
            otherwise=upstream_compose_input("district_heat_share"),
        ),
        # former prepare_sector_network_at
        powerplants=resources("powerplants.csv"),
        inflow=resources("inflow_per_region.nc"),
        hydro_capacities=ancient("data/hydro_capacities.csv"),
        corridors=resources("corridors.csv"),
        projects=resources("projects.csv"),
        klien_ror_corridor=branch(
            config_provider("mods", "update_hydro_capacities_AT", "enable"),
            then=resources("klien_ror_corridor.csv"),
        ),
        industrial_demand_profiles=branch(
            config_provider("industry", "demand_profiles", "enable"),
            then=resources("industrial_demand_profiles.csv"),
        ),
        annual_demand_overrides=branch(
            config_provider("industry", "annual_demand_overrides", "enable"),
            then=resources("industrial_demand_overrides.csv"),
        ),
        # former modify_prenetwork_at
        tyndp_zones="data/pypsa-at/tyndp_zones.csv",
        tyndp_trajectories=branch(
            tyndp_enabled("PEMMDB_corridors"),
            then=resources("tyndp_trajectories.csv"),
        ),
        tyndp_transmission_trajectories=branch(
            tyndp_enabled("tyndp_lower_bounds"),
            then=resources("tyndp_transmission_trajectories.csv"),
        ),
        nuts3_buildings=branch(
            config_provider("mods", "klien_potential_limits", "enable"),
            then=resources("klien_potentials/nuts3_pv_buildings.csv"),
        ),
        nuts3_ground=branch(
            config_provider("mods", "klien_potential_limits", "enable"),
            then=resources("klien_potentials/nuts3_pv_ground.csv"),
        ),
        nuts3_wind=branch(
            config_provider("mods", "klien_potential_limits", "enable"),
            then=resources("klien_potentials/nuts3_wind.csv"),
        ),
        onwind_brownfield=resources("onwind_brownfield_at.csv"),
        biogas_plants_at=resources("biogas_plants_at.csv"),
        gas_input_nodes_simplified=resources("gas_input_locations_simplified.csv"),
        gas_storage_capacities="data/pypsa-at/gas_input_locations_s_AT35DE16_updated.csv",
        gas_distribution_grid="data/pypsa-at/AGGM_gas_distribution_grid_AT35.csv",
        clustered_gas_network=resources("gas_network_clustered.csv"),
        h2_imports_tyndp=branch(
            lambda w: config_provider("sector", "h2_topology_tyndp")(w)
            and tyndp_enabled("tyndp_h2_imports")(w),
            then=resources("h2_import_potentials_{horizon}.csv"),
        ),
        heat_demand_nea_at=branch(
            demand_update_enabled("update_heat_nea"),
            then=resources("heat_demand_nea_at.csv"),
        ),
        electricity_base_load_at=branch(
            config_provider("mods", "electricity_base_load", "enable"),
            then=resources("electricity_base_load_at.csv"),
        ),
        district_heat_share_at=branch(
            demand_update_enabled("update_heat_nea"),
            then=resources("district_heat_share_at.csv"),
        ),
        code_files=at_code(scripts("compose_network.py")),
    params:
        **rules.compose_network_de.params,
        # former prepare_sector_network_at
        consider_efficiency_classes=config_provider(
            "clustering", "consider_efficiency_classes"
        ),
        aggregation_strategies=config_provider("clustering", "aggregation_strategies"),
        exclude_carriers=config_provider("clustering", "exclude_carriers"),
        carrier_to_load_mapping=config_provider("demand", "carrier_to_load_mapping"),
        annual_demand_overrides=config_provider("industry", "annual_demand_overrides"),
        update_hydro_capacities_AT=config_provider("mods", "update_hydro_capacities_AT"),
        aviation_demand_factor=config_provider("mods", "aviation_demand_factor"),
        bev_dsm_start_year=config_provider("mods", "bev_dsm_start_year"),
        grid_projects=lambda w: {
            "length_factor": config_provider("lines", "length_factor")(w),
            "s_max_pu": config_provider("lines", "s_max_pu")(w),
            "h2_retrofit_capacity_per_ch4": config_provider(
                "sector", "H2_retrofit_capacity_per_CH4"
            )(w),
        },
        # former modify_prenetwork_at
        klien_potential_limits_enable=config_provider(
            "mods", "klien_potential_limits", "enable"
        ),
        klien_potential_limits_technologies=config_provider(
            "mods", "klien_potential_limits", "technologies"
        ),
        klien_potential_limits_use_technical_potentials=config_provider(
            "mods", "klien_potential_limits", "use_technical_potentials"
        ),
        klien_potential_limits_climate_scenario=config_provider(
            "mods", "klien_potential_limits", "climate_scenario"
        ),
        klien_potential_limits_year=config_provider(
            "mods", "klien_potential_limits", "year"
        ),
        klien_potential_limits_ambition=config_provider(
            "mods", "klien_potential_limits", "ambition"
        ),
        block_russian_gas_imports=config_provider("mods", "block_russian_gas_imports"),
        admin_levels=config_provider("clustering", "administrative"),
        custom_clustering=custom_clustering_at,
        nea_at_version=config_provider("data", "nea-at", "version"),
        heat_map_version=config_provider("data", "heat_demand_at", "version"),
        district_heat_version=config_provider("data", "district-heat-at", "version"),
        # read by mods (F-WF-07-REQ-02)
        mods=config_provider("mods"),
        biomass=config_provider("biomass"),
        full_network=config_provider("mods", "full_network", "enable"),
        add_biogas_to_power_plants_AT=config_provider(
            "mods", "add_biogas_to_power_plants_AT", "enable"
        ),
        electricity_base_load=config_provider("mods", "electricity_base_load"),
        use_nea_transport_demand=config_provider(
            "demand", "transport", "use_nea_demand"
        ),


ruleorder: compose_network_at > compose_network_de > compose_network
