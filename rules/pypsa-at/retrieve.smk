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
# GTIF Austria into the data folder, and build_klien_potentials_at aggregates the
# PV and wind potentials to the model's NUTS3 regions under resources/; `archive`
# downloads the aggregated tables from Zenodo. The hydro catchments are used as
# published and land in the data folder for both sources.
KLIEN_RAW_FILES = {
    "pv_buildings": "pv/pv_buildings/pv_buildings_EEPOT_W23.geojson",
    "pv_ground_sealed": "pv/pv_ground_mounted_sealed/pv_ground_mounted_sealed_EEPOT_W23.geojson",
    "pv_ground_unsealed": "pv/pv_ground_mounted_unsealed/pv_ground_mounted_unsealed_EEPOT_W23.geojson",
    "wind": "wind/wind_EEPOT_W23.geojson",
    "hydro_pathway": "hydro/Hydro_EEPOT.csv",
    "hydro_catchments": "hydro/hydro_EEPOT_W23.geojson",
}
# file names of the hydro catchments in the data folder, as in the archive
KLIEN_HYDRO_FILES = {
    "hydro_pathway": "catchments_hydro.csv",
    "hydro_catchments": "catchments_hydro.geojson",
}


def klien_potentials_file(name):
    """Path of one KLIEN table for either data source.

    ``build`` reads the NUTS3 tables built under ``resources/klien_potentials/``,
    ``archive`` the retrieved ``data/klien_potentials/archive/{version}/`` files.
    The hydro catchments are always read from the data folder.
    """
    if KLIEN_POTENTIALS["source"] == "build" and name.startswith("nuts3_"):
        return resources(f"klien_potentials/{name}")
    return f"{KLIEN_POTENTIALS['folder']}/{name}"


if KLIEN_POTENTIALS["source"] == "build":

    rule retrieve_klien_potentials_at:
        input:
            **{
                key: storage(f"{KLIEN_POTENTIALS['url']}/{path}")
                for key, path in KLIEN_RAW_FILES.items()
            },
        output:
            **{
                key: f"{KLIEN_POTENTIALS['folder']}/"
                + KLIEN_HYDRO_FILES.get(key, Path(path).name)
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
            nuts3_buildings=storage(f"{KLIEN_POTENTIALS['url']}/nuts3_pv_buildings.csv"),
            nuts3_ground=storage(f"{KLIEN_POTENTIALS['url']}/nuts3_pv_ground.csv"),
            nuts3_wind=storage(f"{KLIEN_POTENTIALS['url']}/nuts3_wind.csv"),
            hydro_pathway=storage(f"{KLIEN_POTENTIALS['url']}/catchments_hydro.csv"),
            hydro_catchments=storage(
                f"{KLIEN_POTENTIALS['url']}/catchments_hydro.geojson"
            ),
        output:
            nuts3_buildings=f"{KLIEN_POTENTIALS['folder']}/nuts3_pv_buildings.csv",
            nuts3_ground=f"{KLIEN_POTENTIALS['folder']}/nuts3_pv_ground.csv",
            nuts3_wind=f"{KLIEN_POTENTIALS['folder']}/nuts3_wind.csv",
            hydro_pathway=f"{KLIEN_POTENTIALS['folder']}/catchments_hydro.csv",
            hydro_catchments=f"{KLIEN_POTENTIALS['folder']}/catchments_hydro.geojson",
        log:
            logs_shared("retrieve_klien_potentials_at.log"),
        message:
            "Retrieving pre-aggregated KLIEN potentials (PV, wind, hydro) from archive"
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
            ods=f"{KFZ_BESTAND_AT['folder']}/kfz-bestand_{KFZ_BESTAND_AT['version']}.ods",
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
            ods=f"{STATISTIK_AT_REGIONS['folder']}/RegGemVz{STATISTIK_AT_REGIONS['version']}.ods",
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
        "typ": f"1811756/BeStGes-{ECONTROL['version']}_KW2EPLTyp.xlsx",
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
