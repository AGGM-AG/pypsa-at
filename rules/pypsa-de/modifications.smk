# SPDX-FileCopyrightText: Contributors to PyPSA-DE <https://github.com/pypsa/pypsa-eur>
#
# SPDX-License-Identifier: CC BY 4.0


rule build_scenarios:
    input:
        ariadne_database="data/ariadne_database.csv",
        scenario_yaml=config["run"]["scenarios"]["manual_file"],
    output:
        scenario_yaml=config["run"]["scenarios"]["file"],
    log:
        "logs/build_scenarios.log",
    params:
        scenarios=config["run"]["name"],
        leitmodelle=config["pypsa-de"]["leitmodelle"],
    script:
        scripts("pypsa-de/build_scenarios.py")


rule build_exogenous_mobility_data:
    input:
        ariadne="data/ariadne_database.csv",
        energy_totals=resources("energy_totals.csv"),
    output:
        mobility_data=resources("modified_mobility_data_{horizon}.csv"),
    log:
        logs("build_exogenous_mobility_data_{horizon}.log"),
    resources:
        mem_mb=1000,
    params:
        reference_scenario=config_provider("pypsa-de", "reference_scenario"),
        leitmodelle=config_provider("pypsa-de", "leitmodelle"),
        uba_for_mobility=config_provider("pypsa-de", "uba_for_mobility"),
        shipping_oil_share=config_provider("sector", "shipping_oil_share"),
        aviation_demand_factor=config_provider("sector", "aviation_demand_factor"),
        energy_totals_year=config_provider("energy", "energy_totals_year"),
    script:
        scripts("pypsa-de/build_exogenous_mobility_data.py")


rule build_egon_data:
    input:
        demandregio_spatial=f"{EGON['folder']}/demandregio_spatial_2018.json",
        mapping_38_to_4=storage(
            "https://ffeopendatastorage.blob.core.windows.net/opendata/mapping_from_4_to_38.json",
            keep_local=True,
        ),
        mapping_technologies=f"{EGON['folder']}/mapping_technologies.json",
        nuts3=resources("nuts3_shapes.geojson"),
    output:
        heating_technologies_nuts3=resources("heating_technologies_nuts3.geojson"),
    log:
        logs("build_egon_data.log"),
    script:
        scripts("pypsa-de/build_egon_data.py")


ruleorder: modify_district_heat_share > build_district_heat_share


rule modify_district_heat_share:
    input:
        heating_technologies_nuts3=resources("heating_technologies_nuts3.geojson"),
        onshore_regions=resources("onshore_regions.geojson"),
        district_heat_share=resources("district_heat_share_{horizon}.csv"),
    output:
        district_heat_share=resources("district_heat_share_{horizon}-modified.csv"),
    log:
        logs("modify_district_heat_share_{horizon}.log"),
    resources:
        mem_mb=1000,
    params:
        district_heating=config_provider("sector", "district_heating"),
    script:
        scripts("pypsa-de/modify_district_heat_share.py")


ruleorder: modify_industry_production > build_industrial_production_per_country_tomorrow


rule modify_existing_heating:
    input:
        ariadne="data/ariadne_database.csv",
        existing_heating="data/existing_infrastructure/existing_heating_raw.csv",
    output:
        existing_heating=resources("existing_heating.csv"),
    log:
        logs("modify_existing_heating.log"),
    resources:
        mem_mb=1000,
    script:
        scripts("pypsa-de/modify_existing_heating.py")


rule build_existing_chp_de:
    input:
        mastr_biomass="data/mastr/bnetza_open_mastr_2023-08-08_B_biomass.csv",
        mastr_combustion="data/mastr/bnetza_open_mastr_2023-08-08_B_combustion.csv",
        plz_mapping=storage(
            "https://raw.githubusercontent.com/WZBSocialScienceCenter/plz_geocoord/master/plz_geocoord.csv",
            keep_local=True,
        ),
        regions=resources("onshore_regions.geojson"),
    output:
        german_chp=resources("german_chp.csv"),
    log:
        logs("build_existing_chp_de.log"),
    resources:
        mem_mb=4000,
    script:
        scripts("pypsa-de/build_existing_chp_de.py")


rule modify_industry_production:
    input:
        ariadne="data/ariadne_database.csv",
        industrial_production_per_country_tomorrow=resources(
            "industrial_production_per_country_tomorrow_{horizon}.csv"
        ),
    output:
        industrial_production_per_country_tomorrow=resources(
            "industrial_production_per_country_tomorrow_{horizon}-modified.csv"
        ),
    log:
        logs("modify_industry_production_{horizon}.log"),
    resources:
        mem_mb=1000,
    params:
        reference_scenario=config_provider("pypsa-de", "reference_scenario"),
    script:
        scripts("pypsa-de/modify_industry_production.py")


rule build_wasserstoff_kernnetz:
    input:
        wasserstoff_kernnetz_1=storage(
            "https://fnb-gas.de/wp-content/uploads/2024/07/2024_07_22_Anlage2_Leitungsmeldungen_weiterer_potenzieller_Wasserstoffnetzbetreiber.xlsx",
            keep_local=True,
        ),
        wasserstoff_kernnetz_2=storage(
            "https://fnb-gas.de/wp-content/uploads/2024/07/2024_07_22_Anlage3_FNB_Massnahmenliste_Neubau.xlsx",
            keep_local=True,
        ),
        wasserstoff_kernnetz_3=storage(
            "https://fnb-gas.de/wp-content/uploads/2024/07/2024_07_22_Anlage4_FNB_Massnahmenliste_Umstellung.xlsx",
            keep_local=True,
        ),
        gadm=storage(
            "https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_DEU_1.json.zip",
            keep_local=True,
        ),
        locations="data/pypsa-de/wasserstoff_kernnetz/locations_wasserstoff_kernnetz.csv",
        onshore_regions=resources("onshore_regions_base.geojson"),
        regions_offshore=resources("offshore_regions_base.geojson"),
    output:
        cleaned_wasserstoff_kernnetz=resources("wasserstoff_kernnetz.csv"),
    log:
        logs("build_wasserstoff_kernnetz.log"),
    params:
        kernnetz=config_provider("wasserstoff_kernnetz"),
    script:
        scripts("pypsa-de/build_wasserstoff_kernnetz.py")


rule cluster_wasserstoff_kernnetz:
    input:
        cleaned_h2_network=resources("wasserstoff_kernnetz.csv"),
        onshore_regions=resources("onshore_regions.geojson"),
        regions_offshore=resources("offshore_regions.geojson"),
    output:
        clustered_h2_network=resources("wasserstoff_kernnetz_clustered.csv"),
    log:
        logs("cluster_wasserstoff_kernnetz.log"),
    params:
        kernnetz=config_provider("wasserstoff_kernnetz"),
    script:
        scripts("pypsa-de/cluster_wasserstoff_kernnetz.py")


# PyPSA-DE wiring into PyPSA-Eur rules. PyPSA-DE used to patch these rules in
# place; here every change is a `use rule ... as ..._de` override, so the
# PyPSA-Eur rule files stay untouched. PyPSA-AT builds on the `_de` rules.


rule modify_industry_sector_ratios:
    input:
        industry_sector_ratios=resources("industry_sector_ratios.csv"),
        idees=rules.retrieve_jrc_idees.output["directory"],
    output:
        industry_sector_ratios=resources("industry_sector_ratios-modified.csv"),
    log:
        logs("modify_industry_sector_ratios.log"),
    resources:
        mem_mb=1000,
    params:
        industry=config_provider(
            "industry",
            subset=[
                "reference_year",
                "steam_biomass_fraction",
                "steam_hydrogen_fraction",
                "steam_electricity_fraction",
            ],
        ),
    script:
        scripts("pypsa-de/modify_industry_sector_ratios.py")


use rule build_industry_sector_ratios_intermediate as build_industry_sector_ratios_intermediate_de with:
    input:
        **{
            **rules.build_industry_sector_ratios_intermediate.input,
            "industry_sector_ratios": rules.modify_industry_sector_ratios.output[
                "industry_sector_ratios"
            ],
        },


ruleorder: build_industry_sector_ratios_intermediate_de > build_industry_sector_ratios_intermediate


use rule build_industrial_production_per_node as build_industrial_production_per_node_de with:
    input:
        **{
            **rules.build_industrial_production_per_node.input,
            "industrial_production_per_country_tomorrow": resources(
                "industrial_production_per_country_tomorrow_{horizon}-modified.csv"
            ),
        },


ruleorder: build_industrial_production_per_node_de > build_industrial_production_per_node


use rule build_existing_heating_distribution as build_existing_heating_distribution_de with:
    input:
        **{
            **rules.build_existing_heating_distribution.input,
            "existing_heating": rules.modify_existing_heating.output[
                "existing_heating"
            ],
        },


ruleorder: build_existing_heating_distribution_de > build_existing_heating_distribution


def get_compose_inputs_de(w):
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
        wkn=(
            rules.cluster_wasserstoff_kernnetz.output.clustered_h2_network
            if config_provider("wasserstoff_kernnetz", "enable")(w)
            else []
        ),
    )
    inputs["code_dependencies"] = inputs["code_dependencies"] + [
        "scripts/pypsa-de/modify_prenetwork.py"
    ]
    return inputs


use rule compose_network as compose_network_de with:
    input:
        unpack(get_compose_inputs_de),
    params:
        **rules.compose_network.params,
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


ruleorder: compose_network_de > compose_network


use rule solve_network as solve_network_de with:
    input:
        **rules.solve_network.input,
        energy_totals=resources("energy_totals.csv"),
        co2_totals_name=resources("co2_totals.csv"),
    params:
        **rules.solve_network.params,
        n_clusters=config_provider("clustering", "cluster_network", "n_clusters"),
        energy_totals_year=config_provider("energy", "energy_totals_year"),


ruleorder: solve_network_de > solve_network
