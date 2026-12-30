# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
PyPSA-AT patch to the compose_network rule.

Upstream composes the network in a single rule. PyPSA-DE patches its inputs and
params in ``rules/compose.smk``; PyPSA-AT keeps that file unpatched and adds them here.
The AT inputs and params of the former ``prepare_sector_network_at``, ``add_existing_baseyear_at`` and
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


def get_compose_inputs_pypsa_de(w):
    """PyPSA-Eur compose inputs plus the PyPSA-DE inputs of modify_prenetwork."""
    inputs = get_compose_inputs(w)
    sector = config_provider("sector")(w)
    if not sector["enabled"]:
        return inputs

    horizon = int(w.horizon)
    uba_industry = sector["industry"] and horizon in config_provider(
        "pypsa-de", "uba_for_industry", "enable"
    )(w)
    inputs.update(
        district_heat_share=rules.modify_district_heat_share.output[
            "district_heat_share"
        ],
        german_chps=rules.build_existing_chp_de.output["german_chp"],
        modified_mobility_data=(
            resources(f"modified_mobility_data_{horizon}.csv")
            if sector["transport"]
            else []
        ),
        industrial_demand_2025=(
            resources("industrial_energy_demand_2025.csv") if sector["industry"] else []
        ),
        industrial_production_per_country_tomorrow=(
            resources(
                f"industrial_production_per_country_tomorrow_{horizon}-modified.csv"
            )
            if uba_industry
            else []
        ),
        industry_sector_ratios=(
            resources(f"industry_sector_ratios_{horizon}.csv") if uba_industry else []
        ),
        new_industrial_energy_demand=(
            "data/pypsa-de/UBA_Projektionsbericht2025_Abbildung31_MWMS.csv"
            if uba_industry
            else []
        ),
        onshore_regions=resources("onshore_regions.geojson"),
        regions_offshore=resources("offshore_regions.geojson"),
        offshore_connection_points="data/pypsa-de/offshore_connection_points.csv",
        wkn=branch(
            config_provider("wasserstoff_kernnetz", "enable"),
            then=rules.cluster_wasserstoff_kernnetz.output.clustered_h2_network,
        )(w),
    )
    inputs["code_dependencies"] = inputs["code_dependencies"] + [
        "scripts/pypsa-de/modify_prenetwork.py"
    ]
    return inputs


def upstream_compose_input(
    key: str,
) -> "Callable[[snakemake.io.Wildcards], str | list[str]]":
    """Input function for the PyPSA-DE compose input ``key``."""
    return lambda w: get_compose_inputs_pypsa_de(w).get(key, [])


def get_compose_inputs_at(w):
    """PyPSA-DE compose inputs without the ones AT features replace."""
    inputs = get_compose_inputs_pypsa_de(w)
    for key in AT_REPLACED_COMPOSE_INPUTS:
        inputs.pop(key, None)
    return inputs


use rule compose_network as compose_network_at with:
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
        heating_stock_shares=branch(
            heating_stock_enabled,
            then=resources("heating_stock_shares_at.csv"),
        ),
        heating_stock_solar=branch(
            heating_stock_enabled,
            then=resources("heating_stock_solar_at.csv"),
        ),
        heating_stock_vintages=branch(
            heating_stock_enabled,
            then=resources("heating_stock_vintages_at.csv"),
        ),
        code_files=at_code(scripts("compose_network.py")),
    params:
        **rules.compose_network.params,
        # read by scripts/pypsa-de/modify_prenetwork.py
        planning_horizons=config_provider("planning_horizons"),
        efuel_export_ban=config_provider("solving", "constraints", "efuel_export_ban"),
        enable_kernnetz=config_provider("wasserstoff_kernnetz", "enable"),
        pypsa_de_enabled=config_provider("pypsa-de", "enable"),
        technology_occurrence=config_provider("first_technology_occurrence"),
        fossil_boiler_ban=config_provider("new_decentral_fossil_boiler_ban"),
        coal_ban=config_provider("coal_generation_ban"),
        nuclear_ban=config_provider("nuclear_generation_ban"),
        H2_transmission_efficiency=config_provider(
            "sector", "transmission_efficiency", "H2 pipeline"
        ),
        H2_retrofit=config_provider("sector", "H2_retrofit"),
        transmission_costs=config_provider("costs", "transmission"),
        must_run=config_provider("must_run"),
        H2_plants=config_provider("electricity", "H2_plants"),
        onshore_nep_force=config_provider("onshore_nep_force"),
        offshore_nep_force=config_provider("offshore_nep_force"),
        shipping_methanol_efficiency=config_provider(
            "sector", "shipping_methanol_efficiency"
        ),
        shipping_oil_efficiency=config_provider("sector", "shipping_oil_efficiency"),
        shipping_methanol_share=config_provider("sector", "shipping_methanol_share"),
        scale_capacity=config_provider("scale_capacity"),
        bev_charge_rate=config_provider("sector", "bev_charge_rate"),
        bev_energy=config_provider("sector", "bev_energy"),
        bev_dsm_availability=config_provider("sector", "bev_dsm_availability"),
        uba_for_industry=config_provider("pypsa-de", "uba_for_industry", "enable"),
        scale_industry_non_energy=config_provider(
            "pypsa-de", "uba_for_industry", "scale_non_energy"
        ),
        limit_cross_border_flows_ac=config_provider(
            "pypsa-de", "limit_cross_border_flows_ac"
        ),
        space_heat_DE_factor=config_provider("pypsa-de", "reduce_space_heat_DE_factor"),
        space_heat_EU_factor=config_provider(
            "sector", "reduce_space_heat_exogenously_factor"
        ),
        deactivate_early_transmission_expansion=config_provider(
            "pypsa-de", "deactivate_early_transmission_expansion"
        ),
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


ruleorder: compose_network_at > compose_network
