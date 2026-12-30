# SPDX-FileCopyrightText: 2025-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Build the TYNDP hydrogen import corridors of one planning horizon.

The corridors come from the ``h2_imports`` table of the TYNDP extract
(F-OT-02-REQ-03) with their flat capacity ``p_nom_mw`` and its annual energy
``energy_year_mwh`` (D11 B of PR #280). The landing node of a corridor maps to
its country through the zone table (F-OT-02-REQ-01), and the country to the
model bus where the hydrogen lands:

- Germany lands in the north: ``DEM`` with the custom clustering at level 3,
  ``DE9`` (Lower Saxony) at NUTS1.
- Italy lands in Sicily (``IT1``) at level 1.
- Every other country lands at its country bus.

Only the TYNDP years carry corridors; any other horizon (2025) has none.

Rule
----
build_tyndp_h2_imports_at

Input
-----
h2_imports : parquet
    Import corridors of the TYNDP extract, from ``retrieve_tyndp_extract_at``.
tyndp_zones : csv
    TYNDP market nodes and their model regions.
busmap : csv
    Region of each bus, from ``cluster_network``.

Params
------
tyndp : dict
    Settings of ``mods.tyndp``.
countries : list of str
    Countries of the run.
admin_levels : dict
    Administrative levels per country, which select the regions of the run.

Wildcards
---------
horizon
    Planning horizon of the corridors.

Output
------
h2_import_potentials : csv
    Import corridors with capacity, energy and landing bus. Read by
    ``compose_network_at``.

See Also
--------
mods.utils.read_tyndp_zones
mods.utils.select_tyndp
"""

import logging

import pandas as pd

from mods import read_tyndp_zones, select_tyndp
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)

COLUMNS = ["Corridor", "bus0", "bus1", "p_nom", "marginal_cost", "e_sum_max"]


def landing_buses(admin_levels: dict) -> dict[str, str]:
    """
    Map a country to the bus where its hydrogen imports land.

    Parameters
    ----------
    admin_levels
        Per-country administrative clustering levels from
        ``config.clustering.administrative``.

    Returns
    -------
    :
        Country code to landing bus, for the countries split into regions.
    """
    mapping = {}
    if admin_levels.get("DE") == 1:
        mapping["DE"] = "DE9"  # NUTS1 Lower Saxony
    if admin_levels.get("DE") == 3:
        mapping["DE"] = "DEM"  # custom clustering, North Germany
    if admin_levels.get("IT") == 1:
        mapping["IT"] = "IT1"  # Sicily
    if admin_levels.get("FR") == 1:
        mapping["FR"] = "FR0"  # mainland France
    return mapping


def build_h2_imports(
    imports: pd.DataFrame,
    zones: pd.DataFrame,
    horizon: int,
    countries: list[str],
    admin_levels: dict,
    buses: set[str],
) -> pd.DataFrame:
    """
    Select the corridors of one horizon and map them to the model buses.

    Parameters
    ----------
    imports
        The ``h2_imports`` table of the extract, identity columns dropped.
    zones
        The zone table.
    horizon
        The planning horizon.
    countries
        Countries of the run; corridors landing elsewhere are dropped.
    admin_levels
        Per-country administrative clustering levels.
    buses
        The buses of the clustered network.

    Returns
    -------
    :
        One row per corridor and band with the columns ``Corridor, bus0, bus1,
        p_nom`` (MW), ``marginal_cost`` (EUR/MWh) and ``e_sum_max`` (MWh).

    Raises
    ------
    ValueError
        If a landing node has no row in the zone table, or a landing bus is
        not part of the network.
    """
    rows = imports[imports["year"] == horizon]
    hydrogen = zones[zones["carrier"] == "hydrogen"].set_index("market_node")
    unknown = sorted(set(rows["node_to"]) - set(hydrogen.index))
    if unknown:
        raise ValueError(f"H2 import landing nodes without a zone: {unknown}")
    country = rows["node_to"].map(hydrogen["country"])
    rows = rows[country.isin(countries)]
    country = country[rows.index]
    out = pd.DataFrame(
        {
            "Corridor": rows["corridor"],
            "bus0": rows["node_from"],
            "bus1": country.replace(landing_buses(admin_levels)),
            "p_nom": rows["p_nom_mw"],
            # a band without price is offered at 0 EUR/MWh, as in Open-TYNDP
            "marginal_cost": rows["offer_price_eur_per_mwh"].fillna(0.0),
            "e_sum_max": rows["energy_year_mwh"],
        }
    )[COLUMNS]
    missing = sorted(set(out["bus1"]) - buses)
    if missing:
        raise ValueError(f"H2 import landing buses not in the network: {missing}")
    return out.reset_index(drop=True)


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_tyndp_h2_imports_at", horizon="2030")
    configure_logging(snakemake)
    set_scenario_config(snakemake)

    imports = select_tyndp(
        pd.read_parquet(snakemake.input.h2_imports),
        snakemake.params.tyndp,
        "h2_imports",
    )
    busmap = pd.read_csv(snakemake.input.busmap, index_col=0).squeeze()
    corridors = build_h2_imports(
        imports,
        read_tyndp_zones(snakemake.input.tyndp_zones),
        int(snakemake.wildcards.horizon),
        snakemake.params.countries,
        snakemake.params.admin_levels,
        set(busmap.unique()),
    )
    if corridors.empty:
        logger.info(f"No TYNDP H2 import corridors in {snakemake.wildcards.horizon}.")
    corridors.to_csv(snakemake.output.h2_import_potentials)
