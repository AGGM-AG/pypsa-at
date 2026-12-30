# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Write the PEMMDB rows of the corridor register (F-SC-02, F-OT-01).

The TYNDP PEMMDB capacity bands (``tyndp_trajectories.csv``) of every modelled
country outside ``mods.PEMMDB_corridors.skip_countries`` become ``capacity``
rows of the register format (:mod:`mods.constraints.corridor_register`):
``total`` basis, horizon scope, one row per bound. A band counts every vintage,
the existing fleet included; the constraint code adds no brownfield arithmetic.

The bands are measured at the port PEMMDB reports:

=========================  ==========  ===================  ===================
PEMMDB carrier             Component   Register carrier     Port (bus carrier)
=========================  ==========  ===================  ===================
onwind                     Generator   onwind               bus
solar rooftop              Generator   solar rooftop        bus
solar(-hsat)               Generator   solar+solar-hsat     bus
H2 Electrolysis            Link        H2 Electrolysis      electric input
battery discharger         Link        battery discharger   output (AC)
home battery discharger    Link        home b. discharger   output (low voltage)
nuclear                    Link        nuclear              output (AC)
=========================  ==========  ===================  ===================

Kept from the former attribute writes until F-OT-01 replaces them: a band that
is zero in every year is no source value and gives no row; utility solar of a
country without a band takes the band of a neighbour (``SOLAR_PROXIES``);
Northern Ireland (``GB1``) gets no electrolysis. Kosovo shares the Serbian row.

Rule
----
build_pemmdb_corridors_at

Input
-----
tyndp_trajectories : csv
    PEMMDB capacity bands, from ``build_tyndp_trajectories_at``.
tyndp_zones : csv
    TYNDP market nodes and their model regions.

Params
------
countries : list of str
    Countries of the run.
planning_horizons : list of int
    Horizons of the run.
skip_countries : list of str
    Countries without PEMMDB corridors.
admin_levels : dict
    Administrative levels per country, which select the regions of the run.

Output
------
corridors : csv
    Register rows, one column per planning horizon. Read by
    ``build_corridors_at``.

See Also
--------
mods.constraints.corridor_register.corridor_rows
mods.network.pemmdb.aggregate_by_cluster_and_country
mods.utils.read_tyndp_zones
mods.utils.resolve_tyndp_locations
mods.utils.tyndp_proxies
"""

import logging

import pandas as pd
from snakemake.script import Snakemake

from mods import (
    KEY_COLUMNS,
    aggregate_by_cluster_and_country,
    corridor_rows,
    read_tyndp_zones,
    resolve_tyndp_locations,
    tyndp_proxies,
)
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)

# origin of the rows in the corridor register (F-SC-02-REQ-01)
ORIGIN = "pemmdb"

# PEMMDB carrier -> (component, register carrier, bus_carrier of the measured port)
TECHNOLOGIES = {
    "onwind": ("Generator", "onwind", ""),
    "solar rooftop": ("Generator", "solar rooftop", ""),
    "solar(-hsat)": ("Generator", "solar+solar-hsat", ""),
    "H2 Electrolysis": ("Link", "H2 Electrolysis", ""),
    "battery discharger": ("Link", "battery discharger", "AC"),
    "home battery discharger": ("Link", "home battery discharger", "low voltage"),
    "nuclear": ("Link", "nuclear", "AC"),
}
# utility solar of a country without a band takes the band of a neighbour
SOLAR_PROXIES = {"BE": "NL", "CH": "AT", "NO": "SE", "SI": "SK"}
# locations without a source value (GB1) or with zero in every year (FR1, Corsica)
# for a carrier: bound to zero
ZERO_BANDS = {
    ("GB1", "H2 Electrolysis"),
    ("FR1", "H2 Electrolysis"),
    ("FR1", "battery discharger"),
    ("FR1", "home battery discharger"),
    ("FR1", "solar rooftop"),
}


def bands_per_location(bands: pd.DataFrame, location_mapping: dict) -> pd.DataFrame:
    """
    Sum the bands of the TYNDP nodes per model location, carrier and year.

    Parameters
    ----------
    bands
        ``tyndp_trajectories.csv``.
    location_mapping
        The TYNDP location mapping of the clustering.

    Returns
    -------
    :
        Columns ``location``, ``pypsa_eur_carrier``, ``year``, ``p_nom_min``,
        ``p_nom_max``.
    """
    parts = []
    for year, group in bands.groupby("pyear"):
        bands = aggregate_by_cluster_and_country(group, location_mapping)
        parts.append(bands.reset_index().assign(year=int(year)))
    return pd.concat(parts, ignore_index=True)


def apply_proxies(bands: pd.DataFrame, locations: list[str]) -> pd.DataFrame:
    """
    Add the utility-solar band of a neighbour where a country has none.

    Parameters
    ----------
    bands
        Output of :func:`bands_per_location`.
    locations
        The model locations that receive rows.

    Returns
    -------
    :
        The bands with the proxied utility-solar rows replaced.
    """
    replaced = []
    for location, source in SOLAR_PROXIES.items():
        if location not in locations:
            continue
        solar = bands["pypsa_eur_carrier"] == "solar(-hsat)"
        own = bands[solar & (bands["location"] == location)]
        if not own.empty and (own[["p_nom_min", "p_nom_max"]] != 0).any().any():
            continue
        donor = bands[solar & (bands["location"] == source)]
        if donor.empty:
            raise ValueError(f"No utility-solar band of {source} to proxy {location}.")
        replaced.append(donor.assign(location=location))
        bands = bands[~(solar & (bands["location"] == location))]
    return pd.concat([bands, *replaced], ignore_index=True)


def to_register(
    bands: pd.DataFrame,
    locations: list[str],
    horizons: list[int],
    proxies: dict[str, str],
) -> pd.DataFrame:
    """
    Turn the bands of the model locations into register rows.

    Parameters
    ----------
    bands
        Bands per location, carrier and year.
    locations
        The model locations that receive rows (outside the skipped countries).
    horizons
        The planning horizons of the run.
    proxies
        Countries sharing a market node with another one, from the zone
        table (``{"XK": "RS"}``); their location is the joint row.

    Returns
    -------
    :
        Register rows; lower bounds of zero are left out.
    """
    bands = bands[bands["location"].isin(locations)]
    bands = bands[bands["pypsa_eur_carrier"].isin(TECHNOLOGIES)]
    for location, carrier in ZERO_BANDS:
        if location in locations:
            mask = (bands["location"] == location) & (
                bands["pypsa_eur_carrier"] == carrier
            )
            bands.loc[mask, ["p_nom_min", "p_nom_max"]] = 0.0
            years = sorted(bands["year"].unique())
            missing = [y for y in years if not ((bands[mask]["year"] == y).any())]
            extra = pd.DataFrame(
                {
                    "location": location,
                    "pypsa_eur_carrier": carrier,
                    "year": missing,
                    "p_nom_min": 0.0,
                    "p_nom_max": 0.0,
                }
            )
            bands = pd.concat([bands, extra], ignore_index=True)
    key = ["location", "pypsa_eur_carrier"]
    nonzero = bands.groupby(key)[["p_nom_min", "p_nom_max"]].transform(
        lambda col: (col != 0).any()
    )
    explicit = bands.set_index(key).index.isin(list(ZERO_BANDS))
    bands = bands[nonzero.any(axis=1).to_numpy() | explicit]

    proxied = {source: proxy for proxy, source in proxies.items()}
    records = []
    for row in bands.itertuples(index=False):
        component, carrier, bus_carrier = TECHNOLOGIES[row.pypsa_eur_carrier]
        location = row.location
        if location in proxied:
            location = f"{location}+{proxied[location]}"
        common = {
            "location": location,
            "component": component,
            "carrier": carrier,
            "bus_carrier": bus_carrier,
            "year": row.year,
        }
        records.append(common | {"sense": "max", "value": row.p_nom_max})
        records.append(common | {"sense": "min", "value": row.p_nom_min})
    long = pd.DataFrame(
        records,
        columns=[
            "location",
            "component",
            "carrier",
            "bus_carrier",
            "year",
            "sense",
            "value",
        ],
    )
    # a lower bound of zero in every year bounds nothing
    lower = long["sense"] == "min"
    empty_lower = (
        long[lower]
        .groupby(["location", "carrier"])["value"]
        .transform(lambda col: (col == 0).all())
    )
    long = long.drop(index=empty_lower[empty_lower].index)
    rows = corridor_rows(
        long,
        horizons,
        defaults={
            "accessor": "capacity",
            "basis": "total",
            "scope": "horizon",
            "origin": ORIGIN,
        },
    )
    return rows.sort_values(KEY_COLUMNS, ignore_index=True)


def main(snakemake: Snakemake) -> pd.DataFrame:
    """
    Build the PEMMDB rows of the corridor register.

    Parameters
    ----------
    snakemake
        The Snakemake workflow object.

    Returns
    -------
    :
        The register rows.
    """
    horizons = [int(year) for year in snakemake.params.planning_horizons]
    skip = tuple(snakemake.params.skip_countries)
    countries = [c for c in snakemake.params.countries if not c.startswith(skip)]
    zones = read_tyndp_zones(snakemake.input.tyndp_zones)
    proxies = tyndp_proxies(zones)
    location_mapping = resolve_tyndp_locations(snakemake.params.admin_levels, zones)
    bands = pd.read_csv(snakemake.input.tyndp_trajectories)
    bands = bands_per_location(bands, location_mapping)
    # the model locations of the countries the run models; Kosovo is covered
    # by the joint Serbian row
    locations = sorted(
        location
        for location in bands["location"].unique()
        if location[:2] in countries and location not in proxies
    )
    locations += [c for c in SOLAR_PROXIES if c in countries and c not in locations]
    bands = apply_proxies(bands, locations)
    rows = to_register(bands, locations, horizons, proxies)
    logger.info(f"PEMMDB corridor rows: {len(rows)} for {len(locations)} locations.")
    return rows


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_pemmdb_corridors_at", run="AT_KN2040")

    configure_logging(snakemake)
    set_scenario_config(snakemake)
    main(snakemake).to_csv(snakemake.output.corridors, index=False)
