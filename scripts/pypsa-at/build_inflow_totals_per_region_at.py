# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.

"""
Build total hydroelectric inflows for each model region based on PEMMDB.

Rule
----
build_inflow_totals_per_region_at

Input
-----
powerplants : csv
    Power plants of the run, from ``overwrite_powerplants_at``.
hydro_inflows : parquet
    Hydro inflows of the TYNDP extract, from ``retrieve_tyndp_extract_at``;
    empty without TYNDP data.
pemmdb_capacities : parquet
    PEMMDB capacities of the TYNDP extract, from ``retrieve_tyndp_extract_at``;
    empty without TYNDP data.
tyndp_zones : csv
    TYNDP market nodes and their model regions.
hydro_inflow_targets : csv
    Austrian inflow targets, from ``build_hydro_inflow_targets_at``; empty if
    the Austrian hydro update is off.
costs : csv
    Technology costs, from ``process_cost_data``.

Params
------
consider_efficiency_classes : bool
    Whether power plants are grouped by efficiency.
aggregation_strategies : dict
    How attributes of aggregated power plants combine.
exclude_carriers : list of str
    Carriers that are not aggregated.
hydro : dict
    Settings of ``renewable.hydro``.
tyndp : dict
    Settings of ``mods.tyndp``.
admin_levels : dict
    Administrative levels per country, which select the regions of the run.
update_hydro_capacities_AT : bool
    Whether the Austrian hydro fleet follows the KLIEN and PEMMDB data.

Output
------
totals : csv
    Annual inflow per region and carrier. Read by
    ``build_inflows_per_region_at``.

See Also
--------
mods.utils.read_tyndp_zones
mods.utils.resolve_tyndp_locations
mods.utils.select_tyndp
mods.utils.tyndp_proxies
"""

import logging

import pandas as pd

from mods import (
    read_tyndp_zones,
    resolve_tyndp_locations,
    select_tyndp,
    tyndp_proxies,
)
from scripts._helpers import (
    configure_logging,
    load_costs,
    set_scenario_config,
)
from scripts.add_electricity import load_and_aggregate_powerplants

logger = logging.getLogger(__name__)


# PECD hydro inflow code -> model carrier
INFLOW_CARRIERS = {"HRR": "ror", "HPI": "ror", "HRI": "hydro", "HOL": "PHS"}
# PEMMDB turbine capacities that normalise the run-of-river inflow
ROR_CAPACITY_TYPES = {
    "Run of River - Turbine": "Run of River - MW",
    "Pondage - Turbine": "Pondage - MW",
}

# TYNDP has no inflow for these locations: their plants share the inflow of
# another location by capacity. FR1 is Corsica, FR0 mainland France.
INFLOW_PROXIES = {"FR1": "FR0"}


def extract_inflow_totals_tyndp(
    hydro_inflows: pd.DataFrame, capacities: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Annual inflow energy and run-of-river capacity per market node.

    The inflow of a node and technology is the mean over all weather
    scenarios of the first TYNDP year (F-HY-02-REQ-03); the run-of-river and
    pondage turbine capacities of the same year normalise the run-of-river
    inflow.

    Parameters
    ----------
    hydro_inflows
        Hydro inflows of the TYNDP extract, MWh/a per weather scenario.
    capacities
        PEMMDB capacities of the TYNDP extract.

    Returns
    -------
    tuple:
         (inflow_df, market_info_df)
            - inflow_df: market nodes x model carriers, MWh/a
            - market_info_df: market nodes x ``Run of River - MW``,
              ``Pondage - MW``
    """
    year = hydro_inflows["year"].min()
    inflows = hydro_inflows[hydro_inflows["year"] == year]
    inflow_df = (
        inflows.groupby(["market_node", "technology"])["value"]
        .mean()
        .unstack("technology")
        .T.groupby(INFLOW_CARRIERS)
        .sum()
        .T.fillna(0.0)
    )
    inflow_df.index.name = "country"
    ror = capacities[
        (capacities["year"] == year)
        & capacities["pemmdb_type"].isin(ROR_CAPACITY_TYPES)
    ]
    market_info_df = (
        ror.pivot_table(
            index="market_node", columns="pemmdb_type", values="value", aggfunc="sum"
        )
        .rename(columns=ROR_CAPACITY_TYPES)
        .reindex(columns=list(ROR_CAPACITY_TYPES.values()), fill_value=0.0)
        .fillna(0.0)
    )
    return inflow_df, market_info_df


def process_inflow_per_region(
    inflow_df: pd.DataFrame,
    market_info_df: pd.DataFrame,
    location_mapping: dict,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Group PEMMDB inflow data by model location.

    Parameters
    ----------
    inflow_df
        DataFrame containing Inflow Totals
    market_info_df
        DataFrame containing market info data for hydro technologies
    location_mapping
        The resolved TYNDP location mapping; nodes outside the run map to None

    Returns
    -------
    tuple:
        (inflow_df, market_info_df)
            - inflow_df: locations x model carriers, MWh/a
            - market_info_df: locations x run-of-river capacity labels
    """
    inflow_df = inflow_df.groupby(inflow_df.index.map(location_mapping)).sum()
    market_info_df = market_info_df.groupby(
        market_info_df.index.map(location_mapping)
    ).sum()

    return inflow_df, market_info_df


def normalize_ror(
    inflow_df: pd.DataFrame,
    ppl: pd.DataFrame,
    market_info_df: pd.DataFrame,
    proxies: dict[str, str],
) -> tuple[pd.Series, dict[str, str]]:
    """
    Normalize ror inflow data using available powerplants capacities.

    Parameters
    ----------
    inflow_df
        DataFrame containing Inflow Totals
    ppl
        DataFrame containing capacities for all hydro powerplants
    market_info_df
        DataFrame containing market info data for hydro technologies
    proxies
        Locations sharing the inflow of another one: countries with a common
        market node, from the zone table (``{"XK": "RS"}``), and
        ``INFLOW_PROXIES``

    Returns
    -------
    :
        (inflows, region_to_country_mapping)
            - inflows: Inflows as Series
            - region_to_country_mapping: Mapping of model regions to respective tyndp country codes
    """
    inflow_df = (
        inflow_df.stack().rename_axis(index=["country", "carrier"]).rename("inflow")
    )

    powerplants_df = ppl.copy()

    region_to_country_mapping = {
        region: country
        for region in powerplants_df["bus"]
        for country in inflow_df.index.get_level_values("country")
        if region.startswith(country)
    } | proxies

    powerplants_df["country"] = powerplants_df["bus"].map(region_to_country_mapping)
    powerplant_sums = powerplants_df.groupby(["country", "carrier"])["p_nom"].sum()

    combined_df = inflow_df.to_frame().join(powerplant_sums, how="outer")
    combined_df["p_nom"] = combined_df["p_nom"].fillna(0)

    combined_df["pure_ror_capa_pemmdb"] = combined_df.index.get_level_values(
        "country"
    ).map(market_info_df["Run of River - MW"])
    combined_df["pondage_capa_pemmdb"] = combined_df.index.get_level_values(
        "country"
    ).map(market_info_df["Pondage - MW"])
    combined_df["ror_capa_pemmdb"] = (
        combined_df["pure_ror_capa_pemmdb"] + combined_df["pondage_capa_pemmdb"]
    )

    ror_mask = combined_df.index.get_level_values("carrier") == "ror"
    ror_nonzero_mask = ror_mask & (combined_df["ror_capa_pemmdb"] > 0)
    # yield per MW of PEMMDB run-of-river and pondage, times the fleet capacity;
    # inflow without PEMMDB capacity has no plant in PEMMDB and is spilled
    # there (FI in TYNDP 2026 lists run-of-river inflow next to the same
    # energy as reservoir inflow), so it gives no energy
    zero_capacity = ror_mask & ~ror_nonzero_mask & (combined_df["inflow"] > 0)
    if zero_capacity.any():
        logger.warning(
            "Run-of-river inflow without PEMMDB capacity, dropped: "
            f"{sorted(combined_df.index[zero_capacity].get_level_values('country'))}"
        )
    combined_df.loc[ror_mask & ~ror_nonzero_mask, "inflow"] = 0.0
    combined_df.loc[ror_nonzero_mask, "inflow"] *= (
        combined_df.loc[ror_nonzero_mask, "p_nom"]
        / combined_df.loc[ror_nonzero_mask, "ror_capa_pemmdb"]
    )

    return combined_df["inflow"], region_to_country_mapping


def distribute_inflow_to_powerplants(
    inflow: pd.Series,
    powerplants_df: pd.DataFrame,
    region_to_country_mapping: dict[str, str],
) -> pd.DataFrame:
    """
    Distribute regional inflow values to individual powerplant bus regions.

    Distribute inflow totals to model regions based on their p_nom share
            - For each hydro-related technology (ror, hydro, PHS):
            - For each powerplant region: inflow = country_inflow * (p_nom_region / p_nom_total_country)

    Parameters
    ----------
    inflow
        Series with inflow regions and technologies (ror, hydro, PHS) as index.
    powerplants_df
        DataFrame with columns ['bus', 'carrier', 'p_nom'].
                       'bus' should be in format like "AT01 ror", "AT02 hydro", etc.
    region_to_country_mapping
        Mapping of model regions to respective tyndp country codes

    Returns
    -------
    :
        DataFrame with containing distributed inflow values.
    """
    powerplants_df["country"] = powerplants_df["bus"].map(region_to_country_mapping)
    inflow_df = inflow.reset_index()
    powerplants_df["dist_key"] = powerplants_df["p_nom"] / powerplants_df.groupby(
        ["country", "carrier"]
    )["p_nom"].transform("sum")
    combined_df = powerplants_df.merge(
        inflow_df, on=["country", "carrier"], how="outer"
    )
    combined_df["bus"] = combined_df["bus"].fillna(combined_df["country"])
    combined_df = combined_df.fillna(0)
    combined_df["inflow"] *= combined_df["dist_key"]

    return combined_df[["bus", "carrier", "inflow"]]


def apply_hydro_inflow_targets(
    distributed: pd.DataFrame, targets: pd.DataFrame
) -> pd.DataFrame:
    """
    Replace regional inflow totals with calibrated targets.

    For every carrier present in ``targets``, the rows of all Austrian
    regions (buses starting with ``AT`` plus every bus named in ``targets``)
    are set to the target value, or to zero where a region has no target.
    Carriers absent from ``targets`` keep their PEMMDB-based values, as do
    all other countries; with the Austrian calibration enabled the targets
    cover ``ror``, ``hydro`` and ``PHS``.

    Parameters
    ----------
    distributed
        Frame with columns ``bus``, ``carrier`` and ``inflow`` from
        :func:`distribute_inflow_to_powerplants`.
    targets
        Frame with columns ``bus``, ``carrier`` and ``inflow`` (MWh) from
        ``build_hydro_inflow_targets_at``; empty when the calibration is
        disabled.

    Returns
    -------
    :
        The frame with replaced Austrian rows.
    """
    if targets.empty:
        logger.info("No hydro inflow targets given; keeping PEMMDB-based totals.")
        return distributed

    key = ["bus", "carrier"]
    carriers = targets["carrier"].unique()
    at_buses = pd.Index(
        distributed.loc[distributed["bus"].str.startswith("AT"), "bus"].unique()
    )
    buses = at_buses.union(targets["bus"].unique())

    out = distributed.set_index(key)["inflow"]
    replaced = pd.MultiIndex.from_product([buses, carriers], names=key)
    before = out.reindex(replaced).fillna(0.0)
    after = targets.set_index(key)["inflow"].reindex(replaced).fillna(0.0)
    out = pd.concat([out[~out.index.isin(replaced)], after]).sort_index()

    for carrier in carriers:
        logger.info(
            f"Replaced AT {carrier} inflow totals with calibrated targets: "
            f"{before.xs(carrier, level='carrier').sum() / 1e6:.2f} -> "
            f"{after.xs(carrier, level='carrier').sum() / 1e6:.2f} TWh."
        )
    return out.reset_index()


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake(
            "build_inflow_totals_per_region_at",
            # configfiles="config/test/config.at10.yaml",
            horizon="2030",
            run="AT_KN2040",
        )

    configure_logging(snakemake)
    set_scenario_config(snakemake)

    logger.info("Calculating distributed inflow totals totals per region...")

    costs = load_costs(snakemake.input.costs)
    ppl = load_and_aggregate_powerplants(
        snakemake.input.powerplants,
        costs,
        snakemake.params.consider_efficiency_classes,
        snakemake.params.aggregation_strategies,
        snakemake.params.exclude_carriers,
    )
    ppl = ppl[["bus", "carrier", "p_nom"]]
    ppl = ppl[ppl["carrier"].isin(["PHS", "hydro", "ror"])]

    tyndp = snakemake.params.tyndp
    if tyndp["enable"]:
        inflow_df, market_info_df = extract_inflow_totals_tyndp(
            select_tyndp(
                pd.read_parquet(snakemake.input.hydro_inflows), tyndp, "hydro_inflows"
            ),
            select_tyndp(
                pd.read_parquet(snakemake.input.pemmdb_capacities),
                tyndp,
                "pemmdb_capacities",
            ),
        )

        zones = read_tyndp_zones(snakemake.input.tyndp_zones)
        location_mapping = resolve_tyndp_locations(snakemake.params.admin_levels, zones)
        inflow_df, market_info_df = process_inflow_per_region(
            inflow_df, market_info_df, location_mapping
        )

        inflow, region_to_country_mapping = normalize_ror(
            inflow_df, ppl, market_info_df, tyndp_proxies(zones) | INFLOW_PROXIES
        )
        distributed_inflow_df = distribute_inflow_to_powerplants(
            inflow, ppl, region_to_country_mapping
        )
    else:
        # no TYNDP data (mods.tyndp): only the calibrated Austrian rows below;
        # every other region keeps the upstream inflow (patch_inflows)
        logger.info("TYNDP data disabled (mods.tyndp): no PEMMDB inflow totals.")
        distributed_inflow_df = pd.DataFrame(columns=["bus", "carrier", "inflow"])

    if snakemake.params.update_hydro_capacities_AT:
        hydro_inflow_targets = pd.read_csv(snakemake.input.hydro_inflow_targets)
        distributed_inflow_df = apply_hydro_inflow_targets(
            distributed_inflow_df, hydro_inflow_targets
        )

    # Write the primary output (distributed inflow totals)
    distributed_inflow_df.to_csv(snakemake.output.totals, index=False)
    logger.info(f"Saved distributed inflow totals to {snakemake.output.totals}")
