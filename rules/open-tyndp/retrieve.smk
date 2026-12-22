# SPDX-FileCopyrightText: 2025-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Retrieval rules for Open-TYNDP datasets.

Downloads TYNDP 2024 data from the publicly available Google Cloud Storage
data store maintained by Open Energy Transition:
https://storage.googleapis.com/open-tyndp-data-store

The data store is populated by the open-tyndp project:
https://github.com/open-energy-transition/open-tyndp

The `tyndp` dataset entry in `data/versions.csv` must point to the Google
data store archive so that PEMMDB and the reference grids are available.
"""

# `dataset_version` and Snakemake imports are available from the enclosing
# Snakefile scope (rules/common.smk is included before this file).
# `copy2`, `unpack_archive`, `rmtree` are imported in rules/retrieve.smk.


# Versioning not implemented as the dataset is used only for plotting
# License - MIT - Copyright (c) 2021 Gavin Rehkemper
# Website: https://github.com/gavinr/world-countries-centroids
rule retrieve_countries_centroids:
    input:
        storage(
            "https://cdn.jsdelivr.net/gh/gavinr/world-countries-centroids@v1.0.0/dist/countries.geojson"
        ),
    output:
        "data/countries_centroids.geojson",
    log:
        "logs/retrieve_countries_centroids.log",
    retries: 2
    run:
        copy2(input[0], output[0])


if (OPEN_TYNDP_DATASET := dataset_version("tyndp"))["source"] in [
    "primary",
    "archive",
]:

    rule retrieve_open_tyndp:
        input:
            pemmdb=storage(OPEN_TYNDP_DATASET["url"] + "/PEMMDB2.zip"),
            nodes=storage(OPEN_TYNDP_DATASET["url"] + "/Nodes.zip"),
            line_data=storage(OPEN_TYNDP_DATASET["url"] + "/Line-data.zip"),
            hydro_inflows=storage(OPEN_TYNDP_DATASET["url"] + "/Hydro-Inflows.zip"),
            supply_tool=storage(
                OPEN_TYNDP_DATASET["url"] + "/20240518-Supply-Tool.xlsm.zip"
            ),
            demand_profiles=storage(OPEN_TYNDP_DATASET["url"] + "/Demand-Profiles.zip"),
            hydrogen=storage(OPEN_TYNDP_DATASET["url"] + "/Hydrogen.zip"),
            investment_datasets=storage(
                OPEN_TYNDP_DATASET["url"] + "/Investment-Datasets.zip"
            ),
            offshore_hubs=storage(OPEN_TYNDP_DATASET["url"] + "/Offshore-hubs.zip"),
        output:
            pemmdb_zip=f"{OPEN_TYNDP_DATASET['folder']}/PEMMDB2.zip",
            pemmdb=directory(f"{OPEN_TYNDP_DATASET['folder']}/PEMMDB2"),
            nodes_zip=f"{OPEN_TYNDP_DATASET['folder']}/Nodes.zip",
            nodes=f"{OPEN_TYNDP_DATASET['folder']}/Nodes/LIST OF NODES.xlsx",
            line_data_zip=f"{OPEN_TYNDP_DATASET['folder']}/Line-data.zip",
            elec_reference_grid=f"{OPEN_TYNDP_DATASET['folder']}/Line data/ReferenceGrid_Electricity.xlsx",
            h2_reference_grid=f"{OPEN_TYNDP_DATASET['folder']}/Line data/ReferenceGrid_Hydrogen.xlsx",
            hydro_inflows_zip=f"{OPEN_TYNDP_DATASET['folder']}/Hydro-Inflows.zip",
            hydro_inflows=directory(f"{OPEN_TYNDP_DATASET['folder']}/Hydro Inflows"),
            supply_tool_zip=f"{OPEN_TYNDP_DATASET['folder']}/20240518-Supply-Tool.xlsm.zip",
            supply_tool=f"{OPEN_TYNDP_DATASET['folder']}/20240518-Supply-Tool.xlsm",
            demand_profiles_zip=f"{OPEN_TYNDP_DATASET['folder']}/Demand-Profiles.zip",
            demand_profiles=directory(f"{OPEN_TYNDP_DATASET['folder']}/Demand Profiles"),
            hydrogen_zip=f"{OPEN_TYNDP_DATASET['folder']}/Hydrogen.zip",
            hydrogen=directory(f"{OPEN_TYNDP_DATASET['folder']}/Hydrogen"),
            h2_imports=f"{OPEN_TYNDP_DATASET['folder']}/Hydrogen/H2 IMPORTS GENERATORS PROPERTIES.xlsx",
            h2_storages=f"{OPEN_TYNDP_DATASET['folder']}/Hydrogen/H2 STORAGES.xlsx",
            smr=f"{OPEN_TYNDP_DATASET['folder']}/Hydrogen/SMR Figures.xlsx",
            investment_datasets_zip=f"{OPEN_TYNDP_DATASET['folder']}/Investment-Datasets.zip",
            trajectories=f"{OPEN_TYNDP_DATASET['folder']}/Investment Datasets/TRAJECTORY.xlsx",
            invest_grid=f"{OPEN_TYNDP_DATASET['folder']}/Investment Datasets/GRID.xlsx",
            offshore_hubs_zip=f"{OPEN_TYNDP_DATASET['folder']}/Offshore-hubs.zip",
            offshore_nodes=f"{OPEN_TYNDP_DATASET['folder']}/Offshore hubs/NODE.xlsx",
            offshore_grid=f"{OPEN_TYNDP_DATASET['folder']}/Offshore hubs/GRID.xlsx",
            offshore_electrolysers=f"{OPEN_TYNDP_DATASET['folder']}/Offshore hubs/ELECTROLYSER.xlsx",
            offshore_generators=f"{OPEN_TYNDP_DATASET['folder']}/Offshore hubs/GENERATOR.xlsx",
        log:
            "logs/retrieve_open_tyndp.log",
        message:
            "Retrieving TYNDP 2024 data package from open-tyndp Google data store "
            "(PEMMDB v2.4, reference grids, nodes, hydro inflows, demand profiles, "
            "H2 data, investment datasets, offshore hubs)"
        run:
            for key in input.keys():
                zip_output_key = f"{key}_zip"
                copy2(input[key], output[zip_output_key])
                output_folder = Path(output[zip_output_key]).parent
                unpack_archive(output[zip_output_key], output_folder)
                # Remove __MACOSX directory if present (macOS artifact in zips)
                macosx_dir = output_folder / "__MACOSX"
                rmtree(macosx_dir, ignore_errors=True)


# Vendored from https://github.com/open-energy-transition/open-tyndp/blob/51cd29e9af79d5c56a922e7bd9f6eb0d8dc12d00/rules/retrieve.smk
# (Open-TYNDP v0.10, `_unpack_tyndp_2026` and `retrieve_tyndp_2026`). PyPSA-AT changes:
# only the files build_tyndp_extract_at reads are retrieved, PEMMDB_CommonData.xlsx is
# added, the rule runs only for the build path of tyndp-extract-at (F-OT-02-REQ-03).
if TYNDP_EXTRACT_AT["source"] == "build":

    def _unpack_tyndp_2026(input, output):
        for key in input.keys():
            if Path(input[key]).suffix != ".zip":
                copy2(input[key], output[key])
                continue

            # Keep zip file
            zip_file = Path(output[f"{key}_zip"])
            copy2(input[key], zip_file)

            # unzip
            output_folder = zip_file.parent
            unpack_archive(zip_file, output_folder)

            # Flatten duplicated top-level folder, e.g. `Demand/Demand`
            extracted = output_folder / zip_file.stem
            if (nested := extracted / extracted.name).is_dir():
                for path in nested.iterdir():
                    target = extracted / path.name
                    if target.is_dir():
                        rmtree(target)
                    move(path, target)
                nested.rmdir()

            # Drop `_corrected` suffix from re-issued files
            for path in extracted.rglob("*_corrected.*"):
                path.replace(path.with_stem(path.stem.removesuffix("_corrected")))

            # Remove __MACOSX directories if they exist
            for folder in [output_folder, extracted]:
                rmtree(folder / "__MACOSX", ignore_errors=True)

    rule retrieve_tyndp_2026:
        input:
            line_data=storage(TYNDP_2026["url"] + "/inputs/Line-data.zip"),
            hydro_inflows=storage(TYNDP_2026["url"] + "/inputs/Hydro-Inflow.zip"),
            pemmdb=storage(TYNDP_2026["url"] + "/inputs/PEMMDB_2.X.zip"),
            common_data=storage(TYNDP_2026["url"] + "/inputs/PEMMDB_CommonData.xlsx"),
            hydrogen=storage(TYNDP_2026["url"] + "/inputs/Hydrogen.zip"),
        output:
            line_data_zip=f"{TYNDP_2026['folder']}/Line-data.zip",
            elec_reference_grid=f"{TYNDP_2026['folder']}/Line-data/ReferenceGrid_Electricity.xlsx",
            hydro_inflows_zip=f"{TYNDP_2026['folder']}/Hydro-Inflow.zip",
            hydro_inflows=directory(f"{TYNDP_2026['folder']}/Hydro-Inflow"),
            pemmdb_zip=f"{TYNDP_2026['folder']}/PEMMDB_2.X.zip",
            pemmdb=directory(f"{TYNDP_2026['folder']}/PEMMDB_2.X"),
            common_data=f"{TYNDP_2026['folder']}/PEMMDB_CommonData.xlsx",
            hydrogen_zip=f"{TYNDP_2026['folder']}/Hydrogen.zip",
            h2_imports=f"{TYNDP_2026['folder']}/Hydrogen/H2 IMPORTS GENERATORS PROPERTIES.xlsx",
            h2_import_profiles=f"{TYNDP_2026['folder']}/Hydrogen/H2 IMPORT PROFILES.xlsx",
        log:
            "logs/retrieve_tyndp_2026.log",
        message:
            "Retrieving the TYNDP 2026 files of the PyPSA-AT extract"
        run:
            _unpack_tyndp_2026(input, output)
