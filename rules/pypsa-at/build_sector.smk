# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
PyPSA-AT sector build rules.

Overrides of upstream rules in ``rules/build_sector.smk`` and AT-specific
sector datasets (gas network, heat demand, energy balances, transport).
"""


rule build_industrial_demand_overrides_at:
    input:
        nea_at=f"{NEA_AT['folder']}/nea_at.csv",
        energiebilanz_at=f"{ENERGIEBILANZ_AT['folder']}/energiebilanz_at.csv",
        industrial_distribution_key=resources("industrial_distribution_key.csv"),
        code_files=at_code(scripts("pypsa-at/build_industrial_demand_overrides_at.py")),
    output:
        industrial_demand_overrides=resources("industrial_demand_overrides.csv"),
        excluded=resources("industrial_demand_overrides_excluded.csv"),
    log:
        logs("build_industrial_demand_overrides_at.log"),
    benchmark:
        benchmarks("build_industrial_demand_overrides_at")
    threads: 1
    resources:
        mem_mb=2000,
    params:
        target_years=config_provider(
            "industry", "annual_demand_overrides", "target_years"
        ),
        source_category=config_provider(
            "industry", "annual_demand_overrides", "source_category"
        ),
        key_fallback=config_provider(
            "industry", "annual_demand_overrides", "key_fallback"
        ),
    message:
        "Building annual industrial demand overrides from NEA data"
    script:
        scripts("pypsa-at/build_industrial_demand_overrides_at.py")


# AT-owned adaptation of the (not yet merged) PyPSA-Eur PR #1875 "Temporal
# industry load": builds normalized hourly industry demand profiles (one
# resource file covering all planning horizons) from FfE load-shape data.
# Applied to network Loads by mods/demand/industrial_demand.py during
# compose_network -- see F-IN-02 in specs/FEATURE-MAP.md.
# Gated behind `industry.demand_profiles.enable` so the rule (and the FfE
# retrieval it depends on) is only defined when opted in.
if config.get("industry", {}).get("demand_profiles", {}).get("enable", False):

    rule build_industrial_demand_profiles_at:
        input:
            industry_sector_ratios=expand(
                resources("industry_sector_ratios_{horizon}.csv"),
                horizon=config["planning_horizons"],
                allow_missing=True,
            ),
            industrial_production_per_node=expand(
                resources("industrial_production_{horizon}.csv"),
                horizon=config["planning_horizons"],
                allow_missing=True,
            ),
            ffe_profiles=f"{FFE_INDUSTRY_LOAD_PROFILES['folder']}/ffe_industry_load_profiles.json",
            snapshot_weightings=resources("snapshot_weightings.csv"),
        output:
            industrial_demand_profiles=resources("industrial_demand_profiles.csv"),
        log:
            logs("build_industrial_demand_profiles_at.log"),
        benchmark:
            benchmarks("build_industrial_demand_profiles_at")
        threads: 1
        resources:
            mem_mb=2000,
        params:
            planning_horizons=config_provider("planning_horizons"),
            snapshots=config_provider("snapshots"),
            drop_leap_day=config_provider("enable", "drop_leap_day"),
            carrier_mapping=config_provider(
                "industry", "demand_profiles", "carrier_mapping"
            ),
        message:
            "Building normalized hourly industry demand profiles"
        script:
            scripts("pypsa-at/build_industrial_demand_profiles_at.py")


# --- AT gas network ----------------------------------------------------------


rule modify_brownfield_gas_network_at:
    input:
        clustered_gas_network_raw=resources("gas_network_clustered_raw.csv"),
        brownfield_gas_network_AT35=("data/pypsa-at/AGGM_gas_network_base_AT35.csv"),
        regions_onshore=resources("onshore_regions.geojson"),
        regions_offshore=resources("offshore_regions.geojson"),
        code_files=at_code(scripts("pypsa-at/modify_brownfield_gas_network_at.py")),
    output:
        clustered_gas_network=resources("gas_network_clustered.csv"),
    log:
        logs("modify_brownfield_gas_network_at.log"),
    resources:
        mem_mb=4000,
    params:
        length_factor=config_provider("links", "length_factor"),
        admin_levels=config_provider("clustering", "administrative"),
        modify_brownfield_gas_network_AT=config_provider(
            "mods", "modify_brownfield_gas_network_AT", "enable"
        ),
    script:
        scripts("pypsa-at/modify_brownfield_gas_network_at.py")


# cluster_gas_network: redirect the clustered gas network to a "_raw" file so
# modify_brownfield_gas_network_at can merge in the AGGM brownfield network.
use rule cluster_gas_network as cluster_gas_network_at with:
    output:
        clustered_gas_network=resources("gas_network_clustered_raw.csv"),


ruleorder: modify_brownfield_gas_network_at > cluster_gas_network  # AT wins for the final .csv


# --- Wasserstoff-Kernnetz (PyPSA-DE) -------------------------------------------


# build_wasserstoff_kernnetz: require the GADM input only when it is read. The
# script reads GADM boundaries only to geocode the pipeline locations again
# (wasserstoff_kernnetz.reload_locations: true); by default it reads the
# shipped locations CSV instead. The upstream input made every run check the
# geodata.ucdavis.edu URL, which often fails and stops the workflow.
# `with: input:` replaces the whole input block, so the other inputs are
# repeated here and must follow rules/pypsa-de/modifications.smk.
use rule build_wasserstoff_kernnetz as build_wasserstoff_kernnetz_at with:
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
        gadm=branch(
            config_provider("wasserstoff_kernnetz", "reload_locations"),
            then=storage(
                "https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_DEU_1.json.zip",
                keep_local=True,
            ),
        ),
        locations="data/pypsa-de/wasserstoff_kernnetz/locations_wasserstoff_kernnetz.csv",
        onshore_regions=resources("onshore_regions_base.geojson"),
        regions_offshore=resources("offshore_regions_base.geojson"),


ruleorder: build_wasserstoff_kernnetz_at > build_wasserstoff_kernnetz


# --- AT heat, energy balance and transport datasets ---------------------------


def demand_update_enabled(block):
    """Condition for branch(): mods.demand and its update ``block`` are both on."""

    def condition(w) -> bool:
        return config_provider("mods", "demand", "enable")(w) and config_provider(
            "mods", "demand", block, "enable"
        )(w)

    return condition


def heat_demand_at_raster_path(scenario, year):
    return f"{HEAT_DEMAND_DATASET['folder']}/{HEAT_DEMAND_DATASETS[scenario][year]}"


def heat_demand_at_inputs(w):
    scenario = heat_map_scenario(w)
    return [
        heat_demand_at_raster_path("WEM", 2021),
        heat_demand_at_raster_path(scenario, 2030),
        heat_demand_at_raster_path(scenario, 2050),
    ]


rule build_heat_demand_at:
    input:
        nuts3_shapes=resources("nuts3_shapes.geojson"),
        heatmaps=heat_demand_at_inputs,
        code_files=at_code(scripts("pypsa-at/build_heat_demand_at.py")),
    output:
        heat_demand=resources("heat_demand_at.csv"),
    log:
        logs("build_heat_demand_at.log"),
    benchmark:
        benchmarks("build_heat_demand_at")
    threads: 1
    resources:
        mem_mb=4000,
    params:
        planning_horizons=config_provider("planning_horizons"),
        base_year=config_provider("mods", "demand", "update_heat_nea", "base_year"),
        admin_levels=config_provider("clustering", "administrative"),
    message:
        "Building Austrian NUTS3 heat demand from heatmaps"
    script:
        scripts("pypsa-at/build_heat_demand_at.py")


def heat_map_scenario(w):
    return config_provider("mods", "demand", "update_heat_nea", "scenario")(w)


rule build_district_heat_potential_at:
    input:
        nuts3_shapes=resources("nuts3_shapes.geojson"),
        heatmap=lambda w: heat_demand_at_raster_path(heat_map_scenario(w), 2050),
        areas=lambda w: (
            f"{DISTRICT_HEAT_AT['folder']}/{DISTRICT_HEAT_LAYERS[heat_map_scenario(w)]}.gml"
        ),
        networks=f"{DISTRICT_HEAT_AT['folder']}/FW-Netze.csv",
        code_files=at_code(scripts("pypsa-at/build_district_heat_potential_at.py")),
    output:
        potential=resources("district_heat_potential_at.csv"),
    log:
        logs("build_district_heat_potential_at.log"),
    benchmark:
        benchmarks("build_district_heat_potential_at")
    threads: 1
    resources:
        mem_mb=4000,
    params:
        admin_levels=config_provider("clustering", "administrative"),
    message:
        "Building the Austrian district-heat potential per region"
    script:
        scripts("pypsa-at/build_district_heat_potential_at.py")


rule recalibrate_heat_demand_at:
    input:
        heat_demand=resources("heat_demand_at.csv"),
        district_heat_potential=resources("district_heat_potential_at.csv"),
        nea_at=f"{NEA_AT['folder']}/nea_at.csv",
        nuts3_shapes=resources("nuts3_shapes.geojson"),
        heating_efficiencies=resources("heating_efficiencies.csv"),
        energy_totals=resources("pop_weighted_energy_totals.csv"),
        heat_totals=resources("pop_weighted_heat_totals.csv"),
        code_files=at_code(scripts("pypsa-at/recalibrate_heat_demand_at.py")),
        urban_fraction=lambda w: [
            resources("district_heat_share_{horizon}-modified.csv").format(
                run=w.run, horizon=year
            )
            for year in config_provider("planning_horizons")(w)
        ],
    output:
        heat_demand=resources("heat_demand_nea_at.csv"),
        district_heat_share=resources("district_heat_share_at.csv"),
    log:
        logs("recalibrate_heat_demand_at.log"),
    benchmark:
        benchmarks("recalibrate_heat_demand_at")
    threads: 1
    resources:
        mem_mb=2000,
    params:
        planning_horizons=config_provider("planning_horizons"),
        cluster_heat_buses=config_provider("sector", "cluster_heat_buses"),
        admin_levels=config_provider("clustering", "administrative"),
        heat_demand=config_provider("mods", "demand", "update_heat_nea"),
        energy_totals_year=config_provider("energy", "energy_totals_year"),
        snapshots=config_provider("snapshots"),
        drop_leap_day=config_provider("enable", "drop_leap_day"),
    message:
        "Recalibrating Austrian heat demand to useful heat derived from the NEA"
    script:
        scripts("pypsa-at/recalibrate_heat_demand_at.py")


def heating_stock_enabled(w) -> bool:
    """Condition for branch(): the heating stock and the heat Loads it needs are on."""
    return demand_update_enabled("update_heat_nea")(w) and demand_update_enabled(
        "heating_stock"
    )(w)


rule build_heating_stock_at:
    input:
        nea_at=f"{NEA_AT['folder']}/nea_at.csv",
        heating_efficiencies=resources("heating_efficiencies.csv"),
        heat_demand=resources("heat_demand_nea_at.csv"),
        dwellings="data/pypsa-at/heating_dwellings_AT.csv",
        build_years="data/pypsa-at/heating_build_years_AT.csv",
        code_files=at_code(scripts("pypsa-at/build_heating_stock_at.py")),
    output:
        shares=resources("heating_stock_shares_at.csv"),
        solar_area=resources("heating_stock_solar_at.csv"),
        vintages=resources("heating_stock_vintages_at.csv"),
    log:
        logs("build_heating_stock_at.log"),
    benchmark:
        benchmarks("build_heating_stock_at")
    threads: 1
    resources:
        mem_mb=1000,
    params:
        planning_horizons=config_provider("planning_horizons"),
        cluster_heat_buses=config_provider("sector", "cluster_heat_buses"),
        nea_year=config_provider("mods", "demand", "update_heat_nea", "base_year"),
        energy_totals_year=config_provider("energy", "energy_totals_year"),
        vintage_years=config_provider(
            "mods", "demand", "heating_stock", "vintage_years"
        ),
    message:
        "Building the Austrian decentral heating stock"
    script:
        scripts("pypsa-at/build_heating_stock_at.py")


rule modify_district_heat_share_at:
    input:
        district_heat_share_at=resources("district_heat_share_at.csv"),
        district_heat_share=resources("district_heat_share_{horizon}-modified.csv"),
        # PyPSA-DE reads the unmodified table for the heating stock, so the rows of
        # the other countries come from it
        stock=resources("district_heat_share_{horizon}.csv"),
        code_files=at_code(scripts("pypsa-at/modify_district_heat_share_at.py")),
    output:
        district_heat_share=resources("district_heat_share_{horizon}-modified_at.csv"),
        stock=resources("district_heat_share_{horizon}-stock_at.csv"),
    log:
        logs("modify_district_heat_share_at_{horizon}.log"),
    benchmark:
        benchmarks("modify_district_heat_share_at_{horizon}")
    threads: 1
    resources:
        mem_mb=1000,
    message:
        "Replacing Austrian district-heat shares for one planning horizon."
    script:
        scripts("pypsa-at/modify_district_heat_share_at.py")


if NEA_AT["source"] == "build":

    rule build_nea_at:
        input:
            **{b: f"{NEA_AT['folder']}/NEA{b}Daten.ods" for b in BUNDESLAENDER},
            code_files=at_code(scripts("pypsa-at/build_nea_at.py")),
        output:
            nea_at=f"{NEA_AT['folder']}/nea_at.csv",
            excluded=f"{NEA_AT['folder']}/nea_at_excluded.csv",
        log:
            logs_shared("build_nea_at.log"),
        resources:
            mem_mb=5000,
        params:
            version=NEA_AT["version"],
        message:
            "Building stacked Statistik Austria NEA .csv"
        script:
            scripts("pypsa-at/build_nea_at.py")


if ENERGIEBILANZ_AT["source"] == "build":

    rule build_energiebilanz_at:
        input:
            **{
                land: f"{ENERGIEBILANZ_AT['folder']}/{land}DatenPublikation.ods"
                for land in ENERGIEBILANZ_LAENDER
            },
            code_files=at_code(scripts("pypsa-at/build_energiebilanz_at.py")),
        output:
            energiebilanz_at=f"{ENERGIEBILANZ_AT['folder']}/energiebilanz_at.csv",
        log:
            logs_shared("build_energiebilanz_at.log"),
        resources:
            mem_mb=5000,
        params:
            version=ENERGIEBILANZ_AT["version"],
        message:
            "Building the long-format Statistik Austria Energiebilanz .csv"
        script:
            scripts("pypsa-at/build_energiebilanz_at.py")


if STATISTIK_AT_REGIONS["source"] in ["primary", "build"]:

    rule extract_statistik_at_regions_at:
        input:
            ods=rules.retrieve_statistik_at_regions_at.output["ods"],
            code_files=at_code(scripts("pypsa-at/extract_statistik_at_regions_at.py")),
        output:
            regions=f"{STATISTIK_AT_REGIONS['folder']}/regions_at.csv",
        log:
            logs_shared("extract_statistik_at_regions_at.log"),
        resources:
            mem_mb=2000,
        params:
            # `primary` downloads what the source serves, only `build` pins the year
            version=(
                STATISTIK_AT_REGIONS["version"]
                if STATISTIK_AT_REGIONS["source"] == "build"
                else None
            ),
        message:
            "Extracting the long-format Statistik Austria municipality register"
        script:
            scripts("pypsa-at/extract_statistik_at_regions_at.py")


rule build_statistik_at_regions_at:
    input:
        regions=f"{STATISTIK_AT_REGIONS['folder']}/regions_at.csv",
        nuts3_shapes=resources("nuts3_shapes.geojson"),
        code_files=at_code(scripts("pypsa-at/build_statistik_at_regions_at.py")),
    output:
        regional_data=resources("statistik_at_regions.csv"),
    log:
        logs("build_statistik_at_regions_at.log"),
    benchmark:
        benchmarks("build_statistik_at_regions_at")
    threads: 1
    resources:
        mem_mb=2000,
    params:
        planning_horizons=config_provider("planning_horizons"),
    message:
        "Building general Statistik Austria regional data CSV"
    script:
        scripts("pypsa-at/build_statistik_at_regions_at.py")


if KFZ_BESTAND_AT["source"] in ["primary", "build"]:

    rule extract_kfz_bestand_at:
        input:
            ods=rules.retrieve_kfz_bestand_at.output["ods"],
            code_files=at_code(scripts("pypsa-at/extract_kfz_bestand_at.py")),
        output:
            kfz_bestand=f"{KFZ_BESTAND_AT['folder']}/kfz_bestand_at.csv",
        log:
            logs_shared("extract_kfz_bestand_at.log"),
        resources:
            mem_mb=2000,
        params:
            # `primary` downloads what the source serves, only `build` pins the year
            version=(
                KFZ_BESTAND_AT["version"]
                if KFZ_BESTAND_AT["source"] == "build"
                else None
            ),
        message:
            "Extracting the long-format Statistik Austria vehicle stock"
        script:
            scripts("pypsa-at/extract_kfz_bestand_at.py")


rule build_kfz_bestand_at:
    input:
        kfz_bestand=f"{KFZ_BESTAND_AT['folder']}/kfz_bestand_at.csv",
        regional_data=rules.build_statistik_at_regions_at.output["regional_data"],
        transport_data_in=resources("transport_data_raw.csv"),
        code_files=at_code(scripts("pypsa-at/build_kfz_bestand_at.py")),
    output:
        transport_data_out=resources("transport_data_raw_at.csv"),
    log:
        logs("build_kfz_bestand.log"),
    benchmark:
        benchmarks("build_kfz_bestand")
    threads: 1
    resources:
        mem_mb=2000,
    params:
        admin_levels=config_provider("clustering", "administrative"),
        energy_totals_year=config_provider("energy", "energy_totals_year"),
    message:
        "Building regional Statistik Austria vehicle stock data"
    script:
        scripts("pypsa-at/build_kfz_bestand_at.py")


rule build_transport_pop_layout_at:
    input:
        clustered_pop_layout=resources("pop_layout.csv"),
        transport_data_raw=resources("transport_data_raw_at.csv"),
    output:
        pop_layout=resources("pop_layout_transport_at.csv"),
    log:
        logs("build_transport_pop_layout_at.log"),
    threads: 1
    resources:
        mem_mb=1000,
    message:
        "Mapping nodes with regional car stock data to their own rows"
    script:
        scripts("pypsa-at/build_transport_pop_layout_at.py")


use rule build_transport_demand as build_transport_demand_at with:
    input:
        **{
            **rules.build_transport_demand.input,
            "transport_data_raw": resources("transport_data_raw_at.csv"),
            "clustered_pop_layout": rules.build_transport_pop_layout_at.output[
                "pop_layout"
            ],
        },
    output:
        transport_demand=resources("transport_demand_at_unpatched.csv"),
        transport_data=resources("transport_data_at.csv"),
        avail_profile=resources("avail_profile_at.csv"),
        dsm_profile=resources("dsm_profile_at.csv"),
    log:
        logs("build_transport_demand_at.log"),
    benchmark:
        benchmarks("build_transport_demand_at")


rule patch_transport_demand_at:
    input:
        transport_demand=resources("transport_demand_at_unpatched.csv"),
        nea_at=f"{NEA_AT['folder']}/nea_at.csv",
        temp_air_total=resources("temp_air_total.nc"),
        clustered_pop_layout=resources("pop_layout.csv"),
        code_files=at_code(scripts("pypsa-at/patch_transport_demand_at.py")),
    output:
        transport_demand_patched=resources("transport_demand_at.csv"),
    log:
        logs("patch_transport_demand_at.log"),
    benchmark:
        benchmarks("patch_transport_demand_at")
    threads: 1
    resources:
        mem_mb=2000,
    params:
        planning_horizons=config_provider("planning_horizons"),
        sector=config_provider("sector"),
    message:
        "Patching transport demand using Statistik Austria Nutzenergieanalyse"
    script:
        scripts("pypsa-at/patch_transport_demand_at.py")


rule build_tyndp_h2_imports_at:
    input:
        h2_imports=tyndp_extract("h2_imports"),
        tyndp_zones="data/pypsa-at/tyndp_zones.csv",
        busmap=resources("busmap_cluster_network.csv"),
        code_files=at_code(scripts("pypsa-at/build_tyndp_h2_imports_at.py")),
    output:
        h2_import_potentials=resources("h2_import_potentials_{horizon}.csv"),
    log:
        logs("build_tyndp_h2_imports_at_{horizon}.log"),
    benchmark:
        benchmarks("build_tyndp_h2_imports_at/{horizon}")
    threads: 1
    resources:
        mem_mb=1000,
    params:
        tyndp=config_provider("mods", "tyndp"),
        countries=config_provider("countries"),
        admin_levels=config_provider("clustering", "administrative"),
    message:
        "Building TYNDP H2 import corridors for {wildcards.horizon}"
    script:
        scripts("pypsa-at/build_tyndp_h2_imports_at.py")


# PyPSA-DE patches the following PyPSA-Eur rules in place. PyPSA-AT keeps the
# PyPSA-Eur rule files unpatched and connects the PyPSA-DE outputs here.


rule modify_industry_sector_ratios_at:
    input:
        industry_sector_ratios=resources("industry_sector_ratios.csv"),
        idees=rules.retrieve_jrc_idees.output["directory"],
        code_files=at_code(scripts("pypsa-at/modify_industry_sector_ratios_at.py")),
    output:
        industry_sector_ratios=resources("industry_sector_ratios-modified.csv"),
    log:
        logs("modify_industry_sector_ratios_at.log"),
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
        scripts("pypsa-at/modify_industry_sector_ratios_at.py")


use rule build_industry_sector_ratios_intermediate as build_industry_sector_ratios_intermediate_at with:
    input:
        **{
            **rules.build_industry_sector_ratios_intermediate.input,
            "industry_sector_ratios": rules.modify_industry_sector_ratios_at.output[
                "industry_sector_ratios"
            ],
        },


ruleorder: build_industry_sector_ratios_intermediate_at > build_industry_sector_ratios_intermediate


use rule build_industrial_production_per_node as build_industrial_production_per_node_at with:
    input:
        **{
            **rules.build_industrial_production_per_node.input,
            "industrial_production_per_country_tomorrow": resources(
                "industrial_production_per_country_tomorrow_{horizon}-modified.csv"
            ),
        },


ruleorder: build_industrial_production_per_node_at > build_industrial_production_per_node


use rule build_existing_heating_distribution as build_existing_heating_distribution_at with:
    input:
        **{
            **rules.build_existing_heating_distribution.input,
            "existing_heating": rules.modify_existing_heating.output[
                "existing_heating"
            ],
            # the heating stock reads the same Austrian shares as the heat Loads
            "district_heat_share": branch(
                demand_update_enabled("update_heat_nea"),
                then=resources("district_heat_share_{horizon}-stock_at.csv"),
                otherwise=resources("district_heat_share_{horizon}.csv"),
            ),
        },


ruleorder: build_existing_heating_distribution_at > build_existing_heating_distribution
