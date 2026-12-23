# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Build a general Austrian municipality and regional register CSV."""

from pathlib import Path

import geopandas as gpd
import pandas as pd
from snakemake.script import Snakemake

from scripts._helpers import configure_logging, set_scenario_config

OUTPUT_COLUMNS = [
    "federal_state_code",
    "federal_state",
    "nuts2_code",
    "nuts3_code",
    "nuts3_name",
    "district_code",
    "district_name",
    "district_name_judicial",
    "municipality_code",
    "municipality_name",
    "postal_code",
    "population",
]
# The base year 2025 reads the population at 1 January 2025
POPULATION_DATE = "2025-01-01"


def read_municipalities(path: str | Path, date: str = POPULATION_DATE) -> pd.DataFrame:
    """
    Read municipality-level records from the long Statistik Austria register.

    Parameters
    ----------
    path
        Path to the long register table of ``extract_statistik_at_regions_at``.
    date
        Reference date of the population, ISO format.

    Returns
    -------
    :
        One row per municipality and judicial district with its population.
    """
    source = pd.read_csv(path)
    population = source.query("indicator == 'population' and date == @date")
    if population.empty:
        raise ValueError(f"The register has no population at {date}.")
    return population.drop(columns=["indicator", "date"]).rename(
        columns={"value": "population"}
    )


def add_nuts2_code(
    municipalities: pd.DataFrame, nuts3_shapes: str | Path
) -> pd.DataFrame:
    """
    Add the model-compatible NUTS2 code from the final NUTS3 shapes.

    Parameters
    ----------
    municipalities
        Municipality records containing ``nuts3_code``.
    nuts3_shapes
        Final project NUTS3 GeoJSON. Its ``level2`` column contains the
        model-compatible NUTS2 assignment.

    Returns
    -------
    :
        Municipality records with a validated ``nuts2_code`` column.
    """
    shapes = gpd.read_file(nuts3_shapes)[["level3", "level2"]].rename(
        columns={"level3": "nuts3_code", "level2": "nuts2_code"}
    )
    result = municipalities.merge(
        shapes.drop_duplicates(),
        on="nuts3_code",
        how="left",
    )
    if result["nuts2_code"].isna().any():
        missing = sorted(result.loc[result["nuts2_code"].isna(), "nuts3_code"].unique())
        raise ValueError(f"Missing NUTS2 assignments for NUTS3 codes: {missing}")
    return result


def main(snakemake: Snakemake) -> None:
    """
    Build the general regional register CSV.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object providing inputs, params, and config.

    Returns
    -------
    :
        Result is written to the snakemake output
    """
    base_year = snakemake.params.planning_horizons[0]
    if base_year != 2025:
        raise NotImplementedError(
            f"Base year {base_year} is not supported: the Statistik Austria "
            f"register is read with the population at {POPULATION_DATE}, "
            "which is only valid for base year 2025."
        )
    municipalities = read_municipalities(snakemake.input.regions)
    result = add_nuts2_code(municipalities, snakemake.input.nuts3_shapes)
    result[OUTPUT_COLUMNS].to_csv(snakemake.output.regional_data, index=False)


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_statistik_at_regions_at")
    configure_logging(snakemake)
    set_scenario_config(snakemake)
    main(snakemake)
