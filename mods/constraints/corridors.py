# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Apply and verify the rows of the corridor register (F-SC-02-REQ-02, -03).

Every row of ``corridors.csv`` (format in :mod:`mods.constraints.corridor_register`)
reaches the model in one of two ways:

* **attribute**: the row bounds the nominal capacity of exactly one extendable
  component with nothing else counting toward it; the bound is written to the
  component attribute and to the variable bound of the model.
* **constraint**: otherwise one Linopy constraint whose left-hand side is a
  statistics expression of PyPSA (``n.optimize.expressions``). The expression of
  a capacity row carries the existing capacity as its constant, so the written
  value is the bound. Rows at horizon scope also get a ``GlobalConstraint`` with
  the bound as ``constant``, so the dual is stored in the solved network.

The same selection evaluated with ``n.statistics`` on the solved network is the
verification of a row (:func:`check_corridors`).

Location rule (F-SC-02-REQ-03 criterion 5): a component sits at the
``location`` of its bus at the port the row measures (the port whose bus
carries ``bus_carrier``, else port 0). A branch whose port-0 bus is at ``EU``
resolves at port 1. A location cell matches as a prefix; ``EU`` matches the
``EU`` bus only, ``All`` every location but ``EU``. The evaluation package
applies the same rule; it is duplicated here so that the solve step does not
import ``evals``.

Verified against PyPSA 1.4.0 (``n.optimize.expressions``). The three defects the
specification records for 1.3.0 (carrier filters with the snapshot dimension,
the port of ``transmission``, the energy level of stores) do not occur there.
"""

import logging
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import pypsa
from linopy import LinearExpression

from mods.constraints.corridor_register import (
    BOTH_DIRECTIONS,
    BRANCH_COMPONENTS,
    KEY_COLUMNS,
    read_register,
    row_name,
    split_cell,
    split_direction,
)

logger = logging.getLogger(__name__)

NOMINAL = {
    "Generator": "p_nom",
    "Link": "p_nom",
    "Line": "s_nom",
    "Store": "e_nom",
    "StorageUnit": "p_nom",
}
GLOBAL_PREFIX = "GlobalConstraint-"
# Temporary (D5 on PR #273): keep a fleet above its PEMMDB corridor until the
# fleet follows PEMMDB (F-HY-01-REQ-05, F-OT-04); see fleet_floor().
KEEP_FLEET_ABOVE_CORRIDOR = True
SNAPSHOT_PREFIX = "Corridor-"


@dataclass
class Selection:
    """
    The components a register row addresses, per component class.

    Attributes
    ----------
    ports
        Per component class, the measured port of every selected component.
    orientation
        Per component class, +1 or -1 per selected branch of a directed row
        (+1 if the branch points from the first to the second side).
    """

    ports: dict[str, pd.Series] = field(default_factory=dict)
    orientation: dict[str, pd.Series] = field(default_factory=dict)

    @property
    def empty(self) -> bool:
        """Whether no component is selected."""
        return all(s.empty for s in self.ports.values())


def _bus_columns(n: pypsa.Network, c: str) -> list[str]:
    """Bus columns of a component class, port order (``bus`` for one-ports)."""
    static = n.components[c].static
    if c not in BRANCH_COMPONENTS:
        return ["bus"]
    ports = sorted(
        int(col[3:])
        for col in static.columns
        if col.startswith("bus") and col[3:].isdigit()
    )
    return [f"bus{port}" for port in ports]


def _location_matches(locations: pd.Series, cell: str) -> pd.Series:
    """
    Whether each location matches a location cell (prefix rule).

    Parameters
    ----------
    locations
        Bus locations.
    cell
        A location cell without direction, e.g. ``"AT"``, ``"DE1+DE2"``, ``"All"``.

    Returns
    -------
    :
        Boolean mask like ``locations``.
    """
    mask = pd.Series(False, index=locations.index)
    for token in split_cell(cell):
        if token == "All":
            mask |= locations != "EU"
        elif token == "EU":
            mask |= locations == "EU"
        else:
            mask |= locations.str.startswith(token)
    return mask


def _carriers(n: pypsa.Network, row: pd.Series) -> list[str]:
    """
    The exact carriers of a row; unknown names fail.

    Parameters
    ----------
    n
        The network.
    row
        A register row.

    Returns
    -------
    :
        The carrier names.

    Raises
    ------
    ValueError
        If a carrier is neither in ``n.carriers`` nor used by a component of
        the row's classes.
    """
    carriers = split_cell(row["carrier"])
    known = set(n.carriers.index)
    for c in split_cell(row["component"]):
        known |= set(n.components[c].static["carrier"])
    if unknown := [name for name in carriers if name not in known]:
        raise ValueError(
            f"Corridor register row {row[KEY_COLUMNS].to_dict()}: carrier(s) "
            f"{unknown} are not carriers of the network."
        )
    return carriers


def _bus_location(n: pypsa.Network, buses: pd.Series) -> pd.Series:
    """Location of buses; a bus without ``location`` stands for itself."""
    location = (
        n.buses["location"].replace("", np.nan) if "location" in n.buses else None
    )
    if location is None:
        return buses.astype(str)
    return buses.map(location).fillna(buses).astype(str)


def select(n: pypsa.Network, row: pd.Series) -> Selection:
    """
    Select the components a register row addresses.

    Parameters
    ----------
    n
        The network.
    row
        A validated register row.

    Returns
    -------
    :
        The selection; may be empty.
    """
    carriers = _carriers(n, row)
    direction = split_direction(row["location"])
    bus_carrier = row["bus_carrier"]
    selection = Selection()
    for c in split_cell(row["component"]):
        static = n.components[c].static
        static = static[static["carrier"].isin(carriers)]
        columns = _bus_columns(n, c)
        if direction:
            source, _, target = direction
            bus0 = static[columns[0]]
            bus1 = static[columns[1]]
            carrier_ok = (bus0.map(n.buses.carrier) == bus_carrier) & (
                bus1.map(n.buses.carrier) == bus_carrier
            )
            loc0, loc1 = _bus_location(n, bus0), _bus_location(n, bus1)
            forward = (
                carrier_ok
                & _location_matches(loc0, source)
                & _location_matches(loc1, target)
            )
            reverse = (
                carrier_ok
                & _location_matches(loc0, target)
                & _location_matches(loc1, source)
            )
            orientation = pd.Series(0, index=static.index)
            orientation[forward] = 1
            orientation[reverse] = -1
            orientation = orientation[orientation != 0]
            selection.orientation[c] = orientation
            # nominal capacity of a branch is read at port 0; transmission is
            # measured at port 1 regardless of this port
            selection.ports[c] = pd.Series(0, index=orientation.index)
            continue

        port = pd.Series(-1, index=static.index)
        if bus_carrier:
            for i, col in reversed(list(enumerate(columns))):
                is_carrier = static[col].map(n.buses.carrier) == bus_carrier
                port[is_carrier] = i
        else:
            port[:] = 0
        port = port[port >= 0]
        buses = pd.Series(
            [static.at[name, columns[p]] for name, p in port.items()],
            index=port.index,
            dtype=object,
        )
        location = _bus_location(n, buses)
        if c in BRANCH_COMPONENTS and len(columns) > 1:
            at_eu = (port == 0) & (location == "EU")
            if at_eu.any():
                location[at_eu] = _bus_location(
                    n, static.loc[at_eu[at_eu].index, columns[1]]
                )
        selection.ports[c] = port[_location_matches(location, row["location"])]
    return selection


def _factor(n: pypsa.Network, c: str, ports: pd.Series) -> pd.Series:
    """Capacity at the measured port per unit of nominal capacity."""
    if c not in BRANCH_COMPONENTS:
        return pd.Series(1.0, index=ports.index)
    static = n.components[c].static
    factor = pd.Series(1.0, index=ports.index)
    for name, port in ports.items():
        if port > 0:
            factor[name] = abs(
                static.at[name, "efficiency" if port == 1 else f"efficiency{port}"]
            )
    return factor


def _additions_only(
    n: pypsa.Network, c: str, names: pd.Index, base_year: int
) -> pd.Index:
    """Components built after the base year."""
    build_year = n.components[c].static.loc[names, "build_year"]
    return names[build_year.to_numpy() > base_year]


def _row_names(
    n: pypsa.Network, row: pd.Series, selection: Selection, c: str, base_year: int
) -> pd.Index:
    """Selected component names of one class, filtered by the row basis."""
    names = selection.ports[c].index
    if row["basis"] == "additions":
        names = _additions_only(n, c, names, base_year)
    return names


def capacity_ranges(
    n: pypsa.Network, row: pd.Series, selection: Selection, base_year: int
) -> dict[str, float]:
    """
    Fixed capacity and the extendable range of the components of a row.

    Parameters
    ----------
    n
        The network before the solve.
    row
        A ``capacity`` row.
    selection
        The selection of the row.
    base_year
        First planning horizon of the run.

    Returns
    -------
    :
        ``existing`` (non-extendable capacity), ``ext_min`` and ``ext_max``
        (bounds of the extendable capacity), each at the measured port, and
        ``extendable`` (count of extendable components).
    """
    out = {"existing": 0.0, "ext_min": 0.0, "ext_max": 0.0, "extendable": 0}
    for c in selection.ports:
        names = _row_names(n, row, selection, c, base_year)
        if names.empty:
            continue
        attr = NOMINAL[c]
        static = n.components[c].static.loc[names]
        factor = _factor(n, c, selection.ports[c].loc[names])
        ext = static[f"{attr}_extendable"].astype(bool)
        out["existing"] += float((static.loc[~ext, attr] * factor[~ext]).sum())
        out["ext_min"] += float((static.loc[ext, f"{attr}_min"] * factor[ext]).sum())
        out["ext_max"] += float((static.loc[ext, f"{attr}_max"] * factor[ext]).sum())
        out["extendable"] += int(ext.sum())
    return out


def build_expression(
    n: pypsa.Network,
    row: pd.Series,
    selection: Selection,
    base_year: int,
    solved: bool = False,
):
    """
    Left-hand side of a register row, or its value on a solved network.

    Parameters
    ----------
    n
        The network; with a model attached unless ``solved``.
    row
        A validated register row.
    selection
        The selection of the row.
    base_year
        First planning horizon of the run.
    solved
        Evaluate with ``n.statistics`` instead of building a Linopy expression.

    Returns
    -------
    :
        A ``LinearExpression`` (with a ``snapshot`` dimension at snapshot
        scope), or for ``solved`` a float (horizon) or a series per snapshot.
    """
    accessor = row["accessor"]
    per_snapshot = row["scope"] == "snapshot"
    groupby_time = False if per_snapshot else "sum"
    stats = n.statistics if solved else n.optimize.expressions
    total = 0
    for c, ports in selection.ports.items():
        names = _row_names(n, row, selection, c, base_year)
        if names.empty:
            continue
        if accessor == "capacity":
            part = _capacity(n, stats, c, ports.loc[names], solved)
        elif accessor in ("supply", "withdrawal"):
            method = getattr(stats, accessor)
            values = method(
                components=c,
                bus_carrier=row["bus_carrier"] or None,
                groupby=False,
                groupby_time=groupby_time,
                **({"nice_names": False, "drop_zero": False} if solved else {}),
            )
            part = _sum_present(values, names)
        elif accessor == "storage_level":
            if solved:
                part = n.components[c].dynamic["e"][list(names)].sum(axis=1)
            else:
                # Workaround: n.optimize.expressions.operation(components="Store",
                # groupby=False) fails in PyPSA 1.4.0 with linopy 0.10.1 (KeyError
                # 'const' in linopy.merge; upstream issue pending). The accessor
                # returns the energy level variable Store-e, used here directly.
                part = 1 * n.model.variables["Store-e"].sel(name=list(names)).sum(
                    "name"
                )
        elif accessor == "transmission":
            values = stats.transmission(
                components=c,
                at_port=1,
                groupby=False,
                groupby_time=groupby_time,
                **({"nice_names": False} if solved else {}),
            )
            if solved:
                # n.statistics.transmission(at_port=1) returns the port-1 power in
                # the withdrawal convention (negative when flowing from bus0 to
                # bus1), n.optimize.expressions.transmission(at_port=1) the power
                # delivered at bus1; PyPSA 1.4.0, upstream issue pending
                values = -1 * values
            orientation = selection.orientation[c].loc[names]
            forward = orientation.index[orientation > 0]
            reverse = orientation.index[orientation < 0]
            part = _sum_present(values, forward) - _sum_present(values, reverse)
        else:  # validated before
            raise ValueError(f"Unknown accessor {accessor!r}.")
        total = part if isinstance(total, int) and total == 0 else total + part
    return total


def _sum_present(values, names: pd.Index):
    """Sum over the names the statistics return; absent names contribute zero."""
    if isinstance(values, LinearExpression):
        present = [name for name in names if name in values.coords["name"].values]
        if not present:
            return 0
        return values.sel(name=present).sum("name")
    if isinstance(values, pd.DataFrame) and "snapshot" not in str(values.index.names):
        values = values.T if values.columns.name != "snapshot" else values
    if isinstance(values.index, pd.MultiIndex):
        values = values.droplevel(
            [lvl for lvl in values.index.names if lvl not in ("name", None)]
        )
    present = [name for name in names if name in values.index]
    if not present:
        return 0.0
    return values.loc[present].sum()


def _capacity(n, stats, c: str, ports: pd.Series, solved: bool):
    """Nominal capacity at the measured ports, existing capacity included."""
    factor = _factor(n, c, ports)
    if solved:
        attr = NOMINAL[c]
        static = n.components[c].static.loc[ports.index]
        return float((static[f"{attr}_opt"] * factor).sum())
    total = 0
    for port in sorted(ports.unique()):
        names = ports.index[ports == port]
        kwargs = {"at_port": str(port)} if c in BRANCH_COMPONENTS else {}
        values = stats.capacity(components=c, groupby=False, **kwargs)
        # with an explicit port the accessor returns the magnitude at that port
        # (nominal capacity times its efficiency); selecting the port through
        # ``bus_carrier`` instead would sign input ports negative
        part = values.sel(name=list(names)).sum("name")
        total = part if isinstance(total, int) and total == 0 else total + part
    return total


def _is_base_year_bound(row: pd.Series) -> bool:
    """
    Whether a base-year row builds a bound (F-SC-02-REQ-01 criterion 3).

    NTC rows (``transmission``) and the upper capacity corridor outside
    Austria and Germany (F-TC-10-REQ-01) do. Every other base-year row is a
    calibration check only. The third exception, the PyPSA-DE limits for
    Germany, arrives with their rows.
    """
    if row["accessor"] == "transmission":
        return True
    if split_direction(row["location"]):
        return False
    tokens = split_cell(row["location"])
    outside = all(
        token not in ("All", "EU") and not token.startswith(("AT", "DE"))
        for token in tokens
    )
    return outside and row["accessor"] == "capacity" and row["sense"] == "max"


def _attribute_target(
    n: pypsa.Network, row: pd.Series, selection: Selection, base_year: int
) -> tuple[str, str] | None:
    """
    The one component whose attribute expresses the row, if there is one.

    Returns
    -------
    :
        ``(component class, name)`` or ``None``.
    """
    if (row["accessor"], row["basis"], row["scope"]) != (
        "capacity",
        "total",
        "horizon",
    ):
        return None
    if selection.orientation:
        return None
    members = [
        (c, name)
        for c in selection.ports
        for name in _row_names(n, row, selection, c, base_year)
    ]
    if len(members) != 1:
        return None
    c, name = members[0]
    attr = NOMINAL[c]
    if not n.components[c].static.at[name, f"{attr}_extendable"]:
        return None
    if selection.ports[c].at[name] != 0:
        return None
    return c, name


def _conflicts(report: pd.DataFrame, tol: float) -> list[str]:
    """
    Static conflicts between rows and with component bounds (criterion 4).

    Parameters
    ----------
    report
        The pre-solve report of the rows that build a bound.
    tol
        Tolerance in the unit of the row.

    Returns
    -------
    :
        One message per conflict.
    """
    messages = []
    capacity = report[report["accessor"] == "capacity"]
    for _, r in capacity.iterrows():
        floor = r["existing"] + r["ext_min"]
        ceiling = r["existing"] + r["ext_max"]
        if r["sense"] == "max" and floor > r["bound"] + tol:
            messages.append(
                f"{r['name']}: upper bound {r['bound']:.2f} is below the existing "
                f"capacity plus the minimum of the extendable components "
                f"({r['existing']:.2f} + {r['ext_min']:.2f}) of {r['components']}."
            )
        if r["sense"] == "min" and ceiling < r["bound"] - tol:
            messages.append(
                f"{r['name']}: lower bound {r['bound']:.2f} is above the existing "
                f"capacity plus the maximum of the extendable components "
                f"({r['existing']:.2f} + {r['ext_max']:.2f}) of {r['components']}."
            )
    keys = [col for col in KEY_COLUMNS if col != "sense"]
    for key, group in report.groupby(keys):
        senses = group.set_index("sense")["bound"]
        if {"min", "max"} <= set(senses.index) and senses["min"] > senses["max"] + tol:
            messages.append(
                f"Row {dict(zip(keys, key))}: lower bound {senses['min']:.2f} is above "
                f"the upper bound {senses['max']:.2f}."
            )
    pair_keys = [col for col in KEY_COLUMNS if col not in ("sense", "basis")]
    for key, group in capacity.groupby(pair_keys):
        lower = group[(group["basis"] == "additions") & (group["sense"] == "min")]
        upper = group[(group["basis"] == "total") & (group["sense"] == "max")]
        if lower.empty or upper.empty:
            continue
        room = upper["bound"].iloc[0] - upper["existing"].iloc[0]
        if lower["bound"].iloc[0] > room + tol:
            messages.append(
                f"Row {dict(zip(pair_keys, key))}: the lower bound on additions "
                f"{lower['bound'].iloc[0]:.2f} is above the total upper bound minus the "
                f"existing capacity ({room:.2f})."
            )
    return messages


def _check_locations_exist(n: pypsa.Network, row: pd.Series) -> None:
    """
    Fail for a location cell that matches no bus of the network.

    Parameters
    ----------
    n
        The network.
    row
        A register row.

    Raises
    ------
    ValueError
        If a side of the location matches no bus location.
    """
    locations = _bus_location(n, n.buses.index.to_series())
    direction = split_direction(row["location"])
    cells = [direction[0], direction[2]] if direction else [row["location"]]
    for cell in cells:
        if not _location_matches(locations, cell).any():
            raise ValueError(
                f"Corridor register row {row[KEY_COLUMNS].to_dict()}: location "
                f"{cell!r} matches no bus of the network."
            )


def fleet_floor(
    row: pd.Series, horizon: int, base_year: int, fleet: float
) -> tuple[float, str]:
    """
    Raise an upper capacity bound to the existing fleet where the fleet is larger.

    Two rules keep a fleet that already exceeds its corridor instead of failing
    the run:

    - ``base_year``: in the base year the ceiling outside Austria and Germany is
      the larger of the existing fleet and the corridor (F-TC-10-REQ-01). This
      rule is permanent.
    - ``fleet_above_corridor``: in later horizons the PEMMDB upper bands of
      several countries lie below the fleet, because the fleet does not follow
      PEMMDB yet (F-HY-01-REQ-05, F-OT-04). This rule is temporary: set
      :data:`KEEP_FLEET_ABOVE_CORRIDOR` to ``False`` when those features are
      implemented; ``test_no_upper_row_below_the_fleet`` then passes and its
      strict ``xfail`` marker fails until it is removed.

    Parameters
    ----------
    row
        A capacity row.
    horizon
        Planning horizon.
    base_year
        First planning horizon.
    fleet
        Existing capacity plus the minimum of the extendable components.

    Returns
    -------
    :
        The bound to apply and the rule that raised it (empty if none).
    """
    bound = float(row[str(horizon)])
    if row["accessor"] != "capacity" or row["sense"] != "max" or fleet <= bound:
        return bound, ""
    if horizon == base_year:
        return fleet, "base_year"
    if KEEP_FLEET_ABOVE_CORRIDOR:
        return fleet, "fleet_above_corridor"
    return bound, ""


def prepare_corridors(
    n: pypsa.Network,
    register: pd.DataFrame,
    horizon: int,
    base_year: int,
    tol: float,
) -> pd.DataFrame:
    """
    Select every row of a horizon, decide how it applies and check it statically.

    Parameters
    ----------
    n
        The network (model attached or not).
    register
        The validated register.
    horizon
        The planning horizon.
    base_year
        First planning horizon of the run.
    tol
        Tolerance of the static checks.

    Returns
    -------
    :
        The pre-solve report, one line per row with a value in ``horizon``:
        key columns, ``name``, ``bound``, ``method`` (``constraint``,
        ``attribute`` or ``calibration``), ``components``, and for capacity rows
        ``existing``, ``ext_min``, ``ext_max``, ``forced_build`` and
        ``fid_vintages``.

    Raises
    ------
    ValueError
        For a row without components, and for every static conflict.
    """
    column = str(horizon)
    lines, selections = [], {}
    for _, row in register[register[column].notna()].iterrows():
        selection = select(n, row)
        if selection.empty:
            _check_locations_exist(n, row)
        name = row_name(row, horizon)
        if horizon == base_year and not _is_base_year_bound(row):
            method = "calibration"
        elif selection.empty:
            # the location exists but holds no matching component, e.g. a
            # carrier that is added only in later horizons (criterion 3)
            method = "empty"
        elif _attribute_target(n, row, selection, base_year):
            method = "attribute"
        else:
            method = "constraint"
        line = row[KEY_COLUMNS].to_dict() | {
            "name": name,
            "bound": float(row[column]),
            "method": method,
            "components": sum(len(p) for p in selection.ports.values()),
        }
        if row["accessor"] == "capacity":
            ranges = capacity_ranges(n, row, selection, base_year)
            line |= ranges
            line["forced_build"] = (
                max(0.0, line["bound"] - ranges["existing"])
                if row["sense"] == "min"
                else 0.0
            )
            line["fid_vintages"] = (
                ranges["existing"] if row["basis"] == "additions" else 0.0
            )
            line["corridor"] = line["bound"]
            line["raised_by"] = ""
            if method in ("constraint", "attribute"):
                line["bound"], line["raised_by"] = fleet_floor(
                    row, horizon, base_year, ranges["existing"] + ranges["ext_min"]
                )
                if line["raised_by"] == "fleet_above_corridor":
                    logger.warning(
                        f"{name}: existing fleet {line['bound']:.2f} is above the "
                        f"corridor {line['corridor']:.2f}; the fleet is kept and "
                        "nothing is added (until F-OT-04)."
                    )
        lines.append(line)
        selections[name] = selection
    report = pd.DataFrame(lines)
    if report.empty:
        return report
    bound = report[~report["method"].isin(["calibration", "empty"])]
    messages = _conflicts(report[report["method"] != "calibration"], tol)
    for _, line in bound.iterrows():
        for name in constraint_names(line, line["name"]):
            if name in n.global_constraints.index:
                messages.append(
                    f"{name}: a GlobalConstraint of this name exists already."
                )
    if messages:
        raise ValueError(
            "Corridor register conflicts found before the solve:\n- "
            + "\n- ".join(messages)
        )
    report.attrs["selections"] = selections
    return report


def _both_directions(row) -> bool:
    """Whether a row bounds the net flow in both directions (``A<->B``)."""
    return row["accessor"] == "transmission" and BOTH_DIRECTIONS in row["location"]


def constraint_names(row, name: str) -> list[str]:
    """
    Constraint names of a register row: one, or two for ``A<->B`` flows.

    Parameters
    ----------
    row
        A register row.
    name
        The row name of the horizon (:func:`row_name`).

    Returns
    -------
    :
        ``[name]``, or ``[name + " ->", name + " <-"]`` for a flow bounded in
        both directions.
    """
    return [f"{name} ->", f"{name} <-"] if _both_directions(row) else [name]


def _constraint_parts(line, lhs) -> list:
    """Pairs of constraint name and left-hand side for one row."""
    names = constraint_names(line, line["name"])
    if len(names) == 2:
        return [(names[0], lhs), (names[1], -1 * lhs)]
    return [(names[0], lhs)]


def apply_corridors(
    n: pypsa.Network,
    register: pd.DataFrame,
    horizon: int,
    base_year: int,
    tol: float,
) -> pd.DataFrame:
    """
    Apply the rows of a horizon to the model of ``n``.

    Parameters
    ----------
    n
        The network with its Linopy model.
    register
        The validated register.
    horizon
        The planning horizon.
    base_year
        First planning horizon of the run.
    tol
        Tolerance of the static checks.

    Returns
    -------
    :
        The pre-solve report (see :func:`prepare_corridors`).
    """
    report = prepare_corridors(n, register, horizon, base_year, tol)
    if report.empty:
        logger.info(f"Corridor register has no bound for {horizon}.")
        return report
    selections = report.attrs["selections"]
    existing_names = set(n.model.constraints)
    for _, line in report.iterrows():
        if line["method"] in ("calibration", "empty"):
            continue
        row = line[KEY_COLUMNS]
        selection = selections[line["name"]]
        if line["method"] == "attribute":
            c, name = _attribute_target(n, row, selection, base_year)
            attr = NOMINAL[c]
            variable = n.model.variables[f"{c}-{attr}"]
            if line["sense"] == "max":
                n.components[c].static.at[name, f"{attr}_max"] = line["bound"]
                variable.upper.loc[{"name": name}] = line["bound"]
            else:
                n.components[c].static.at[name, f"{attr}_min"] = line["bound"]
                variable.lower.loc[{"name": name}] = line["bound"]
            continue

        sign = "<=" if line["sense"] == "max" else ">="
        lhs = build_expression(n, row, selection, base_year)
        if not isinstance(lhs, LinearExpression):
            raise ValueError(f"{line['name']}: the row has no variable to bound.")
        per_snapshot = line["scope"] == "snapshot"
        for name, expression in _constraint_parts(line, lhs):
            cname = (SNAPSHOT_PREFIX if per_snapshot else GLOBAL_PREFIX) + name
            if cname in existing_names:
                raise ValueError(f"{cname}: a constraint of this name exists already.")
            n.model.add_constraints(expression, sign, line["bound"], name=cname)
            if not per_snapshot:
                n.add(
                    "GlobalConstraint",
                    name,
                    sense=sign,
                    constant=line["bound"],
                    type="corridor",
                    carrier_attribute="",
                )
    with pd.option_context("display.max_rows", None, "display.width", 200):
        columns = [
            col
            for col in [
                "name",
                "method",
                "bound",
                "existing",
                "forced_build",
                "fid_vintages",
            ]
            if col in report
        ]
        logger.info(f"Corridor register, horizon {horizon}:\n{report[columns]}")
    return report


def check_corridors(
    n: pypsa.Network,
    register: pd.DataFrame,
    horizon: int,
    base_year: int,
    tol: float,
) -> pd.DataFrame:
    """
    Evaluate every row of a horizon on the solved network (F-SC-02-REQ-03 crit. 6).

    Parameters
    ----------
    n
        The solved network.
    register
        The validated register.
    horizon
        The planning horizon.
    base_year
        First planning horizon of the run.
    tol
        Allowed violation in the unit of the row.

    Returns
    -------
    :
        One line per row: key columns, ``horizon``, ``method``, ``bound``,
        ``value`` (worst snapshot at snapshot scope), ``slack`` (negative when
        violated), ``dual`` and ``violated``. Calibration rows carry the
        deviation of the value from the source as ``slack``.
    """
    column = str(horizon)
    lines = []
    for _, row in register[register[column].notna()].iterrows():
        selection = select(n, row)
        name = row_name(row, horizon)
        method = (
            "calibration"
            if horizon == base_year and not _is_base_year_bound(row)
            else "applied"
        )
        bound = float(row[column])
        value = build_expression(n, row, selection, base_year, solved=True)
        names = constraint_names(row, name)
        if len(names) == 2:
            signed = (
                value.loc[value.abs().idxmax()]
                if isinstance(value, pd.Series)
                else value
            )
            names = names[:1] if signed >= 0 else names[1:]
            value = abs(value)
        if isinstance(value, pd.Series):
            value = value.max() if row["sense"] == "max" else value.min()
        value = float(value)
        raised_by = ""
        if method == "applied" and row["accessor"] == "capacity":
            fleet = capacity_ranges(n, row, selection, base_year)
            bound, raised_by = fleet_floor(
                row, horizon, base_year, fleet["existing"] + fleet["ext_min"]
            )
        slack = bound - value if row["sense"] == "max" else value - bound
        dual = (
            n.global_constraints.at[names[0], "mu"]
            if names[0] in n.global_constraints.index
            else np.nan
        )
        lines.append(
            row[KEY_COLUMNS].to_dict()
            | {
                "horizon": horizon,
                "method": method,
                "corridor": float(row[column]),
                "raised_by": raised_by,
                "bound": bound,
                "value": value,
                "slack": slack,
                "dual": dual,
                "violated": method == "applied" and slack < -tol,
            }
        )
    return pd.DataFrame(
        lines,
        columns=KEY_COLUMNS
        + [
            "horizon",
            "method",
            "corridor",
            "raised_by",
            "bound",
            "value",
            "slack",
            "dual",
            "violated",
        ],
    )


def constraint_corridors(n: pypsa.Network, snakemake, investment_year: int) -> None:
    """
    Apply the corridor register to the model (entry of the solve step).

    Parameters
    ----------
    n
        The network with its Linopy model.
    snakemake
        The Snakemake object; reads ``input.corridors`` and ``params.corridors``
        (``enable``, ``tol``) and ``params.planning_horizons``.
    investment_year
        The planning horizon.
    """
    cfg = snakemake.params.corridors
    if not cfg["enable"]:
        logger.info("Corridor register disabled (mods.corridors.enable: false).")
        return
    horizons = [int(year) for year in snakemake.params.planning_horizons]
    register = read_register(snakemake.input.corridors, horizons)
    apply_corridors(n, register, investment_year, min(horizons), cfg["tol"])
