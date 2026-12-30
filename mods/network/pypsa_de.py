# SPDX-FileCopyrightText: Contributors to PyPSA-DE <https://github.com/pypsa/pypsa-de>
# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Helpers that the imported PyPSA-DE layer needs on unpatched PyPSA-Eur code.

PyPSA-DE patches PyPSA-Eur files; PyPSA-AT does not. The functions here replace
the patches that ``scripts/pypsa-de/modify_prenetwork.py`` relies on. They live
in ``mods/``, because the next PyPSA-DE import replaces that file.
"""

from logging import getLogger

import numpy as np
import pandas as pd
import pypsa

logger = getLogger(__name__)

# Overnight-cost columns per component that PyPSA-DE reads or writes
ONIGHT_COST_COLUMNS = {
    "Generator": ("onight_cost", "connection_onight_cost"),
    "Line": ("onight_cost",),
    "Link": ("onight_cost",),
    "Store": ("onight_cost",),
}


def add_onight_cost_columns(n: pypsa.Network) -> None:
    """
    Add empty overnight-cost columns, which only PyPSA-DE's reporting uses.

    PyPSA-DE fills them in its patches of the PyPSA-Eur scripts and its
    pre-network code expects them to exist.

    Parameters
    ----------
    n
        The network before the PyPSA-DE modifications; changed in place.
    """
    for component, columns in ONIGHT_COST_COLUMNS.items():
        for column in columns:
            n.components[component].static[column] = np.nan


def drop_onight_cost_columns(n: pypsa.Network) -> None:
    """
    Remove the overnight-cost columns after the PyPSA-DE modifications.

    Only a part of the assets would carry a value, which is misleading in the
    solved network.

    Parameters
    ----------
    n
        The network after the PyPSA-DE modifications; changed in place.
    """
    for component, columns in ONIGHT_COST_COLUMNS.items():
        n.components[component].static.drop(columns=list(columns), inplace=True)


def lossy_bidirectional_links(
    n: pypsa.Network,
    carrier: str,
    efficiencies: dict[str, float] | None = None,
    subset: pd.Index | None = None,
) -> None:
    """
    Split bidirectional links into two unidirectional links with losses.

    Like the PyPSA-Eur function of the same name, but limited to ``subset``,
    so links added in earlier horizons are not reversed a second time.

    Parameters
    ----------
    n
        The network; changed in place.
    carrier
        Carrier of the links to split.
    efficiencies
        ``efficiency_static``, ``efficiency_per_1000km`` and
        ``compression_per_1000km``; a missing entry means no such loss.
    subset
        Links to consider; ``None`` takes all.
    """
    efficiencies = efficiencies or {}
    if subset is None:
        subset = n.links.index
    carrier_i = n.links.query("carrier == @carrier").index.intersection(subset)

    if all((v == 1.0) for v in efficiencies.values()) or carrier_i.empty:
        return

    efficiency_static = efficiencies.get("efficiency_static", 1)
    efficiency_per_1000km = efficiencies.get("efficiency_per_1000km", 1)
    compression_per_1000km = efficiencies.get("compression_per_1000km", 0)

    logger.info(
        f"Specified losses for {carrier} transmission "
        f"(static: {efficiency_static}, per 1000km: {efficiency_per_1000km}, "
        f"compression per 1000km: {compression_per_1000km}). "
        "Splitting bidirectional links."
    )

    n.links.loc[carrier_i, "p_min_pu"] = 0
    n.links.loc[carrier_i, "efficiency"] = (
        efficiency_static
        * efficiency_per_1000km ** (n.links.loc[carrier_i, "length"] / 1e3)
    )
    rev_links = (
        n.links.loc[carrier_i].copy().rename({"bus0": "bus1", "bus1": "bus0"}, axis=1)
    )
    rev_links["length_original"] = rev_links["length"]
    rev_links["capital_cost"] = 0
    rev_links["length"] = 0
    rev_links["reversed"] = True
    rev_links.index = rev_links.index.map(lambda x: x + "-reversed")
    rev_links.index.name = "name"

    n.links["reversed"] = n.links.get("reversed", False)
    n.links = pd.concat([n.links, rev_links], sort=False)
    n.links["length_original"] = n.links["length_original"].fillna(n.links.length)

    # compression losses after concatenation take electricity at bus0 in either direction
    carrier_i = carrier_i.union(rev_links.index)
    if compression_per_1000km > 0:
        n.links.loc[carrier_i, "bus2"] = n.links.loc[carrier_i, "bus0"].map(
            n.buses.location
        )  # electricity
        n.links.loc[carrier_i, "efficiency2"] = (
            -compression_per_1000km * n.links.loc[carrier_i, "length_original"] / 1e3
        )


def mean_load_power(n: pypsa.Network, loads_i: pd.Index) -> pd.Series:
    """
    Return the weighted mean power in MW of the given Loads.

    Uses the time series where a Load has one (PyPSA-Eur >= v2026.11 adds
    ``industry electricity`` with an hourly profile and static ``p_set = 0``),
    otherwise the static ``p_set``.

    Parameters
    ----------
    n
        The network.
    loads_i
        Names of the Loads.

    Returns
    -------
    :
        Mean power per Load.
    """
    weights = n.snapshot_weightings.generators
    p_set = n.get_switchable_as_dense("Load", "p_set", inds=loads_i)
    return p_set.mul(weights, axis=0).sum() / weights.sum()


def scale_loads(n: pypsa.Network, loads_i: pd.Index, factor: float) -> None:
    """
    Scale the static and time-varying ``p_set`` of the given Loads.

    Parameters
    ----------
    n
        The network; changed in place.
    loads_i
        Names of the Loads.
    factor
        Factor on the power.
    """
    n.loads.loc[loads_i, "p_set"] *= factor
    dynamic = n.loads_t.p_set.columns.intersection(loads_i)
    n.loads_t.p_set[dynamic] *= factor
