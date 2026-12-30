# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests of the grid projects in merged corridor assets (F-SC-06-REQ-02)."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pypsa
import pytest

from evals.utils import get_grid_projects_built
from mods.constraints.project_register import (
    PROJECT_REGISTER_COLUMNS,
    build_register,
    empty_register,
    projects_in_grid_snapshot,
)
from mods.network.grid_projects import (
    STATE_KEY,
    add_grid_projects,
    add_register_grid_projects,
    allocate_grid_projects,
    check_project_rounding,
    due_grid_projects,
    freeze_grid,
    resolve_location,
    round_grid_projects,
)
from mods.network.upstream_projects import (
    check_base_grid_not_under_construction,
    filter_transmission_projects,
)
from mods.utils import REPORT_TABLE_READERS

BASE_YEAR = 2025
HORIZONS = [2025, 2030, 2035]
NO_OVERRIDES = pd.DataFrame(columns=["project_id", "field", "value", "reference"])
SECTORS = ("electricity", "methane", "hydrogen", "co2")
CONFIG = {
    "enable": True,
    "last_restricted_year": 2040,
    "last_restricted_year_co2": 2035,
    "nuclear_from_projects": False,
    "sectors": {
        s: {"bounds": True, "under_discussion": False, "grid_freeze": False}
        for s in SECTORS
    },
}
COSTS = pd.DataFrame(
    {"capital_cost": [70.0, 90.0, 40.0, 13.0, 8.0, 170.0]},
    index=[
        "HVAC overhead",
        "HVDC overhead",
        "H2 (g) pipeline",
        "H2 (g) pipeline repurposed",
        "CH4 (g) pipeline",
        "CO2 pipeline",
    ],
).assign(investment=lambda df: df["capital_cost"] * 10.0)
NO_BUILT = pd.Series(dtype=float)


def config(sector: str | None = None, **changes) -> dict:
    """CONFIG with changes to one sector."""
    sectors = {s: dict(cfg) for s, cfg in CONFIG["sectors"].items()}
    if sector:
        sectors[sector] |= changes
    return CONFIG | {"sectors": sectors}


def record(**overrides) -> dict:
    base = {
        "project_id": "G1",
        "name": "Line 1",
        "class": "grid",
        "technology": "AC",
        "component": "Line",
        "location": "",
        "location0": "AT111",
        "location1": "AT112",
        "capacity": 1000.0,
        "unit": "MW",
        "commissioning_year": 2028,
        "cost": np.nan,
        "source": "APG",
        "edition": "2025",
        "source_status": "under_construction",
    }
    return base | overrides


def register(*rows, snapshot: int | None = None) -> pd.DataFrame:
    return build_register(
        [pd.DataFrame(list(rows), columns=PROJECT_REGISTER_COLUMNS)],
        NO_OVERRIDES,
        BASE_YEAR,
        grid_snapshot_year=snapshot,
    )


def network() -> pypsa.Network:
    """AT111, AT112 and DE2 with AC, H2 and gas buses, one line and pipelines."""
    n = pypsa.Network()
    n.set_snapshots(pd.RangeIndex(2, name="snapshot"))
    n.add("Carrier", ["AC", "DC", "H2", "gas", "H2 pipeline", "gas pipeline"])
    nodes = ["AT111", "AT112", "DE2"]
    coords = {"AT111": (16.4, 48.2), "AT112": (16.0, 47.8), "DE2": (11.6, 48.1)}
    for carrier, suffix in (("AC", ""), ("H2", " H2"), ("gas", " gas")):
        n.add(
            "Bus",
            [f"{node}{suffix}" for node in nodes],
            carrier=carrier,
            location=nodes,
            x=[coords[node][0] for node in nodes],
            y=[coords[node][1] for node in nodes],
        )
    n.add(
        "Line",
        "L1",
        bus0="AT111",
        bus1="AT112",
        s_nom=2000.0,
        s_nom_min=2000.0,
        s_nom_max=22000.0,
        s_nom_extendable=True,
        x=10.0,
        r=1.0,
        num_parallel=2.0,
        length=50.0,
        capital_cost=3500.0,
    )
    n.add(
        "Link",
        "gas pipeline AT111 -> DE2",
        bus0="AT111 gas",
        bus1="DE2 gas",
        carrier="gas pipeline",
        p_nom=5000.0,
        p_min_pu=-1.0,
        length=300.0,
        lifetime=np.inf,
    )
    n.add(
        "Link",
        "H2 pipeline AT111 -> DE2-2030",
        bus0="AT111 H2",
        bus1="DE2 H2",
        carrier="H2 pipeline",
        p_nom_extendable=True,
        p_min_pu=-1.0,
        length=300.0,
        capital_cost=12000.0,
        lifetime=50.0,
        build_year=2030,
    )
    return n


def merge(n, reg, horizon=2030, previous=2025, built=NO_BUILT, cfg=CONFIG):
    return add_grid_projects(
        n, reg, horizon, previous, built, cfg, COSTS, 1.25, 0.6, 0.7
    )


# --- location resolution (decision Q22 A) -----------------------------------


@pytest.mark.parametrize(
    ("code", "locations", "expected"),
    [
        ("AT332", ["AT331", "AT332", "DE2"], "AT332"),
        ("AT332", ["AT32", "AT33", "DE2"], "AT33"),
        ("CZ020", ["AT33", "CZ"], "CZ"),
        ("DE300", ["DEH", "DEJ", "DEK", "DEL", "DEM"], "DEL"),
        ("DE300", ["DE1", "DE2", "DE3", "DE4", "DE5", "DE6", "DEA", "DEG"], "DE3"),
        ("IT1", ["IT0", "IT1"], "IT1"),
    ],
    ids=["AT35", "AT10", "country", "DE5 via groups", "DE16 by prefix", "island"],
)
def test_location_resolves_for_every_supported_clustering(code, locations, expected):
    assert resolve_location(code, locations) == expected


@pytest.mark.parametrize("code", ["ITC11", "AT1"], ids=["island country", "coarse"])
def test_unresolved_location_fails(code):
    with pytest.raises(ValueError, match=f"Location '{code}' resolves to"):
        resolve_location(code, ["IT0", "IT1", "AT11", "AT12"])


# --- register cutoff at the OSM snapshot (decision Q13 A) --------------------


def test_grid_project_up_to_the_snapshot_year_is_brownfield():
    reg = register(
        record(commissioning_year=2026),
        record(
            project_id="N1",
            **{"class": "non-grid"},
            technology="ror",
            component="Generator",
            location="AT11",
            location0="",
            location1="",
            commissioning_year=2026,
        ),
        snapshot=2026,
    )
    assert reg.set_index("project_id")["brownfield"].to_dict() == {
        "G1": True,
        "N1": False,
    }
    assert list(projects_in_grid_snapshot(reg, BASE_YEAR)["project_id"]) == ["G1"]


def test_grid_project_after_the_snapshot_year_is_a_project():
    reg = register(record(commissioning_year=2027), snapshot=2026)
    assert not reg["brownfield"].any()
    assert projects_in_grid_snapshot(reg, BASE_YEAR).empty


# --- merging into corridor assets (criteria 1-4, Q14 A) ----------------------


def test_fid_ac_project_raises_the_corridor_line():
    """Criteria 1, 2: built capacity is fixed in the merged line."""
    n = network()
    state = merge(n, register(record()))
    line = n.lines.loc["L1"]
    assert line["s_nom"] == 3000.0
    assert line["s_nom_min"] == 3000.0
    assert line["x"] == pytest.approx(10.0 * 2000 / 3000)
    assert line["num_parallel"] == pytest.approx(3.0)
    assert state.set_index("project_id").loc[
        "G1", ["asset", "credited", "offered"]
    ].tolist() == ["L1", 1000.0, 0.0]


def test_planned_ac_project_raises_the_maximum_only():
    """Criterion 3: extendable between zero and the project capacity."""
    n = network()
    state = merge(n, register(record(source_status="in_permitting")))
    line = n.lines.loc["L1"]
    assert line["s_nom"] == 2000.0
    assert line["s_nom_min"] == 2000.0
    assert line["s_nom_max"] >= 3000.0
    assert state["offered"].tolist() == [1000.0]


def test_project_exists_only_from_its_commissioning_year():
    """Criterion 1."""
    n = network()
    state = merge(n, register(record(commissioning_year=2033)))
    assert state.empty
    assert n.lines.at["L1", "s_nom"] == 2000.0


@pytest.mark.parametrize(("included", "count"), [(False, 0), (True, 1)])
def test_under_discussion_project_only_when_the_sector_includes_it(included, count):
    """Criterion 4."""
    reg = register(record(source_status="under_consideration"))
    cfg = config("electricity", under_discussion=included)
    assert len(due_grid_projects(reg, 2030, cfg)) == count


def test_planned_ac_project_without_a_line_is_a_new_fixed_line():
    """Criterion 9: no candidate AC lines, so it is fixed in every horizon."""
    reg = register(record(location1="DE212", source_status="in_permitting"))
    for horizon, previous in ((2030, 2025), (2035, 2030)):
        n = network()
        state = merge(n, reg, horizon, previous)
        line = n.lines.loc["AC AT111 <-> DE2 projects"]
        assert not line["s_nom_extendable"]
        assert line["s_nom"] == line["s_nom_min"] == line["s_nom_max"] == 1000.0
        assert line["s_max_pu"] == 0.7
        # criterion 8: without a plan cost, the cost per km of its class
        assert line["capital_cost"] == pytest.approx(70.0 * line["length"])
        assert state[["credited", "offered"]].values.tolist() == [[1000.0, 0.0]]


def test_new_fixed_line_carries_the_plan_cost_of_its_project():
    """Criterion 8: the annualized plan cost is the total, whatever the length."""
    n = network()
    merge(n, register(record(location1="DE212", capacity=500.0, cost=1e6)))
    line = n.lines.loc["AC AT111 <-> DE2 projects"]
    # COSTS: capital_cost / investment = 0.1
    assert line["capital_cost"] * line["s_nom"] == pytest.approx(1e5)


def test_fid_ac_project_without_a_line_is_a_new_fixed_line():
    """Criterion 9: a known line with its capacity and reactance."""
    n = network()
    state = merge(n, register(record(location1="DE212", capacity=1698.0)))
    line = n.lines.loc["AC AT111 <-> DE2 projects"]
    assert not line["s_nom_extendable"]
    assert line["s_nom"] == line["s_nom_min"] == line["s_nom_max"] == 1698.0
    assert line["num_parallel"] == pytest.approx(1.0, rel=1e-3)
    assert line["x"] == pytest.approx(0.246 * line["length"], rel=1e-3)
    assert state["asset"].tolist() == ["AC AT111 <-> DE2 projects"]


@pytest.mark.parametrize(
    ("skip_iterations", "upstream", "rounding", "fails"),
    [
        (False, True, True, True),
        (True, True, True, False),
        (False, False, True, False),
        (False, True, False, False),
    ],
)
def test_project_rounding_excludes_upstream_rounding(
    skip_iterations, upstream, rounding, fails
):
    """Decision Q24 B: one setting per purpose, both at once fail."""
    projects = {"enable": True, "rounding": {"enable": rounding, "threshold": 0.3}}
    options = {
        "skip_iterations": skip_iterations,
        "post_discretization": {"enable": upstream},
    }
    if fails:
        with pytest.raises(ValueError, match="Switch one of them off"):
            check_project_rounding(projects, options)
    else:
        check_project_rounding(projects, options)


def test_project_inside_one_bus_adds_nothing():
    n = network()
    state = merge(n, register(record(location0="AT111", location1="AT1119")))
    assert state.empty
    assert n.lines.at["L1", "s_nom"] == 2000.0


def test_dc_project_on_a_new_corridor_gets_a_candidate_link_with_its_plan_cost():
    """Criteria 1, 3, 8: published plan cost, annualized."""
    n = network()
    reg = register(
        record(
            technology="DC",
            component="Link",
            location1="DE212",
            source_status="in_permitting",
            cost=2.0e9,
        )
    )
    state = merge(n, reg)
    name = "DC AT111 <-> DE2 projects"
    link = n.links.loc[name]
    assert link["p_nom_extendable"]
    assert (link["p_nom_min"], link["p_nom_max"]) == (0.0, 1000.0)
    # plan cost per MW times the ratio of capital_cost to investment (0.1)
    assert link["capital_cost"] == pytest.approx(2.0e9 / 1000.0 * 0.1)
    assert link["length"] > 0
    assert state["asset"].tolist() == [name]


def test_project_without_plan_cost_costs_its_class_per_km():
    """Criterion 8: per-km cost times the corridor length."""
    n = network()
    reg = register(
        record(
            technology="gas pipeline",
            component="Link",
            location1="DE212",
            source_status="in_permitting",
        )
    )
    merge(n, reg)
    link = n.links.loc["gas pipeline AT111 gas <-> DE2 gas projects"]
    assert link["capital_cost"] == pytest.approx(8.0 * 300.0)


def test_fid_project_on_a_vintage_carrier_enters_once():
    """Hydrogen pipelines are carried by add_brownfield: no second addition."""
    reg = register(
        record(technology="H2 pipeline", component="Link", location1="DE212")
    )
    first = network()
    merge(first, reg, 2030, 2025)
    assert first.links.at["H2 pipeline AT111 -> DE2-2030", "p_nom_min"] == 1000.0
    later = network()
    state = merge(later, reg, 2035, 2030)
    assert later.links.at["H2 pipeline AT111 -> DE2-2030", "p_nom_min"] == 0.0
    assert state[["credited", "added"]].iloc[0].tolist() == [1000.0, 0.0]


def test_repurposing_project_removes_the_converted_methane_capacity():
    """Criterion 6: H2 capacity divided by the retrofit ratio."""
    n = network()
    n.add(
        "Link",
        "H2 pipeline retrofitted AT111 -> DE2-2030",
        bus0="AT111 H2",
        bus1="DE2 H2",
        carrier="H2 pipeline retrofitted",
        p_nom_extendable=True,
        lifetime=50.0,
        length=300.0,
    )
    reg = register(
        record(
            technology="H2 pipeline retrofitted",
            component="Link",
            location1="DE212",
            capacity=600.0,
        )
    )
    merge(n, reg)
    assert n.links.at["gas pipeline AT111 -> DE2", "p_nom"] == pytest.approx(4000.0)


# --- allocation and later horizons (criterion 3, Q21 A) ----------------------


def solved(n: pypsa.Network, state: pd.DataFrame, s_nom_opt: float) -> pypsa.Network:
    """Stand-in for a solved network."""
    n.meta[STATE_KEY] = state.to_dict(orient="tight")
    n.lines["s_nom_opt"] = s_nom_opt
    n.links["p_nom_opt"] = n.links["p_nom"]
    return n


def test_allocation_fills_planned_projects_in_commissioning_order():
    n = network()
    reg = register(
        record(project_id="A", source_status="in_permitting", commissioning_year=2027),
        record(project_id="B", source_status="in_permitting", commissioning_year=2029),
    )
    state = merge(n, reg)
    built = allocate_grid_projects(solved(n, state, 2000.0 + 1500.0))
    assert built.to_dict() == {"A": 1000.0, "B": 500.0}


def test_partly_built_project_stays_a_candidate_for_the_rest():
    """Criterion 3: built part fixed, remaining part offered again."""
    n = network()
    reg = register(record(source_status="in_permitting"))
    state = merge(n, reg, 2035, 2030, built=pd.Series({"G1": 400.0}))
    line = n.lines.loc["L1"]
    assert line["s_nom"] == 2400.0
    assert line["s_nom_min"] == 2400.0
    assert state[["credited", "offered"]].iloc[0].tolist() == [400.0, 600.0]


def test_allocation_of_a_network_without_projects_is_empty():
    assert allocate_grid_projects(network()).empty


# --- freeze (criterion 5) ---------------------------------------------------


def test_frozen_sector_grows_only_through_projects():
    n = network()
    reg = register(record(source_status="in_permitting"))
    cfg = config("electricity", grid_freeze=True)
    state = merge(n, reg, cfg=cfg)
    assert freeze_grid(n, 2030, cfg, state) == ["electricity"]
    assert n.lines.at["L1", "s_nom_max"] == 3000.0


def test_no_freeze_after_the_last_restricted_year_or_when_off():
    cfg = config("electricity", grid_freeze=True)
    for horizon, sector_cfg in ((2045, cfg), (2030, CONFIG)):
        n = network()
        assert freeze_grid(n, horizon, sector_cfg, merge(n, empty_register())) == []
        assert n.lines.at["L1", "s_nom_max"] == 22000.0


def test_frozen_line_with_projects_solves_within_its_offer():
    """Criteria 3 and 5 in a solve: expansion only up to the project capacity."""
    n = network()
    n.add("Generator", "cheap", bus="AT111", p_nom=5000.0, marginal_cost=1.0)
    n.add("Generator", "dear", bus="AT112", p_nom=5000.0, marginal_cost=1000.0)
    n.add("Load", "load", bus="AT112", p_set=4000.0)
    # one year: the saving of 999 EUR/MWh beats the line cost
    n.snapshot_weightings.loc[:, :] = 4380.0
    reg = register(record(source_status="in_permitting"))
    cfg = config("electricity", grid_freeze=True)
    state = merge(n, reg, cfg=cfg)
    freeze_grid(n, 2030, cfg, state)
    status, _ = n.optimize(solver_name="highs", solver_options={"output_flag": False})
    assert status == "ok"
    assert n.lines.at["L1", "s_nom_opt"] == pytest.approx(3000.0)
    n.meta[STATE_KEY] = state.to_dict(orient="tight")
    assert allocate_grid_projects(n).to_dict() == {"G1": pytest.approx(1000.0)}


# --- orchestrator and report table ------------------------------------------


def _snakemake(tmp_path, reg: pd.DataFrame, cfg: dict) -> SimpleNamespace:
    path = tmp_path / "projects.csv"
    reg.to_csv(path, index=False)
    costs = tmp_path / "costs.csv"
    COSTS.to_csv(costs)
    return SimpleNamespace(
        input=SimpleNamespace(projects=str(path), tech_costs=str(costs)),
        params=SimpleNamespace(
            mods={"projects": cfg},
            planning_horizons=HORIZONS,
            grid_projects={
                "length_factor": 1.25,
                "h2_retrofit_capacity_per_ch4": 0.6,
                "s_max_pu": 0.7,
            },
        ),
        wildcards=SimpleNamespace(horizon="2030"),
    )


def test_orchestrator_writes_the_state_to_the_network(tmp_path):
    n = network()
    add_register_grid_projects(n, _snakemake(tmp_path, register(record()), CONFIG))
    assert n.lines.at["L1", "s_nom"] == 3000.0
    assert STATE_KEY in n.meta


@pytest.mark.parametrize(
    ("reg", "cfg"),
    [(empty_register(), CONFIG), (register(record()), CONFIG | {"enable": False})],
    ids=["header-only register", "disabled"],
)
def test_orchestrator_changes_nothing_without_projects(tmp_path, reg, cfg):
    n = network()
    add_register_grid_projects(n, _snakemake(tmp_path, reg, cfg))
    assert n.lines.at["L1", "s_nom"] == 2000.0


def test_report_table_holds_the_grid_rows_only(tmp_path):
    """Decision Q21 A: the register reaches n.meta through REPORT_TABLES."""
    reg = register(
        record(),
        record(
            project_id="N1",
            **{"class": "non-grid"},
            technology="ror",
            component="Generator",
            location="AT11",
            location0="",
            location1="",
        ),
    )
    path = tmp_path / "projects.csv"
    reg.to_csv(path, index=False)
    table = pd.DataFrame.from_dict(
        REPORT_TABLE_READERS["grid_projects"](path, None), orient="tight"
    )
    assert table["project_id"].tolist() == ["G1"]


# --- upstream project lists (Q18 A, Q13 A) -----------------------------------


def upstream_tables() -> dict[str, pd.DataFrame]:
    lines = pd.DataFrame(
        {
            "bus0": ["AT111", "DE2"],
            "bus1": ["DE2", "CZ"],
            "project_status": "in_permitting",
            "build_year": 2030,
        },
        index=["TYNDP2020_48", "NEP_1"],
    )
    empty = pd.DataFrame()
    return {
        "new_buses": empty,
        "new_lines": lines,
        "new_links": empty,
        "adjust_lines": empty,
        "adjust_links": empty,
    }


def base_network() -> pypsa.Network:
    n = network()
    n.add("Bus", "CZ", carrier="AC", location="CZ")
    n.buses["country"] = n.buses["location"].str[:2]
    n.lines["under_construction"] = False
    return n


def test_upstream_projects_with_an_austrian_endpoint_are_removed():
    """F-EG-05-REQ-01 criterion 5."""
    filtered, report = filter_transmission_projects(
        upstream_tables(), base_network(), True
    )
    assert filtered["new_lines"].index.tolist() == ["NEP_1"]
    assert report["project"].tolist() == ["TYNDP2020_48"]


def test_base_grid_under_construction_fails_while_grid_projects_are_on():
    """Decision Q13 A."""
    n = base_network()
    n.lines.loc["L1", "under_construction"] = True
    with pytest.raises(ValueError, match="under construction"):
        check_base_grid_not_under_construction(n)
    filtered, _ = filter_transmission_projects(upstream_tables(), n, False)
    assert len(filtered["new_lines"]) == 1


def test_evals_report_the_built_capacity_per_project(tmp_path):
    """Decision Q21 A: evals read the register from n.meta only."""
    n = network()
    reg = register(record(), record(project_id="G2", commissioning_year=2033))
    path = tmp_path / "projects.csv"
    reg.to_csv(path, index=False)
    state = merge(n, reg)
    solved(n, state, 3000.0)
    n.meta["resources"] = {
        "grid_projects": REPORT_TABLE_READERS["grid_projects"](path, None)
    }
    report = get_grid_projects_built(n).set_index("project_id")
    assert report["built"].to_dict() == {"G1": 1000.0, "G2": 0.0}
    assert report.at["G1", "asset"] == "L1"


def test_planned_link_project_on_an_existing_corridor_keeps_its_plan_cost():
    """Criterion 8 on a merged link corridor: candidate next to the existing link."""
    n = network()
    n.add(
        "Link",
        "DC1",
        bus0="AT111",
        bus1="DE2",
        carrier="DC",
        p_nom=500.0,
        p_nom_min=500.0,
        p_nom_max=30500.0,
        p_nom_extendable=True,
        length=300.0,
        capital_cost=27000.0,
        lifetime=np.inf,
    )
    reg = register(
        record(
            technology="DC",
            component="Link",
            location1="DE212",
            source_status="in_permitting",
            cost=1.0e9,
        )
    )
    state = merge(n, reg)
    assert n.links.at["DC1", "p_nom_max"] == 30500.0
    candidate = n.links.loc["DC AT111 <-> DE2 projects"]
    assert candidate["length"] == 300.0
    assert candidate["capital_cost"] == pytest.approx(1.0e9 / 1000.0 * 0.1)
    assert state["asset"].tolist() == ["DC AT111 <-> DE2 projects"]


ROUNDING = config("electricity", grid_freeze=True) | {
    "rounding": {"enable": True, "threshold": 0.3}
}


def solved_corridor(load: float, cfg: dict = ROUNDING) -> pypsa.Network:
    """Solve AT111 -> AT112 with a planned 1000 MW project on the frozen line."""
    n = network()
    n.add("Generator", "cheap", bus="AT111", p_nom=5000.0, marginal_cost=1.0)
    n.add("Generator", "dear", bus="AT112", p_nom=5000.0, marginal_cost=1000.0)
    n.add("Load", "load", bus="AT112", p_set=load)
    n.snapshot_weightings.loc[:, :] = 4380.0
    state = merge(n, register(record(source_status="in_permitting")), cfg=cfg)
    freeze_grid(n, 2030, cfg, state)
    n.meta[STATE_KEY] = state.to_dict(orient="tight")
    n.optimize(solver_name="highs", solver_options={"output_flag": False})
    return n


@pytest.mark.parametrize(
    ("load", "rounded"), [(2200.0, 2000.0), (2500.0, 3000.0)], ids=["20 %", "50 %"]
)
def test_rounding_builds_a_project_in_full_or_not_at_all(load, rounded):
    """Criterion 3: zero or full capacity per project, then one more solve."""
    n = solved_corridor(load)
    assert round_grid_projects(n, ROUNDING)
    assert not n.lines.at["L1", "s_nom_extendable"]
    assert n.lines.at["L1", "s_nom"] == pytest.approx(rounded)
    status, _ = n.optimize(solver_name="highs", solver_options={"output_flag": False})
    assert status == "ok"
    assert allocate_grid_projects(n).to_dict() == {
        "G1": pytest.approx(rounded - 2000.0)
    }


def test_rounding_off_changes_nothing():
    n = solved_corridor(2500.0, config("electricity", grid_freeze=True))
    assert not round_grid_projects(n, CONFIG)
    assert n.lines.at["L1", "s_nom_extendable"]
