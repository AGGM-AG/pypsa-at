# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Write the regulatory rows of the corridor register (F-RG-08, F-SC-02-REQ-01).

The enabled floors of the RG domain (generation per technology, F-RG-02;
electrolysis capacity, F-RG-03) become lower-bound rows of the register. Each
target is one row whose origin is its configuration key, with the value from the
first planning horizon at or after its start year on (F-RG-08-REQ-04).

Outputs
-------

- ``resources/<prefix>/<run>/corridors/regulatory.csv``: register rows, one
  column per planning horizon.
"""

import logging

import pandas as pd
from snakemake.script import Snakemake

from mods import regulatory_rows
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)


def main(snakemake: Snakemake) -> pd.DataFrame:
    """
    Build the regulatory rows.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object.

    Returns
    -------
    :
        The register rows.
    """
    rows = regulatory_rows(
        snakemake.params.mods,
        snakemake.params.planning_horizons,
        snakemake.params.renewable_carriers,
        snakemake.params.distribution_grid,
    )
    logger.info(f"Regulatory rows of the corridor register:\n{rows}")
    return rows


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_regulatory_corridors_at", run="AT_KN2040")

    configure_logging(snakemake)
    set_scenario_config(snakemake)
    main(snakemake).to_csv(snakemake.output.corridors, index=False)
