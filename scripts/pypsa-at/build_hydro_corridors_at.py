# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.

"""
Write the hydro rows of the corridor register (F-SC-02, F-HY-03, F-HY-04).

PEMMDB turbine, pump and storage capacities per country and the KLIEN
run-of-river corridor per Austrian region become ``capacity`` rows of the
register format (:mod:`mods.constraints.corridor_register`): ``total`` basis,
horizon scope, upper bound, measured at port 0. Source years are interpolated
to the planning horizons; no year or region is padded with zero, so a country,
carrier or horizon without a source value has no bound.

Rule
----
build_hydro_corridors_at

Input
-----
pemmdb_capacities : parquet
    PEMMDB capacities of the TYNDP extract, from ``retrieve_tyndp_extract_at``;
    empty without TYNDP data.
tyndp_zones : csv
    TYNDP market nodes and their model regions.
powerplants : csv
    Power plants of the run, from ``overwrite_powerplants_at``.
klien_ror_corridor : csv
    Run-of-river corridor per region, from ``build_klien_ror_corridor_at``; empty
    if the Austrian hydro update is off.
costs : csv
    Technology costs, from ``process_cost_data``.

Params
------
countries : list of str
    Countries of the run.
planning_horizons : list of int
    Horizons of the run.
consider_efficiency_classes : bool
    Whether power plants are grouped by efficiency.
aggregation_strategies : dict
    How attributes of aggregated power plants combine.
exclude_carriers : list of str
    Carriers that are not aggregated.
admin_levels : dict
    Administrative levels per country, which select the regions of the run.
update_hydro_capacities_AT : bool
    Whether the Austrian hydro fleet follows the KLIEN and PEMMDB data.
tyndp : dict
    Settings of ``mods.tyndp``.
skip_countries : list of str
    Countries without PEMMDB corridors.
renewable_carriers : list of str
    Renewable carriers of the run.

Output
------
corridors : csv
    Register rows, one column per planning horizon. Read by
    ``build_corridors_at``.

See Also
--------
mods.constraints.corridor_register.corridor_rows
mods.utils.read_tyndp_zones
mods.utils.resolve_tyndp_locations
mods.utils.select_tyndp
mods.utils.tyndp_proxies
"""

import logging

import pandas as pd
from snakemake.script import Snakemake

from mods import (
    HYDRO_CARRIER_MAPPING,
    KEY_COLUMNS,
    corridor_rows,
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

# origin of the rows in the corridor register (F-SC-02-REQ-01)
ORIGIN = "hydro"


def extract_hydro_capacities_tyndp(capacities: pd.DataFrame) -> pd.Series:
    """
    PEMMDB hydropower capacities per TYNDP year, market node and type.

    Parameters
    ----------
    capacities
        PEMMDB capacities of the TYNDP extract, one edition and scenario.

    Returns
    -------
    :
        Values indexed by ``year`` (str), ``region`` (market node) and
        ``carrier`` (PEMMDB hydro type).
    """
    hydro = capacities[capacities["pemmdb_carrier"] == "Hydro"]
    return (
        hydro.assign(year=hydro["year"].astype(str))
        .rename(columns={"market_node": "region", "pemmdb_type": "carrier"})
        .groupby(["year", "region", "carrier"])["value"]
        .sum()
    )


def _map_index(
    df: pd.DataFrame,
    mapping: dict[str, str | tuple[str | None, ...]],
    column: str,
    new_name: str | tuple[str, ...] | None = None,
) -> pd.DataFrame:
    """
    Uses a mapping to map a column in a MultiIndex to one or more new MultiIndex columns.

    If mapping values are tuples, the original level is expanded into multiple
    levels named by `new_name`.

    Parameters
    ----------
    df
        DataFrame with index to map
    mapping
        Mapping dictionary of values for column
    column
        Name of the column to map
    new_name
        New column name(s) to use. Needs to be passed when mapping values are tuples.

    Returns
    -------
    out
        Copy of the DataFrame with modified index.
    """
    idx = df.index.to_frame(index=False)
    loc = idx.columns.get_loc(column)
    mapped = pd.DataFrame(idx.pop(column).map(mapping).tolist())

    names = column if new_name is None else new_name
    names = [names] if isinstance(names, str) else list(names)

    if mapped.shape[1] != len(names):
        raise ValueError("new_name needs to match the number of mapped columns")

    mapped.columns = names

    out = df.copy()
    out.index = pd.MultiIndex.from_frame(
        pd.concat([idx.iloc[:, :loc], mapped, idx.iloc[:, loc:]], axis=1)
    )
    return out


def filter_market_data(snakemake: Snakemake, market_data: pd.DataFrame) -> pd.DataFrame:
    """
    Reduce market data to entries for actually existing powerplants in the model.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object.
    market_data
        The extracted market data

    Returns
    -------
    :
        The filtered DataFrame
    """
    costs = load_costs(snakemake.input.costs)
    country_list = snakemake.params.countries
    ppl = load_and_aggregate_powerplants(
        snakemake.input.powerplants,
        costs,
        snakemake.params.consider_efficiency_classes,
        snakemake.params.aggregation_strategies,
        snakemake.params.exclude_carriers,
    )

    market_data_country = market_data.index.get_level_values("region")
    market_data_carrier = (
        market_data.index.get_level_values("carrier").str.split().str[0]
    )
    market_data_keys = pd.MultiIndex.from_arrays(
        [market_data_country, market_data_carrier],
        names=["region_key", "carrier_key"],
    )

    ppl["country"] = ppl["bus"].str[:2]
    ppl = ppl[
        ppl["country"].isin(country_list)
        & (ppl["country"] != "XK")
        & ppl["carrier"].isin(set(market_data_carrier))
    ]
    ppl_keys = pd.MultiIndex.from_frame(
        ppl.assign(
            region_key=ppl["bus"],
            carrier_key=ppl["carrier"],
        )[["region_key", "carrier_key"]]
    )

    market_keys = list(market_data_keys.unique())
    ppl_keys_unique = list(ppl_keys.unique())

    def is_match(market_key, ppl_key):
        market_region, market_carrier = market_key
        ppl_region, ppl_carrier = ppl_key

        return market_carrier == ppl_carrier and ppl_region.startswith(market_region)

    missing = [
        ppl_key
        for ppl_key in ppl_keys_unique
        if not any(is_match(market_key, ppl_key) for market_key in market_keys)
    ]

    if len(missing):
        # no row is no bound (F-SC-02-REQ-01 criterion 4)
        logger.info(f"No PEMMDB hydro corridor for the plants of {sorted(missing)}.")

    return market_data[
        [
            any(is_match(market_key, ppl_key) for ppl_key in ppl_keys_unique)
            for market_key in market_data_keys
        ]
    ]


def apply_klien_hydro_buildout_at(
    corridors: pd.Series, snakemake: Snakemake
) -> pd.Series:
    """
    Replace the national Austrian ``ror`` upper bound by the regional KLIEN corridor.

    The corridor is built by ``build_klien_ror_corridor_at`` from the KLIEN
    realisable hydropower pathway per catchment, located in the model regions
    through the calibrated fleet. The national ``AT`` ror rows are dropped and
    one row per Austrian region and corridor year is written with the region's
    capacity. Reservoir (``hydro discharger`` / ``hydro store``) and PHS keep
    their PEMMDB rows. Guarded by ``mods.update_hydro_capacities_AT.enable``.

    Parameters
    ----------
    corridors
        Source values indexed by (year, region, carrier, variable, sense).
    snakemake
        The Snakemake workflow object.

    Returns
    -------
    :
        The source values with the AT ror rows replaced by regional rows.

    Raises
    ------
    ValueError
        If the corridor lacks a planning horizon.
    """
    if not snakemake.params.update_hydro_capacities_AT:
        logger.info(
            "Skipping the KLIEN ror buildout for AT. config option "
            "mods.update_hydro_capacities_AT.enable is false."
        )
        return corridors

    corridor = pd.read_csv(snakemake.input.klien_ror_corridor)
    years = {int(year) for year in corridor["year"]}
    if missing := sorted(
        int(y) for y in snakemake.params.planning_horizons if int(y) not in years
    ):
        raise ValueError(
            f"The KLIEN ror corridor has no entry for {missing}. "
            "Check the build_klien_ror_corridor_at rule."
        )
    regions = corridors.index.get_level_values("region")
    carriers = corridors.index.get_level_values("carrier")
    corridors = corridors[~((regions == "AT") & (carriers == "ror"))]
    regional = pd.Series(
        corridor["value"].to_numpy(),
        index=pd.MultiIndex.from_arrays(
            [
                corridor["year"].astype(str).to_numpy(),
                corridor["region"].to_numpy(),
                ["ror"] * len(corridor),
                ["Generator-p_nom"] * len(corridor),
                ["max"] * len(corridor),
            ],
            names=corridors.index.names,
        ),
        name=corridors.name,
    )
    logger.info(f"KLIEN ror corridor for AT: {corridor['region'].nunique()} regions.")
    return pd.concat([corridors, regional]).sort_index()


def to_register(
    corridors: pd.Series, horizons: list[int], proxies: dict[str, str]
) -> pd.DataFrame:
    """
    Turn hydro source values into register rows.

    Parameters
    ----------
    corridors
        Source values indexed by (year, region, carrier, variable, sense), with
        ``variable`` as ``<component>-<attribute>``.
    horizons
        The planning horizons of the run.
    proxies
        Countries sharing a market node with another one, from the zone
        table (``{"XK": "RS"}``).

    Returns
    -------
    :
        Register rows: ``capacity``, ``total``, horizon scope, measured at port
        0 (empty ``bus_carrier``). Kosovo shares the Serbian row.
    """
    long = corridors.rename("value").reset_index()
    long["component"] = long["variable"].str.split("-").str[0]
    proxied = {source: proxy for proxy, source in proxies.items()}
    long["location"] = long["region"].map(
        lambda region: f"{region}+{proxied[region]}" if region in proxied else region
    )
    return corridor_rows(
        long[["location", "component", "carrier", "sense", "year", "value"]],
        horizons,
        defaults={
            "bus_carrier": "",
            "accessor": "capacity",
            "basis": "total",
            "scope": "horizon",
            "origin": ORIGIN,
        },
    )


def drop_skip_countries(market_info: pd.Series, skip_countries: list[str]) -> pd.Series:
    """
    Drop the PEMMDB rows of Austria and Germany (F-HY-03-REQ-01).

    Austria follows KLIEN and the project register, Germany the PyPSA-DE layer;
    the Austrian run-of-river rows of the KLIEN corridor are added afterwards.

    Parameters
    ----------
    market_info
        PEMMDB capacities indexed by ``year, region, carrier, variable, sense``.
    skip_countries
        Country codes without PEMMDB rows.

    Returns
    -------
    :
        The rows of the other countries.
    """
    region = market_info.index.get_level_values("region")
    return market_info[~region.str.startswith(tuple(skip_countries))]


def main(snakemake: Snakemake) -> pd.DataFrame:
    """
    Build the hydro rows of the corridor register.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object.

    Returns
    -------
    :
        The register rows; none when the run models no hydro.
    """
    horizons = [int(year) for year in snakemake.params.planning_horizons]
    if "hydro" not in snakemake.params.renewable_carriers:
        # a reduced run (e.g. the CI test configuration) models no hydro: no
        # row may name a carrier the network lacks (F-SC-02-REQ-02 crit. 5)
        logger.info("No hydro in electricity.renewable_carriers: no hydro rows.")
        return pd.DataFrame(columns=[*KEY_COLUMNS, *map(str, horizons)])
    zones = read_tyndp_zones(snakemake.input.tyndp_zones)
    if not snakemake.params.tyndp["enable"]:
        # no TYNDP data (mods.tyndp): only the KLIEN rows of Austria remain
        logger.info("TYNDP data disabled (mods.tyndp): no PEMMDB hydro rows.")
        empty = pd.Series(
            [],
            index=pd.MultiIndex.from_arrays(
                [[]] * 5, names=["year", "region", "carrier", "variable", "sense"]
            ),
            name="value",
            dtype=float,
        )
        rows = apply_klien_hydro_buildout_at(empty, snakemake)
        if rows.empty:
            return pd.DataFrame(columns=[*KEY_COLUMNS, *map(str, horizons)])
        return to_register(rows, horizons, tyndp_proxies(zones))
    market_info = extract_hydro_capacities_tyndp(
        select_tyndp(
            pd.read_parquet(snakemake.input.pemmdb_capacities),
            snakemake.params.tyndp,
            "pemmdb_capacities",
        )
    )

    location_mapping = resolve_tyndp_locations(snakemake.params.admin_levels, zones)
    market_info = _map_index(market_info, location_mapping, "region")
    market_info = _map_index(
        market_info, HYDRO_CARRIER_MAPPING, "carrier", ("carrier", "variable", "sense")
    )
    market_info = market_info[market_info.index.isin(market_info.index.dropna())]
    market_info = market_info.groupby(level=market_info.index.names).sum().abs()
    market_info = drop_skip_countries(market_info, snakemake.params.skip_countries)
    market_info = filter_market_data(snakemake, market_info)
    market_info = market_info.sort_index()
    market_info = apply_klien_hydro_buildout_at(market_info, snakemake)
    return to_register(market_info, horizons, tyndp_proxies(zones))


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake(
            "build_hydro_corridors_at",
            run="AT_KN2040",
            # configfiles="config/test/config.at10.yaml",
        )

    configure_logging(snakemake)
    set_scenario_config(snakemake)

    rows = main(snakemake)
    rows.to_csv(snakemake.output.corridors, index=False)
    logger.info(
        f"Saved {len(rows)} hydro corridor rows to {snakemake.output.corridors}"
    )
