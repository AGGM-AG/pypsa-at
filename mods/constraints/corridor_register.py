# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Format of the corridor register (F-SC-02-REQ-01).

The corridor register ``resources/<prefix>/<run>/corridors.csv`` is the one file of bounds the
solve step reads. Every source writes its rows with :func:`corridor_rows`, the
assembling rule joins them with :func:`concat_registers`, and the constraint
code reads them with :func:`read_register`. A row names what it bounds in the
key columns and holds one cumulative value per planning horizon.

Key columns
-----------
``location``
    Prefix of the bus ``location``; ``+`` joins several. ``All`` is every
    location but ``EU``, ``EU`` the ``EU`` bus only. ``A->B`` bounds the net flow
    from A to B, ``A<->B`` the net flow in both directions.
``component``
    PyPSA component class(es), joined by ``+``.
``carrier``
    Exact carrier name(s), joined by ``+``.
``bus_carrier``
    Carrier of the bus at which the quantity is measured; for ``capacity`` it
    selects the port of a branch component. Empty takes the first port.
``accessor``
    ``capacity``, ``supply``, ``withdrawal``, ``storage_level``, ``transmission``
    or ``natural_inflow`` (the supply of generators weighted by the efficiency of
    the turbine of their store, F-HY-10-REQ-01).
``basis``
    ``total`` (existing assets included) or ``additions`` (built after the base year).
``scope``
    ``horizon`` (summed over the planning horizon) or ``snapshot`` (every snapshot).
``sense``
    ``max`` (upper bound) or ``min`` (lower bound).
``origin``
    The configuration key that wrote the row, e.g. ``mods.PEMMDB_corridors`` or
    ``mods.rg_generation_solar.targets.2030``. Two rows that bound the same
    quantity differ in their origin, and every message names it. Rows of a
    regulatory constraint (origin ``mods.rg_…``) follow the common rules of
    :mod:`mods.constraints.regulatory` (F-RG-08).

An empty horizon cell is no bound in that horizon.
"""

from collections.abc import Iterable

import numpy as np
import pandas as pd

KEY_COLUMNS = [
    "location",
    "component",
    "carrier",
    "bus_carrier",
    "accessor",
    "basis",
    "scope",
    "sense",
    "origin",
]
ACCESSORS = {
    "capacity",
    "supply",
    "withdrawal",
    "storage_level",
    "transmission",
    "natural_inflow",
}
BASES = {"total", "additions"}
SCOPES = {"horizon", "snapshot"}
SENSES = {"max", "min"}
COMPONENTS = {"Generator", "Link", "Line", "Store", "StorageUnit"}
BRANCH_COMPONENTS = {"Link", "Line"}
JOIN = "+"
DIRECTED = "->"
BOTH_DIRECTIONS = "<->"


def split_cell(cell: str) -> list[str]:
    """
    Split a ``+`` joined register cell into its names.

    Parameters
    ----------
    cell
        A register cell, e.g. ``"solar+solar-hsat"``.

    Returns
    -------
    :
        The stripped names, in the order of the cell.
    """
    return [part.strip() for part in str(cell).split(JOIN)]


def split_direction(location: str) -> tuple[str, str, str] | None:
    """
    Split a directed location into its sides.

    Parameters
    ----------
    location
        A location cell, e.g. ``"AT->DE"`` or ``"AT<->CH"``.

    Returns
    -------
    :
        ``(from, operator, to)`` for a directed location, ``None`` otherwise.

    Raises
    ------
    ValueError
        If the location uses ``<-`` without ``->``.
    """
    if BOTH_DIRECTIONS in location:
        source, target = location.split(BOTH_DIRECTIONS)
        return source.strip(), BOTH_DIRECTIONS, target.strip()
    if "<-" in location:
        raise ValueError(f"Location {location!r}: '<-' is not allowed, use '->'.")
    if DIRECTED in location:
        source, target = location.split(DIRECTED)
        return source.strip(), DIRECTED, target.strip()
    return None


def row_name(row: pd.Series, horizon: int | str) -> str:
    """
    Name of the constraint of a register row in one horizon.

    The name joins the key columns and the horizon, so the rows ``A->B`` and
    ``B->A`` get different names (F-SC-02-REQ-02 criterion 2).

    Parameters
    ----------
    row
        A register row with the key columns.
    horizon
        The planning horizon.

    Returns
    -------
    :
        The constraint name without the ``GlobalConstraint-`` prefix.
    """
    key = " ".join(str(row[col]) if row[col] != "" else "-" for col in KEY_COLUMNS)
    return f"corridor {key} {horizon}"


def _check_row(row: pd.Series) -> None:
    """
    Raise for one register row whose key columns break the format.

    Parameters
    ----------
    row
        A register row.

    Raises
    ------
    ValueError
        Naming the row and the broken rule.
    """

    def fail(reason: str) -> None:
        raise ValueError(
            f"Corridor register row {row[KEY_COLUMNS].to_dict()}: {reason}"
        )

    for column, allowed in [
        ("accessor", ACCESSORS),
        ("basis", BASES),
        ("scope", SCOPES),
        ("sense", SENSES),
    ]:
        if row[column] not in allowed:
            fail(f"unknown {column} {row[column]!r}, allowed {sorted(allowed)}")
    components = split_cell(row["component"])
    if unknown := set(components) - COMPONENTS:
        fail(f"unknown component(s) {sorted(unknown)}")
    if any(not name for name in split_cell(row["carrier"])):
        fail("empty carrier name")
    if not str(row["location"]).strip():
        fail("empty location")
    if not str(row["origin"]).strip():
        fail("empty origin")

    accessor, scope = row["accessor"], row["scope"]
    try:
        direction = split_direction(row["location"])
    except ValueError as err:
        fail(str(err))
    if direction:
        source, operator, target = direction
        sides = [set(split_cell(source)), set(split_cell(target))]
        if accessor not in {"transmission", "capacity"}:
            fail(f"{accessor!r} is not defined on a directed location")
        if accessor == "capacity" and operator == DIRECTED:
            fail("'capacity' needs '<->', not '->'")
        if (
            accessor == "transmission"
            and operator == BOTH_DIRECTIONS
            and row["sense"] != "max"
        ):
            fail("'transmission' on '<->' is an upper bound in both directions")
        if not row["bus_carrier"]:
            fail("a directed row needs a bus_carrier")
        if sides[0] & sides[1] or not all(sides) or "" in sides[0] | sides[1]:
            fail("the two sides of a directed location must be non-empty and disjoint")
        if "All" in sides[0] and "All" in sides[1]:
            fail("'All' is allowed on one side only")
        if not set(components) <= BRANCH_COMPONENTS:
            fail("a directed row bounds branch components (Link, Line) only")
    elif accessor == "transmission":
        fail("'transmission' needs a directed location ('A->B' or 'A<->B')")

    if accessor == "storage_level" and (scope != "snapshot" or components != ["Store"]):
        fail("'storage_level' is defined for Store at snapshot scope only")
    if accessor == "natural_inflow" and (
        scope != "horizon" or components != ["Generator"]
    ):
        fail("'natural_inflow' is defined for Generator at horizon scope only")
    if accessor == "capacity" and scope != "horizon":
        fail("'capacity' is defined at horizon scope only")
    if row["basis"] == "additions" and accessor != "capacity":
        fail("basis 'additions' is defined for 'capacity' only")


def validate_register(register: pd.DataFrame, horizons: Iterable[int]) -> pd.DataFrame:
    """
    Check a corridor register and return it with string keys and float values.

    Parameters
    ----------
    register
        The register as read from CSV.
    horizons
        The planning horizons of the run; one column each.

    Returns
    -------
    :
        The register with empty key cells as ``""`` and horizon columns as float.

    Raises
    ------
    ValueError
        For missing or extra columns, a broken row, a negative value or rows
        with the same key.
    """
    columns = KEY_COLUMNS + [str(year) for year in horizons]
    if missing := [col for col in columns if col not in register.columns]:
        raise ValueError(f"Corridor register lacks the columns {missing}.")
    if extra := [col for col in register.columns if col not in columns]:
        raise ValueError(
            f"Corridor register has columns {extra} that are neither key columns "
            f"nor planning horizons {list(horizons)}."
        )
    register = register[columns].copy()
    register[KEY_COLUMNS] = register[KEY_COLUMNS].fillna("").astype(str)
    years = columns[len(KEY_COLUMNS) :]
    register[years] = register[years].astype(float)

    for _, row in register.iterrows():
        _check_row(row)
    negative = register[(register[years] < 0).any(axis=1)]
    if not negative.empty:
        raise ValueError(
            "Corridor register values are magnitudes and must not be negative: "
            f"{negative.to_dict('records')}"
        )
    duplicated = register[register.duplicated(KEY_COLUMNS, keep=False)]
    if not duplicated.empty:
        raise ValueError(
            "Corridor register rows with the same key: "
            f"{duplicated[KEY_COLUMNS].to_dict('records')}"
        )
    return register.reset_index(drop=True)


def interpolate_to_horizons(values: pd.Series, horizons: Iterable[int]) -> pd.Series:
    """
    Values of one source series in the planning horizons.

    Linear between source years; before the first and after the last source
    year the nearest value holds (F-SC-02-REQ-01 criterion 2). A source year
    without a value (NaN) is no source point.

    Parameters
    ----------
    values
        Source values indexed by year.
    horizons
        The planning horizons.

    Returns
    -------
    :
        Values indexed by the horizons; NaN only if the source has no value.
    """
    values = values.dropna()
    values.index = values.index.astype(int)
    values = values.groupby(level=0).sum().sort_index()
    horizons = [int(year) for year in horizons]
    if values.empty:
        return pd.Series(np.nan, index=horizons)
    interpolated = np.interp(horizons, values.index, values.to_numpy())
    return pd.Series(interpolated, index=horizons)


def corridor_rows(
    long: pd.DataFrame, horizons: Iterable[int], defaults: dict | None = None
) -> pd.DataFrame:
    """
    Turn source values per year into register rows.

    Parameters
    ----------
    long
        One record per key and source year with the columns ``year`` and
        ``value`` and the key columns; key columns missing here are taken from
        ``defaults``.
    horizons
        The planning horizons of the run.
    defaults
        Values for key columns that ``long`` does not carry, e.g.
        ``{"accessor": "capacity", "basis": "total"}``.

    Returns
    -------
    :
        Validated register rows with one column per planning horizon.
    """
    horizons = [int(year) for year in horizons]
    long = long.copy()
    for column, value in (defaults or {}).items():
        if column not in long:
            long[column] = value
    if missing := [col for col in KEY_COLUMNS if col not in long]:
        raise ValueError(f"Source rows lack the key columns {missing}.")
    long[KEY_COLUMNS] = long[KEY_COLUMNS].fillna("").astype(str)
    if long.empty:
        return validate_register(
            pd.DataFrame(columns=KEY_COLUMNS + [str(y) for y in horizons]), horizons
        )
    rows = []
    for key, group in long.groupby(KEY_COLUMNS, sort=True):
        series = interpolate_to_horizons(group.set_index("year")["value"], horizons)
        rows.append(dict(zip(KEY_COLUMNS, key)) | {str(y): series[y] for y in horizons})
    return validate_register(pd.DataFrame(rows), horizons)


def concat_registers(
    parts: Iterable[pd.DataFrame], horizons: Iterable[int]
) -> pd.DataFrame:
    """
    Join the rows of several sources into one register.

    Parameters
    ----------
    parts
        Register rows per source.
    horizons
        The planning horizons of the run.

    Returns
    -------
    :
        The validated register; rows with the same key from two sources fail.
    """
    horizons = list(horizons)
    frames = [validate_register(part, horizons) for part in parts]
    columns = KEY_COLUMNS + [str(year) for year in horizons]
    joined = pd.concat([pd.DataFrame(columns=columns)] + frames, ignore_index=True)
    return validate_register(joined, horizons)


def read_register(path: str, horizons: Iterable[int]) -> pd.DataFrame:
    """
    Read and validate the corridor register.

    Parameters
    ----------
    path
        Path of ``corridors.csv``.
    horizons
        The planning horizons of the run.

    Returns
    -------
    :
        The validated register.
    """
    register = pd.read_csv(path, dtype=dict.fromkeys(KEY_COLUMNS, str))
    return validate_register(register, horizons)
