# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
PyPSA-AT electricity build rules.

Overrides of upstream rules in ``rules/build_electricity.smk`` and AT-specific
electricity datasets (OSM network, NUTS3 shapes, power plants, hydro inflow,
costs, corridor register).
"""

from zipfile import ZIP_DEFLATED, ZipFile


# powerplantmatching 0.8.x tags the large German lignite condensing units
# Set="CHP", which the inherited PyPSA-DE powerplants_filter then drops. See
# scripts/pypsa-at/patch_powerplants_set_at.py for the full rationale.
rule patch_powerplants_set_at:
    input:
        powerplants=rules.retrieve_powerplants.output["powerplants"],
    output:
        powerplants=resources_shared("powerplants_set_patched.csv"),
    log:
        logs_shared("patch_powerplants_set_at.log"),
    threads: 1
    resources:
        mem_mb=2000,
    message:
        "Restoring Set=PP on the large German lignite condensing units"
    script:
        scripts("pypsa-at/patch_powerplants_set_at.py")


# Overrides upstream build_powerplants for two reasons:
# 1. input: the Set-patched ppm table from patch_powerplants_set_at, which must
#    run before build_powerplants applies powerplants_filter (the filter would
#    drop the mis-tagged German lignite units for good).
# 2. output: a "-raw" file that overwrite_powerplants_at post-processes into the
#    final powerplants.csv, so every downstream rule (upstream and AT) reads the
#    calibrated fleet without being redirected.
use rule build_powerplants as build_powerplants_at with:
    input:
        **{
            **rules.build_powerplants.input,
            "powerplants": rules.patch_powerplants_set_at.output["powerplants"],
        },
    output:
        resources("powerplants-raw.csv"),


rule create_onshore_regions_nuts3_at:
    input:
        regions=resources("onshore_regions.geojson"),
        shapes=resources("nuts3_shapes.geojson"),
    output:
        regions_nuts3=resources("onshore_regions_nuts3.geojson"),
    log:
        logs("create_onshore_regions_nuts3_at.log"),
    benchmark:
        benchmarks("create_onshore_regions_nuts3_at")
    threads: 1
    message:
        "Building NUTS3 onshore regions geojson"
    script:
        scripts("pypsa-at/create_onshore_regions_nuts3_at.py")


use rule determine_availability_matrix as determine_availability_matrix_onwind_nuts3_at with:
    input:
        **{
            **rules.determine_availability_matrix.input,
            "regions": resources("onshore_regions_nuts3.geojson"),
        },
    output:
        nc=resources("nuts3/availability_matrix_{technology}.nc"),
        plot=branch(
            config["atlite"]["plot_availability_matrix"],
            then=resources("nuts3/availability_matrix_{technology}.png"),
        ),
    log:
        logs("nuts3/determine_availability_matrix_{technology}.log"),
    benchmark:
        benchmarks("nuts3/determine_availability_matrix_{technology}")
    wildcard_constraints:
        technology="onwind",
    message:
        "Determining availability matrix for {wildcards.technology} technology for nuts3"


use rule build_renewable_profiles as build_renewable_profiles_onwind_nuts3_at with:
    input:
        **{
            **rules.build_renewable_profiles.input,
            "availability_matrix": resources(
                "nuts3/availability_matrix_{technology}.nc"
            ),
            "distance_regions": resources("onshore_regions_nuts3.geojson"),
            "resource_regions": resources(
                "onshore_regions_nuts3.geojson"  # Input needed by original rule
            ),
        },
    output:
        **{
            **rules.build_renewable_profiles.output,
            "profile": resources("nuts3/profile_{technology}.nc"),
            "class_regions": resources("nuts3/regions_by_class_{technology}.geojson"),
        },
    log:
        logs("nuts3/build_renewable_profile_{technology}.log"),
    benchmark:
        benchmarks("nuts3/build_renewable_profile_{technology}")
    wildcard_constraints:
        technology="onwind",
    message:
        "Building NUTS3 renewable profiles for onwind technology"


def use_klien_onwind(w):
    """Whether the run clusters Austria at NUTS2, where KLIEN weights apply.

    Evaluated per scenario, so runs with different (custom) clusterings can
    share one workflow. ``mods.modify_nuts3_shapes`` AT10* implies NUTS2.
    """
    mode = config_provider("clustering", "mode")(w)
    admin_levels = config_provider("clustering", "administrative")(w)
    return mode == "administrative" and admin_levels.get("AT") == 2


# The upstream onwind profile is written to a "-raw" file. The KLIEN rule
# below turns it into the final profile: KLIEN-weighted NUTS3 profiles for
# Austria at NUTS2, otherwise an unchanged copy.
use rule build_renewable_profiles as build_renewable_profiles_onwind_raw_at with:
    output:
        **{
            **rules.build_renewable_profiles.output,
            "profile": resources("profile_{technology}-raw.nc"),
            "class_regions": resources("regions_by_class_{technology}.geojson"),
        },
    log:
        logs("build_renewable_profile_{technology}-raw.log"),
    benchmark:
        benchmarks("build_renewable_profile_{technology}-raw")
    wildcard_constraints:
        technology="onwind",
    message:
        "Building raw renewable profiles for onwind technology"


ruleorder: build_renewable_profiles_onwind_raw_at > build_renewable_profiles


if KLIEN_POTENTIALS["source"] == "build":

    rule build_klien_potentials_at:
        input:
            **{
                key: rules.retrieve_klien_potentials_at.output[key]
                for key in KLIEN_RAW_FILES
            },
            code_files=at_code(scripts("pypsa-at/build_klien_potentials_at.py")),
        output:
            **{
                key: f"{KLIEN_POTENTIALS['folder']}/{name}"
                for key, name in KLIEN_FILES.items()
            },
        log:
            logs_shared("build_klien_potentials_at.log"),
        threads: 1
        resources:
            mem_mb=4000,
        message:
            "Converting the raw KLIEN potentials to parquet"
        script:
            scripts("pypsa-at/build_klien_potentials_at.py")


rule build_klien_nuts3_potentials_at:
    input:
        **{
            key: f"{KLIEN_POTENTIALS['folder']}/{KLIEN_FILES[key]}"
            for key in [
                "pv_buildings",
                "pv_ground_sealed",
                "pv_ground_unsealed",
                "wind",
            ]
        },
        nuts3_shapes=resources("nuts3_shapes.geojson"),
        code_files=at_code(scripts("pypsa-at/build_klien_nuts3_potentials_at.py")),
    output:
        nuts3_buildings=resources("klien_potentials/nuts3_pv_buildings.csv"),
        nuts3_ground=resources("klien_potentials/nuts3_pv_ground.csv"),
        nuts3_wind=resources("klien_potentials/nuts3_wind.csv"),
    log:
        logs("build_klien_nuts3_potentials_at.log"),
    threads: 1
    resources:
        mem_mb=2000,
    message:
        "Aggregating the KLIEN potentials (PV + wind) to NUTS3 regions"
    script:
        scripts("pypsa-at/build_klien_nuts3_potentials_at.py")


rule build_renewable_profiles_onwind_klien_at:
    input:
        profile_raw=resources("profile_{technology}-raw.nc"),
        profile_nuts3=branch(
            use_klien_onwind, resources("nuts3/profile_{technology}.nc"), []
        ),
        klien_wind=branch(
            use_klien_onwind, resources("klien_potentials/nuts3_wind.csv"), []
        ),
        code_files=at_code(
            scripts("pypsa-at/build_renewable_profiles_onwind_klien_at.py")
        ),
    output:
        profile=resources("profile_{technology}.nc"),
    log:
        logs("build_renewable_profile_{technology}_klien.log"),
    benchmark:
        benchmarks("build_renewable_profile_{technology}_klien")
    wildcard_constraints:
        technology="onwind",
    params:
        apply_klien=use_klien_onwind,
    message:
        "Applying KLIEN-weighted NUTS3 onwind profiles where Austria is at NUTS2"
    script:
        scripts("pypsa-at/build_renewable_profiles_onwind_klien_at.py")


ruleorder: build_renewable_profiles_onwind_klien_at > build_renewable_profiles


# --- AT OSM network, base network and NUTS3 shapes ---------------------------


# The archive `osm-at` is the prebuilt PyPSA-Eur network OSM_BASE plus the Austrian
# grid below 220 kV (F-EG-01), documented in data/pypsa-at/osm_at_archive.md.
# `source: build` rebuilds it from raw Overpass files in the data folder:
# retrieve_osm_raw_at unpacks the published ones (retrieve.smk); without a url in the
# registry, for a new version, retrieve_osm_data_raw queries the Overpass API.
if OSM_DATASET["source"] == "build":

    # Upstream rules on Austrian raw data; their upstream jobs cover all countries.
    use rule clean_osm_data as clean_osm_data_at with:
        input:
            **{
                feature: expand(
                    f"{OSM_RAW_FOLDER_AT}/{{country}}/{feature}.json",
                    country=OSM_RAW_COUNTRIES_AT,
                )
                for feature in OSM_RAW_FEATURES_AT
            },
        output:
            **{
                name: resources(f"osm/clean-at/{name}.geojson")
                for name in rules.clean_osm_data.output.keys()
            },
        log:
            logs("clean_osm_data_at.log"),
        benchmark:
            benchmarks("clean_osm_data_at")

    use rule build_osm_network as build_osm_network_raw_at with:
        input:
            **{
                name: resources(f"osm/clean-at/{name}.geojson")
                for name in rules.clean_osm_data.output.keys()
            },
            country_shapes=resources("country_shapes.geojson"),
        output:
            **{
                name: resources(f"osm/raw-at/{Path(path).name}")
                for name, path in rules.build_osm_network.output.items()
            },
        log:
            logs("build_osm_network_raw_at.log"),
        benchmark:
            benchmarks("build_osm_network_raw_at")
        params:
            voltages=config_provider("electricity", "voltages"),
            line_types=config_provider("lines", "types"),
            # As in the PyPSA-Eur release of OSM_BASE (config.osm-release.yaml)
            under_construction="remove",
            remove_after="2026-12-31",

    rule build_osm_network_at:
        input:
            **{
                f"base_{name}": f"{OSM_BASE['folder']}/{name}.csv"
                for name in OSM_COMPONENTS_AT
            },
            at_buses=resources("osm/raw-at/buses.csv"),
            at_lines=resources("osm/raw-at/lines.csv"),
            at_transformers=resources("osm/raw-at/transformers.csv"),
            exceptions="data/pypsa-at/osm_transformer_exceptions.csv",
            # Raw Overpass JSON carries the `operator` and unmodified `frequency`
            # tags that `clean_osm_data` drops and overwrites respectively.
            raw=expand(
                f"{OSM_RAW_FOLDER_AT}/AT/{{feature}}.json",
                feature=OSM_RAW_FEATURES_AT,
            ),
            code_files=at_code(scripts("pypsa-at/build_osm_network_at.py")),
        output:
            **{
                name: resources(f"osm/build-at/{name}.csv")
                for name in OSM_COMPONENTS_AT
            },
        log:
            logs("build_osm_network_at.log"),
        threads: 1
        resources:
            mem_mb=4000,
        params:
            voltages=config_provider("electricity", "voltages"),
            countries=config_provider("countries"),
        message:
            "Adding the Austrian grid below 220 kV to the prebuilt OSM network"
        script:
            scripts("pypsa-at/build_osm_network_at.py")

    rule zip_osm_raw_at:
        """Packs the raw Overpass files for the Zenodo release of the AT OSM archive."""
        input:
            expand(
                f"{OSM_RAW_FOLDER_AT}/{{country}}/{{feature}}.json",
                country=OSM_RAW_COUNTRIES_AT,
                feature=OSM_RAW_FEATURES_AT,
            ),
        output:
            resources(f"osm/build-at/{OSM_RAW_ZIP_AT}"),
        log:
            logs("zip_osm_raw_at.log"),
        run:
            with ZipFile(output[0], "w", ZIP_DEFLATED) as archive:
                for path in input:
                    archive.write(path, Path(path).relative_to(OSM_RAW_FOLDER_AT))

    # The Zenodo map must show the archive contents. resources/networks/base.nc
    # is corridor-filtered (filter_osm_lines_at), so the map gets its own base
    # network built from the unfiltered build-at files instead.
    def input_base_network_release(w):
        components = {"buses", "lines", "links", "converters", "transformers"}
        return {c: resources(f"osm/build-at/{c}.csv") for c in components}

    use rule base_network as base_network_release_at with:
        input:
            unpack(input_base_network_release),
            nuts3_shapes=resources("nuts3_shapes.geojson"),
            country_shapes=resources("country_shapes.geojson"),
            offshore_shapes=resources("offshore_shapes.geojson"),
            europe_shape=resources("europe_shape.geojson"),
        output:
            base_network=resources("osm/build-at/networks/base.nc"),
            onshore_regions=resources("osm/build-at/networks/regions_onshore.geojson"),
            offshore_regions=resources("osm/build-at/networks/regions_offshore.geojson"),
            admin_shapes=resources("osm/build-at/networks/admin_shapes.geojson"),
        log:
            logs("base_network_release_at.log"),
        benchmark:
            benchmarks("base_network_release_at")
        message:
            "Building unfiltered base network of the AT OSM archive for the release map"

    rule map_osm_network_at:
        input:
            base_network=resources("osm/build-at/networks/base.nc"),
        output:
            map=resources("osm/build-at/map.html"),
        log:
            logs("map_osm_network_at.log"),
        threads: 1
        resources:
            mem_mb=4000,
        params:
            line_types=config["lines"]["types"],
            release_version=OSM_DATASET["version"],
            include_polygons=False,
            export=False,
        message:
            "Preparing interactive map of the AT OSM archive for the Zenodo release."
        script:
            scripts("prepare_osm_network_release.py")


def osm_at_component(component):
    """Path of one AT OSM component CSV, for either data source.

    ``build`` reads the freshly built ``resources/osm/build-at/`` files,
    ``archive`` the retrieved ``data/osm/archive/{version}/`` files.
    """
    if OSM_DATASET["source"] == "build":
        return resources(f"osm/build-at/{component}.csv")
    return f"{OSM_DATASET['folder']}/{component}.csv"


rule filter_osm_lines_at:
    input:
        lines=osm_at_component("lines"),
        buses=osm_at_component("buses"),
        transformers=osm_at_component("transformers"),
        nuts3_shapes=resources("nuts3_shapes.geojson"),
        electricity_network_overrides="data/pypsa-at/electricity_network_overrides.csv",
        code_files=at_code(scripts("pypsa-at/filter_osm_lines_at.py")),
    output:
        lines=resources("osm/model/lines.csv"),
        buses=resources("osm/model/buses.csv"),
        report=resources("osm/model/line_rules.csv"),
    log:
        logs("filter_osm_lines_at.log"),
    threads: 1
    resources:
        mem_mb=2000,
    params:
        voltages=config_provider("electricity", "voltages"),
    message:
        "Filtering inter-regional 110 kV corridors from the AT OSM lines"
    script:
        scripts("pypsa-at/filter_osm_lines_at.py")


def input_base_network_at(w):
    """Route the base network onto the corridor-filtered AT OSM files.

    Lines and buses come from ``filter_osm_lines_at``, which also strips the
    archive provenance columns (they crash the clustering aggregation); the
    remaining components are passed through from the configured OSM data
    source unchanged.

    Redefining upstream ``input_base_network()`` does not work: the
    ``base_network`` rule captures the function object at parse time, long
    before this file is included. The rule itself is therefore shadowed
    below via ``use rule`` + ``ruleorder``, mirroring the
    ``compose_network_at`` pattern.

    Parameters
    ----------
    w:
        The Snakemake workflow wildcards object. Unused.

    Returns
    -------
    :
        A dictionary with component names as keys and Paths as values.
    """
    components = {"links", "converters", "transformers"}
    inputs = {c: osm_at_component(c) for c in components}
    inputs["lines"] = resources("osm/model/lines.csv")
    inputs["buses"] = resources("osm/model/buses.csv")
    return inputs


use rule base_network as base_network_at with:
    input:
        unpack(input_base_network_at),
        nuts3_shapes=resources("nuts3_shapes.geojson"),
        country_shapes=resources("country_shapes.geojson"),
        offshore_shapes=resources("offshore_shapes.geojson"),
        europe_shape=resources("europe_shape.geojson"),
    message:
        "Building base network from the corridor-filtered AT OSM dataset"


ruleorder: base_network_at > base_network


# --- Upstream rule overrides -------------------------------------------------
# Upstream rules are kept pristine (identical to pypsa-de). Instead of editing
# them, we shadow them here so AT can intercept their outputs:
#   use rule X as X_at with:   inherit X's directives, change only what AT needs
#   ruleorder: X_at > X        when both rules could produce the same file, AT wins
# The reverted upstream rule still exists but is fully shadowed and never runs.
#
# Pattern used below: rename an upstream rule's output to a "*-raw"/"*_raw"
# file, then let a dedicated modify_* rule transform raw -> final.


# build_nuts3_shapes: redirect nuts3_shapes to a "-raw" file so modify_nuts3_shapes_at
# can post-process it into the final nuts3_shapes.geojson.
use rule build_nuts3_shapes as build_nuts3_shapes_at with:
    output:
        nuts3_shapes=resources("nuts3_shapes-raw.geojson"),


rule modify_nuts3_shapes_at:
    input:
        nuts3_shapes=resources("nuts3_shapes-raw.geojson"),
        code_files=at_code(scripts("pypsa-at/modify_nuts3_shapes_at.py")),
    output:
        nuts3_shapes=resources("nuts3_shapes.geojson"),
    log:
        logs("modify_nuts3_shapes_at.log"),
    threads: 1
    resources:
        mem_mb=1500,
    params:
        clustering=config_provider("clustering", "mode"),
        admin_levels=config_provider("clustering", "administrative"),
        custom_clustering=custom_clustering_at,
        full_network=config_provider("mods", "full_network", "enable"),
    script:
        scripts("pypsa-at/modify_nuts3_shapes_at.py")


ruleorder: modify_nuts3_shapes_at > build_nuts3_shapes  # AT wins for the final nuts3_shapes.geojson


ruleorder: overwrite_powerplants_at > build_powerplants  # AT wins for the final .csv


# Overwrite attributes in the power plants resource CSV file
rule overwrite_powerplants_at:
    input:
        powerplants=resources("powerplants-raw.csv"),
        anlagenregister=f"{ANLAGENREGISTER['folder']}/anlagenregister_plants.csv",
        postal_to_nuts="data/pypsa-at/AT-Postal-to-NUTS.csv",
        postal_centroids=f"{GEONAMES_POSTAL_CODES_AT['folder']}/AT.txt",
        hydro_duplicates="data/pypsa-at/hydro_duplicate_plants_AT.csv",
        hydro_reclassification="data/pypsa-at/hydro_technology_reclassification_AT.csv",
        grenzkraftwerke="data/pypsa-at/grenzkraftwerke_AT.csv",
        missing_hydro_plants="data/pypsa-at/missing_hydro_plants_AT.csv",
        bestandsstatistik_typ=f"{ECONTROL['folder']}/BeStGes-{ECONTROL_YEAR}_KW2EPLTyp.xlsx",
        klien_catchments=f"{KLIEN_POTENTIALS['folder']}/catchments_hydro.parquet",
        catchment_corrections="data/pypsa-at/hydro_catchment_corrections_AT.csv",
        diversion_overrides="data/pypsa-at/hydro_diversion_overrides_AT.csv",
        regions_onshore=resources("onshore_regions.geojson"),
        anlagenregister_nuts3=branch(
            config_provider("mods", "update_gas_capacities_AT", "enable"),
            f"{ANLAGENREGISTER['folder']}/anlagenregister_nuts3.csv",
        ),
        gas_overrides="data/pypsa-at/gas_powerplant_overrides_AT.csv",
        gas_targets=branch(
            config_provider("mods", "update_gas_capacities_AT", "enable"),
            resources("gas_calibration_targets_AT.csv"),
        ),
        code_files=at_code(scripts("pypsa-at/overwrite_powerplants_at.py")),
    output:
        powerplants=resources("powerplants.csv"),
        biogas_plants=resources("biogas_plants_at.csv"),
        residual_plants=resources("hydro_residual_plants.csv"),
        gas_deviations=resources("gas_brownfield_deviations.csv"),
    log:
        logs("overwrite_powerplants.log"),
    threads: 1
    resources:
        mem_mb=4000,
    params:
        add_biogas_to_power_plants_AT=config_provider(
            "mods", "add_biogas_to_power_plants_AT", "enable"
        ),
        update_hydro_capacities_AT=config_provider(
            "mods", "update_hydro_capacities_AT", "enable"
        ),
        klien_residual_plants=config_provider(
            "mods", "update_hydro_capacities_AT", "klien_residual_plants"
        ),
        update_gas_capacities_AT=config_provider(
            "mods", "update_gas_capacities_AT", "enable"
        ),
        threshold_capacity=config_provider("existing_capacities", "threshold_capacity"),
        clustering=custom_clustering_at,
    message:
        "Overriding power plant attributes."
    script:
        scripts("pypsa-at/overwrite_powerplants_at.py")


# --- AT electricity datasets -------------------------------------------------


def at_cost_year(w):
    """Cost year for AT power plant aggregation in rules without a horizon.

    Upstream changed ``costs.year`` to default to the requested horizon. The
    AT rules below have no ``{horizon}`` wildcard, so they keep the former
    default and use the last planning horizon unless ``costs.year`` is set.
    """
    return (
        config_provider("costs", "year")(w)
        or config_provider("planning_horizons")(w)[-1]
    )


def use_energiemosaik(w):
    """Whether the Energiemosaik key is configured (the archive is CC BY-NC-SA)."""
    key = config_provider("mods", "electricity_base_load", "distribution_key")(w)
    return key == "energiemosaik"


rule build_electricity_base_load_at:
    input:
        nea_at=f"{NEA_AT['folder']}/nea_at.csv",
        industrial_distribution_key=resources("industrial_distribution_key.csv"),
        statistik_at_regions=resources("statistik_at_regions.csv"),
        energiemosaik=branch(
            use_energiemosaik,
            f"{ENERGIEMOSAIK_AT['folder']}/Energiemosaik_Datenpaket_AT.zip",
            [],
        ),
        code_files=at_code(scripts("pypsa-at/build_electricity_base_load_at.py")),
    output:
        electricity_base_load=resources("electricity_base_load_at.csv"),
    log:
        logs("build_electricity_base_load_at.log"),
    benchmark:
        benchmarks("build_electricity_base_load_at")
    threads: 1
    resources:
        mem_mb=2000,
    params:
        planning_horizons=config_provider("planning_horizons"),
        distribution_key=config_provider(
            "mods", "electricity_base_load", "distribution_key"
        ),
        clustering=custom_clustering_at,
    message:
        "Building the Austrian base electricity load table from NEA and regional keys"
    script:
        scripts("pypsa-at/build_electricity_base_load_at.py")


rule build_tyndp_trajectories_at:
    input:
        pemmdb_capacities=tyndp_extract("pemmdb_capacities"),
        carrier_mapping="data/pypsa-at/pemmdb_technology_map.csv",
        tyndp_zones="data/pypsa-at/tyndp_zones.csv",
        code_files=at_code(scripts("pypsa-at/build_tyndp_trajectories_at.py")),
    output:
        tyndp_trajectories=resources("tyndp_trajectories.csv"),
    log:
        logs("build_tyndp_trajectories_at.log"),
    benchmark:
        benchmarks("build_tyndp_trajectories_at")
    threads: 1
    params:
        tyndp=config_provider("mods", "tyndp"),
        planning_horizons=config_provider("planning_horizons"),
    message:
        "Building TYNDP capacity bands (p_nom_min/p_nom_max)"
    script:
        scripts("pypsa-at/build_tyndp_trajectories_at.py")


rule build_tyndp_transmission_trajectories_at:
    input:
        ntc=tyndp_extract("ntc"),
        ntc_projects=branch(
            tyndp_enabled("projects"),
            then=resources("tyndp_ntc_projects.csv"),
        ),
        network=resources("networks/clustered.nc"),
        tyndp_zones="data/pypsa-at/tyndp_zones.csv",
        code_files=at_code(
            scripts("pypsa-at/build_tyndp_transmission_trajectories_at.py")
        ),
    output:
        tyndp_transmission_trajectories=resources("tyndp_transmission_trajectories.csv"),
    log:
        logs("build_tyndp_transmission_trajectories_at.log"),
    benchmark:
        benchmarks("build_tyndp_transmission_trajectories_at")
    threads: 1
    resources:
        mem_mb=1000,
    params:
        tyndp=config_provider("mods", "tyndp"),
        countries=config_provider("countries"),
        planning_horizons=config_provider("planning_horizons"),
        admin_levels=config_provider("clustering", "administrative"),
        custom_clustering=custom_clustering_at,
        projects=config_provider("mods", "projects"),
    message:
        "Building TYNDP transmission capacity trajectories"
    script:
        scripts("pypsa-at/build_tyndp_transmission_trajectories_at.py")


rule build_inflow_profile_at:
    input:
        cutout=lambda w: input_cutout(
            w, config_provider("renewable", "hydro", "cutout")(w)
        ),
        regions=resources("onshore_regions.geojson"),
    output:
        profile=resources("hydro_inflow_profile.nc"),
    log:
        logs("build_inflow_profile_at.log"),
    benchmark:
        benchmarks("build_inflow_profile_at")
    resources:
        mem_mb=5000,
    params:
        snapshots=config_provider("snapshots"),
        drop_leap_day=config_provider("enable", "drop_leap_day"),
    message:
        "Building hydropower inflow profile"
    script:
        scripts("pypsa-at/build_inflow_profile_at.py")


rule build_inflow_totals_per_region_at:
    input:
        powerplants=resources("powerplants.csv"),
        hydro_inflows=branch(tyndp_enabled(), tyndp_extract("hydro_inflows")),
        pemmdb_capacities=branch(tyndp_enabled(), tyndp_extract("pemmdb_capacities")),
        tyndp_zones="data/pypsa-at/tyndp_zones.csv",
        hydro_inflow_targets=branch(
            config_provider("mods", "update_hydro_capacities_AT", "enable"),
            resources("hydro_inflow_targets.csv"),
        ),
        costs=lambda w: resources(f"costs_{at_cost_year(w)}_processed.csv"),
        code_files=at_code(scripts("pypsa-at/build_inflow_totals_per_region_at.py")),
    output:
        totals=resources("inflow_totals_per_region.csv"),
    log:
        logs("inflow_totals_per_region.log"),
    benchmark:
        benchmarks("inflow_totals_per_region")
    resources:
        mem_mb=5000,
    params:
        consider_efficiency_classes=config_provider(
            "clustering", "consider_efficiency_classes"
        ),
        aggregation_strategies=config_provider("clustering", "aggregation_strategies"),
        exclude_carriers=config_provider("clustering", "exclude_carriers"),
        hydro=config_provider("renewable", "hydro"),
        tyndp=config_provider("mods", "tyndp"),
        admin_levels=config_provider("clustering", "administrative"),
        custom_clustering=custom_clustering_at,
        update_hydro_capacities_AT=config_provider(
            "mods", "update_hydro_capacities_AT", "enable"
        ),
    message:
        "Building hydropower inflow totals per region"
    script:
        scripts("pypsa-at/build_inflow_totals_per_region_at.py")


rule build_inflows_per_region_at:
    input:
        profile=resources("hydro_inflow_profile.nc"),
        totals=resources("inflow_totals_per_region.csv"),
    output:
        inflow=resources("inflow_per_region.nc"),
    log:
        logs("build_inflows_per_region_at.log"),
    benchmark:
        benchmarks("build_inflows_per_region_at")
    resources:
        mem_mb=5000,
    message:
        "Building hydropower inflows per region"
    script:
        scripts("pypsa-at/build_inflows_per_region_at.py")


rule build_hydro_inflow_targets_at:
    input:
        powerplants=resources("powerplants.csv"),
        regions_onshore=resources("onshore_regions.geojson"),
        klien_catchments=f"{KLIEN_POTENTIALS['folder']}/catchments_hydro.parquet",
        diversion_overrides="data/pypsa-at/hydro_diversion_overrides_AT.csv",
        catchment_corrections="data/pypsa-at/hydro_catchment_corrections_AT.csv",
        grenzkraftwerke="data/pypsa-at/grenzkraftwerke_AT.csv",
        econtrol_annual=f"{ECONTROL['folder']}/BStGes-JR1_Bilanz.xlsx",
        econtrol_capacity=f"{ECONTROL['folder']}/BeStGes-JR_KWEPL.xlsx",
    output:
        targets=resources("hydro_inflow_targets.csv"),
        catchment_regions=resources("hydro_catchment_regions.csv"),
    log:
        logs("hydro_inflow_targets.log"),
    benchmark:
        benchmarks("hydro_inflow_targets")
    resources:
        mem_mb=4000,
    params:
        snapshots=config_provider("snapshots"),
        drop_leap_day=config_provider("enable", "drop_leap_day"),
    message:
        "Building KLIEN-calibrated Austrian hydro inflow targets per region"
    script:
        scripts("pypsa-at/build_hydro_inflow_targets_at.py")


rule build_klien_ror_corridor_at:
    input:
        powerplants=resources("powerplants.csv"),
        klien_catchments=f"{KLIEN_POTENTIALS['folder']}/catchments_hydro.parquet",
        catchment_regions=resources("hydro_catchment_regions.csv"),
        hydro_inflow_targets=resources("hydro_inflow_targets.csv"),
    output:
        klien_ror_corridor=resources("klien_ror_corridor.csv"),
    log:
        logs("klien_ror_corridor.log"),
    benchmark:
        benchmarks("klien_ror_corridor")
    resources:
        mem_mb=2000,
    params:
        planning_horizons=config_provider("planning_horizons"),
        klien_ambition=config_provider("mods", "klien_potential_limits", "ambition"),
        klien_climate_scenario=config_provider(
            "mods", "klien_potential_limits", "climate_scenario"
        ),
    message:
        "Building the KLIEN run-of-river capacity corridor per AT region"
    script:
        scripts("pypsa-at/build_klien_ror_corridor_at.py")


rule build_hydro_corridors_at:
    input:
        pemmdb_capacities=branch(tyndp_enabled(), tyndp_extract("pemmdb_capacities")),
        tyndp_zones="data/pypsa-at/tyndp_zones.csv",
        powerplants=resources("powerplants.csv"),
        klien_ror_corridor=branch(
            config_provider("mods", "update_hydro_capacities_AT", "enable"),
            resources("klien_ror_corridor.csv"),
        ),
        costs=lambda w: resources(f"costs_{at_cost_year(w)}_processed.csv"),
        code_files=at_code(scripts("pypsa-at/build_hydro_corridors_at.py"))
        + ["scripts/_helpers.py"],
    output:
        corridors=resources("corridors/hydro.csv"),
    log:
        logs("build_hydro_corridors_at.log"),
    benchmark:
        benchmarks("build_hydro_corridors_at")
    resources:
        mem_mb=5000,
    params:
        countries=config_provider("countries"),
        planning_horizons=config_provider("planning_horizons"),
        consider_efficiency_classes=config_provider(
            "clustering", "consider_efficiency_classes"
        ),
        aggregation_strategies=config_provider("clustering", "aggregation_strategies"),
        exclude_carriers=config_provider("clustering", "exclude_carriers"),
        admin_levels=config_provider("clustering", "administrative"),
        custom_clustering=custom_clustering_at,
        update_hydro_capacities_AT=config_provider(
            "mods", "update_hydro_capacities_AT", "enable"
        ),
        tyndp=config_provider("mods", "tyndp"),
        skip_countries=config_provider("mods", "PEMMDB_corridors", "skip_countries"),
        renewable_carriers=config_provider("electricity", "renewable_carriers"),
    message:
        "Building the hydro rows of the corridor register"
    script:
        scripts("pypsa-at/build_hydro_corridors_at.py")


rule build_pemmdb_corridors_at:
    input:
        tyndp_trajectories=resources("tyndp_trajectories.csv"),
        tyndp_zones="data/pypsa-at/tyndp_zones.csv",
        code_files=at_code(scripts("pypsa-at/build_pemmdb_corridors_at.py")),
    output:
        corridors=resources("corridors/pemmdb.csv"),
    log:
        logs("build_pemmdb_corridors_at.log"),
    benchmark:
        benchmarks("build_pemmdb_corridors_at")
    params:
        countries=config_provider("countries"),
        planning_horizons=config_provider("planning_horizons"),
        skip_countries=config_provider("mods", "PEMMDB_corridors", "skip_countries"),
        admin_levels=config_provider("clustering", "administrative"),
        custom_clustering=custom_clustering_at,
    message:
        "Building the PEMMDB rows of the corridor register"
    script:
        scripts("pypsa-at/build_pemmdb_corridors_at.py")


rule build_regulatory_corridors_at:
    input:
        code_files=at_code(scripts("pypsa-at/build_regulatory_corridors_at.py")),
    output:
        corridors=resources("corridors/regulatory.csv"),
    log:
        logs("build_regulatory_corridors_at.log"),
    benchmark:
        benchmarks("build_regulatory_corridors_at")
    params:
        planning_horizons=config_provider("planning_horizons"),
        mods=config_provider("mods"),
        renewable_carriers=config_provider("electricity", "renewable_carriers"),
        distribution_grid=config_provider("sector", "electricity_distribution_grid"),
    message:
        "Building the regulatory rows of the corridor register"
    script:
        scripts("pypsa-at/build_regulatory_corridors_at.py")


# build_transmission_projects: redirect its tables to "-raw" files, so that
# filter_transmission_projects_at removes the projects with an Austrian
# endpoint before add_transmission_projects_and_dlr adds them (F-EG-05-REQ-01
# criterion 5, F-SC-06-REQ-02).
use rule build_transmission_projects as build_transmission_projects_at with:
    output:
        new_lines=resources("transmission_projects/new_lines-raw.csv"),
        new_links=resources("transmission_projects/new_links-raw.csv"),
        adjust_lines=resources("transmission_projects/adjust_lines-raw.csv"),
        adjust_links=resources("transmission_projects/adjust_links-raw.csv"),
        new_buses=resources("transmission_projects/new_buses-raw.csv"),


rule filter_transmission_projects_at:
    input:
        base_network=resources("networks/base.nc"),
        new_lines=resources("transmission_projects/new_lines-raw.csv"),
        new_links=resources("transmission_projects/new_links-raw.csv"),
        adjust_lines=resources("transmission_projects/adjust_lines-raw.csv"),
        adjust_links=resources("transmission_projects/adjust_links-raw.csv"),
        new_buses=resources("transmission_projects/new_buses-raw.csv"),
        code_files=at_code(scripts("pypsa-at/filter_transmission_projects_at.py")),
    output:
        new_lines=resources("transmission_projects/new_lines.csv"),
        new_links=resources("transmission_projects/new_links.csv"),
        adjust_lines=resources("transmission_projects/adjust_lines.csv"),
        adjust_links=resources("transmission_projects/adjust_links.csv"),
        new_buses=resources("transmission_projects/new_buses.csv"),
        removed=resources("transmission_projects/removed_at.csv"),
    log:
        logs("filter_transmission_projects_at.log"),
    benchmark:
        benchmarks("filter_transmission_projects_at")
    params:
        projects=config_provider("mods", "projects"),
    message:
        "Removing upstream transmission projects with an Austrian endpoint"
    script:
        scripts("pypsa-at/filter_transmission_projects_at.py")


ruleorder: filter_transmission_projects_at > build_transmission_projects


rule build_tyndp_projects_at:
    input:
        project_list=tyndp_project_list,
        locations="data/pypsa-at/tyndp_project_locations.csv",
        overrides="data/pypsa-at/project_overrides.csv",
        code_files=at_code(scripts("pypsa-at/build_tyndp_projects_at.py")),
    output:
        projects=resources("tyndp_projects.csv"),
        ntc=resources("tyndp_ntc_projects.csv"),
    log:
        logs("build_tyndp_projects_at.log"),
    benchmark:
        benchmarks("build_tyndp_projects_at")
    params:
        edition=config_provider("mods", "tyndp", "edition"),
        s_max_pu=config_provider("lines", "s_max_pu"),
        countries=config_provider("countries"),
    message:
        "Reading the TYNDP projects that concern Austria"
    script:
        scripts("pypsa-at/build_tyndp_projects_at.py")


rule build_project_register_at:
    input:
        projects=["data/pypsa-at/projects.csv"],
        tyndp_projects=branch(
            tyndp_enabled("projects"),
            then=resources("tyndp_projects.csv"),
        ),
        overrides="data/pypsa-at/project_overrides.csv",
        code_files=at_code(scripts("pypsa-at/build_project_register_at.py")),
    output:
        projects=resources("projects.csv"),
        corridors=resources("corridors/projects.csv"),
        in_grid_snapshot=resources("projects_in_osm.csv"),
    log:
        logs("build_project_register_at.log"),
    benchmark:
        benchmarks("build_project_register_at")
    params:
        planning_horizons=config_provider("planning_horizons"),
        projects=config_provider("mods", "projects"),
        tyndp_enable=config_provider("mods", "tyndp", "enable"),
        # grid projects up to this year are in the OSM grid (Q13 A on PR #283)
        grid_snapshot_year=int(str(OSM_DATASET["added"])[:4]),
    message:
        "Building the shared infrastructure project register"
    script:
        scripts("pypsa-at/build_project_register_at.py")


rule build_corridors_at:
    input:
        hydro=resources("corridors/hydro.csv"),
        regulatory=resources("corridors/regulatory.csv"),
        projects=resources("corridors/projects.csv"),
        pemmdb=branch(
            tyndp_enabled("PEMMDB_corridors"),
            resources("corridors/pemmdb.csv"),
        ),
        code_files=at_code(scripts("pypsa-at/build_corridors_at.py")),
    output:
        corridors=resources("corridors.csv"),
    log:
        logs("build_corridors_at.log"),
    benchmark:
        benchmarks("build_corridors_at")
    params:
        planning_horizons=config_provider("planning_horizons"),
        corridors=config_provider("mods", "corridors"),
        pemmdb_enable=config_provider("mods", "PEMMDB_corridors", "enable"),
        tyndp_enable=config_provider("mods", "tyndp", "enable"),
        adjustments=config_provider("adjustments"),
        projects=config_provider("mods", "projects"),
    message:
        "Joining the sources into the corridor register"
    script:
        scripts("pypsa-at/build_corridors_at.py")


if ANLAGENREGISTER["source"] in ("build", "archive"):

    rule build_anlagenregister_at:
        input:
            plants=f"{ANLAGENREGISTER['folder']}/anlagenregister_plants.csv",
            postal_to_nuts="data/pypsa-at/AT-Postal-to-NUTS.csv",
        output:
            nuts3=f"{ANLAGENREGISTER['folder']}/anlagenregister_nuts3.csv",
        log:
            logs_shared("build_anlagenregister_at.log"),
        benchmark:
            benchmarks_shared("build_anlagenregister_at")
        threads: 1
        resources:
            mem_mb=4000,
        message:
            "Aggregating E-Control Anlagenregister plants to NUTS3"
        script:
            scripts("pypsa-at/build_anlagenregister_at.py")


rule build_gas_calibration_targets_at:
    input:
        bestandsstatistik=f"{ECONTROL['folder']}/BeStGes-JR_KWEPL.xlsx",
        betriebsstatistik=f"{ECONTROL['folder']}/BStGes-JR1_Bilanz.xlsx",
    output:
        targets=resources("gas_calibration_targets_AT.csv"),
    log:
        logs("build_gas_calibration_targets_at.log"),
    benchmark:
        benchmarks("build_gas_calibration_targets_at")
    threads: 1
    resources:
        mem_mb=1000,
    message:
        "Building the E-Control calibration targets for the Austrian gas power plants"
    script:
        scripts("pypsa-at/build_gas_calibration_targets_at.py")


rule build_onwind_brownfield_at:
    input:
        wind_production=f"{WIND_POWER_AT['folder']}/wind_prodction_at.xlsx",
        nuts3_wind=resources("klien_potentials/nuts3_wind.csv"),
        costs=lambda w: resources(
            f"costs_{config_provider('planning_horizons',0)(w)}_processed.csv"
        ),
        at_regions=resources("statistik_at_regions.csv"),
        code_files=at_code(scripts("pypsa-at/build_onwind_brownfield_at.py")),
    output:
        wind_brownfield=resources("onwind_brownfield_at.csv"),
    log:
        logs("onwind_brownfield_at.log"),
    benchmark:
        benchmarks("onwind_brownfield_at")
    threads: 1
    resources:
        mem_mb=2000,
    params:
        admin_levels=config_provider("clustering", "administrative"),
    message:
        "Building at onwind brownfield capacities"
    script:
        scripts("pypsa-at/build_onwind_brownfield_at.py")
