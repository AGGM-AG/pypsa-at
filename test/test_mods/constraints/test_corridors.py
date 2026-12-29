# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Corridor register rows on a small network (F-SC-02-REQ-02, -03).

Each test applies register rows to the model, solves it and compares the
left-hand side of the constraint at the optimum with the value
``check_corridors`` evaluates with ``n.statistics`` (F-SC-02-REQ-03 criterion 7).
"""

import logging

import numpy as np
import pandas as pd
import pypsa
import pytest
from pypsa import NetworkCollection

from mods.constraints import corridors
from mods.constraints.corridor_register import row_name, validate_register
from mods.constraints.corridors import (
    GLOBAL_PREFIX,
    SNAPSHOT_PREFIX,
    apply_corridors,
    check_corridors,
    constraint_names,
    prepare_corridors,
)
from mods.utils import network_config
from test.conftest import require_config
from test.reference_values import PYPSA_AT_VERSION

HORIZONS = [2025, 2030]
BASE_YEAR = 2025
HORIZON = 2030
TOL = 1e-3


def network() -> pypsa.Network:
    """
    Three regions in two countries plus Switzerland and an EU gas bus.

    AT11 and AT12 (Austria), DE1 (Germany), CH; one DC link AT11-DE1 and one
    AC line DE1-AT12; solar in AT, gas in DE and at the EU bus, a battery and
    an electrolyser in AT11.
    """
    n = pypsa.Network()
    n.set_snapshots(pd.RangeIndex(4, name="snapshot"))
    n.snapshot_weightings.loc[:, :] = 2.0
    n.add(
        "Carrier",
        [
            "AC",
            "gas",
            "solar",
            "solar-hsat",
            "ror",
            "battery",
            "battery discharger",
            "battery charger",
            "H2",
            "H2 Electrolysis",
            "DC",
            "OCGT",
        ],
    )
    n.add(
        "Bus",
        ["AT11", "AT12", "DE1", "CH", "EU gas", "AT11 battery", "AT11 H2"],
        carrier=["AC", "AC", "AC", "AC", "gas", "battery", "H2"],
        location=["AT11", "AT12", "DE1", "CH", "EU", "AT11", "AT11"],
    )
    solar = [1.0, 0.8, 0.1, 0.0]
    n.add(
        "Generator",
        "AT11 solar",
        bus="AT11",
        carrier="solar",
        p_nom=5.0,
        p_max_pu=solar,
        build_year=2020,
    )
    n.add(
        "Generator",
        "AT11 solar-2030",
        bus="AT11",
        carrier="solar",
        p_nom_extendable=True,
        p_max_pu=solar,
        capital_cost=1.0,
        build_year=2030,
    )
    n.add(
        "Generator",
        "AT12 solar-hsat-2030",
        bus="AT12",
        carrier="solar-hsat",
        p_nom_extendable=True,
        p_max_pu=solar,
        capital_cost=1.5,
        build_year=2030,
    )
    n.add(
        "Generator",
        "DE1 gas",
        bus="DE1",
        carrier="gas",
        p_nom=100.0,
        marginal_cost=50.0,
        build_year=2010,
    )
    n.add("Generator", "CH ror", bus="CH", carrier="ror", p_nom=3.0, build_year=1990)
    n.add(
        "Generator",
        "CH ror-2030",
        bus="CH",
        carrier="ror",
        p_nom_extendable=True,
        capital_cost=5.0,
        build_year=2030,
    )
    n.add(
        "Generator",
        "EU gas",
        bus="EU gas",
        carrier="gas",
        p_nom=50.0,
        marginal_cost=20.0,
    )
    n.add(
        "Link",
        "AT11 OCGT",
        bus0="EU gas",
        bus1="AT11",
        carrier="OCGT",
        p_nom=10.0,
        efficiency=0.4,
        build_year=2015,
    )
    n.add(
        "Link",
        "AT11 battery discharger",
        bus0="AT11 battery",
        bus1="AT11",
        carrier="battery discharger",
        p_nom_extendable=True,
        efficiency=0.9,
        capital_cost=0.1,
        build_year=2030,
    )
    n.add(
        "Link",
        "AT11 battery charger",
        bus0="AT11",
        bus1="AT11 battery",
        carrier="battery charger",
        p_nom_extendable=True,
        efficiency=0.9,
        capital_cost=0.1,
        build_year=2030,
    )
    n.add(
        "Store",
        "AT11 battery",
        bus="AT11 battery",
        carrier="battery",
        e_nom_extendable=True,
        e_cyclic=True,
        capital_cost=0.1,
        build_year=2030,
    )
    n.add(
        "Link",
        "AT11 H2 Electrolysis",
        bus0="AT11",
        bus1="AT11 H2",
        carrier="H2 Electrolysis",
        p_nom_extendable=True,
        efficiency=0.7,
        capital_cost=2.0,
        build_year=2030,
    )
    n.add("Load", "AT11 H2 load", bus="AT11 H2", carrier="H2", p_set=1.0)
    n.add(
        "Link",
        "AT11-DE1",
        bus0="AT11",
        bus1="DE1",
        carrier="DC",
        p_nom=10.0,
        p_min_pu=-1.0,
        build_year=2000,
    )
    n.add(
        "Line",
        "DE1-AT12",
        bus0="DE1",
        bus1="AT12",
        carrier="AC",
        s_nom=20.0,
        x=0.1,
        r=0.01,
        build_year=2000,
        s_nom_extendable=True,
        s_nom_min=20.0,
        capital_cost=0.5,
    )
    for bus, load in [
        ("AT11", [8, 6, 4, 4]),
        ("AT12", [3, 3, 3, 3]),
        ("DE1", [20, 20, 20, 20]),
        ("CH", [1, 1, 1, 1]),
    ]:
        n.add("Load", f"{bus} load", bus=bus, carrier="AC", p_set=load)
    n.add(
        "Generator",
        "CH backstop",
        bus="CH",
        carrier="gas",
        p_nom=10.0,
        marginal_cost=500.0,
    )
    return n


def row(**overrides) -> dict:
    """A register row with defaults; ``value`` fills both horizons."""
    value = overrides.pop("value", 10.0)
    base = {
        "location": "AT",
        "component": "Generator",
        "carrier": "solar+solar-hsat",
        "bus_carrier": "AC",
        "accessor": "capacity",
        "basis": "total",
        "scope": "horizon",
        "sense": "max",
        "origin": "test",
    }
    return base | overrides | {str(y): value for y in HORIZONS}


def register(*rows) -> pd.DataFrame:
    return validate_register(pd.DataFrame(list(rows)), HORIZONS)


def solve(n: pypsa.Network, reg: pd.DataFrame, horizon: int = HORIZON) -> pd.DataFrame:
    """Apply ``reg`` in the extra functionality, solve, return the pre-solve report."""
    reports = []

    def extra(n, snapshots):
        reports.append(apply_corridors(n, reg, horizon, BASE_YEAR, TOL))

    status, _ = n.optimize(
        solver_name="highs",
        extra_functionality=extra,
        solver_options={"output_flag": False},
    )
    assert status == "ok"
    return reports[0]


def model_value(n: pypsa.Network, name: str, bound: float, per_snapshot: bool):
    """Left-hand side of a constraint at the optimum, constant included."""
    prefix = SNAPSHOT_PREFIX if per_snapshot else GLOBAL_PREFIX
    con = n.model.constraints[prefix + name]
    value = con.lhs.solution + (bound - con.rhs)
    return value.to_series() if per_snapshot else float(value)


def assert_model_matches_statistics(n, reg, horizon=HORIZON):
    """F-SC-02-REQ-03 crit. 7: constraint value at the optimum = statistics value."""
    check = check_corridors(n, reg, horizon, BASE_YEAR, TOL)
    for (_, r), (_, c) in zip(reg.iterrows(), check.iterrows()):
        per_snapshot = r["scope"] == "snapshot"
        name = constraint_names(r, row_name(r, horizon))[0]
        value = model_value(n, name, float(r[str(horizon)]), per_snapshot)
        if name.endswith(" ->"):
            value = abs(value)
        if per_snapshot:
            value = value.max() if r["sense"] == "max" else value.min()
        assert value == pytest.approx(c["value"], abs=TOL), r.to_dict()
    assert not check["violated"].any(), check
    return check


class TestCapacity:
    def test_upper_bound_over_two_carriers_is_binding_with_dual(self):
        n = network()
        reg = register(row(value=12.0))
        solve(n, reg)
        check = assert_model_matches_statistics(n, reg)
        name = row_name(reg.iloc[0], HORIZON)
        assert n.global_constraints.at[name, "constant"] == 12.0
        assert check.loc[0, "value"] == pytest.approx(12.0)
        assert n.global_constraints.at[name, "mu"] < 0
        assert check.loc[0, "dual"] == n.global_constraints.at[name, "mu"]

    def test_constant_of_the_expression_is_the_existing_capacity(self):
        n = network()
        reg = register(row(value=12.0))
        solve(n, reg)
        con = n.model.constraints[GLOBAL_PREFIX + row_name(reg.iloc[0], HORIZON)]
        # 5 MW existing solar moved to the right-hand side
        assert float(con.rhs) == pytest.approx(7.0)

    def test_lower_bound_forces_build_and_is_reported(self):
        n = network()
        reg = register(row(sense="min", value=40.0))
        report = solve(n, reg)
        assert report.loc[0, "forced_build"] == pytest.approx(35.0)
        check = assert_model_matches_statistics(n, reg)
        assert check.loc[0, "value"] >= 40.0 - TOL

    def test_additions_exclude_existing_and_report_fid_vintages(self):
        n = network()
        reg = register(row(basis="additions", value=4.0))
        report = solve(n, reg)
        assert report.loc[0, "existing"] == 0.0
        check = assert_model_matches_statistics(n, reg)
        assert check.loc[0, "value"] <= 4.0 + TOL

    def test_output_port_scales_with_efficiency(self):
        n = network()
        reg = register(
            row(component="Link", carrier="battery discharger", sense="min", value=9.0)
        )
        solve(n, reg)
        assert_model_matches_statistics(n, reg)
        assert n.links.at["AT11 battery discharger", "p_nom_opt"] >= 10.0 - TOL

    def test_single_extendable_component_uses_the_attribute(self):
        n = network()
        reg = register(
            row(
                location="AT11",
                component="Link",
                carrier="H2 Electrolysis",
                sense="min",
                value=3.0,
            )
        )
        report = solve(n, reg)
        assert report.loc[0, "method"] == "attribute"
        assert n.links.at["AT11 H2 Electrolysis", "p_nom_min"] == 3.0
        assert n.links.at["AT11 H2 Electrolysis", "p_nom_opt"] >= 3.0 - TOL
        assert row_name(reg.iloc[0], HORIZON) not in n.global_constraints.index
        check = check_corridors(n, reg, HORIZON, BASE_YEAR, TOL)
        assert not check["violated"].any()

    def test_store_energy(self):
        n = network()
        reg = register(
            row(
                location="AT11",
                component="Store",
                carrier="battery",
                bus_carrier="battery",
                sense="min",
                value=2.0,
            )
        )
        report = solve(n, reg)
        assert report.loc[0, "method"] == "attribute"
        assert n.stores.at["AT11 battery", "e_nom_opt"] >= 2.0 - TOL

    def test_capacity_of_branches_in_both_directions(self):
        n = network()
        reg = register(
            row(
                location="AT<->DE",
                component="Line+Link",
                carrier="AC+DC",
                sense="min",
                value=35.0,
            )
        )
        solve(n, reg)
        check = assert_model_matches_statistics(n, reg)
        assert check.loc[0, "value"] >= 35.0 - TOL


class TestLocations:
    def test_all_excludes_the_eu_bus(self):
        n = network()
        reg = register(row(location="All", carrier="gas", value=1000.0))
        report = prepare_corridors(n, reg, HORIZON, BASE_YEAR, TOL)
        assert report.loc[0, "existing"] == pytest.approx(110.0)

    def test_eu_matches_the_eu_bus_only(self):
        n = network()
        reg = register(
            row(location="EU", carrier="gas", bus_carrier="gas", value=1000.0)
        )
        report = prepare_corridors(n, reg, HORIZON, BASE_YEAR, TOL)
        assert report.loc[0, "existing"] == pytest.approx(50.0)

    def test_branch_at_eu_resolves_at_port_one(self):
        n = network()
        reg = register(
            row(
                location="AT11",
                component="Link",
                carrier="OCGT",
                bus_carrier="",
                value=1000.0,
            )
        )
        report = prepare_corridors(n, reg, HORIZON, BASE_YEAR, TOL)
        assert report.loc[0, "existing"] == pytest.approx(10.0)

    def test_plus_list_of_locations_is_one_aggregate(self):
        n = network()
        reg = register(row(location="AT11+AT12", value=1000.0))
        report = prepare_corridors(n, reg, HORIZON, BASE_YEAR, TOL)
        assert report.loc[0, "components"] == 3

    def test_location_is_a_prefix_of_the_bus_location(self):
        n = network()
        reg = register(row(location="AT1", value=1000.0))
        assert (
            prepare_corridors(n, reg, HORIZON, BASE_YEAR, TOL).loc[0, "components"] == 3
        )

    def test_location_without_bus_fails(self):
        n = network()
        with pytest.raises(ValueError, match="matches no bus"):
            prepare_corridors(n, register(row(location="FR")), HORIZON, BASE_YEAR, TOL)

    def test_location_without_matching_component_is_reported(self):
        n = network()
        reg = register(row(location="CH", carrier="solar", value=5.0))
        report = prepare_corridors(n, reg, HORIZON, BASE_YEAR, TOL)
        assert report.loc[0, "method"] == "empty"
        assert report.loc[0, "components"] == 0

    def test_empty_row_with_a_positive_lower_bound_fails(self):
        n = network()
        reg = register(row(location="CH", carrier="solar", sense="min", value=5.0))
        with pytest.raises(ValueError, match="lower bound 5.00 is above"):
            prepare_corridors(n, reg, HORIZON, BASE_YEAR, TOL)

    def test_carrier_is_matched_exactly(self):
        n = network()
        with pytest.raises(ValueError, match="not carriers of the network"):
            prepare_corridors(n, register(row(carrier="sol")), HORIZON, BASE_YEAR, TOL)


class TestFlows:
    def test_supply_over_the_horizon_is_weighted(self):
        n = network()
        reg = register(row(accessor="supply", value=40.0))
        solve(n, reg)
        check = assert_model_matches_statistics(n, reg)
        assert check.loc[0, "value"] <= 40.0 + TOL

    def test_supply_per_snapshot(self):
        n = network()
        reg = register(row(accessor="supply", scope="snapshot", value=6.0))
        solve(n, reg)
        assert_model_matches_statistics(n, reg)
        name = row_name(reg.iloc[0], HORIZON)
        assert SNAPSHOT_PREFIX + name in n.model.constraints

    def test_withdrawal_lower_bound(self):
        n = network()
        reg = register(
            row(
                location="AT11",
                component="Link",
                carrier="H2 Electrolysis",
                accessor="withdrawal",
                sense="min",
                value=10.0,
            )
        )
        solve(n, reg)
        check = assert_model_matches_statistics(n, reg)
        # the H2 load needs 8 MWh H2 = 11.4 MWh electricity
        assert check.loc[0, "value"] == pytest.approx(8.0 / 0.7, abs=TOL)

    def test_storage_level_per_snapshot(self):
        n = network()
        reg = register(
            row(
                location="AT11",
                component="Store",
                carrier="battery",
                bus_carrier="battery",
                accessor="storage_level",
                scope="snapshot",
                value=1.0,
            )
        )
        solve(n, reg)
        assert_model_matches_statistics(n, reg)

    @pytest.mark.parametrize("scope, value", [("snapshot", 2.0), ("horizon", 10.0)])
    def test_net_flow_from_austria_to_germany(self, scope, value):
        n = network()
        reg = register(
            row(
                location="AT->DE",
                component="Link+Line",
                carrier="DC+AC",
                accessor="transmission",
                scope=scope,
                value=value,
            )
        )
        solve(n, reg)
        assert_model_matches_statistics(n, reg)

    def test_both_directions(self):
        n = network()
        reg = register(
            row(
                location="DE<->AT",
                component="Link+Line",
                carrier="DC+AC",
                accessor="transmission",
                scope="snapshot",
                value=1.0,
            )
        )
        solve(n, reg)
        name = row_name(reg.iloc[0], HORIZON)
        assert {SNAPSHOT_PREFIX + name + " ->", SNAPSHOT_PREFIX + name + " <-"} <= set(
            n.model.constraints
        )
        check = assert_model_matches_statistics(n, reg)
        assert check.loc[0, "value"] <= 1.0 + TOL


class TestBaseYear:
    def test_austrian_row_is_a_calibration_check_only(self):
        n = network()
        reg = register(row(value=1.0))
        report = solve(n, reg, horizon=BASE_YEAR)
        assert report.loc[0, "method"] == "calibration"
        assert row_name(reg.iloc[0], BASE_YEAR) not in n.global_constraints.index
        check = check_corridors(n, reg, BASE_YEAR, BASE_YEAR, TOL)
        assert check.loc[0, "method"] == "calibration"
        assert not check.loc[0, "violated"]

    def test_net_flow_row_builds_a_bound(self):
        n = network()
        reg = register(
            row(
                location="AT->DE",
                component="Link+Line",
                carrier="DC+AC",
                accessor="transmission",
                scope="snapshot",
                value=5.0,
            )
        )
        report = prepare_corridors(n, reg, BASE_YEAR, BASE_YEAR, TOL)
        assert report.loc[0, "method"] == "constraint"

    def test_ceiling_outside_at_and_de_keeps_the_existing_fleet(self):
        n = network()
        reg = register(row(location="CH", carrier="ror", value=1.0))
        report = solve(n, reg, horizon=BASE_YEAR)
        assert report.loc[0, "bound"] == pytest.approx(3.0)
        assert report.loc[0, "raised_by"] == "base_year"
        assert n.generators.at["CH ror-2030", "p_nom_opt"] == pytest.approx(
            0.0, abs=TOL
        )

    def test_lower_bound_outside_at_and_de_is_no_bound(self):
        n = network()
        reg = register(row(location="CH", carrier="ror", sense="min", value=5.0))
        report = prepare_corridors(n, reg, BASE_YEAR, BASE_YEAR, TOL)
        assert report.loc[0, "method"] == "calibration"


class TestFleetAboveCorridor:
    """Temporary rule of D5 (PR #273) until the fleet follows PEMMDB (F-OT-04)."""

    def _report(self):
        n = network()
        reg = register(row(location="DE", carrier="gas", value=10.0))
        return prepare_corridors(n, reg, HORIZON, BASE_YEAR, TOL)

    def test_fleet_above_the_corridor_is_kept(self):
        report = self._report()
        assert report.loc[0, "corridor"] == pytest.approx(10.0)
        assert report.loc[0, "bound"] > 10.0
        assert report.loc[0, "raised_by"] == "fleet_above_corridor"

    def test_without_the_rule_the_conflict_fails(self, monkeypatch):
        monkeypatch.setattr(corridors, "KEEP_FLEET_ABOVE_CORRIDOR", False)
        with pytest.raises(ValueError, match="below the existing"):
            self._report()


class TestStaticConflicts:
    def test_lower_bound_above_reachable_capacity(self):
        n = network()
        n.generators.loc["AT12 solar-hsat-2030", "p_nom_max"] = 1.0
        n.generators.loc["AT11 solar-2030", "p_nom_max"] = 1.0
        with pytest.raises(ValueError, match="above the existing"):
            prepare_corridors(
                n, register(row(sense="min", value=50.0)), HORIZON, BASE_YEAR, TOL
            )

    def test_lower_above_upper(self):
        n = network()
        reg = register(row(sense="min", value=20.0), row(sense="max", value=10.0))
        with pytest.raises(ValueError, match="above the upper bound"):
            prepare_corridors(n, reg, HORIZON, BASE_YEAR, TOL)

    def test_additions_floor_above_total_room(self):
        n = network()
        reg = register(
            row(basis="additions", sense="min", value=10.0),
            row(basis="total", sense="max", value=12.0),
        )
        with pytest.raises(ValueError, match="lower bound on additions"):
            prepare_corridors(n, reg, HORIZON, BASE_YEAR, TOL)

    def test_existing_global_constraint_name(self):
        n = network()
        reg = register(row(value=12.0))
        n.add(
            "GlobalConstraint", row_name(reg.iloc[0], HORIZON), sense="<=", constant=1
        )
        with pytest.raises(ValueError, match="exists already"):
            prepare_corridors(n, reg, HORIZON, BASE_YEAR, TOL)

    def test_row_without_extendable_capacity_that_holds_is_reported(self, caplog):
        n = network()
        reg = register(row(location="DE", carrier="gas", value=150.0))
        with caplog.at_level(logging.INFO):
            report = solve(n, reg)
        assert report.loc[0, "extendable"] == 0
        assert report.loc[0, "existing"] == pytest.approx(100.0)


def test_violation_is_detected_after_the_solve():
    n = network()
    reg = register(row(value=12.0))
    solve(n, reg)
    tighter = reg.copy()
    tighter[str(HORIZON)] = 8.0
    check = check_corridors(n, tighter, HORIZON, BASE_YEAR, TOL)
    assert check.loc[0, "violated"]
    assert check.loc[0, "slack"] == pytest.approx(-4.0)


def test_no_value_in_a_horizon_is_no_bound():
    n = network()
    reg = register(row(value=12.0))
    reg[str(HORIZON)] = np.nan
    assert prepare_corridors(n, reg, HORIZON, BASE_YEAR, TOL).empty


def test_corridors_hold_on_the_solved_networks(
    nc: NetworkCollection, run_resource
) -> None:
    """
    Every register row holds on the solved network of its horizon (F-SC-02).

    Rows applied as named constraints carry the bound as ``constant`` of their
    GlobalConstraint (F-SC-02-REQ-02 criterion 2).
    """
    cfg = require_config(nc, "mods", "corridors", enable=False)
    for year, n in nc.networks.items():
        horizons = [int(y) for y in network_config(n)["planning_horizons"]]
        register = validate_register(run_resource(n, "corridors.csv"), horizons)
        check = check_corridors(n, register, int(year), min(horizons), cfg["tol"])
        assert not check["violated"].any(), check[check["violated"]]
        # rows without a bound in this horizon, such as regulatory rows before
        # their start year, have no check line (F-RG-08-REQ-04)
        active = register[register[str(year)].notna()]
        assert len(active) == len(check)
        for (_, r), (_, c) in zip(active.iterrows(), check.iterrows()):
            name = row_name(r, int(year))
            if name in n.global_constraints.index:
                assert n.global_constraints.at[name, "constant"] == pytest.approx(
                    c["bound"]
                )


@pytest.mark.xfail(
    PYPSA_AT_VERSION == "0.1.0-alpha",
    strict=True,
    reason="Temporary until the fleet follows PEMMDB (F-HY-01-REQ-05, F-OT-04): "
    "when this passes, set corridors.KEEP_FLEET_ABOVE_CORRIDOR to False and "
    "remove this marker (D5 on PR #273).",
)
def test_no_upper_row_below_the_fleet(nc: NetworkCollection, run_resource) -> None:
    """
    After the base year no upper capacity row lies below the existing fleet.

    Verifies F-HY-01-REQ-05, F-OT-04-REQ-01.
    """
    cfg = require_config(nc, "mods", "corridors", enable=False)
    raised = []
    for year, n in nc.networks.items():
        horizons = [int(y) for y in network_config(n)["planning_horizons"]]
        register = validate_register(run_resource(n, "corridors.csv"), horizons)
        check = check_corridors(n, register, int(year), min(horizons), cfg["tol"])
        raised += check.loc[check["raised_by"] == "fleet_above_corridor"].to_dict(
            "records"
        )
    assert not raised, pd.DataFrame(raised)[["location", "carrier", "horizon"]]
