# SPDX-FileCopyrightText: Contributors to PyPSA-AT <https://github.com/AGGM-AG/pypsa-at>
#
# SPDX-License-Identifier: MIT

"""
Build the ``osm-at`` electricity grid archive (F-EG-01).

The archive is the prebuilt PyPSA-Eur OSM network of a named version, unchanged
for the countries of the run, plus the Austrian domestic grid below 220 kV. The
content contract is ``data/pypsa-at/osm_at_archive.md``.

Steps
-----
1. **Base.** Buses, lines, links, converters and transformers of the prebuilt
   network, limited to the countries of the run.
2. **Austrian layer.** The upstream rules ``clean_osm_data`` and
   ``build_osm_network`` run on Austrian raw data with the 110 kV level (rules
   ``clean_osm_data_at`` and ``build_osm_network_raw_at``). From their result
   come the lines below 220 kV with both ends in Austria, their buses, and the
   transformers that end on these buses. Railway traction is removed.
3. **Join.** The end of a transformer at or above 220 kV moves to the bus of the
   prebuilt network with the same voltage at the same station. Both networks
   name a station after one of its OSM objects and may pick different ones, so
   the nearest bus within :data:`MAX_STATION_DISTANCE_KM` counts as the same.

Operator and frequency recovery
-------------------------------
``clean_osm_data`` drops the ``operator`` tag and overwrites ``frequency``:
invalid values become ``"50"``, which silently relabels 16.7 Hz railway traction
as ordinary 50 Hz. Both are recovered from the raw Overpass JSON for the
Austrian lines and buses; assets abroad keep empty values:

``operator``
    The verbatim OSM value(s). Cleaned components are merged from several OSM
    objects, so disagreeing values are joined with `` | ``.
``operator_clean``
    ``operator`` mapped onto a canonical alias via :data:`OPERATOR_ALIASES`
    (e.g. every APG spelling becomes ``APG``). Unmatched values are passed
    through verbatim and logged, so nothing is lost silently.
``tag_frequency``
    The raw ``frequency`` tag before upstream normalisation, so 16.7 Hz
    traction stays identifiable downstream.
"""

import json
import logging
import re
from csv import QUOTE_NONNUMERIC
from pathlib import Path

import geopandas as gpd
import pandas as pd

from mods.network.osm_lines import TRANSMISSION_KV, require_110_kv
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(Path(__file__).stem)

# Ordered ``(pattern, canonical name)`` pairs, matched case-insensitively
# against a single OSM ``operator`` value; the first hit wins. Order matters
# only where one pattern would shadow another: "Verbund Hydro Power GmbH" is
# Verbund's generation arm and must be caught before the APG rule, which
# otherwise claims the "Verbund / APG" spelling.
OPERATOR_ALIASES: tuple[tuple[str, str], ...] = (
    (r"verbund\s*hydro|^\s*vhp\s*$", "Verbund Hydro Power"),
    (r"\bapg\b|austrian power grid|austrian grid power", "APG"),
    (r"öbb", "ÖBB-Infrastruktur"),
    (r"netz\s*n(ö|oe)|netz\s*nieder(ö|oe)sterreich", "Netz NÖ"),
    (r"netz\s*o(ö|oe)|netz\s*ober(ö|oe)sterreich", "Netz OÖ"),
    (r"wiener netze", "Wiener Netze"),
    (r"\bkng\b|k(ä|ae)rnten netz", "Kärnten Netz"),
    (r"kelag|energie klagenfurt", "KELAG"),
    (r"linz netz|linz ag", "Linz Netz"),  # codespell:ignore linz
    (r"wels strom", "Wels Strom"),
    (
        r"energienetze steiermark|stromnetz steiermark|steweag|"
        r"e-steiermark|energie steiermark",
        "Energienetze Steiermark",
    ),
    (r"salzburg netz|salzburg ag|tauernkraftwerke", "Salzburg Netz"),
    (r"tiwag|tinetz|tiroler netze", "TINETZ"),
    (r"vorarlberger energienetze|illwerke|\bvkw\b", "Vorarlberger Energienetze"),
    (r"netz burgenland|energie burgenland", "Netz Burgenland"),
    (r"ennskraftwerke", "Ennskraftwerke"),
    # Wien Energie (supply/generation) is a different entity from Wiener Netze
    # (the DNO), so the two are deliberately kept apart.
    (r"wien energie", "Wien Energie"),
    (r"^\s*ikb\b|innsbrucker kommunalbetriebe", "IKB"),
    # Neighbouring TSOs, kept distinct so cross-border assets stay attributable.
    (r"amprion", "Amprion"),
    (r"tennet", "TenneT"),
    (r"swissgrid|^\s*nok\s*$", "Swissgrid"),
    (r"terna", "Terna"),
    (r"mavir", "MAVIR"),
    (r"(č|c)eps", "ČEPS"),
)

# OSM object references look like ``way/123`` or ``relation/456``; a cleaned
# component may list several, separated by semicolons.
_REF_RE = re.compile(r"(?:way|relation)/\d+")

# Railway traction is tagged 16.7 Hz (occasionally 16.67). Anything strictly
# between these bounds counts as traction; 0 Hz is DC and 50 Hz is the public
# grid, so both stay outside the window.
TRACTION_HZ_RANGE = (10.0, 25.0)
PUBLIC_HZ = 50.0
TRACTION_OPERATOR = "ÖBB-Infrastruktur"

#: Largest distance between two buses of the same station in the two networks.
MAX_STATION_DISTANCE_KM = 1.0

#: Metric CRS for distances between stations.
METRIC_CRS = 3035

#: Columns of the archive files in their order, without the index.
ARCHIVE_COLUMNS = {
    "buses": [
        "voltage",
        "dc",
        "symbol",
        "under_construction",
        "tags",
        "x",
        "y",
        "country",
        "geometry",
        "operator",
        "operator_clean",
        "tag_frequency",
    ],
    "lines": [
        "bus0",
        "bus1",
        "voltage",
        "circuits",
        "length",
        "underground",
        "under_construction",
        "tags",
        "geometry",
        "operator",
        "operator_clean",
        "tag_frequency",
    ],
    "links": [
        "bus0",
        "bus1",
        "voltage",
        "p_nom",
        "length",
        "underground",
        "under_construction",
        "tags",
        "geometry",
    ],
    "converters": ["bus0", "bus1", "voltage", "p_nom", "geometry"],
    "transformers": [
        "bus0",
        "bus1",
        "voltage_bus0",
        "voltage_bus1",
        "s_nom",
        "geometry",
    ],
}
BRANCHES = ("lines", "links", "converters", "transformers")

Network = dict[str, pd.DataFrame]


def load_osm_tags(paths: list[str]) -> dict[str, dict[str, str]]:
    """
    Index ``operator`` and ``frequency`` from raw Overpass JSON files.

    Parameters
    ----------
    paths:
        Raw Overpass JSON files as written by ``retrieve_osm_data``. Each holds
        an ``elements`` list whose entries carry ``type``, ``id`` and ``tags``.

    Returns
    -------
    dict
        Maps ``"way/123"`` / ``"relation/456"`` to the subset of tags we keep.
    """
    tags: dict[str, dict[str, str]] = {}
    for path in paths:
        with open(path) as f:
            elements = json.load(f).get("elements", [])
        for element in elements:
            osm_tags = element.get("tags") or {}
            ref = f"{element['type']}/{element['id']}"
            tags[ref] = {
                "operator": osm_tags.get("operator"),
                "frequency": osm_tags.get("frequency"),
            }
    logger.info(f"Indexed OSM tags for {len(tags)} objects from {len(paths)} files.")
    return tags


def match_operator_alias(value: str) -> str | None:
    """
    Return the alias for one raw OSM ``operator`` value, or None if unlisted.

    Kept separate from :func:`canonical_operator` so callers can tell "matched a
    rule that happens to be spelled like its alias" (``"APG"`` -> ``"APG"``)
    apart from "matched nothing and was passed through".
    """
    for pattern, alias in OPERATOR_ALIASES:
        if re.search(pattern, value, flags=re.IGNORECASE):
            return alias
    return None


def canonical_operator(value: str) -> str:
    """Map one raw OSM ``operator`` value onto its alias, or pass it through."""
    return match_operator_alias(value) or value


def add_operator_columns(
    df: pd.DataFrame,
    osm_tags: dict[str, dict[str, str]],
) -> pd.DataFrame:
    """
    Attach ``operator``, ``operator_clean`` and ``tag_frequency`` to *df*.

    Values are collected from every OSM object listed in the ``tags`` column and
    de-duplicated in first-seen order. Components merged from objects that
    disagree keep every value, joined with `` | ``, rather than picking one.

    Parameters
    ----------
    df:
        Cleaned component table (lines or buses) carrying a ``tags`` column of
        ``;``-separated OSM references.
    osm_tags:
        Lookup as returned by :func:`load_osm_tags`.

    Returns
    -------
    pd.DataFrame
        Copy of *df* with the three columns appended.
    """
    if "tags" not in df.columns:
        raise ValueError(
            "Component table has no 'tags' column, so OSM operators cannot be "
            f"resolved. Found columns: {df.columns.tolist()}"
        )

    def _collect(cell: object) -> tuple[str, str, str]:
        operators: dict[str, None] = {}
        aliases: dict[str, None] = {}
        frequencies: dict[str, None] = {}
        for ref in _REF_RE.findall(str(cell)):
            entry = osm_tags.get(ref)
            if entry is None:
                continue
            operator = (entry.get("operator") or "").strip()
            if operator:
                operators[operator] = None
                aliases[canonical_operator(operator)] = None
            frequency = (entry.get("frequency") or "").strip()
            if frequency:
                frequencies[frequency] = None
        return (
            " | ".join(operators),
            " | ".join(aliases),
            " | ".join(sorted(frequencies)),
        )

    resolved = df["tags"].map(_collect)
    out = df.copy()
    out["operator"] = resolved.str[0].replace("", pd.NA)
    out["operator_clean"] = resolved.str[1].replace("", pd.NA)
    out["tag_frequency"] = resolved.str[2].replace("", pd.NA)

    resolved_count = int(out["operator"].notna().sum())
    logger.info(
        f"Resolved an operator for {resolved_count}/{len(out)} components "
        f"({resolved_count / len(out):.0%})."
        if len(out)
        else "No components to resolve."
    )

    unmatched = sorted(
        {
            operator
            for cell in out["operator"].dropna()
            for operator in cell.split(" | ")
            if match_operator_alias(operator) is None
        }
    )
    if unmatched:
        logger.warning(
            f"{len(unmatched)} operator value(s) have no alias in "
            f"OPERATOR_ALIASES and are passed through verbatim: {unmatched}"
        )
    return out


def parse_frequencies(cell: object) -> set[float]:
    """Parse a ``tag_frequency`` cell (``"16.7"``, ``"16.7 | 50;50"``) into floats."""
    values = set()
    for token in re.split(r"[|;]", str(cell)):
        try:
            values.add(float(token.strip().replace(",", ".")))
        except ValueError:
            continue
    return values


def is_traction(operator_clean: object, tag_frequency: object) -> bool:
    """
    Decide whether a component belongs to the railway traction network.

    An explicit 50 Hz tag always wins: ÖBB also owns ordinary public-grid lines
    (the feeds to its converter stations), and those must stay in the model.
    That also settles the conflicting case of a component merged from a 16.7 Hz
    and a 50 Hz object — dropping real public-grid infrastructure is the worse
    error, and the operator columns keep such a line reviewable.

    Otherwise a 16.7 Hz tag is decisive, and an ÖBB line carrying no frequency
    tag at all is assumed to be traction.
    """
    frequencies = parse_frequencies(tag_frequency)
    if PUBLIC_HZ in frequencies:
        return False
    low, high = TRACTION_HZ_RANGE
    if any(low < f < high for f in frequencies):
        return True
    return TRACTION_OPERATOR in str(operator_clean)


def drop_traction_lines(lines: pd.DataFrame) -> pd.DataFrame:
    """
    Remove railway traction lines from *lines*.

    The 16.7 Hz traction network is galvanically separate from the 50 Hz public
    grid, so its lines cannot carry system power and do not belong in the
    dataset. ``clean_osm_data`` does not drop them: it overwrites ``frequency``
    with ``"50"``, which relabels traction as ordinary AC. This filter therefore
    relies on ``tag_frequency``, recovered by :func:`add_operator_columns`.

    Parameters
    ----------
    lines:
        Lines DataFrame carrying ``operator_clean`` and ``tag_frequency``.

    Returns
    -------
    pd.DataFrame
        Copy of *lines* without traction lines.
    """
    missing = {"operator_clean", "tag_frequency"} - set(lines.columns)
    if missing:
        raise ValueError(
            f"Cannot identify traction lines, columns missing: {sorted(missing)}. "
            "Run add_operator_columns() first."
        )

    drop_mask = lines.apply(
        lambda row: is_traction(row["operator_clean"], row["tag_frequency"]), axis=1
    )

    n_dropped = int(drop_mask.sum())
    if n_dropped:
        logger.info(
            f"Dropping {n_dropped} railway traction lines "
            f"({n_dropped / len(lines):.1%} of all lines)."
        )
        logger.debug(f"Dropped line IDs: {lines.index[drop_mask].tolist()}")
    else:
        logger.info("No railway traction lines found.")

    return lines[~drop_mask].copy()


def limit_to_countries(network: Network, countries: list[str]) -> Network:
    """
    Keep the buses of some countries and the branches between them.

    Parameters
    ----------
    network
        Component tables of an OSM network.
    countries
        ISO2 codes of the countries to keep.

    Returns
    -------
    :
        The limited component tables.
    """
    buses = network["buses"]
    buses = buses[buses["country"].isin(countries)]
    limited = {"buses": buses}
    for name in BRANCHES:
        branches = network[name]
        inside = branches["bus0"].isin(buses.index) & branches["bus1"].isin(buses.index)
        limited[name] = branches[inside]
    return limited


def drop_traction_buses(
    buses: pd.DataFrame, lines: pd.DataFrame, transformers: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Remove traction substations and buses without any connection.

    A substation tagged as traction stays if a line of ``lines`` ends there,
    because that line is a 50 Hz feed.

    Parameters
    ----------
    buses
        Buses with the columns ``operator_clean`` and ``tag_frequency``.
    lines
        Lines without the traction lines, see :func:`drop_traction_lines`.
    transformers
        Transformers with the columns ``bus0`` and ``bus1``.

    Returns
    -------
    :
        The remaining buses, and the transformers between remaining buses.
    """
    traction = pd.Series(
        [
            is_traction(operator, frequency)
            for operator, frequency in zip(
                buses["operator_clean"], buses["tag_frequency"]
            )
        ],
        index=buses.index,
        dtype=bool,
    )
    has_line = buses.index.isin(lines["bus0"]) | buses.index.isin(lines["bus1"])
    removed = buses.index[traction & ~has_line]
    transformers = transformers[
        ~(transformers["bus0"].isin(removed) | transformers["bus1"].isin(removed))
    ]
    has_transformer = buses.index.isin(transformers["bus0"]) | buses.index.isin(
        transformers["bus1"]
    )
    kept = buses[~buses.index.isin(removed) & (has_line | has_transformer)]
    logger.info(
        f"Dropping {len(removed)} traction substations and "
        f"{len(buses) - len(removed) - len(kept)} unconnected buses."
    )
    return kept, transformers


def austrian_layer(built: Network, osm_tags: dict[str, dict[str, str]]) -> Network:
    """
    Extract the Austrian 50 Hz grid below 220 kV from the 110 kV build.

    Parameters
    ----------
    built
        Buses, lines and transformers of ``build_osm_network`` with 110 kV.
    osm_tags
        Raw tags from :func:`load_osm_tags`.

    Returns
    -------
    :
        ``buses`` and ``lines`` below 220 kV, and ``transformers`` with at least
        one end on these buses. Ends at or above 220 kV are not in ``buses``.
    """
    buses = built["buses"].query("country == 'AT' and voltage < @TRANSMISSION_KV")
    buses = add_operator_columns(buses, osm_tags)

    lines = built["lines"]
    lines = lines[lines["bus0"].isin(buses.index) & lines["bus1"].isin(buses.index)]
    lines = drop_traction_lines(add_operator_columns(lines, osm_tags))

    transformers = built["transformers"]
    austrian = built["buses"].index[built["buses"]["country"] == "AT"]
    transformers = transformers[
        transformers["bus0"].isin(austrian)
        & transformers["bus1"].isin(austrian)
        & (
            transformers["bus0"].isin(buses.index)
            | transformers["bus1"].isin(buses.index)
        )
    ]
    buses, transformers = drop_traction_buses(buses, lines, transformers)
    return {"buses": buses, "lines": lines, "transformers": transformers}


def match_stations(
    buses: pd.DataFrame,
    base_buses: pd.DataFrame,
    max_distance_km: float = MAX_STATION_DISTANCE_KM,
) -> pd.Series:
    """
    Find the bus of the prebuilt network for each bus at or above 220 kV.

    Parameters
    ----------
    buses
        Buses of the 110 kV build with ``voltage``, ``x`` and ``y``.
    base_buses
        Buses of the prebuilt network, with the same columns and ``dc``.
    max_distance_km
        Buses further apart are different stations.

    Returns
    -------
    :
        Bus id in ``base_buses`` per entry of ``buses``; missing without a match.
    """

    def points(df: pd.DataFrame) -> gpd.GeoSeries:
        geometry = gpd.points_from_xy(df["x"], df["y"], crs=4326)
        return gpd.GeoSeries(geometry, index=df.index).to_crs(METRIC_CRS)

    candidates = base_buses[base_buses["dc"] != "t"]
    base_points = points(candidates)
    matches = pd.Series(pd.NA, index=buses.index, dtype="object")
    for bus, point in points(buses).items():
        voltage = buses.at[bus, "voltage"]
        same_voltage = candidates.index[candidates["voltage"] == voltage]
        if bus in same_voltage:
            matches[bus] = bus
            continue
        distances = base_points[same_voltage].distance(point)
        if not distances.empty and distances.min() <= max_distance_km * 1e3:
            matches[bus] = distances.idxmin()
    return matches


def join_transformers(
    transformers: pd.DataFrame,
    built_buses: pd.DataFrame,
    layer_buses: pd.DataFrame,
    base_buses: pd.DataFrame,
    exceptions: pd.DataFrame,
) -> pd.DataFrame:
    """
    Move the transformer ends at or above 220 kV to the prebuilt network.

    Without a matching station the transformer is dropped if its end is a
    virtual bus: that is a split point of a line next to a 110 kV station, and
    OSM knows no substation of that voltage there. A real station without a
    match must be listed in ``exceptions``, otherwise the build fails.

    Parameters
    ----------
    transformers
        Transformers of :func:`austrian_layer`.
    built_buses
        All buses of the 110 kV build.
    layer_buses
        Buses of :func:`austrian_layer`.
    base_buses
        Buses of the prebuilt network.
    exceptions
        Reviewed stations without a counterpart, with the column ``bus_id``.

    Returns
    -------
    :
        Transformers whose ends are all in ``layer_buses`` or ``base_buses``.
    """
    ends = pd.concat([transformers["bus0"], transformers["bus1"]])
    upper = built_buses.loc[sorted(set(ends) - set(layer_buses.index))]
    matches = match_stations(upper, base_buses)

    unmatched = matches.index[matches.isna()]
    virtual = unmatched[unmatched.str.startswith("virtual")]
    stations = set(unmatched) - set(virtual)
    listed = set(exceptions["bus_id"])
    if missing := sorted(stations - listed):
        raise ValueError(
            f"The substations {missing} have no counterpart within "
            f"{MAX_STATION_DISTANCE_KM} km in the prebuilt network. Review them and "
            "list them in data/pypsa-at/osm_transformer_exceptions.csv."
        )
    if stale := sorted(listed - stations):
        raise ValueError(
            f"The substations {stale} in osm_transformer_exceptions.csv now have a "
            "counterpart or are gone. Remove their rows."
        )
    logger.info(
        f"Matched {matches.notna().sum()} of {len(matches)} substations. Dropping "
        f"the transformers of {len(stations)} listed substations and at "
        f"{len(virtual)} split points of lines: {sorted(virtual)}."
    )

    joined = transformers[
        ~(transformers["bus0"].isin(unmatched) | transformers["bus1"].isin(unmatched))
    ].copy()
    for end in ("bus0", "bus1"):
        joined[end] = joined[end].map(matches.dropna()).fillna(joined[end])

    points = pd.concat([base_buses, layer_buses])[["x", "y"]]
    joined["geometry"] = [
        f"LINESTRING ({points.at[bus0, 'x']} {points.at[bus0, 'y']}, "
        f"{points.at[bus1, 'x']} {points.at[bus1, 'y']})"
        for bus0, bus1 in zip(joined["bus0"], joined["bus1"])
    ]
    return joined


def overlay(base: Network, layer: Network) -> Network:
    """
    Append the Austrian layer to the prebuilt network.

    Parameters
    ----------
    base
        The prebuilt network, limited to the countries of the run.
    layer
        The Austrian grid below 220 kV with its transformers.

    Returns
    -------
    :
        The archive tables with the columns of ``ARCHIVE_COLUMNS``, sorted by id.
    """
    network = {}
    for name, columns in ARCHIVE_COLUMNS.items():
        parts = [base[name]] + ([layer[name]] if name in layer else [])
        table = pd.concat([part.reindex(columns=columns) for part in parts])
        network[name] = table.sort_index()
    return network


def check_archive(network: Network) -> None:
    """
    Fail if the archive breaks its content contract.

    Parameters
    ----------
    network
        The component tables of the archive.

    Raises
    ------
    ValueError
        On duplicate ids, a branch whose bus is missing (``base_network`` would
        drop it without a message), a line below 220 kV that is not domestic, or
        an Austrian traction asset.
    """
    buses, lines = network["buses"], network["lines"]
    problems = []
    for name, table in network.items():
        if table.index.has_duplicates:
            ids = table.index[table.index.duplicated()].unique().tolist()
            problems.append(f"duplicate ids in {name}: {ids}")
    for name in BRANCHES:
        branches = network[name]
        dangling = ~(
            branches["bus0"].isin(buses.index) & branches["bus1"].isin(buses.index)
        )
        if dangling.any():
            ids = branches.index[dangling].tolist()
            problems.append(f"{name} with a missing bus: {ids}")

    austrian = buses.index[buses["country"] == "AT"]
    domestic = lines["bus0"].isin(austrian) & lines["bus1"].isin(austrian)
    foreign_low = lines.index[(lines["voltage"] < TRANSMISSION_KV) & ~domestic]
    if len(foreign_low):
        problems.append(f"lines below 220 kV outside Austria: {foreign_low.tolist()}")

    traction = lines.index[
        [
            is_traction(operator, frequency)
            for operator, frequency in zip(
                lines["operator_clean"], lines["tag_frequency"]
            )
        ]
    ]
    if len(traction):
        problems.append(f"traction lines: {traction.tolist()}")
    on_line = set(lines["bus0"]) | set(lines["bus1"])
    traction_buses = [
        bus
        for bus, operator, frequency in zip(
            buses.index, buses["operator_clean"], buses["tag_frequency"]
        )
        if is_traction(operator, frequency) and bus not in on_line
    ]
    if traction_buses:
        problems.append(f"traction substations without a line: {traction_buses}")

    if problems:
        raise ValueError("The osm-at archive is inconsistent: " + "; ".join(problems))


def read_component(path: str) -> pd.DataFrame:
    """
    Read a component table of an OSM archive.

    Parameters
    ----------
    path
        CSV file with the ids in the first column and ``'`` as quote character.

    Returns
    -------
    :
        The table, indexed by id.
    """
    return pd.read_csv(path, index_col=0, quotechar="'", low_memory=False)


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_osm_network_at")

    configure_logging(snakemake)
    set_scenario_config(snakemake)

    require_110_kv(snakemake.params.voltages)

    base = limit_to_countries(
        {
            name: read_component(snakemake.input[f"base_{name}"])
            for name in ARCHIVE_COLUMNS
        },
        snakemake.params.countries,
    )
    built = {
        name: read_component(snakemake.input[f"at_{name}"])
        for name in ("buses", "lines", "transformers")
    }
    exceptions = pd.read_csv(snakemake.input.exceptions)
    osm_tags = load_osm_tags(snakemake.input.raw)

    layer = austrian_layer(built, osm_tags)
    layer["transformers"] = join_transformers(
        layer["transformers"],
        built["buses"],
        layer["buses"],
        base["buses"],
        exceptions,
    )
    # The Austrian assets of the prebuilt network get their tags as well.
    austrian = base["buses"]["country"] == "AT"
    touches_austria = base["lines"]["bus0"].isin(base["buses"].index[austrian]) | base[
        "lines"
    ]["bus1"].isin(base["buses"].index[austrian])
    for name, selected in (("buses", austrian), ("lines", touches_austria)):
        tagged = add_operator_columns(base[name][selected], osm_tags)
        base[name] = pd.concat([tagged, base[name][~selected]])

    network = overlay(base, layer)
    check_archive(network)

    for name, table in network.items():
        table.to_csv(snakemake.output[name], quotechar="'", quoting=QUOTE_NONNUMERIC)
    counts = ", ".join(f"{len(table)} {name}" for name, table in network.items())
    logger.info(f"Wrote the osm-at archive with {counts}.")
