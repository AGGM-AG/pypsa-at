# SPDX-FileCopyrightText: 2025-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Retrieval of the raw TYNDP 2026 files for the build path of the TYNDP extract.

Downloads the TYNDP 2026 bundle from the Open-TYNDP data store
(https://storage.googleapis.com/open-tyndp-data-store), maintained by the
open-tyndp project (https://github.com/open-energy-transition/open-tyndp).
Only `build_tyndp_extract_at` reads these files; a default run reads the
archived extract instead (F-OT-02-REQ-03).
"""

# `dataset_version`, `copy2`, `move`, `unpack_archive` and `rmtree` are
# available from the enclosing Snakefile scope.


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
