# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Build the TYNDP capacity bands per market node, carrier and planning horizon.

Reads the PEMMDB capacities of the TYNDP extract (F-OT-02-REQ-03) and maps
every PEMMDB carrier and type with ``data/pypsa-at/pemmdb_technology_map.csv``
to the carrier of the PyPSA-AT corridor. TYNDP 2026 publishes NT+ point values
only, so the upper band is the NT+ value and the lower band is zero: the
existing fleet stays the lower bound (F-OT-01-REQ-01). A planning horizon
between two TYNDP years gets the linear interpolation of both, a horizon
before the first TYNDP year the value of the first year, a horizon after the
last TYNDP year the value of the last year.

Only market nodes of the zone table with a modelled country are kept.

Outputs
-------

- ``resources/tyndp_trajectories.csv``: columns ``bus, pypsa_eur_carrier,
  scenario, pyear, p_nom_min, p_nom_max``.
"""

import logging

import numpy as np
import pandas as pd

from mods.utils import read_tyndp_zones
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)

COLUMNS = ["bus", "pypsa_eur_carrier", "scenario", "pyear", "p_nom_min", "p_nom_max"]


def select_tyndp(
    table: pd.DataFrame, edition: str, scenario: str, name: str
) -> pd.DataFrame:
    """
    Rows of one TYNDP edition and scenario of an extract table.

    Raises
    ------
    ValueError
        If the extract holds no rows of the configured edition and scenario,
        so a scenario override never falls back silently (F-OT-02-REQ-02).
    """
    rows = table[(table["edition"] == edition) & (table["scenario"] == scenario)]
    if rows.empty:
        available = sorted(set(zip(table["edition"], table["scenario"])))
        raise ValueError(
            f"TYNDP extract table {name} has no rows for edition {edition}, "
            f"scenario {scenario}; it holds {available}."
        )
    return rows


def map_carriers(capacities: pd.DataFrame, carrier_map: pd.DataFrame) -> pd.DataFrame:
    """
    Sum the PEMMDB capacities per market node, PyPSA-AT carrier and year.

    Parameters
    ----------
    capacities
        PEMMDB capacities of the extract.
    carrier_map
        ``pemmdb_carrier, pemmdb_type, quantity -> pypsa_eur_carrier``.

    Returns
    -------
    :
        Columns ``bus, pypsa_eur_carrier, year, value``.
    """
    key = ["pemmdb_carrier", "pemmdb_type", "quantity"]
    mapped = capacities.merge(carrier_map[[*key, "pypsa_eur_carrier"]], on=key)
    return (
        mapped.groupby(["market_node", "pypsa_eur_carrier", "year"], as_index=False)[
            "value"
        ]
        .sum()
        .rename(columns={"market_node": "bus"})
    )


def interpolate_horizons(bands: pd.DataFrame, horizons: list[int]) -> pd.DataFrame:
    """
    Values per planning horizon from the values per TYNDP year.

    Linear between two TYNDP years, the nearest TYNDP year outside them.

    Parameters
    ----------
    bands
        Columns ``bus, pypsa_eur_carrier, year, value``.
    horizons
        The planning horizons of the run.

    Returns
    -------
    :
        Columns ``bus, pypsa_eur_carrier, pyear, value``.
    """
    wide = bands.pivot_table(
        index=["bus", "pypsa_eur_carrier"], columns="year", values="value"
    )
    years = np.array(wide.columns, dtype=float)
    out = {
        horizon: [np.interp(horizon, years, row) for row in wide.to_numpy()]
        for horizon in horizons
    }
    result = pd.DataFrame(out, index=wide.index)
    result.columns.name = "pyear"
    return result.stack().rename("value").reset_index()


def build_trajectories(
    capacities: pd.DataFrame,
    carrier_map: pd.DataFrame,
    zones: pd.DataFrame,
    horizons: list[int],
    scenario: str,
) -> pd.DataFrame:
    """
    TYNDP capacity bands per market node, carrier and planning horizon.

    Parameters
    ----------
    capacities
        PEMMDB capacities of the extract, one edition and scenario.
    carrier_map
        The PEMMDB technology map.
    zones
        The zone table.
    horizons
        The planning horizons of the run.
    scenario
        The TYNDP scenario, written to the ``scenario`` column.

    Returns
    -------
    :
        Columns of ``COLUMNS``.
    """
    modelled = set(zones.loc[zones["country"] != "", "market_node"])
    dropped = sorted(set(capacities["market_node"]) - modelled)
    if dropped:
        logger.info(f"PEMMDB nodes outside the model, dropped: {dropped}")
    capacities = capacities[capacities["market_node"].isin(modelled)]
    bands = interpolate_horizons(map_carriers(capacities, carrier_map), horizons)
    return bands.assign(scenario=scenario, p_nom_min=0.0, p_nom_max=bands["value"])[
        COLUMNS
    ].sort_values(["bus", "pypsa_eur_carrier", "pyear"], ignore_index=True)


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_tyndp_trajectories_at")
    configure_logging(snakemake)
    set_scenario_config(snakemake)

    tyndp = snakemake.params.tyndp
    capacities = select_tyndp(
        pd.read_parquet(snakemake.input.pemmdb_capacities),
        str(tyndp["edition"]),
        tyndp["scenario"],
        "pemmdb_capacities",
    )
    trajectories = build_trajectories(
        capacities,
        pd.read_csv(snakemake.input.carrier_mapping),
        read_tyndp_zones(snakemake.input.tyndp_zones),
        [int(y) for y in snakemake.params.planning_horizons],
        tyndp["scenario"],
    )
    trajectories.to_csv(snakemake.output.tyndp_trajectories, index=False)
    logger.info(f"Wrote {len(trajectories)} TYNDP band rows.")
