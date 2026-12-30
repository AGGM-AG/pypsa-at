# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Capacity, changes and annual cost of the Austrian distribution grids."""

import pandas as pd
import pypsa
from pypsa import NetworkCollection

DISTRIBUTION_GRIDS = ["gas distribution grid", "electricity distribution grid"]

INDEX = ["carrier", "location"]


def _grids_of_horizon(n: pypsa.Network) -> pd.DataFrame:
    """Capacity, expansion and annual cost per grid and Austrian region."""
    options = {
        "components": "Link",
        "carrier": DISTRIBUTION_GRIDS,
        "groupby": ["country", "reversed", *INDEX],
        "nice_names": False,
        "drop_zero": False,
    }
    table = pd.DataFrame(
        {
            "capacity_mw": n.statistics.optimal_capacity(**options),
            "expanded_mw": n.statistics.expanded_capacity(**options),
            "annual_cost_eur": n.statistics.capex(**options),
        }
    )
    # an electricity grid is one Link per direction with the same capacity
    return table.query("country == 'AT' & not reversed").groupby(level=INDEX).sum()


def distribution_grid_report(nc: NetworkCollection) -> pd.DataFrame:
    """
    Report the Austrian gas and electricity distribution grids per region.

    Capacity that is in one horizon and neither in the next nor added there is
    decommissioned. In the base year, the electricity grid counts as expanded,
    because the model builds it from scratch.

    Parameters
    ----------
    nc
        The solved networks with the year as index.

    Returns
    -------
    :
        One row per grid, region and year with ``capacity_mw``, ``expanded_mw``
        (reinvestment for gas), ``decommissioned_mw`` and ``annual_cost_eur``.
    """
    report = pd.concat(
        {int(year): _grids_of_horizon(n) for year, n in nc.networks.items()},
        names=["year"],
    ).sort_index()
    previous = report["capacity_mw"].groupby(level=INDEX).shift()
    decommissioned = previous + report["expanded_mw"] - report["capacity_mw"]
    report.insert(2, "decommissioned_mw", decommissioned.fillna(0).clip(lower=0))
    return report.reorder_levels([*INDEX, "year"]).sort_index()
