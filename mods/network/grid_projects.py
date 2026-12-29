# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Grid projects of the register in merged corridor assets (F-SC-06-REQ-02).

Every grid project of the register (power lines, DC links, methane, hydrogen
and CO2 pipelines) enters at compose, in every planning horizon at or after its
commissioning year. Projects are not separate components: they are merged
into the asset of their bus pair and carrier (decision Q14 A on PR #283).
Parallel assets between the same buses are hard for the solver, and an
extendable AC line at zero capacity would distort the angles of its parallel
lines.

- **Built capacity** (FID projects, and planned projects built in an earlier
  horizon) raises the nominal capacity and its minimum.
- **Remaining capacity** of the due planned projects raises the maximum of the
  corridor line (AC). For links it goes into one candidate link per corridor,
  ``"<technology> <bus0> <-> <bus1> projects"``, which carries the plan cost of
  its projects (criterion 8); hydrogen retrofits stay in the upstream asset.
  There are no candidate AC lines: an AC project between buses without a line
  is a new fixed line, a planned project included (decision D4 C on PR #285).
  A merged AC line keeps its technology cost: one line has one cost.
- **Identity**: the register reaches the solved network as the report table
  ``grid_projects`` (``REPORT_TABLES``). The compose step writes the
  per-horizon state, i.e. the asset and the capacity credited as built, added to
  the asset and offered to the optimizer for each project, to
  ``n.meta["grid_project_state"]``. :func:`allocate_grid_projects` turns a
  solved network into the capacity built per project (Q21 A).

Lines, DC links and methane pipelines are rebuilt from the base network in
every horizon, so their built project capacity is added again each time.
Hydrogen and CO2 pipelines are carried as vintages by ``add_brownfield``
(finite lifetime), so only capacity that is newly due is added.
"""

import logging

import numpy as np
import pandas as pd
import pypsa
from pypsa.descriptors import nominal_attrs
from snakemake.script import Snakemake

from mods.clustering.constants import DE5_GROUPS
from mods.constants import PROJECT_SECTORS
from mods.constraints.project_register import (
    capacity_in_model_units,
    included_statuses,
)

logger = logging.getLogger(__name__)

# carrier of the buses a grid technology connects
GRID_BUS_CARRIER = {
    "AC": "AC",
    "DC": "AC",
    "gas pipeline": "gas",
    "H2 pipeline": "H2",
    "H2 pipeline retrofitted": "H2",
    "CO2 pipeline": "co2 dense",
}
# technology-data row of the per-km cost of each grid technology (criterion 8)
GRID_COST = {
    "AC": "HVAC overhead",
    "DC": "HVDC overhead",
    "gas pipeline": "CH4 (g) pipeline",
    "H2 pipeline": "H2 (g) pipeline",
    "H2 pipeline retrofitted": "H2 (g) pipeline repurposed",
    "CO2 pipeline": "CO2 pipeline",
}
STATE_KEY = "grid_project_state"
STATE_COLUMNS = ["project_id", "component", "asset", "credited", "added", "offered"]
# line type of new AC lines: the 380 kV type of lines.types in
# config.default.yaml, which the base network gives every 380 kV line
NEW_LINE_TYPE = "Al/St 240/40 4-bundle 380.0"
NUTS1_TO_DE5 = {nuts1: de5 for de5, codes in DE5_GROUPS.items() for nuts1 in codes}


def resolve_location(code: str, locations: pd.Index | list[str]) -> str:
    """
    Model location of a register location code (decision Q22 A on PR #283).

    A NUTS code resolves to the one location that is a prefix of it:
    ``AT332`` gives ``AT332`` (AT35) or ``AT33`` (AT10), ``CZ020`` gives
    ``CZ``. In the DE5 clusterings, German codes resolve through
    :data:`mods.clustering.constants.DE5_GROUPS` (NUTS 1 to macro region).
    An exact location label, such as an island node ``IT1``, resolves to
    itself.

    Parameters
    ----------
    code
        The register location.
    locations
        The bus locations of the network.

    Returns
    -------
    :
        The matching location.

    Raises
    ------
    ValueError
        If no location or more than one matches.
    """
    locations = set(locations)
    code = str(code)
    if code in locations:
        return code
    german = {loc for loc in locations if loc.startswith("DE")}
    if code.startswith("DE") and german and german <= set(DE5_GROUPS):
        matches = [NUTS1_TO_DE5[code[:3]]] if code[:3] in NUTS1_TO_DE5 else []
        matches = [loc for loc in matches if loc in locations]
    else:
        matches = [loc for loc in locations if code.startswith(loc)]
    if len(matches) != 1:
        raise ValueError(
            f"Location {code!r} resolves to {sorted(matches)} instead of one bus "
            "location; give a NUTS code (NUTS 3 in Austria) or the node label."
        )
    return matches[0]


def due_grid_projects(
    register: pd.DataFrame, horizon: int, config: dict
) -> pd.DataFrame:
    """
    Grid projects that exist in ``horizon``.

    Parameters
    ----------
    register
        The project register.
    horizon
        The planning horizon being composed.
    config
        ``mods.projects``.

    Returns
    -------
    :
        Grid projects that are not brownfield, are commissioned at or before
        ``horizon`` and have a status the sector includes (criterion 4), sorted
        by commissioning year and ``project_id``.
    """
    if register.empty:
        return register
    grid = register.query(
        "`class` == 'grid' and not brownfield and commissioning_year <= @horizon",
        engine="python",
    )
    sector = grid["technology"].map(PROJECT_SECTORS)
    included = pd.Series(
        [
            status in included_statuses(config, s)
            for status, s in zip(grid["status"], sector)
        ],
        index=grid.index,
        dtype=bool,
    )
    return grid[included].sort_values(["commissioning_year", "project_id"])


def _bus(n: pypsa.Network, code: str, carrier: str) -> str:
    """Bus of a carrier at the location a register code resolves to."""
    buses = n.buses[n.buses["carrier"] == carrier]
    location = resolve_location(code, buses["location"].dropna().unique())
    match = buses.index[buses["location"] == location]
    if len(match) != 1:
        raise ValueError(
            f"Location {location!r} has {list(match)} buses of carrier {carrier!r}."
        )
    return match[0]


def corridor_asset(
    n: pypsa.Network, project: pd.Series, bus0: str, bus1: str
) -> str | None:
    """
    The asset of a project's bus pair and carrier.

    Parameters
    ----------
    n
        The pre-network.
    project
        A register record.
    bus0, bus1
        Buses of the two project locations.

    Returns
    -------
    :
        The line of the bus pair (the largest one if there are parallel lines),
        or the extendable link of the carrier (else the largest link), or
        ``None`` for a corridor without an asset.
    """
    c = "Line" if project["technology"] == "AC" else "Link"
    static = n.components[c].static
    pair = ((static["bus0"] == bus0) & (static["bus1"] == bus1)) | (
        (static["bus0"] == bus1) & (static["bus1"] == bus0)
    )
    if c == "Link":
        pair &= static["carrier"] == project["technology"]
    assets = static[pair]
    if assets.empty:
        return None
    nominal = nominal_attrs[c]
    extendable = assets[assets[f"{nominal}_extendable"]]
    pool = extendable if not extendable.empty else assets
    return pool[nominal].idxmax()


def _length(n: pypsa.Network, bus0: str, bus1: str, length_factor: float) -> float:
    """Haversine distance between two buses times the length factor, in km."""
    x0, y0, x1, y1 = np.radians(
        [n.buses.at[bus0, "x"], n.buses.at[bus0, "y"]]
        + [n.buses.at[bus1, "x"], n.buses.at[bus1, "y"]]
    )
    a = (
        np.sin((y1 - y0) / 2) ** 2
        + np.cos(y0) * np.cos(y1) * np.sin((x1 - x0) / 2) ** 2
    )
    return float(2 * 6371 * np.arcsin(np.sqrt(a)) * length_factor)


def project_capital_cost(
    projects: pd.DataFrame, capacity: pd.Series, length: float, costs: pd.DataFrame
) -> float:
    """
    Annualized cost per MW of the candidate capacity of a corridor (criterion 8).

    A project with a published plan cost carries that cost as its total,
    annualized with the ratio of ``capital_cost`` to ``investment`` of its
    technology. A project without one costs the per-km cost of its technology
    times the corridor length. Several candidates give their capacity-weighted
    mean.

    Parameters
    ----------
    projects
        Candidate projects of one corridor.
    capacity
        Their candidate capacity in MW, indexed like ``projects``.
    length
        Corridor length in km.
    costs
        Processed technology costs, indexed by technology.

    Returns
    -------
    :
        The capital cost in EUR/MW/a.
    """
    row = costs.loc[projects["technology"].map(GRID_COST)]
    per_km = row["capital_cost"].to_numpy() * length
    annual = (row["capital_cost"] / row["investment"]).to_numpy()
    plan = pd.to_numeric(projects["cost"], errors="coerce").to_numpy()
    full = capacity_in_model_units(projects).to_numpy()
    cost = np.where(np.isnan(plan), per_km, plan * annual / full)
    return float(np.average(cost, weights=capacity.to_numpy()))


def _set_bounds(
    static: pd.DataFrame, asset: str, nominal: str, added: float, offered: float
) -> None:
    """
    Add built capacity to an asset and offer more capacity on top.

    The minimum is at least the new nominal capacity; under brownfield it
    already holds the previous optimum, which includes earlier projects. An
    extendable asset keeps a larger maximum (a later freeze trims it); a fixed
    asset gets exactly its minimum plus the offered capacity.
    """
    static.at[asset, nominal] += added
    floor = max(static.at[asset, f"{nominal}_min"], static.at[asset, nominal])
    static.at[asset, f"{nominal}_min"] = floor
    if static.at[asset, f"{nominal}_extendable"]:
        static.at[asset, f"{nominal}_max"] = max(
            static.at[asset, f"{nominal}_max"], floor + offered
        )
    elif offered > 0:
        static.at[asset, f"{nominal}_max"] = floor + offered
        static.at[asset, f"{nominal}_extendable"] = True


def _scale_line(static: pd.DataFrame, line: str, before: float) -> None:
    """Keep the impedance per MW of a line whose capacity grew (Q16 A)."""
    after = static.at[line, "s_nom"]
    if before > 0 and after > before:
        for attr in ("x", "r"):
            static.at[line, attr] *= before / after
        static.at[line, "num_parallel"] *= after / before


def add_grid_projects(
    n: pypsa.Network,
    register: pd.DataFrame,
    horizon: int,
    previous: int | None,
    built: pd.Series,
    config: dict,
    costs: pd.DataFrame,
    length_factor: float,
    h2_retrofit_ratio: float,
    s_max_pu: float,
) -> pd.DataFrame:
    """
    Merge the due grid projects into the corridor assets of ``horizon``.

    Parameters
    ----------
    n
        The pre-network, modified in place.
    register
        The project register.
    horizon
        The planning horizon being composed.
    previous
        The planning horizon before it, ``None`` in the base year.
    built
        Capacity in MW built per planned project in earlier horizons
        (:func:`allocate_grid_projects` of the previous solved network).
    config
        ``mods.projects``.
    costs
        Processed technology costs, indexed by technology.
    length_factor
        ``lines.length_factor`` for new link corridors.
    h2_retrofit_ratio
        ``sector.H2_retrofit_capacity_per_CH4``.
    s_max_pu
        ``lines.s_max_pu`` for new AC lines.

    Returns
    -------
    :
        The state per project: asset, component, capacity counted as built
        (``fixed``) and capacity offered to the optimizer (``offered``).
    """
    projects = due_grid_projects(register, horizon, config)
    capacity = capacity_in_model_units(projects)
    rows = []
    for (technology, loc0, loc1), group in projects.groupby(
        [
            projects["technology"],
            projects[["location0", "location1"]].astype(str).min(axis=1),
            projects[["location0", "location1"]].astype(str).max(axis=1),
        ],
        sort=False,
    ):
        carrier = GRID_BUS_CARRIER[technology]
        bus0, bus1 = _bus(n, loc0, carrier), _bus(n, loc1, carrier)
        if bus0 == bus1:
            logger.info(
                f"Grid projects {list(group['project_id'])}: both ends in {bus0}, "
                "intra-region, no capacity."
            )
            continue
        c = "Line" if technology == "AC" else "Link"
        nominal = nominal_attrs[c]
        asset = corridor_asset(n, group.iloc[0], bus0, bus1)
        static = n.components[c].static
        vintage = asset is not None and np.isfinite(static.at[asset, "lifetime"])
        # no candidate AC lines: an unbuilt line would still force equal voltage
        # angles at its buses; without a line, planned projects are fixed too
        new_line = c == "Line" and asset is None
        credited, added, offered = {}, {}, {}
        for idx, project in group.iterrows():
            pid, full = project["project_id"], capacity[idx]
            new = previous is None or project["commissioning_year"] > previous
            if project["status"] == "FID" or new_line:
                credited[pid], offered[pid] = full, 0.0
            else:
                credited[pid] = min(float(built.get(pid, 0.0)), full)
                offered[pid] = full - credited[pid]
            # vintage carriers carry what an earlier horizon built themselves
            carried = vintage and not (project["status"] == "FID" and new)
            added[pid] = 0.0 if carried else credited[pid]
        added_total, offered_total = sum(added.values()), sum(offered.values())
        # links: the remaining capacity goes into a candidate link with the plan
        # cost (criterion 8); retrofits stay in the upstream asset, whose
        # constraint pairs methane and hydrogen links by position
        if new_line:
            asset_of = _add_project_line(
                n, group, bus0, bus1, added, costs, length_factor, s_max_pu
            )
        elif c == "Link" and (
            asset is None
            or (offered_total > 0 and technology != "H2 pipeline retrofitted")
        ):
            asset_of = _add_candidate_link(
                n, group, asset, bus0, bus1, added_total, offered, costs, length_factor
            )
        else:
            before = static.at[asset, nominal]
            _set_bounds(static, asset, nominal, added_total, offered_total)
            if c == "Line":
                _scale_line(static, asset, before)
            asset_of = asset
        if technology == "H2 pipeline retrofitted" and h2_retrofit_ratio > 0:
            # methane pipelines are rebuilt every horizon: remove all converted
            _retire_methane(n, bus0, bus1, sum(credited.values()) / h2_retrofit_ratio)
        for pid in group["project_id"]:
            rows.append([pid, c, asset_of, credited[pid], added[pid], offered[pid]])
    state = pd.DataFrame(rows, columns=STATE_COLUMNS)
    logger.info(
        f"Grid projects in {horizon}: {len(state)} projects, "
        f"{state['credited'].sum():.0f} MW built, "
        f"{state['offered'].sum():.0f} MW offered."
    )
    return state


def _add_project_line(
    n: pypsa.Network,
    group: pd.DataFrame,
    bus0: str,
    bus1: str,
    added: dict[str, float],
    costs: pd.DataFrame,
    length_factor: float,
    s_max_pu: float,
) -> str:
    """
    Add a fixed AC line for the projects between buses without a line.

    The line has the 380 kV type, as many circuits as its capacity needs and
    the reactance of that type and its length. It carries the plan cost of its
    projects, or the technology cost per km without one (criterion 8).
    """
    s_nom = sum(added.values())
    name = f"AC {bus0} <-> {bus1} projects"
    line_type = n.line_types.loc[NEW_LINE_TYPE]
    v_nom = 380.0
    num_parallel = s_nom / (np.sqrt(3) * v_nom * line_type["i_nom"])
    length = _length(n, bus0, bus1, length_factor)
    n.add(
        "Line",
        name,
        bus0=bus0,
        bus1=bus1,
        carrier="AC",
        type=NEW_LINE_TYPE,
        v_nom=v_nom,
        num_parallel=num_parallel,
        length=length,
        x=line_type["x_per_length"] * length / num_parallel,
        r=line_type["r_per_length"] * length / num_parallel,
        s_nom=s_nom,
        s_nom_min=s_nom,
        s_nom_max=s_nom,
        s_nom_extendable=False,
        s_max_pu=s_max_pu,
        capital_cost=project_capital_cost(
            group, group["project_id"].map(added), length, costs
        ),
        lifetime=np.inf,
    )
    logger.info(f"Grid projects: new AC line {name} with {s_nom:.0f} MW.")
    return name


def check_project_rounding(projects: dict, solving_options: dict) -> None:
    """
    Fail if the project rounding and the upstream unit rounding are both on.

    Parameters
    ----------
    projects
        ``mods.projects``.
    solving_options
        ``solving.options``.

    Raises
    ------
    ValueError
        If ``mods.projects.rounding.enable`` is set while iterations run with
        ``post_discretization.enable``.
    """
    rounding = projects.get("rounding", {}).get("enable", False)
    upstream = not solving_options.get("skip_iterations", False) and (
        solving_options.get("post_discretization", {}).get("enable", False)
    )
    if projects["enable"] and rounding and upstream:
        raise ValueError(
            "mods.projects.rounding.enable and solving.options.post_discretization."
            "enable are both on with skip_iterations: false. The upstream step "
            "rounds every extendable line and DC link to multiples of one unit "
            "size per carrier and fixes it in the last iteration, so the "
            "project rounding finds no expansion left to round, and merged "
            "corridor assets are rounded as a whole instead of per project "
            "(F-SC-06-REQ-02). Switch one of them off."
        )


def _add_candidate_link(
    n: pypsa.Network,
    group: pd.DataFrame,
    asset: str | None,
    bus0: str,
    bus1: str,
    added: float,
    offered: dict,
    costs: pd.DataFrame,
    length_factor: float,
) -> str:
    """
    Add the link that takes the candidate capacity of a link corridor.

    Built capacity goes into the existing asset if there is one, else into
    the new link as its minimum. The new link costs the plan cost of its
    candidates (criterion 8) and has an infinite lifetime, so it is created
    anew in every horizon.

    Returns
    -------
    :
        Name of the new link.
    """
    technology = group["technology"].iloc[0]
    name = f"{technology} {bus0} <-> {bus1} projects"
    links = n.links
    if asset is not None:
        length = float(links.at[asset, "length"])
        p_min_pu = float(links.at[asset, "p_min_pu"])
        efficiency = float(links.at[asset, "efficiency"])
        if added > 0:
            _set_bounds(links, asset, "p_nom", added, 0.0)
            added = 0.0
    else:
        length = _length(n, bus0, bus1, length_factor)
        p_min_pu, efficiency = (0.0 if technology == "CO2 pipeline" else -1.0), 1.0
    candidates = pd.Series(offered).reindex(group["project_id"]).set_axis(group.index)
    total = float(candidates.sum())
    cost = (
        project_capital_cost(
            group[candidates > 0], candidates[candidates > 0], length, costs
        )
        if total > 0
        else 0.0
    )
    n.add(
        "Link",
        name,
        bus0=bus0,
        bus1=bus1,
        carrier=technology,
        p_nom=added,
        p_nom_min=added,
        p_nom_max=added + total,
        p_nom_extendable=total > 0,
        p_min_pu=p_min_pu,
        efficiency=efficiency,
        length=length,
        capital_cost=cost,
        build_year=int(group["commissioning_year"].max()),
        lifetime=np.inf,
    )
    return name


def _retire_methane(n: pypsa.Network, bus0: str, bus1: str, capacity: float) -> None:
    """Remove the methane capacity a hydrogen repurposing project converts (c6)."""
    if capacity <= 0:
        return
    gas0 = bus0.replace("H2", "gas")
    gas1 = bus1.replace("H2", "gas")
    links = n.links
    legs = links.index[
        (links["carrier"] == "gas pipeline")
        & (
            ((links["bus0"] == gas0) & (links["bus1"] == gas1))
            | ((links["bus0"] == gas1) & (links["bus1"] == gas0))
        )
    ]
    if legs.empty:
        raise ValueError(
            f"Repurposing between {bus0} and {bus1}: no methane pipeline to convert."
        )
    leg = links.loc[legs, "p_nom"].idxmax()
    for attr in ("p_nom", "p_nom_min", "p_nom_max"):
        links.at[leg, attr] = max(links.at[leg, attr] - capacity, 0.0)


def freeze_grid(
    n: pypsa.Network, horizon: int, config: dict, state: pd.DataFrame
) -> list[str]:
    """
    No grid capacity except through projects up to the last restricted year (c5).

    Applies to the sectors with ``grid_freeze: true``. The methane grid has
    its own freeze (F-GG-02, ``fix_gas_grid_capacity``) and is skipped here.
    Every extendable line or link of a frozen sector's grid technologies is
    limited to its minimum plus the capacity offered to its projects.

    Parameters
    ----------
    n
        The pre-network, modified in place.
    horizon
        The planning horizon being composed.
    config
        ``mods.projects``.
    state
        The project state of :func:`add_grid_projects`.

    Returns
    -------
    :
        The frozen sectors.
    """
    frozen = []
    offered = state.groupby("asset")["offered"].sum()
    for sector, cfg in config["sectors"].items():
        if sector == "methane" or not cfg.get("grid_freeze", False):
            continue
        last = config[
            "last_restricted_year_co2" if sector == "co2" else "last_restricted_year"
        ]
        if horizon > last:
            continue
        technologies = [t for t, s in PROJECT_SECTORS.items() if s == sector]
        for c, carriers in (("Line", ["AC"]), ("Link", technologies)):
            if c == "Line" and "AC" not in technologies:
                continue
            static = n.components[c].static
            nominal = nominal_attrs[c]
            # every line is AC; links are selected by their grid carrier
            grid = (
                static["carrier"].isin(set(carriers) & set(GRID_BUS_CARRIER))
                if c == "Link"
                else True
            )
            ext = static.index[static[f"{nominal}_extendable"] & grid]
            static.loc[ext, f"{nominal}_max"] = static.loc[
                ext, f"{nominal}_min"
            ] + offered.reindex(ext).fillna(0.0)
        frozen.append(sector)
    if frozen:
        logger.info(f"Grid frozen except projects in {horizon}: {frozen}.")
    return frozen


def allocate_grid_projects(n: pypsa.Network) -> pd.Series:
    """
    Capacity built per grid project up to the horizon of a solved network.

    Reads ``n.meta["grid_project_state"]``. Credited capacity counts as built;
    the expansion of each asset above its nominal capacity goes to its
    offered projects in the order of the state table (commissioning year,
    then ``project_id``) up to their offered capacity.

    Parameters
    ----------
    n
        A solved network.

    Returns
    -------
    :
        Built capacity in MW per ``project_id``; empty without projects.
    """
    state = state_table(n)
    if state.empty:
        return pd.Series(dtype=float, name="built")
    built = state.set_index("project_id")["credited"].astype(float)
    for (c, asset), group in state.groupby(["component", "asset"], sort=False):
        nominal = nominal_attrs[c]
        static = n.components[c].static
        if asset not in static.index:
            continue
        expansion = max(
            static.at[asset, f"{nominal}_opt"] - static.at[asset, nominal], 0.0
        )
        for _, row in group.iterrows():
            share = min(expansion, row["offered"])
            built[row["project_id"]] += share
            expansion -= share
    return built.rename("built")


def round_grid_projects(n: pypsa.Network, config: dict) -> bool:
    """
    Round the planned grid projects of a solved network to zero or full capacity.

    The expansion of each corridor asset is allocated to its offered projects in
    the order of the state table. A project whose share reaches ``threshold``
    times its offered capacity is built in full, otherwise not at all
    (F-SC-06-REQ-02 criterion 3). The asset is then fixed at its optimized
    capacity with the shares replaced by the rounded values, and the state
    credits the rounded capacity. The caller solves the network once more.

    Parameters
    ----------
    n
        A solved network, modified in place.
    config
        ``mods.projects``; reads ``enable`` and ``rounding``.

    Returns
    -------
    :
        ``True`` if an asset was fixed and the network has to be solved again.
    """
    rounding = config.get("rounding", {})
    if not (config["enable"] and rounding.get("enable", False)):
        return False
    state = state_table(n)
    if state.empty or not (state["offered"] > 0).any():
        return False
    threshold = float(rounding["threshold"])
    for (c, asset), group in state[state["offered"] > 0].groupby(
        ["component", "asset"], sort=False
    ):
        nominal = nominal_attrs[c]
        static = n.components[c].static
        optimal = static.at[asset, f"{nominal}_opt"]
        expansion = max(optimal - static.at[asset, nominal], 0.0)
        shares, rounded = 0.0, 0.0
        for idx, row in group.iterrows():
            share = min(expansion, row["offered"])
            expansion -= share
            full = row["offered"] if share >= threshold * row["offered"] else 0.0
            shares += share
            rounded += full
            state.at[idx, "credited"] += full
            state.at[idx, "offered"] = 0.0
            logger.info(
                f"Grid project {row['project_id']}: {share:.0f} of "
                f"{row['offered']:.0f} MW optimal, rounded to {full:.0f} MW."
            )
        fixed = optimal - shares + rounded
        for attr in (nominal, f"{nominal}_min", f"{nominal}_max"):
            static.at[asset, attr] = fixed
        static.at[asset, f"{nominal}_extendable"] = False
    n.meta[STATE_KEY] = state.to_dict(orient="tight")
    return True


def state_table(n: pypsa.Network) -> pd.DataFrame:
    """
    The grid project state written at compose.

    Parameters
    ----------
    n
        A composed or solved network.

    Returns
    -------
    :
        The table of :func:`add_grid_projects`; empty if there is none.
    """
    table = n.meta.get(STATE_KEY)
    if not table:
        return pd.DataFrame(columns=STATE_COLUMNS)
    return pd.DataFrame.from_dict(table, orient="tight").reset_index(drop=True)


def add_register_grid_projects(n: pypsa.Network, snakemake: Snakemake) -> None:
    """
    Merge the grid projects of the register into ``n`` (F-SC-06-REQ-02).

    Returns early when ``mods.projects.enable`` is false.

    Parameters
    ----------
    n
        The pre-network, modified in place.
    snakemake
        The Snakemake object; reads ``input.projects``, ``input.tech_costs``,
        ``input.network_previous`` (brownfield horizons),
        ``params.mods["projects"]``, ``params.planning_horizons``,
        ``params.grid_projects`` and ``wildcards.horizon``.
    """
    config = snakemake.params.mods["projects"]
    if not config["enable"]:
        logger.info("Skipping grid projects: mods.projects.enable is false.")
        return
    horizon = int(snakemake.wildcards.horizon)
    horizons = sorted(int(year) for year in snakemake.params.planning_horizons)
    earlier = [year for year in horizons if year < horizon]
    previous = earlier[-1] if earlier else None
    register = pd.read_csv(snakemake.input.projects)
    built = pd.Series(dtype=float)
    # Namedlist: `in` tests the values, so ask for the attribute
    if previous is not None and hasattr(snakemake.input, "network_previous"):
        built = allocate_grid_projects(pypsa.Network(snakemake.input.network_previous))
    costs = pd.read_csv(snakemake.input.tech_costs, index_col=0)
    params = snakemake.params.grid_projects
    state = add_grid_projects(
        n,
        register,
        horizon,
        previous,
        built,
        config,
        costs,
        params["length_factor"],
        params["h2_retrofit_capacity_per_ch4"],
        params["s_max_pu"],
    )
    freeze_grid(n, horizon, config, state)
    n.meta[STATE_KEY] = state.to_dict(orient="tight")
