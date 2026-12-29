# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""FID non-grid projects as fixed vintages (F-SC-06-REQ-03 criteria 2, 3)."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pypsa
import pytest

from mods.constraints.corridors import apply_corridors
from mods.constraints.project_register import (
    PROJECT_REGISTER_COLUMNS,
    build_register,
    empty_register,
    project_corridor_rows,
)
from mods.network.projects import add_fid_vintages, add_project_vintages

HORIZONS = [2025, 2030, 2035]
BASE_YEAR = 2025
NO_OVERRIDES = pd.DataFrame(columns=["project_id", "commissioning_year", "reference"])
CONFIG = {
    "enable": True,
    "last_restricted_year": 2040,
    "last_restricted_year_co2": 2035,
    "nuclear_from_projects": False,
    "sectors": {
        s: {"bounds": True, "under_discussion": False}
        for s in ("electricity", "methane", "hydrogen", "co2")
    },
}


def record(**overrides) -> dict:
    base = {
        "project_id": "P1",
        "name": "Run-of-river 1",
        "class": "non-grid",
        "technology": "ror",
        "component": "Generator",
        "location": "AT11",
        "location0": "",
        "location1": "",
        "capacity": 10.0,
        "unit": "MW",
        "commissioning_year": 2028,
        "cost": np.nan,
        "source": "AGGM",
        "edition": "2026",
        "source_status": "FID",
    }
    return base | overrides


def register(*rows) -> pd.DataFrame:
    return build_register(
        [pd.DataFrame(list(rows), columns=PROJECT_REGISTER_COLUMNS)],
        NO_OVERRIDES,
        BASE_YEAR,
    )


def network(horizon: int = 2030) -> pypsa.Network:
    """AT11 with a load, an expensive gas plant and an extendable ror template."""
    n = pypsa.Network()
    n.set_snapshots(pd.RangeIndex(2, name="snapshot"))
    n.add("Carrier", ["AC", "ror", "gas"])
    n.add("Bus", ["AT11", "AT12"], carrier="AC", location=["AT11", "AT12"])
    n.add("Load", "AT11 load", bus="AT11", p_set=30.0)
    n.add(
        "Generator",
        "AT11 gas",
        bus="AT11",
        carrier="gas",
        p_nom=100.0,
        marginal_cost=100.0,
    )
    for bus in ("AT11", "AT12"):
        n.add(
            "Generator",
            f"{bus} ror-{horizon}",
            bus=bus,
            carrier="ror",
            p_nom_extendable=True,
            p_nom_max=50.0,
            capital_cost=1.0,
            efficiency=0.9,
            p_max_pu=[1.0, 0.5],
            lifetime=80.0,
            build_year=horizon,
        )
    return n


def test_vintage_copies_the_template_with_the_project_capacity():
    """Criterion 2: copy at the project location, fixed, build year, cost kept."""
    n = network()
    added = add_project_vintages(n, register(record()), 2030, 2025)
    assert list(added) == ["AT11 ror-2030 P1"]
    vintage = n.generators.loc["AT11 ror-2030 P1"]
    template = n.generators.loc["AT11 ror-2030"]
    assert vintage["bus"] == "AT11"
    assert vintage["carrier"] == "ror"
    assert vintage["efficiency"] == template["efficiency"]
    assert vintage["lifetime"] == template["lifetime"]
    assert vintage["capital_cost"] == template["capital_cost"]
    assert vintage["p_nom"] == 10.0
    assert not vintage["p_nom_extendable"]
    assert vintage["build_year"] == 2028
    assert n.generators_t.p_max_pu["AT11 ror-2030 P1"].tolist() == [1.0, 0.5]


def test_vintage_uses_up_potential_of_its_template():
    n = network()
    add_project_vintages(n, register(record()), 2030, 2025)
    assert n.generators.at["AT11 ror-2030", "p_nom_max"] == 40.0


@pytest.mark.parametrize(
    ("horizon", "previous", "added"),
    [(2030, 2025, 1), (2035, 2030, 0)],
)
def test_vintage_enters_in_the_first_horizon_at_or_after_commissioning(
    horizon, previous, added
):
    """Criterion 2: once; add_brownfield carries it on."""
    n = network(horizon)
    assert len(add_project_vintages(n, register(record()), horizon, previous)) == added


@pytest.mark.parametrize(
    "change",
    [{"source_status": "in_permitting"}, {"commissioning_year": 2024}],
    ids=["planned", "brownfield"],
)
def test_only_fid_projects_after_the_base_year_get_vintages(change):
    """Criteria 2, 3 and REQ-01 criterion 6."""
    n = network()
    assert add_project_vintages(n, register(record(**change)), 2030, 2025).empty


def test_project_without_template_fails_naming_the_project():
    """Criterion 2."""
    n = network()
    with pytest.raises(ValueError, match=r"FID project P1: needs exactly one.*'AT2'"):
        add_project_vintages(n, register(record(location="AT2")), 2030, 2025)


def test_project_with_two_templates_fails():
    n = network()
    with pytest.raises(ValueError, match="exactly one"):
        add_project_vintages(n, register(record(location="AT1")), 2030, 2025)


def _snakemake(tmp_path, reg: pd.DataFrame, config: dict) -> SimpleNamespace:
    path = tmp_path / "projects.csv"
    reg.to_csv(path, index=False)
    return SimpleNamespace(
        input=SimpleNamespace(projects=str(path)),
        params=SimpleNamespace(mods={"projects": config}, planning_horizons=HORIZONS),
        wildcards=SimpleNamespace(horizon="2030"),
    )


def test_vintages_are_added_when_the_bounds_are_disabled(tmp_path):
    """Criterion 5: FID vintages do not depend on the sector bounds."""
    config = CONFIG | {
        "sectors": CONFIG["sectors"]
        | {"electricity": {"bounds": False, "under_discussion": False}}
    }
    n = network()
    add_fid_vintages(n, _snakemake(tmp_path, register(record()), config))
    assert "AT11 ror-2030 P1" in n.generators.index


def test_disabled_register_adds_no_vintage(tmp_path):
    n = network()
    add_fid_vintages(
        n, _snakemake(tmp_path, register(record()), CONFIG | {"enable": False})
    )
    assert "AT11 ror-2030 P1" not in n.generators.index


def test_header_only_register_adds_no_vintage(tmp_path):
    # the shipped register file has no rows, so every column reads as object
    n = network()
    before = n.generators.index.copy()
    add_fid_vintages(n, _snakemake(tmp_path, empty_register(), CONFIG))
    assert n.generators.index.equals(before)


def _solve(n: pypsa.Network, reg: pd.DataFrame) -> pd.DataFrame:
    """Solve with the project rows; return the pre-solve report."""
    rows = project_corridor_rows(reg, HORIZONS, CONFIG)
    reports = []

    def extra(n, snapshots):
        reports.append(apply_corridors(n, rows, 2030, BASE_YEAR, 1e-3))

    status, _ = n.optimize(
        solver_name="highs",
        extra_functionality=extra,
        solver_options={"output_flag": False},
    )
    assert status == "ok"
    return reports[0]


def test_fid_vintage_counts_toward_the_project_bound():
    """Criteria 1-3: FID 10 + planned 5 bound the additions to 15 in total."""
    reg = register(
        record(project_id="F"),
        record(project_id="P", capacity=5.0, source_status="in_permitting"),
    )
    n = network()
    add_project_vintages(n, reg, 2030, 2025)
    report = _solve(n, reg)
    assert report["fid_vintages"].tolist() == [10.0]  # F-SC-02-REQ-02 c6
    assert n.generators.at["AT11 ror-2030 F", "p_nom_opt"] == 10.0
    assert n.generators.at["AT11 ror-2030", "p_nom_opt"] == pytest.approx(5.0)


def test_planned_capacity_is_not_forced():
    """Criterion 3: without demand for it, planned capacity stays unbuilt."""
    reg = register(record(project_id="P", capacity=5.0, source_status="in_permitting"))
    n = network()
    n.loads.loc["AT11 load", "p_set"] = 0.0
    _solve(n, reg)
    assert n.generators.at["AT11 ror-2030", "p_nom_opt"] == pytest.approx(0.0)
