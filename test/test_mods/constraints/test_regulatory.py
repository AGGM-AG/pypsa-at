# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Common rules of the regulatory constraints (F-RG-08) on small networks.

- F-RG-08-REQ-01: one switch, value and start year per constraint; an enabled
  constraint without components stops the run.
- F-RG-08-REQ-03: a target above the largest reachable value stops the run before
  the solve, except the hydro target, which is reported; no target is lowered.
- F-RG-08-REQ-04: a target applies from the first horizon at or after its start
  year, in every later horizon, and next to other targets.
"""

import logging
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pypsa
import pytest

from mods.constraints import eag
from mods.constraints.corridor_register import row_name, validate_register
from mods.constraints.corridors import (
    GLOBAL_PREFIX,
    constraint_corridors,
    prepare_corridors,
)
from mods.constraints.regulatory import (
    REGISTER_FLOORS,
    active_targets,
    fuels_count_as_renewable,
    modelled_carriers,
    regulatory_rows,
    target_horizons,
)
from test.test_mods.constraints.test_corridors import (
    BASE_YEAR,
    HORIZON,
    HORIZONS,
    TOL,
    assert_model_matches_statistics,
    network,
    solve,
)

RUN_HORIZONS = [2025, 2030, 2035, 2040, 2050]
RENEWABLES = ["solar", "solar-hsat", "onwind", "hydro"]


def _mods(**changes) -> dict:
    """The RG blocks as in ``config.at.yaml``; ``changes`` replace whole blocks."""
    mods = {
        "rg_renewable_balance": {"enable": True, "targets": {2030: 1.0}},
        "rg_domestic_fuels": {
            "enable": True,
            "targets": {2030: 1.0},
            "fuels": ["gas", "H2", "solid biomass", "methanol"],
            "h2_sources": ["AC", "low voltage", "solid biomass"],
        },
        "rg_generation_solar": {"enable": True, "targets": {2030: 14}},
        "rg_generation_wind": {"enable": True, "targets": {2030: 17}},
        "rg_generation_hydro": {"enable": True, "targets": {2030: 47}},
        "rg_generation_biomass": {"enable": True, "targets": {2030: 5.6}},
        "rg_electrolysis": {"enable": True, "targets": {2030: 1}},
    }
    return mods | changes


def _rows(mods=None, horizons=RUN_HORIZONS) -> pd.DataFrame:
    return regulatory_rows(mods or _mods(), horizons, RENEWABLES, True)


def _rg_row(origin: str, value: float, horizons=HORIZONS, **key) -> dict:
    """A regulatory register row of the test network (from 2030 on)."""
    base = {
        "location": "AT11",
        "component": "Generator",
        "carrier": "solar",
        "bus_carrier": "",
        "accessor": "supply",
        "basis": "total",
        "scope": "horizon",
        "sense": "min",
        "origin": origin,
    }
    return base | key | {str(y): value for y in horizons}


def _register(*rows) -> pd.DataFrame:
    return validate_register(pd.DataFrame(list(rows)), HORIZONS)


# --------------------------------------------------------------------------
# F-RG-08-REQ-04: start year, persistence, several targets
# --------------------------------------------------------------------------


class TestStartYear:
    def test_target_applies_from_its_start_year_on(self):
        assert target_horizons(2030, RUN_HORIZONS) == [2030, 2035, 2040, 2050]

    def test_target_between_horizons_applies_from_the_next_horizon(self):
        assert target_horizons(2035, [2030, 2040]) == [2040]

    def test_target_after_the_last_horizon_applies_nowhere(self):
        assert target_horizons(2060, RUN_HORIZONS) == []

    def test_active_targets_stack(self):
        targets = {2030: 85.1, 2035: 95.1}
        assert active_targets(targets, 2025) == {}
        assert active_targets(targets, 2030) == {2030: 85.1}
        assert active_targets(targets, 2040) == {2030: 85.1, 2035: 95.1}

    def test_register_row_is_a_step_from_the_start_year(self):
        rows = _rows().set_index("origin")
        solar = rows.loc["mods.rg_generation_solar.targets.2030"]
        assert np.isnan(solar["2025"])
        for year in ["2030", "2035", "2040", "2050"]:
            assert solar[year] == pytest.approx(14e6)

    def test_target_for_2035_in_a_2030_2040_run_binds_in_2040_only(self):
        mods = _mods(rg_generation_solar={"enable": True, "targets": {2035: 14}})
        rows = _rows(mods, [2030, 2040]).set_index("origin")
        solar = rows.loc["mods.rg_generation_solar.targets.2035"]
        assert np.isnan(solar["2030"])
        assert solar["2040"] == pytest.approx(14e6)

    def test_several_targets_are_several_rows_and_constraints(self):
        reg = _register(
            _rg_row("mods.rg_generation_solar.targets.2025", 1.0),
            _rg_row("mods.rg_generation_solar.targets.2030", 2.0),
        )
        n = network()
        solve(n, reg)
        for _, r in reg.iterrows():
            assert row_name(r, HORIZON) in n.global_constraints.index
        assert_model_matches_statistics(n, reg)


# --------------------------------------------------------------------------
# F-RG-08-REQ-01: own switch, values arrive unchanged, no silent no-op
# --------------------------------------------------------------------------


class TestSwitch:
    def test_every_block_writes_its_own_rows(self):
        origins = set(_rows()["origin"])
        assert origins == {f"mods.{b}.targets.2030" for b in REGISTER_FLOORS}

    @pytest.mark.parametrize("block", list(REGISTER_FLOORS))
    def test_switching_one_block_off_removes_only_its_rows(self, block):
        on = _rows()
        off = _rows(_mods(**{block: {"enable": False, "targets": {2030: 1}}}))
        assert set(on["origin"]) - set(off["origin"]) == {f"mods.{block}.targets.2030"}
        kept = on[on["origin"] != f"mods.{block}.targets.2030"].reset_index(drop=True)
        assert kept.compare(off.reset_index(drop=True)).empty

    def test_switching_a_row_off_removes_only_its_constraint(self):
        one = _rg_row("mods.rg_generation_solar.targets.2030", 1.0)
        two = _rg_row(
            "mods.rg_generation_wind.targets.2030",
            1.0,
            location="AT12",
            carrier="solar-hsat",
        )
        n_both, n_one = network(), network()
        solve(n_both, _register(one, two))
        solve(n_one, _register(one))
        names_both = set(n_both.global_constraints.index)
        names_one = set(n_one.global_constraints.index)
        assert names_both - names_one == {row_name(pd.Series(two), HORIZON)}

    @pytest.mark.parametrize(
        ("block", "unit", "value"),
        [
            ("rg_generation_solar", 1e6, 14),
            ("rg_generation_hydro", 1e6, 47),
            ("rg_electrolysis", 1e3, 1),
        ],
    )
    def test_value_and_start_year_arrive_unchanged(self, block, unit, value):
        mods = _mods(**{block: {"enable": True, "targets": {2040: value}}})
        row = _rows(mods).set_index("origin").loc[f"mods.{block}.targets.2040"]
        assert np.isnan(row[["2025", "2030", "2035"]].astype(float)).all()
        assert row["2040"] == pytest.approx(value * unit)
        assert row["2050"] == pytest.approx(value * unit)

    def test_constraint_constant_is_the_configured_value(self):
        reg = _register(_rg_row("mods.rg_generation_solar.targets.2030", 3.0))
        n = network()
        solve(n, reg)
        name = row_name(reg.iloc[0], HORIZON)
        assert n.global_constraints.at[name, "constant"] == pytest.approx(3.0)
        assert n.global_constraints.at[name, "sense"] == ">="

    def test_row_without_component_stops_the_run(self):
        reg = _register(
            _rg_row("mods.rg_generation_wind.targets.2030", 1.0, location="CH")
        )
        with pytest.raises(ValueError, match="rg_generation_wind.targets.2030"):
            prepare_corridors(network(), reg, HORIZON, BASE_YEAR, TOL)

    def test_block_without_a_modelled_carrier_stops_the_run(self):
        with pytest.raises(ValueError, match="mods.rg_generation_hydro is enabled"):
            regulatory_rows(_mods(), RUN_HORIZONS, ["solar", "onwind"], True)

    def test_only_modelled_carriers_are_written(self):
        assert modelled_carriers("rg_generation_solar", ["solar"], False, True) == [
            "solar"
        ]
        assert modelled_carriers("rg_generation_hydro", ["hydro"], True, True) == [
            "ror",
            "hydro inflow",
            "PHS inflow",
        ]

    def test_gas_plants_count_for_biomass_only_with_domestic_fuels(self):
        with_fuels = modelled_carriers("rg_generation_biomass", [], True, True)
        without = modelled_carriers("rg_generation_biomass", [], True, False)
        assert "OCGT" in with_fuels
        assert "OCGT" not in without

    def test_regulatory_row_binds_in_the_base_year(self):
        reg = _register(_rg_row("mods.rg_generation_solar.targets.2025", 1.0))
        report = prepare_corridors(network(), reg, BASE_YEAR, BASE_YEAR, TOL)
        assert report.loc[0, "method"] == "constraint"

    def test_disabled_register_with_enabled_floors_stops_the_run(self):
        snakemake = SimpleNamespace(
            params=SimpleNamespace(
                corridors={"enable": False, "tol": TOL}, mods=_mods()
            )
        )
        with pytest.raises(ValueError, match="corridor register, which is disabled"):
            constraint_corridors(network(), snakemake, HORIZON)


# --------------------------------------------------------------------------
# F-RG-08-REQ-03: no target is weakened silently
# --------------------------------------------------------------------------


def _capped_network() -> pypsa.Network:
    """The test network with the extendable AT11 solar capped at zero."""
    n = network()
    n.generators.loc["AT11 solar-2030", "p_nom_max"] = 0.0
    return n


# AT11 solar: 5 MW x (1 + 0.8 + 0.1 + 0) x weighting 2
REACHABLE = 19.0


class TestNotWeakened:
    def test_target_above_the_reachable_supply_stops_the_run(self):
        reg = _register(_rg_row("mods.rg_generation_solar.targets.2030", 30.0))
        with pytest.raises(ValueError) as err:
            prepare_corridors(_capped_network(), reg, HORIZON, BASE_YEAR, TOL)
        message = str(err.value)
        assert "30.00" in message
        assert f"{REACHABLE:.2f}" in message
        assert "mods.rg_generation_solar.targets.2030" in message

    def test_reachable_target_passes(self):
        reg = _register(_rg_row("mods.rg_generation_solar.targets.2030", 18.0))
        report = prepare_corridors(_capped_network(), reg, HORIZON, BASE_YEAR, TOL)
        assert report.loc[0, "reachable"] == pytest.approx(REACHABLE)
        assert report.loc[0, "shortfall"] == 0.0

    def test_hydro_target_above_reach_is_reported_not_stopped(self, caplog):
        reg = _register(_rg_row("mods.rg_generation_hydro.targets.2030", 30.0))
        with caplog.at_level(logging.WARNING):
            report = prepare_corridors(_capped_network(), reg, HORIZON, BASE_YEAR, TOL)
        assert report.loc[0, "shortfall"] == pytest.approx(30.0 - REACHABLE)
        assert "Reported, not stopped" in caplog.text

    def test_capacity_target_above_the_potential_stops_the_run(self):
        n = network()
        n.links.loc["AT11 H2 Electrolysis", "p_nom_max"] = 0.5
        reg = _register(
            _rg_row(
                "mods.rg_electrolysis.targets.2030",
                1.0,
                component="Link",
                carrier="H2 Electrolysis",
                accessor="capacity",
            )
        )
        with pytest.raises(ValueError, match="rg_electrolysis.targets.2030"):
            prepare_corridors(n, reg, HORIZON, BASE_YEAR, TOL)

    def test_target_above_an_upper_row_names_both_origins(self):
        lower = _rg_row(
            "mods.rg_electrolysis.targets.2030",
            2.0,
            location="AT",
            component="Link",
            carrier="H2 Electrolysis",
            accessor="capacity",
        )
        upper = lower | {"sense": "max", "origin": "pemmdb", "2025": 1.0, "2030": 1.0}
        reg = _register(lower, upper)
        with pytest.raises(ValueError) as err:
            prepare_corridors(network(), reg, HORIZON, BASE_YEAR, TOL)
        assert "origin mods.rg_electrolysis.targets.2030" in str(err.value)
        assert "origin pemmdb" in str(err.value)

    def test_the_bound_is_the_target_in_every_horizon(self):
        reg = _register(_rg_row("mods.rg_generation_hydro.targets.2030", 30.0))
        report = prepare_corridors(_capped_network(), reg, HORIZON, BASE_YEAR, TOL)
        assert report.loc[0, "bound"] == 30.0

    def test_no_rg_code_clips_a_target(self):
        root = Path(__file__).resolve().parents[3]
        for module in ["mods/constraints/regulatory.py"]:
            source = (root / module).read_text()
            assert ".clip(" not in source
            assert "min(" not in source


# --------------------------------------------------------------------------
# natural_inflow: the EAG hydro expression of F-HY-10-REQ-01 in the register
# --------------------------------------------------------------------------


def _hydro_network() -> pypsa.Network:
    """Run-of-river, a reservoir and pumped storage in one Austrian region."""
    n = pypsa.Network()
    n.set_snapshots(pd.RangeIndex(4, name="snapshot"))
    n.snapshot_weightings.loc[:, :] = 2.0
    n.add("Bus", "AT1", carrier="AC", location="AT1")
    n.add("Bus", "AT1 hydro", carrier="hydro store", location="AT1")
    n.add("Bus", "AT1 PHS", carrier="PHS store", location="AT1")
    n.add("Generator", "AT1 ror", bus="AT1", carrier="ror", p_nom=2.0)
    n.add("Generator", "AT1 gas", bus="AT1", carrier="gas", p_nom=20, marginal_cost=100)
    n.add("Generator", "AT1 cheap", bus="AT1", carrier="gas", p_nom=3, marginal_cost=1)
    n.add(
        "Generator",
        "AT1 hydro inflow",
        bus="AT1 hydro",
        carrier="hydro inflow",
        p_nom=3.0,
    )
    n.add("Generator", "AT1 PHS inflow", bus="AT1 PHS", carrier="PHS inflow", p_nom=1.0)
    for name, bus in [("hydro", "AT1 hydro"), ("PHS", "AT1 PHS")]:
        n.add("Store", f"AT1 {name}", bus=bus, carrier=name, e_nom=100, e_cyclic=True)
    n.add(
        "Link",
        "AT1 hydro discharger",
        bus0="AT1 hydro",
        bus1="AT1",
        carrier="hydro discharger",
        p_nom=10,
        efficiency=0.9,
    )
    n.add(
        "Link",
        "AT1 PHS discharger",
        bus0="AT1 PHS",
        bus1="AT1",
        carrier="PHS discharger",
        p_nom=10,
        efficiency=0.866,
    )
    # cheap gas in the first snapshots: pumping it into PHS saves expensive gas
    n.add(
        "Link",
        "AT1 PHS charger",
        bus0="AT1",
        bus1="AT1 PHS",
        carrier="PHS charger",
        p_nom=10,
        efficiency=0.866,
    )
    n.add("Load", "AT1 load", bus="AT1", carrier="AC", p_set=[1, 1, 12, 12])
    return n


class TestFuelsCountOnlyWhenCovered:
    """Fuel-fired electricity counts as renewable only under full cover (D7)."""

    @staticmethod
    def _fuels(targets: dict, enable: bool = True) -> dict:
        return _mods()["rg_domestic_fuels"] | {"enable": enable, "targets": targets}

    @pytest.mark.parametrize(
        ("targets", "enable", "horizon", "expected"),
        [
            ({2030: 1.0}, True, 2030, True),
            ({2030: 1.0}, True, 2025, False),
            ({2030: 0.5}, True, 2030, False),
            ({2030: 0.5, 2040: 1.0}, True, 2040, True),
            ({2030: 1.0}, False, 2030, False),
        ],
    )
    def test_fuels_count_only_with_full_active_cover(
        self, targets, enable, horizon, expected
    ):
        cfg = self._fuels(targets, enable)
        assert fuels_count_as_renewable(cfg, horizon) is expected

    def test_biomass_target_splits_where_the_cover_starts(self):
        rows = _rows(_mods(rg_domestic_fuels=self._fuels({2040: 1.0})))
        biomass = rows[rows["origin"] == "mods.rg_generation_biomass.targets.2030"]
        assert len(biomass) == 2
        without, with_gas = (
            biomass[~biomass["carrier"].str.contains("OCGT")].iloc[0],
            biomass[biomass["carrier"].str.contains("OCGT")].iloc[0],
        )
        assert without[["2030", "2035"]].notna().all()
        assert without[["2040", "2050"]].isna().all()
        assert with_gas[["2030", "2035"]].isna().all()
        assert with_gas[["2040", "2050"]].notna().all()
        assert pd.isna(without["2025"]) and pd.isna(with_gas["2025"])

    def test_partial_cover_keeps_gas_plants_out_of_the_biomass_floor(self):
        rows = _rows(_mods(rg_domestic_fuels=self._fuels({2030: 0.5})))
        biomass = rows[rows["origin"].str.startswith("mods.rg_generation_biomass")]
        assert len(biomass) == 1
        assert "OCGT" not in biomass.iloc[0]["carrier"]

    def test_full_cover_from_the_start_is_one_row(self):
        rows = _rows()
        biomass = rows[rows["origin"].str.startswith("mods.rg_generation_biomass")]
        assert len(biomass) == 1
        assert "OCGT" in biomass.iloc[0]["carrier"]

    @staticmethod
    def _ocgt_in_balance(fuels: dict, horizon: int) -> bool:
        n = _eag_network()
        mods = _mods(
            rg_renewable_balance={"enable": True, "targets": {2025: 1.0}},
            rg_domestic_fuels=fuels,
        )
        eag.constraint_renewable_balance(n, _snakemake(mods), horizon)
        con = n.model.constraints[
            "GlobalConstraint-net-zero-electricity-production-AT-2025"
        ]
        ocgt = n.model.variables["Link-p"].sel(name="AT1 OCGT").labels.values
        return bool(np.isin(ocgt, con.lhs.vars.values).any())

    def test_balance_counts_gas_power_under_full_cover(self):
        assert self._ocgt_in_balance(self._fuels({2030: 1.0}), 2030)

    def test_balance_ignores_gas_power_before_the_cover_starts(self):
        assert not self._ocgt_in_balance(self._fuels({2030: 1.0}), 2025)

    def test_balance_ignores_gas_power_under_partial_cover(self):
        assert not self._ocgt_in_balance(self._fuels({2025: 0.5}), 2030)


class TestTargetsAreChecked:
    """An enabled block never loses its targets silently (F-RG-08-REQ-03 AC2)."""

    @pytest.mark.parametrize("block", ["rg_generation_solar", "rg_electrolysis"])
    def test_register_block_without_targets_stops_the_run(self, block):
        with pytest.raises(ValueError, match=f"mods.{block} is enabled but has no"):
            _rows(_mods(**{block: {"enable": True, "targets": {}}}))

    @pytest.mark.parametrize("value", [float("nan"), float("inf"), "nan"])
    def test_non_finite_target_stops_the_run(self, value):
        mods = _mods(rg_generation_wind={"enable": True, "targets": {2030: value}})
        with pytest.raises(ValueError, match="rg_generation_wind.targets.2030"):
            _rows(mods)

    @pytest.mark.parametrize(
        ("block", "entry"),
        [
            ("rg_renewable_balance", eag.constraint_renewable_balance),
            ("rg_domestic_fuels", eag.constraint_domestic_fuels),
        ],
    )
    def test_share_block_without_targets_stops_the_run(self, block, entry):
        mods = _mods(**{block: _mods()[block] | {"targets": {}}})
        with pytest.raises(ValueError, match=f"mods.{block} is enabled but has no"):
            entry(_eag_network(), _snakemake(mods), 2030)

    def test_non_finite_share_stops_the_run(self):
        mods = _mods(rg_renewable_balance={"enable": True, "targets": {2030: None}})
        with pytest.raises(ValueError, match="rg_renewable_balance.targets.2030"):
            eag.constraint_renewable_balance(_eag_network(), _snakemake(mods), 2030)


class TestNaturalInflow:
    ROW = {
        "location": "AT",
        "component": "Generator",
        "carrier": "ror+hydro inflow+PHS inflow",
        "bus_carrier": "",
        "accessor": "natural_inflow",
        "basis": "total",
        "scope": "horizon",
        "sense": "min",
        "origin": "mods.rg_generation_hydro.targets.2030",
    }

    def test_counts_inflow_weighted_by_the_turbine_and_no_pumped_water(self):
        reg = _register(self.ROW | {"2025": 1.0, "2030": 1.0})
        n = _hydro_network()
        solve(n, reg)
        p = n.generators_t.p.mul(n.snapshot_weightings.generators, axis=0).sum()
        expected = (
            p["AT1 ror"] + 0.9 * p["AT1 hydro inflow"] + 0.866 * p["AT1 PHS inflow"]
        )
        check = assert_model_matches_statistics(n, reg)
        assert check.loc[0, "value"] == pytest.approx(expected)
        # the model pumps, and the pumped water is not counted
        assert n.links_t.p0["AT1 PHS charger"].sum() > 0

    def test_reachable_value_is_the_weighted_inflow(self):
        reg = _register(self.ROW | {"2025": 1000.0, "2030": 1000.0})
        with pytest.raises(ValueError, match="largest value the model can reach"):
            prepare_corridors(
                _hydro_network(), reg.assign(origin="test"), HORIZON, BASE_YEAR, TOL
            )
        report = prepare_corridors(_hydro_network(), reg, HORIZON, BASE_YEAR, TOL)
        # 4 snapshots x weighting 2 x (2 + 0.9 x 3 + 0.866 x 1)
        assert report.loc[0, "reachable"] == pytest.approx(8 * (2 + 2.7 + 0.866))


# --------------------------------------------------------------------------
# F-RG-01: the shares between quantities follow the same rules
# --------------------------------------------------------------------------


def _eag_network() -> pypsa.Network:
    """An Austrian region with solar, a gas plant and a load."""
    n = pypsa.Network()
    n.set_snapshots(pd.RangeIndex(2, name="snapshot"))
    n.add("Bus", "AT1", carrier="AC", country="AT")
    n.add("Bus", "AT1 gas", carrier="gas", country="AT")
    n.add("Generator", "AT1 solar", bus="AT1", carrier="solar", p_nom=10)
    n.add(
        "Generator", "AT1 gas", bus="AT1 gas", carrier="gas", p_nom=10, marginal_cost=1
    )
    # four ports, as in the sector-coupled networks
    n.add(
        "Link",
        "AT1 OCGT",
        bus0="AT1 gas",
        bus1="AT1",
        bus2="",
        bus3="",
        bus4="",
        carrier="OCGT",
        p_nom=10,
    )
    n.add("Load", "AT1 load", bus="AT1", carrier="AC", p_set=4.0)
    n.meta = {
        "snakemake_config": {"renewable": {"solar": {}, "hydro": {"carriers": []}}}
    }
    n.optimize.create_model()
    return n


def _snakemake(mods: dict) -> SimpleNamespace:
    return SimpleNamespace(params=SimpleNamespace(mods=mods))


class TestShares:
    def test_balance_applies_from_the_start_year(self):
        n = _eag_network()
        eag.constraint_renewable_balance(n, _snakemake(_mods()), 2025)
        assert n.global_constraints.empty
        eag.constraint_renewable_balance(n, _snakemake(_mods()), 2035)
        assert list(n.global_constraints.index) == [
            "net-zero-electricity-production-AT-2030"
        ]

    def test_balance_share_scales_the_demand(self):
        mods = _mods(rg_renewable_balance={"enable": True, "targets": {2030: 0.5}})
        n = _eag_network()
        eag.constraint_renewable_balance(n, _snakemake(mods), 2030)
        name = "net-zero-electricity-production-AT-2030"
        assert n.global_constraints.at[name, "constant"] == pytest.approx(0.5 * 8.0)

    def test_two_balance_targets_are_two_constraints(self):
        mods = _mods(
            rg_renewable_balance={"enable": True, "targets": {2030: 0.8, 2035: 1.0}}
        )
        n = _eag_network()
        eag.constraint_renewable_balance(n, _snakemake(mods), 2040)
        constants = n.global_constraints["constant"]
        # each target enforces its own share of the demand
        assert constants.to_dict() == pytest.approx(
            {
                "net-zero-electricity-production-AT-2030": 0.8 * 8.0,
                "net-zero-electricity-production-AT-2035": 1.0 * 8.0,
            }
        )

    def test_disabled_balance_adds_nothing(self):
        mods = _mods(rg_renewable_balance={"enable": False, "targets": {2030: 1.0}})
        n = _eag_network()
        eag.constraint_renewable_balance(n, _snakemake(mods), 2030)
        assert n.global_constraints.empty

    def test_gas_for_power_without_green_gas_must_be_zero(self):
        n = _eag_network()
        eag.constraint_domestic_fuels(n, _snakemake(_mods()), 2030)
        con = n.model.constraints["GlobalConstraint-green-gas-production-AT-2030"]
        # only the gas burnt for electricity, with a negative sign: OCGT p <= 0
        terms = pd.Series(
            con.lhs.coeffs.values.ravel(), index=con.lhs.vars.values.ravel()
        )
        terms = terms[terms.index >= 0]
        ocgt = n.model.variables["Link-p"].sel(name="AT1 OCGT").labels.values.ravel()
        assert set(terms.index) == set(ocgt)
        assert (terms < 0).all()

    def test_biomethane_in_the_distribution_grid_counts_as_green_gas(self):
        """
        Verifies F-RG-01-REQ-02: biomethane counts where it enters the grid, and
        gas between the pressure levels is no production.
        """
        n = _eag_network()
        n.add("Bus", "AT1 low", carrier="gas low pressure", country="AT")
        n.add("Bus", "AT1 biogas", carrier="biogas", country="AT")
        ports = {"bus2": "", "bus3": "", "bus4": "", "p_nom": 10}
        for carrier, bus0, bus1 in [
            ("biogas to gas", "AT1 biogas", "AT1 low"),
            ("gas distribution grid", "AT1 gas", "AT1 low"),
            ("gas distribution compressor", "AT1 low", "AT1 gas"),
        ]:
            n.add(
                "Link", f"AT1 {carrier}", bus0=bus0, bus1=bus1, carrier=carrier, **ports
            )
        n.optimize.create_model()
        eag.constraint_domestic_fuels(n, _snakemake(_mods()), 2030)
        con = n.model.constraints["GlobalConstraint-green-gas-production-AT-2030"]
        terms = pd.Series(
            con.lhs.coeffs.values.ravel(), index=con.lhs.vars.values.ravel()
        )
        labels = n.model.variables["Link-p"].labels
        signs = {
            name: terms.get(int(label), 0) > 0
            for name in n.links.index
            for label in labels.sel(name=name).values.ravel()
            if int(label) in terms.index
        }
        assert signs == {"AT1 biogas to gas": True, "AT1 OCGT": False}

    def test_domestic_fuels_without_fuel_use_stops_the_run(self):
        n = _eag_network()
        n.remove("Link", "AT1 OCGT")
        n.optimize.create_model()
        with pytest.raises(ValueError, match="rg_domestic_fuels.targets.2030"):
            eag.constraint_domestic_fuels(n, _snakemake(_mods()), 2030)

    def test_balance_without_renewables_stops_the_run(self):
        n = _eag_network()
        n.remove("Generator", "AT1 solar")
        n.optimize.create_model()
        # without domestic fuels, electricity from gas does not count either
        mods = _mods(rg_domestic_fuels=_mods()["rg_domestic_fuels"] | {"enable": False})
        with pytest.raises(ValueError, match="rg_renewable_balance.targets.2030"):
            eag.constraint_renewable_balance(n, _snakemake(mods), 2030)


def test_names_carry_the_global_prefix():
    reg = _register(_rg_row("mods.rg_generation_solar.targets.2030", 1.0))
    n = network()
    solve(n, reg)
    assert GLOBAL_PREFIX + row_name(reg.iloc[0], HORIZON) in n.model.constraints
