# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Retrieval rules for AT-specific datasets.

Downloads AT-specific data from the sources for the dataset entries in
 `data/versions.csv`.
"""

# `dataset_version` and Snakemake imports are available from the enclosing
# Snakefile scope (rules/common.smk is included before this file).
# `copy2`, `unpack_archive`, `rmtree` and `storage` are imported in rules/retrieve.smk.

# KLIEN_POTENTIALS is defined in Snakefile (dataset_version("klien_potentials"))
# and available via include scope. Individual GeoJSON files are fetched via storage()
# using per-file path fragments appended to KLIEN_POTENTIALS['url'].

from mods.constants import NUTS2_CODES

BUNDESLAENDER = list(NUTS2_CODES.keys())


# KLIEN potentials (F-DA-02, F-DA-07): `build` downloads the raw KLIEN files from
# GTIF Austria into the data folder, and build_klien_potentials_at converts them to
# parquet in the same folder; `archive`
# downloads that form from Zenodo. build_klien_nuts3_potentials_at aggregates the
# PV and wind layers per scenario to resources/klien_potentials/.
KLIEN_RAW_FILES = {
    "pv_buildings": "pv/pv_buildings/pv_buildings_EEPOT_W23.geojson",
    "pv_ground_sealed": "pv/pv_ground_mounted_sealed/pv_ground_mounted_sealed_EEPOT_W23.geojson",
    "pv_ground_unsealed": "pv/pv_ground_mounted_unsealed/pv_ground_mounted_unsealed_EEPOT_W23.geojson",
    "wind": "wind/wind_EEPOT_W23.geojson",
    "hydro_catchments": "hydro/hydro_EEPOT_W23.geojson",
}
# Archived form: one file per raw file, read by every consumer for both sources
KLIEN_FILES = {
    "pv_buildings": "pv_buildings.parquet",
    "pv_ground_sealed": "pv_ground_sealed.parquet",
    "pv_ground_unsealed": "pv_ground_unsealed.parquet",
    "wind": "wind.parquet",
    "hydro_catchments": "catchments_hydro.parquet",
}


if KLIEN_POTENTIALS["source"] == "build":

    rule retrieve_klien_potentials_at:
        input:
            **{
                key: storage(f"{KLIEN_POTENTIALS['url']}/{path}")
                for key, path in KLIEN_RAW_FILES.items()
            },
        output:
            **{
                key: f"{KLIEN_POTENTIALS['folder']}/raw/{Path(path).name}"
                for key, path in KLIEN_RAW_FILES.items()
            },
        log:
            logs_shared("retrieve_klien_potentials_at.log"),
        message:
            "Retrieving the raw KLIEN potentials (PV, wind, hydro) from GTIF Austria"
        run:
            for key in input.keys():
                copy2(input[key], output[key])

elif KLIEN_POTENTIALS["source"] == "archive":

    rule retrieve_klien_potentials_at:
        input:
            **{
                key: storage(f"{KLIEN_POTENTIALS['url']}/{name}")
                for key, name in KLIEN_FILES.items()
            },
        output:
            **{
                key: f"{KLIEN_POTENTIALS['folder']}/{name}"
                for key, name in KLIEN_FILES.items()
            },
        log:
            logs_shared("retrieve_klien_potentials_at.log"),
        message:
            "Retrieving the KLIEN potentials (PV, wind, hydro) from Zenodo"
        run:
            for key in input.keys():
                copy2(input[key], output[key])


# NEA_AT and ENERGIEBILANZ_AT are defined in Snakefile (dataset_version()).
# source "build": fetch the statistik.at ODS files; build_nea_at and
# build_energiebilanz_at (build_sector.smk) regenerate the long-format CSV.
# source "archive": fetch that CSV from the Zenodo mirror.
ENERGIEBILANZ_LAENDER = ["Oesterreich", *BUNDESLAENDER]

if NEA_AT["source"] == "build":

    rule retrieve_nea_at:
        input:
            **{b: storage(f"{NEA_AT['url']}/NEA{b}Daten.ods") for b in BUNDESLAENDER},
        output:
            **{b: f"{NEA_AT['folder']}/NEA{b}Daten.ods" for b in BUNDESLAENDER},
        log:
            logs_shared("retrieve_nea_at.log"),
        message:
            "Retrieving Statistik Austria NEA files per Bundesland"
        run:
            for b in BUNDESLAENDER:
                move(input[b], output[b])

elif NEA_AT["source"] == "archive":

    rule retrieve_nea_at:
        input:
            nea_at=storage(f"{NEA_AT['url']}/statistik-austria_nutzenergieanalyse.csv"),
        output:
            nea_at=f"{NEA_AT['folder']}/nea_at.csv",
        log:
            logs_shared("retrieve_nea_at.log"),
        message:
            "Retrieving the mirrored long-format NEA table from Zenodo"
        run:
            copy2(input.nea_at, output.nea_at)


if ENERGIEBILANZ_AT["source"] == "build":

    rule retrieve_energiebilanz_at:
        input:
            **{
                land: storage(f"{ENERGIEBILANZ_AT['url']}/{land}DatenPublikation.ods")
                for land in ENERGIEBILANZ_LAENDER
            },
        output:
            **{
                land: f"{ENERGIEBILANZ_AT['folder']}/{land}DatenPublikation.ods"
                for land in ENERGIEBILANZ_LAENDER
            },
        log:
            logs_shared("retrieve_energiebilanz_at.log"),
        message:
            "Retrieving Statistik Austria Energiebilanzen for Austria and per Bundesland"
        run:
            for land in ENERGIEBILANZ_LAENDER:
                move(input[land], output[land])

elif ENERGIEBILANZ_AT["source"] == "archive":

    rule retrieve_energiebilanz_at:
        input:
            energiebilanz_at=storage(
                f"{ENERGIEBILANZ_AT['url']}/statistik-austria_energiebilanz.csv"
            ),
        output:
            energiebilanz_at=f"{ENERGIEBILANZ_AT['folder']}/energiebilanz_at.csv",
        log:
            logs_shared("retrieve_energiebilanz_at.log"),
        message:
            "Retrieving the mirrored long-format Energiebilanz table from Zenodo"
        run:
            copy2(input.energiebilanz_at, output.energiebilanz_at)


if ANLAGENREGISTER["source"] == "build":

    rule retrieve_anlagenregister_at:
        input:
            code_files=at_code(scripts("pypsa-at/retrieve_anlagenregister_at.py")),
        output:
            plants=f"{ANLAGENREGISTER['folder']}/anlagenregister_plants.csv",
        log:
            logs_shared("retrieve_anlagenregister_at.log"),
        threads: 1
        resources:
            mem_mb=2000,
        params:
            base_url=ANLAGENREGISTER["url"],
            timeout=900,  # seconds; Strom queries for large Bundesländer take minutes
            retries=2,
            pause=2,  # seconds between requests
        message:
            "Retrieving E-Control Anlagenregister (9 Strom + 1 Gas queries, this takes a while)"
        script:
            scripts("pypsa-at/retrieve_anlagenregister_at.py")

elif ANLAGENREGISTER["source"] == "archive":

    rule retrieve_anlagenregister_at:
        input:
            plants=storage(f"{ANLAGENREGISTER['url']}/anlagenregister_plants.csv"),
        output:
            plants=f"{ANLAGENREGISTER['folder']}/anlagenregister_plants.csv",
        log:
            logs_shared("retrieve_anlagenregister_at.log"),
        message:
            "Retrieving the mirrored E-Control Anlagenregister (plant-level CSV) from Zenodo"
        run:
            copy2(input.plants, output.plants)


# Unmodified mirrors (F-DA-02, F-DA-07): the `primary` and `build` rows give the
# URL of the raw file, the `archive` row the base URL of the Zenodo record.
def mirror_url(dataset, filename):
    if dataset["source"] == "archive":
        return f"{dataset['url']}/{filename}"
    return dataset["url"]


# Statistik Austria vehicle stock and municipality register: `primary` and
# `build` download the published ODS file, which extract_*_at turns into the long
# table; `archive` downloads that long table from Zenodo (F-DA-02, F-DA-07).
if KFZ_BESTAND_AT["source"] in ["primary", "build"]:

    rule retrieve_kfz_bestand_at:
        input:
            ods=storage(KFZ_BESTAND_AT["url"]),
        output:
            ods=f"{KFZ_BESTAND_AT['folder']}/kfz-bestand.ods",
        message:
            "Retrieving Statistik Austria vehicle stock data"
        run:
            copy2(input["ods"], output["ods"])

elif KFZ_BESTAND_AT["source"] == "archive":

    rule retrieve_kfz_bestand_at:
        input:
            csv=storage(f"{KFZ_BESTAND_AT['url']}/statistik-austria_kfz-bestand.csv"),
        output:
            csv=f"{KFZ_BESTAND_AT['folder']}/kfz_bestand_at.csv",
        message:
            "Retrieving the long-format Statistik Austria vehicle stock from Zenodo"
        run:
            copy2(input["csv"], output["csv"])


if STATISTIK_AT_REGIONS["source"] in ["primary", "build"]:

    rule retrieve_statistik_at_regions_at:
        input:
            ods=storage(STATISTIK_AT_REGIONS["url"]),
        output:
            ods=f"{STATISTIK_AT_REGIONS['folder']}/RegGemVz.ods",
        message:
            "Retrieving Statistik Austria municipality register"
        run:
            copy2(input["ods"], output["ods"])

elif STATISTIK_AT_REGIONS["source"] == "archive":

    rule retrieve_statistik_at_regions_at:
        input:
            csv=storage(
                f"{STATISTIK_AT_REGIONS['url']}/statistik-austria_gemeindeverzeichnis.csv"
            ),
        output:
            csv=f"{STATISTIK_AT_REGIONS['folder']}/regions_at.csv",
        message:
            "Retrieving the long-format Statistik Austria municipality register from Zenodo"
        run:
            copy2(input["csv"], output["csv"])


if ECONTROL["source"] in ["primary", "build", "archive"]:
    # e-control.at spreads the files over two document folders, the Zenodo mirror is flat
    ECONTROL_FILES = {
        "typ": f"1811756/BeStGes-{ECONTROL_YEAR}_KW2EPLTyp.xlsx",
        "kwepl": "1811756/BeStGes-JR_KWEPL.xlsx",
        "bilanz": "1811609/BStGes-JR1_Bilanz.xlsx",
    }

    rule retrieve_econtrol_at:
        input:
            **{
                key: storage(
                    f"{ECONTROL['url']}/"
                    + (path if ECONTROL["source"] != "archive" else Path(path).name)
                )
                for key, path in ECONTROL_FILES.items()
            },
        output:
            **{
                key: f"{ECONTROL['folder']}/{Path(path).name}"
                for key, path in ECONTROL_FILES.items()
            },
        message:
            "Retrieving E-Control Bestandsstatistik and Betriebsstatistik (capacity and generation by plant type)"
        run:
            for key in ECONTROL_FILES:
                copy2(input[key], output[key])


if GEONAMES_POSTAL_CODES_AT["source"] in ["primary", "build", "archive"]:

    rule retrieve_geonames_postal_codes_at:
        input:
            zip_file=storage(mirror_url(GEONAMES_POSTAL_CODES_AT, "AT.zip")),
        output:
            postal_codes=f"{GEONAMES_POSTAL_CODES_AT['folder']}/AT.txt",
        message:
            "Retrieving GeoNames postal code centroids for Austria"
        run:
            with ZipFile(input["zip_file"]) as archive:
                with (
                    archive.open("AT.txt") as src,
                    open(output["postal_codes"], "wb") as dst,
                ):
                    dst.write(src.read())


rule retrieve_heat_demand_at:
    input:
        tif=storage(f"{HEAT_DEMAND_DATASET['url']}/{{heatmap_file}}"),
    output:
        tif=f"{HEAT_DEMAND_DATASET['folder']}/{{heatmap_file}}",
    retries: 2
    message:
        "Retrieving Austrian heat demand heatmap {wildcards.heatmap_file}"
    run:
        copy2(input.tif, output.tif)


rule retrieve_district_heat_networks_at:
    input:
        networks=storage(f"{DISTRICT_HEAT_AT['url']}/data/FW-Netze.csv"),
    output:
        networks=f"{DISTRICT_HEAT_AT['folder']}/FW-Netze.csv",
    retries: 2
    message:
        "Retrieving the Austrian district-heat network list"
    run:
        copy2(input.networks, output.networks)


for layer in DISTRICT_HEAT_LAYERS.values():

    rule:
        name:
            f"retrieve_district_heat_areas_{layer.lower()}_at"
        output:
            areas=f"{DISTRICT_HEAT_AT['folder']}/{layer}.gml",
        retries: 2
        params:
            url=f"{DISTRICT_HEAT_AT['url']}/mapserv",
            layer=layer,
        message:
            "Retrieving the Austrian district-heat areas {params.layer}"
        run:
            response = requests.get(
                params.url,
                params={
                    "SERVICE": "WFS",
                    "VERSION": "1.1.0",
                    "REQUEST": "GetFeature",
                    "TYPENAME": f"ms:{params.layer}",
                },
                timeout=300,
            )
            response.raise_for_status()
            # the server reports its errors as a document with status 200
            if f"<ms:{params.layer}>".encode() not in response.content:
                raise ValueError(
                    f"The Heat Map server sent no areas for {params.layer}."
                )
            Path(output.areas).write_bytes(response.content)


if WIND_POWER_AT["source"] == "primary":

    rule retrieve_wind_power_at:
        input:
            wind=storage(WIND_POWER_AT["url"]),
        output:
            wind=f"{WIND_POWER_AT['folder']}/wind_prodction_at.xlsx",
        log:
            logs_shared("retrieve_wind_power_at.log"),
        retries: 2
        message:
            "Retrieving Austrian wind production"
        run:
            copy2(input.wind, output.wind)


# Energiemosaik Austria (BOKU) municipality data package. Licence CC BY-NC-SA
# 3.0 AT (non-commercial, share-alike): the Zenodo mirror keeps that licence,
# and results that read it carry it (F-DA-09-REQ-03).
if ENERGIEMOSAIK_AT["source"] in ["primary", "build", "archive"]:

    rule retrieve_energiemosaik_at:
        input:
            archive=storage(
                mirror_url(ENERGIEMOSAIK_AT, "Energiemosaik_Datenpaket_AT.zip")
            ),
        output:
            archive=f"{ENERGIEMOSAIK_AT['folder']}/Energiemosaik_Datenpaket_AT.zip",
        log:
            logs_shared("retrieve_energiemosaik_at.log"),
        retries: 2
        message:
            "Retrieving the Energiemosaik Austria municipality data package"
        run:
            copy2(input.archive, output.archive)


# TYNDP extract (F-OT-02-REQ-03): one Parquet table per TYNDP dataset PyPSA-AT reads.
# source "build": build_tyndp_extract_at rebuilds the tables from the raw TYNDP 2026 files
# (retrieve_tyndp_2026 in rules/open-tyndp/retrieve.smk).
# source "archive": fetch the tables from the Zenodo record.
TYNDP_EXTRACT_TABLES = [
    "pemmdb_capacities",
    "thermal_parameters",
    "ntc",
    "hydro_inflows",
    "h2_imports",
]


def tyndp_extract(table: str) -> str:
    """Path of one table of the TYNDP extract."""
    return f"{TYNDP_EXTRACT_AT['folder']}/{table}.parquet"


def tyndp_enabled(*blocks: str):
    """
    Condition for branch(): TYNDP data on (mods.tyndp) and every named mods block on.

    With mods.tyndp.enable false no TYNDP rule or download enters the graph
    and every TYNDP consumer keeps the upstream behaviour (F-OT-02-REQ-06).
    """

    def condition(w) -> bool:
        return config_provider("mods", "tyndp", "enable")(w) and all(
            config_provider("mods", block, "enable")(w) for block in blocks
        )

    return condition


if TYNDP_EXTRACT_AT["source"] == "build":

    rule build_tyndp_extract_at:
        input:
            pemmdb=rules.retrieve_tyndp_2026.output.pemmdb,
            common_data=rules.retrieve_tyndp_2026.output.common_data,
            elec_reference_grid=rules.retrieve_tyndp_2026.output.elec_reference_grid,
            hydro_inflows=rules.retrieve_tyndp_2026.output.hydro_inflows,
            h2_imports=rules.retrieve_tyndp_2026.output.h2_imports,
            h2_import_profiles=rules.retrieve_tyndp_2026.output.h2_import_profiles,
            code_files=at_code(scripts("pypsa-at/build_tyndp_extract_at.py"))
            + [
                "scripts/open-tyndp/build_tyndp_pemmdb_data.py",
                "scripts/open-tyndp/_sb_helpers.py",
            ],
        output:
            **{table: tyndp_extract(table) for table in TYNDP_EXTRACT_TABLES},
        log:
            logs_shared("build_tyndp_extract_at.log"),
        resources:
            mem_mb=8000,
        params:
            # the extract is shared by every run: base configuration only
            edition=config["mods"]["tyndp"]["edition"],
            scenario=config["mods"]["tyndp"]["scenario"],
        message:
            "Building the PyPSA-AT TYNDP extract from the raw TYNDP files"
        script:
            scripts("pypsa-at/build_tyndp_extract_at.py")

elif TYNDP_EXTRACT_AT["source"] == "archive":

    rule retrieve_tyndp_extract_at:
        input:
            **{
                table: storage(f"{TYNDP_EXTRACT_AT['url']}/{table}.parquet")
                for table in TYNDP_EXTRACT_TABLES
            },
        output:
            **{table: tyndp_extract(table) for table in TYNDP_EXTRACT_TABLES},
        log:
            logs_shared("retrieve_tyndp_extract_at.log"),
        message:
            "Retrieving the PyPSA-AT TYNDP extract from Zenodo"
        run:
            for table in TYNDP_EXTRACT_TABLES:
                copy2(input[table], output[table])


# Transmission project list of the pinned TYNDP edition (F-EG-05-REQ-01). No open
# licence was found for it, so it stays out of the extract and its Zenodo archive.
tyndp_project_list = f"{TYNDP_PROJECTS['folder']}/transmission_projects_CBA.xlsx"


rule retrieve_tyndp_projects_at:
    input:
        storage(f"{TYNDP_PROJECTS['url']}/transmission_projects_CBA.xlsx"),
    output:
        tyndp_project_list,
    log:
        logs_shared("retrieve_tyndp_projects_at.log"),
    message:
        "Retrieving the TYNDP transmission project list"
    run:
        copy2(input[0], output[0])


# OSM grid archive (F-EG-01). The archive is the prebuilt PyPSA-Eur network of this
# version plus the Austrian grid below 220 kV.
OSM_BASE = dataset_version("osm", source="archive", version="0.8")
OSM_COMPONENTS_AT = ["buses", "lines", "links", "converters", "transformers"]
OSM_RAW_FEATURES_AT = [
    "cables_way",
    "lines_way",
    "routes_relation",
    "substations_way",
    "substations_relation",
]
# The upstream OSM scripts fail without a complete HVDC link in the raw data, and
# Austria has none. Denmark brings one (Storebaelt); build_osm_network_at drops
# every Danish asset of the 110 kV build.
OSM_RAW_COUNTRIES_AT = ["AT", "DK"]
OSM_RAW_ZIP_AT = "osm_raw_at.zip"
# The build row has a url once its raw files are published. Without one, for a new
# version, the upstream rule retrieve_osm_data_raw queries the Overpass API and
# writes to the dataset folder.
OSM_RAW_FOLDER_AT = OSM_DATASET["folder"] + ("/raw" if OSM_DATASET["url"] else "")

if OSM_DATASET["source"] == "build":

    # retrieve_osm_archive_incumbent of upstream writes the same files if its
    # version, by default the latest one, is the base version.
    if OSM_BASE["folder"] != OSM_DATASET_INCUMBENT["folder"]:

        rule retrieve_osm_base_at:
            input:
                **{
                    name: storage(f"{OSM_BASE['url']}/{name}.csv")
                    for name in OSM_COMPONENTS_AT
                },
            output:
                **{
                    name: f"{OSM_BASE['folder']}/{name}.csv"
                    for name in OSM_COMPONENTS_AT
                },
            log:
                logs_shared("retrieve_osm_base_at.log"),
            message:
                "Retrieving the prebuilt PyPSA-Eur OSM network below the AT OSM archive"
            run:
                for name in OSM_COMPONENTS_AT:
                    copy2(input[name], output[name])

    if OSM_DATASET["url"]:

        rule retrieve_osm_raw_at:
            input:
                storage(f"{OSM_DATASET['url']}/{OSM_RAW_ZIP_AT}"),
            output:
                expand(
                    f"{OSM_RAW_FOLDER_AT}/{{country}}/{{feature}}.json",
                    country=OSM_RAW_COUNTRIES_AT,
                    feature=OSM_RAW_FEATURES_AT,
                ),
            log:
                logs_shared("retrieve_osm_raw_at.log"),
            message:
                "Retrieving the raw OSM files of the AT OSM archive from Zenodo"
            run:
                unpack_archive(input[0], OSM_RAW_FOLDER_AT, "zip")
