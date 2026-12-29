# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Replace the Austrian district-heat shares and urban fractions.

The heat buses and Loads read one table and the existing heating stock another
one. Both get the same Austrian shares; the other countries stay unchanged.

Rule
----
modify_district_heat_share_at

Input
-----
district_heat_share_at : csv
    Austrian shares per region and horizon, from ``recalibrate_heat_demand_at``.
district_heat_share : csv
    Shares of all regions for the Loads, from ``modify_district_heat_share``.
stock : csv
    Shares of all regions for the heating stock, from
    ``build_district_heat_share``.

Wildcards
---------
horizon : int
    Planning horizon.

Output
------
district_heat_share : csv
    Shares with the Austrian rows replaced. Read by ``compose_network_at``.
stock : csv
    Stock shares with the Austrian rows replaced. Read by
    ``build_existing_heating_distribution_at``.
"""

import pandas as pd
from snakemake.script import Snakemake


def replace_austrian_shares(
    table: pd.DataFrame, shares_at: pd.DataFrame, planning_horizon: int
) -> pd.DataFrame:
    """
    Replace the Austrian rows of a district-heat share table.

    Parameters
    ----------
    table
        Upstream district-heat shares and urban fractions per region.
    shares_at
        Austrian shares with the columns ``region``, ``year``, ``district`` and
        ``urban``.
    planning_horizon
        Planning horizon of the table.

    Returns
    -------
    :
        The table with the Austrian shares.

    Raises
    ------
    ValueError
        If the Austrian regions of both tables differ.
    """
    shares = shares_at.query("year == @planning_horizon").set_index("region")
    regions = table.index[table.index.str.startswith("AT")]
    if set(regions) != set(shares.index):
        raise ValueError(
            f"Austrian regions without a district-heat share in {planning_horizon}: "
            f"{sorted(set(regions) ^ set(shares.index))}."
        )
    result = table.copy()
    result.loc[regions, "district fraction of node"] = shares["district"]
    result.loc[regions, "urban fraction"] = shares["urban"]
    return result


def decentral_shares(shares_at: pd.DataFrame) -> pd.DataFrame:
    """
    Austrian shares for the existing heating stock.

    The stock holds decentral technologies only, and upstream splits all of them
    by the urban fraction. The urban part of the decentral heat keeps the split of
    the stock equal to the split of the decentral heat Loads. Otherwise boilers
    would stand on ``urban decentral heat`` buses without a Load.

    Parameters
    ----------
    shares_at
        Austrian shares with the columns ``district`` and ``urban``.

    Returns
    -------
    :
        The shares with ``urban`` as the urban part of the decentral heat.
    """
    urban = (shares_at["urban"] - shares_at["district"]) / (1 - shares_at["district"])
    return shares_at.assign(urban=urban)


def main(snakemake: Snakemake) -> None:
    """
    Write both tables of one planning horizon with the Austrian shares.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object providing inputs, wildcards and outputs.
    """
    shares_at = pd.read_csv(snakemake.input.district_heat_share_at)
    tables = {"district_heat_share": shares_at, "stock": decentral_shares(shares_at)}
    for name, shares in tables.items():
        table = pd.read_csv(snakemake.input[name], index_col=0)
        replace_austrian_shares(table, shares, int(snakemake.wildcards.horizon)).to_csv(
            snakemake.output[name]
        )


if __name__ == "__main__":
    from scripts._helpers import configure_logging, mock_snakemake

    if "snakemake" not in globals():
        snakemake = mock_snakemake(
            "modify_district_heat_share_at",
            horizon="2025",
            run="AT_KN2040",
        )
    configure_logging(snakemake)
    main(snakemake)
