# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Shared utilities used by both `mods.constraints` and `mods.network` subpackages."""

import logging
import re
import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any, Literal
from urllib.parse import urlsplit, urlunsplit

import pandas as pd
import pypsa
from pypsa import Network
from snakemake.script import Snakemake

logger = logging.getLogger(__name__)

# root of the pypsa-at working tree that holds this code
REPO_ROOT = Path(__file__).resolve().parents[1]

__all__ = [
    "attach_tyndp_to_network_meta",
    "get_relevant_links_and_lines",
    "get_tyndp_location",
    "read_tyndp_zones",
    "resolve_tyndp_locations",
    "select_tyndp",
    "tyndp_proxies",
]

# scenario of the TYNDP extract tables that do not depend on the TYNDP scenario
TYNDP_NO_SCENARIO = "none"
# extract tables whose rows depend on the TYNDP scenario
TYNDP_SCENARIO_TABLES = {"pemmdb_capacities"}


def get_tyndp_location(n: pypsa.Network, zones: pd.DataFrame) -> dict[str, str]:
    """
    Map the spatial buses of a network to the TYNDP zones of the zone table.

    A bus belongs to the zone of its own name if that zone is a split node of
    the zone table (``IT1``, ``DK0``, ...), otherwise to the zone of its
    country. Austria and Germany, resolved at NUTS level, collapse to ``AT``
    and ``DE``; a country that shares a market node with another one (Kosovo
    in the Serbian node) maps to the zone of that node.

    Parameters
    ----------
    n
        The network whose buses are mapped.
    zones
        The zone table, as read by :func:`read_tyndp_zones`.

    Returns
    -------
    :
        Mapping of bus name to TYNDP zone, e.g. ``"AT31"`` -> ``"AT"``,
        ``"XK"`` -> ``"RS"``.
    """
    buses = n.buses[n.buses.index == n.buses.location].drop(index="EU", errors="ignore")
    elec = zones.query("carrier == 'electricity' and country != ''")
    split_zones = set(elec.loc[elec["zone"] != elec["country"], "zone"])
    country_zone = {c: c for c in elec["country"]} | tyndp_proxies(zones)
    country = buses["country"].where(buses["country"] != "", buses.index.str[:2])
    location = pd.Series(
        [
            bus if bus in split_zones else country_zone.get(c, c)
            for bus, c in zip(buses.index, country)
        ],
        index=buses.index,
    )
    return location.to_dict()


def get_relevant_links_and_lines(
    n: pypsa.Network, zones: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Select the active Links and Lines that cross a TYNDP border.

    Parameters
    ----------
    n
        PyPSA network containing the grid topology.
    zones
        TYNDP zone table that maps the model locations to TYNDP locations.

    Returns
    -------
    relevant_links : pd.DataFrame
        Active DC Links that cross a TYNDP border, with two extra columns
        ``bus0_tyndp`` and ``bus1_tyndp`` holding the TYNDP location codes.
    relevant_lines : pd.DataFrame
        Active AC Lines that cross a TYNDP border, with two extra columns
        ``bus0_tyndp`` and ``bus1_tyndp`` holding the TYNDP location codes.

    Raises
    ------
    ValueError
        If any model border corridor (derived from active AC Lines and DC Links)
        is absent from ``tyndp_transmission``. This ensures every cross-border
        flow in the model has a corresponding NTC capacity entry.

    Notes
    -----
    * Bus-to-location mapping is performed by :func:`get_tyndp_location`.
    * Only connections where the two endpoints belong to *different* TYNDP
      locations are treated as cross-border.
    * Border direction is normalised (alphabetically smaller node first) before
      deduplication and comparison, matching the normalisation applied when
      building the TYNDP CSV.
    * The check is asymmetric: model borders missing from TYNDP raise an error
      (strict), whereas TYNDP borders missing from the model emit only a warning
      (lenient) — corridors defined in TYNDP but absent from the network are
      accepted because not all interconnectors may be modelled.
    """
    tyndp_location_dict = get_tyndp_location(n, zones)

    relevant_lines = n.lines[(n.lines.carrier == "AC") & n.lines.active].copy()
    relevant_lines["bus0_tyndp"] = relevant_lines["bus0"].map(tyndp_location_dict)
    relevant_lines["bus1_tyndp"] = relevant_lines["bus1"].map(tyndp_location_dict)
    relevant_lines = relevant_lines[
        relevant_lines["bus0_tyndp"] != relevant_lines["bus1_tyndp"]
    ]

    relevant_links = n.links[(n.links.carrier == "DC") & (n.links.active)].copy()
    relevant_links["bus0_tyndp"] = relevant_links["bus0"].map(tyndp_location_dict)
    relevant_links["bus1_tyndp"] = relevant_links["bus1"].map(tyndp_location_dict)
    relevant_links = relevant_links[
        relevant_links["bus0_tyndp"] != relevant_links["bus1_tyndp"]
    ]

    return relevant_links, relevant_lines


def sanity_check_links_and_lines(relevant_links, relevant_lines, tyndp_transmission):
    """
    Validate that all model cross-border corridors are covered by the TYNDP data.

    Maps every active AC Line and DC Link in the network to its TYNDP location
    code, identifies cross-border connections, and checks that the set of model
    corridors is a subset of the corridors defined in the TYNDP CSV.

    Parameters
    ----------
    relevant_links
        Links that cross a TYNDP border, with ``bus0_tyndp`` and ``bus1_tyndp``.
    relevant_lines
        Lines that cross a TYNDP border, with ``bus0_tyndp`` and ``bus1_tyndp``.
    tyndp_transmission
        TYNDP transmission capacities per border.

    Returns
    -------
    :
    """
    border_links = relevant_links[["bus0_tyndp", "bus1_tyndp"]].drop_duplicates()
    border_lines = relevant_lines[["bus0_tyndp", "bus1_tyndp"]].drop_duplicates()
    borders = pd.concat([border_links, border_lines])
    # .values strips the column index so pandas does not attempt to align
    # bus1_tyndp → bus0_tyndp and bus0_tyndp → bus1_tyndp by label, which
    # would produce NaN instead of swapping.
    borders.loc[
        borders.bus0_tyndp > borders.bus1_tyndp, ["bus0_tyndp", "bus1_tyndp"]
    ] = borders.loc[
        borders.bus0_tyndp > borders.bus1_tyndp, ["bus1_tyndp", "bus0_tyndp"]
    ].values
    borders = borders.drop_duplicates().sort_values(["bus0_tyndp", "bus1_tyndp"])

    border_tup = list(borders.itertuples(index=False, name=None))
    df_tup = list(
        tyndp_transmission[["from_node", "to_node"]].itertuples(index=False, name=None)
    )

    df_tup_set = set(df_tup)
    border_tup_set = set(border_tup)
    borders_not_in_tyndp = [bt for bt in border_tup if bt not in df_tup_set]
    tyndp_not_in_borders = [dt for dt in df_tup if dt not in border_tup_set]

    if len(borders_not_in_tyndp) > 0:
        raise ValueError(
            f"The following borders are not part of tyndp: {borders_not_in_tyndp}"
        )

    if len(tyndp_not_in_borders) > 0:
        logger.warning(
            f"The following borders are not part of the model: {tyndp_not_in_borders}"
        )


def attach_resource_to_network_meta(
    n, dct: dict[str, Any], errors: Literal["raise", "warn", "ignore"] = "raise"
) -> None:
    """
    Adds the given dictionary to the network resource metadata for postprocessing.

    Parameters
    ----------
    n
        The network to modify metadata for
    dct
        The dictionary to add to the network metadata
    errors
        Whether key conflict errors should be raised, warned or ignores

    Returns
    -------
    :
        Network is modified inplace
    """
    if not hasattr(n, "meta"):
        raise AttributeError("Network is missing meta attribute!")

    if "resources" not in n.meta:
        n.meta["resources"] = {}

    existing_keys = set(n.meta["resources"].keys())
    new_keys = set(dct.keys())
    key_overlap = existing_keys.intersection(new_keys)
    if len(key_overlap) > 0:
        match errors:
            case "raise":
                raise AttributeError(
                    f"Trying to overwrite existing resource keys in n.meta: {key_overlap}."
                )
            case "warn":
                logger.warning(
                    f"Overwriting existing resource keys in n.meta: {key_overlap}."
                )

    n.meta["resources"] |= dct
    logger.info(f"Attached {dct.keys()} to network meta.")


def network_config(n: Network) -> dict:
    """
    Return the workflow configuration stored with a network.

    PyPSA-Eur >= v2026.11 stores the configuration (with the wildcards) under
    ``n.meta["snakemake_config"]``; older networks store it in ``n.meta``
    itself. ``n.meta["resources"]`` stays at the top level in both cases.

    Parameters
    ----------
    n
        A composed or solved network.

    Returns
    -------
    :
        The configuration dictionary.
    """
    return n.meta.get("snakemake_config", n.meta)


def attach_resources_to_network_meta(n: Network, snakemake: Snakemake) -> None:
    """
    Attach the AT input tables that reports read to the network metadata.

    The tables go under ``n.meta["resources"]``. Reports (statistics store,
    evaluations, IAMC export) read them from an archived network without the
    source code; tables that only tests read stay out (F-SC-08-REQ-01).

    Parameters
    ----------
    n
        The pypsa network
    snakemake
        The Snakemake workflow object; ``params.report_tables`` maps table
        names to their input files.

    Returns
    -------
    :
        Modifies network inplace.

    Raises
    ------
    ValueError
        If a table has no reader.
    """
    for name, file in snakemake.params.report_tables.items():
        if name not in REPORT_TABLE_READERS:
            raise ValueError(f"No reader for the report table '{name}' ({file}).")
        table = REPORT_TABLE_READERS[name](Path(file), snakemake)
        attach_resource_to_network_meta(n, {name: table})
    n.name = f"PyPSA-AT Network {snakemake.wildcards.horizon}"


def _read_energy_totals(path: Path, snakemake: Snakemake) -> dict:
    """
    Read the energy totals of the energy-totals year as a tight dictionary.

    Parameters
    ----------
    path
        The ``energy_totals.csv`` resource.
    snakemake
        The Snakemake object of the solve; ``params.energy_totals_year``
        selects the year.

    Returns
    -------
    :
        The table in ``orient="tight"`` form, as ``evals`` reads it.
    """
    return (
        pd.read_csv(path, index_col=[0, 1])
        .xs(snakemake.params["energy_totals_year"], level="year")
        .to_dict(orient="tight")
    )


def _read_grid_projects(path: Path, snakemake: Snakemake) -> dict:
    """
    Read the grid projects of the project register (F-SC-06-REQ-02).

    Parameters
    ----------
    path
        The ``projects.csv`` register.
    snakemake
        The Snakemake object of the solve (unused).

    Returns
    -------
    :
        The grid rows in ``orient="tight"`` form; with
        ``n.meta["grid_project_state"]`` they name the project behind every
        merged corridor asset.
    """
    register = pd.read_csv(path)
    if register.empty:
        return register.to_dict(orient="tight")
    grid = register[register["class"] == "grid"].reset_index(drop=True)
    return grid.astype(object).where(grid.notna(), None).to_dict(orient="tight")


# readers of the tables in REPORT_TABLES of rules/pypsa-at/solve.smk
REPORT_TABLE_READERS: dict[str, Callable[[Path, Snakemake], dict]] = {
    "energy_totals": _read_energy_totals,
    "grid_projects": _read_grid_projects,
}


def _git(*args: str, cwd: Path) -> str:
    """
    Run a git command and return its stripped standard output.

    Parameters
    ----------
    *args
        Arguments of the git command, e.g. ``"rev-parse", "HEAD"``.
    cwd
        The directory git runs in.

    Returns
    -------
    :
        The output of the command.

    Raises
    ------
    subprocess.CalledProcessError
        If git exits with an error.
    """
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout.strip()


def _strip_credentials(url: str) -> str:
    """
    Remove user information, query and fragment from a remote URL.

    A URL with a scheme (``https://``, ``ssh://``, ...) keeps only scheme,
    host and path, so no token or password reaches ``n.meta`` or the logs.
    The scp-like form ``user@host:path`` has no field for a secret and stays.

    Parameters
    ----------
    url
        The remote URL as git reports it.

    Returns
    -------
    :
        The URL without credentials.
    """
    parts = urlsplit(url)
    if not parts.scheme:
        return url
    host = parts.netloc.rsplit("@", 1)[-1]
    return urlunsplit((parts.scheme, host, parts.path, "", ""))


def code_provenance(repo: Path = REPO_ROOT) -> dict[str, Any]:
    """
    Return the commit, repository URL and dirty flag of a pypsa-at checkout.

    The repository URL is the ``origin`` remote, so a fork reports its own
    URL; credentials are removed. The tree is dirty when a
    tracked file has uncommitted changes; untracked files do not count.

    Parameters
    ----------
    repo
        Root of the git working tree.

    Returns
    -------
    :
        ``{"commit": str, "repository": str, "dirty": bool}``

    Raises
    ------
    subprocess.CalledProcessError
        If ``repo`` is no git working tree or has no ``origin`` remote.
    """
    # one status call gives commit and dirty flag of the same checkout state
    status = _git(
        "status", "--porcelain=v2", "--branch", "--untracked-files=no", cwd=repo
    ).splitlines()
    commit = next(
        line.removeprefix("# branch.oid ")
        for line in status
        if line.startswith("# branch.oid ")
    )
    return {
        "commit": commit,
        "repository": _strip_credentials(_git("remote", "get-url", "origin", cwd=repo)),
        "dirty": any(not line.startswith("#") for line in status),
    }


def attach_provenance_to_network_meta(n: Network, repo: Path = REPO_ROOT) -> None:
    """
    Write the code provenance of the run into ``n.meta["provenance"]``.

    Called before the solve, so a failure stops the run before a network is
    written (F-SC-08-REQ-01).

    Parameters
    ----------
    n
        The pypsa network
    repo
        Root of the git working tree of the code that runs.

    Returns
    -------
    :
        Modifies network inplace.
    """
    n.meta["provenance"] = code_provenance(repo)
    logger.info(f"Attached code provenance {n.meta['provenance']} to network meta.")


TYNDP_ZONE_COLUMNS = ["market_node", "carrier", "country", "zone", "scope", "note"]


def read_tyndp_zones(path: str | Path) -> pd.DataFrame:
    """
    Read the TYNDP zone table (F-OT-02-REQ-01).

    The table maps every market node of the pinned TYNDP edition to the model
    countries it covers (one row per node and country), the zone the node
    lands on (the country, or a split node such as ``IT1`` or ``DK0``) and its
    scope: ``full`` or ``border-only`` (Austria and Germany, whose TYNDP values
    are used only for data that crosses their borders, F-OT-02-REQ-05). An
    empty country marks a node that PyPSA-AT does not model.

    Parameters
    ----------
    path
        Path to ``data/pypsa-at/tyndp_zones.csv``.

    Returns
    -------
    :
        The zone table with the columns of ``TYNDP_ZONE_COLUMNS``.
    """
    zones = pd.read_csv(path, dtype=str, keep_default_na=False)
    if list(zones.columns) != TYNDP_ZONE_COLUMNS:
        raise ValueError(f"{path}: columns must be {TYNDP_ZONE_COLUMNS}")
    if zones.duplicated(["market_node", "carrier", "country"]).any():
        raise ValueError(f"{path}: duplicate market_node/carrier/country rows")
    return zones


def select_tyndp(table: pd.DataFrame, tyndp: dict, name: str) -> pd.DataFrame:
    """
    Rows of the run's TYNDP edition and scenario of a TYNDP extract table.

    A table whose data do not depend on the TYNDP scenario (NTC, hydro inflows,
    H2 imports) holds the scenario ``none``; its rows apply to every scenario.

    Parameters
    ----------
    table
        A table of the TYNDP extract, with ``edition`` and ``scenario`` columns.
    tyndp
        The ``mods.tyndp`` configuration block with ``edition`` and ``scenario``.
    name
        The table name, for the error message.

    Returns
    -------
    :
        The matching rows, without the ``edition`` and ``scenario`` columns.

    Raises
    ------
    ValueError
        If the table holds no row of the configured edition and scenario, so a
        scenario override never falls back silently (F-OT-02-REQ-02).
    """
    edition, scenario = str(tyndp["edition"]), str(tyndp["scenario"])
    rows = table[
        (table["edition"].astype(str) == edition)
        & table["scenario"].isin([scenario, TYNDP_NO_SCENARIO])
    ]
    if rows.empty:
        available = sorted(set(zip(table["edition"], table["scenario"])))
        raise ValueError(
            f"TYNDP extract table {name} has no rows for edition {edition}, "
            f"scenario {scenario}; it holds {available}."
        )
    return rows.drop(columns=["edition", "scenario"])


def tyndp_tables_read(mods: dict, sector: dict) -> list[str]:
    """
    The TYNDP extract tables the run reads, from its toggles.

    Parameters
    ----------
    mods
        The ``mods`` configuration.
    sector
        The ``sector`` configuration (H2 import switches).

    Returns
    -------
    :
        Table names; empty when ``mods.tyndp.enable`` is false.
    """
    if not mods["tyndp"]["enable"]:
        return []
    # hydro inflows and hydro corridors read PEMMDB in every run with TYNDP data
    tables = ["pemmdb_capacities", "hydro_inflows"]
    if (
        mods["tyndp_lower_bounds"]["enable"]
        or mods["tyndp_cross_border_flow_limits"]["enable"]
    ):
        tables.append("ntc")
    if mods["tyndp_h2_imports"]["enable"] and sector["h2_topology_tyndp"]:
        tables += ["h2_imports"]
    return tables


def attach_tyndp_to_network_meta(n: Network, mods: dict, sector: dict) -> None:
    """
    Record the TYNDP edition and, per extract table read, its scenario.

    Writes ``n.meta["tyndp"]`` (F-OT-02-REQ-02 criterion 2): ``enable``,
    ``edition`` and ``datasets``, a mapping of each table the run reads to the
    TYNDP scenario of its rows, ``none`` for scenario-independent tables.

    Parameters
    ----------
    n
        The network, modified in place.
    mods
        The ``mods`` configuration.
    sector
        The ``sector`` configuration.
    """
    tyndp = mods["tyndp"]
    datasets = {
        table: str(tyndp["scenario"])
        if table in TYNDP_SCENARIO_TABLES
        else TYNDP_NO_SCENARIO
        for table in tyndp_tables_read(mods, sector)
    }
    n.meta["tyndp"] = {
        "enable": bool(tyndp["enable"]),
        "edition": str(tyndp["edition"]),
        "datasets": datasets,
    }
    logger.info(f"Attached TYNDP data {n.meta['tyndp']} to network meta.")


def tyndp_proxies(zones: pd.DataFrame) -> dict[str, str]:
    """
    Countries that share a market node with another country.

    Returns
    -------
    :
        Mapping of the sharing country to the first country of the node,
        e.g. ``{"XK": "RS"}``.
    """
    rows = zones.query("country != ''")
    first = rows.groupby(["market_node", "carrier"])["country"].transform("first")
    shared = rows[rows["country"] != first]
    return dict(zip(shared["country"], first[shared.index]))


def resolve_tyndp_locations(
    admin_levels: dict,
    custom_clustering: str | bool,
    zones: pd.DataFrame,
    carrier: str = "electricity",
    countries: list[str] | None = None,
) -> dict[str, str | None]:
    """
    Resolve the market nodes of the zone table to the locations of the run.

    A split node (``IT0``/``IT1``/``IT2``, ``DK0``/``DK1``, ...) only exists
    if the custom clustering is active and the country is clustered at
    administrative level 1; for any other level the node collapses to the
    plain country code, so locations missing from the network never enter
    the workflow. A node of the first country of a shared market node maps to
    that country (``RS00`` -> ``RS``). A node outside the countries of the
    run maps to ``None`` and is logged.

    Parameters
    ----------
    admin_levels
        Per-country administrative clustering levels from
        ``config.clustering.administrative``.
    custom_clustering
        The custom clustering name from ``config.mods.modify_nuts3_shapes``
        or a falsy value if the custom clustering is disabled.
    zones
        The zone table, as read by :func:`read_tyndp_zones`.
    carrier
        ``electricity`` or ``hydrogen``.
    countries
        Countries of the run; ``None`` keeps every modelled country.

    Returns
    -------
    :
        Mapping of market node to location, ``None`` for nodes outside the run.
    """
    rows = zones[zones["carrier"] == carrier].drop_duplicates(
        ["market_node", "carrier"], keep="first"
    )
    mapping: dict[str, str | None] = {}
    ignored = []
    for node, country, zone in rows[["market_node", "country", "zone"]].itertuples(
        index=False
    ):
        if not country or (countries is not None and country not in countries):
            mapping[node] = None
            ignored.append(node)
        elif zone != country and custom_clustering and admin_levels.get(country) != 1:
            mapping[node] = country
        else:
            mapping[node] = zone
    if ignored:
        logger.info(f"TYNDP market nodes outside the run, ignored: {sorted(ignored)}")
    return mapping


ELECTRICITY_CARRIERS = ["AC", "low voltage"]


def inflow_turbine_weights(n: pypsa.Network, generators: pd.Index) -> pd.Series:
    """
    Weight generators on store buses by the efficiency of their turbine link.

    The hydro inflow generators (``hydro inflow``, ``PHS inflow``) feed a
    store bus, and their energy reaches the grid only through the discharger
    link of that store, whose efficiency is below one. A production target
    stated in delivered electricity (E-Control counts generation at the
    terminals) therefore weights such a generator by that efficiency.
    Generators on an electricity bus (``ror``, wind, solar) get weight one.
    Where several turbine vintages leave the same store bus, their
    efficiencies are averaged without capacity weighting; the vintages of one
    store share the cost data, so the approximation is exact in practice.

    Parameters
    ----------
    n
        Network with buses, links and generators.
    generators
        Generator names to weight.

    Returns
    -------
    :
        Weights indexed by generator name. The index is named ``name``, the
        component dimension of the optimisation variables, so that a linopy
        expression multiplied with the weights aligns on the generators
        instead of broadcasting over them.

    Raises
    ------
    ValueError
        If a generator sits on a non-electricity bus without a turbine link
        into an electricity bus, so its energy could never reach the grid.
    """
    electricity_buses = n.buses.index[n.buses.carrier.isin(ELECTRICITY_CARRIERS)]
    turbines = n.links[n.links.bus1.isin(electricity_buses)]
    turbine_efficiency = turbines.groupby("bus0")["efficiency"].mean()
    weights = pd.Series(1.0, index=pd.Index(generators, name="name"))
    on_store = ~n.generators.loc[generators, "bus"].isin(electricity_buses)
    store_buses = n.generators.loc[generators[on_store], "bus"]
    missing = store_buses[~store_buses.isin(turbine_efficiency.index)]
    if not missing.empty:
        raise ValueError(
            "Generators on a store bus without a turbine link into an "
            f"electricity bus: {missing.index.tolist()}."
        )
    weights[on_store.to_numpy()] = store_buses.map(turbine_efficiency).to_numpy()
    return weights


def check_complete(
    table: pd.DataFrame, region: str, regions: set[str], what: str
) -> None:
    """
    Stop if a region misses a year that another region has.

    Parameters
    ----------
    table
        Stacked data with a ``year`` column.
    region
        Name of the region column.
    regions
        Regions the data must cover.
    what
        Dataset name used in the error message.

    Raises
    ------
    ValueError
        If a region is missing, or a region misses a year of the table.
    """
    missing = sorted(regions - set(table[region]))
    if missing:
        raise ValueError(f"The {what} data has no rows for {missing}.")
    years = set(table["year"])
    gaps = {
        code: sorted(years - set(group["year"]))
        for code, group in table.groupby(region)
        if years - set(group["year"])
    }
    if gaps:
        raise ValueError(f"The {what} data misses years per region: {gaps}.")


def edition_year(version: str) -> int:
    """
    Return the data year of a yearly statistics edition.

    Parameters
    ----------
    version
        Registry version ``<year>-v<n>``, e.g. ``"2025-v1"``; ``n`` counts
        corrected uploads of the same edition.

    Returns
    -------
    :
        The edition year, e.g. 2025.

    Raises
    ------
    ValueError
        If the version does not have the form ``<year>-v<n>``.
    """
    match = re.fullmatch(r"(\d{4})-v\d+", str(version))
    if match is None:
        raise ValueError(
            f"Edition version {version!r} must have the form '<year>-v<n>', "
            "e.g. '2025-v1'."
        )
    return int(match.group(1))
