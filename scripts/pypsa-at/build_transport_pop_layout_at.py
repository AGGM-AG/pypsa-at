# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Point nodes with regional car stock data to their own row.

Upstream ``build_transport_demand`` breaks the national car stock down to
the nodes by population (``ct`` and ``fraction`` of the population layout).
The Austrian vehicle stock data (``transport_data_raw_at.csv``) has rows per
model region. For those nodes this sets ``ct`` to the node itself and
``fraction`` to one, so upstream takes the regional numbers as they are.
"""

import pandas as pd

from scripts._helpers import configure_logging, set_scenario_config


def regionalise_pop_layout(
    pop_layout: pd.DataFrame, transport_regions: pd.Index
) -> pd.DataFrame:
    """
    Map nodes with own transport data to themselves.

    Parameters
    ----------
    pop_layout
        Clustered population layout with ``ct`` and ``fraction`` columns.
    transport_regions
        Regions with own rows in the transport data.

    Returns
    -------
    :
        A copy of ``pop_layout`` with ``ct`` and ``fraction`` replaced for
        the nodes in ``transport_regions``.
    """
    pop_layout = pop_layout.copy()
    mask = pop_layout.index.isin(transport_regions)
    pop_layout.loc[mask, "ct"] = pop_layout.index[mask]
    pop_layout.loc[mask, "fraction"] = 1.0
    return pop_layout


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_transport_pop_layout_at")
    configure_logging(snakemake)
    set_scenario_config(snakemake)

    pop_layout = pd.read_csv(snakemake.input.clustered_pop_layout, index_col=0)
    transport_data = pd.read_csv(snakemake.input.transport_data_raw, index_col=[0, 1])
    regionalise_pop_layout(
        pop_layout, transport_data.index.get_level_values(0).unique()
    ).to_csv(snakemake.output.pop_layout)
