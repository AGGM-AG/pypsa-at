# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Upstream heat behaviour that PyPSA-AT relies on or overrides (F-HT-02-REQ-01).

A failing test means an upstream merge changed the heat model: check the effect
on Austrian heat, then update the pinned value. That the neutralised settings do
not change Austrian heat Loads is tested in
``test/test_mods/demand/test_heat_demand.py``.
"""

import importlib.util
from functools import cache
from pathlib import Path
from types import ModuleType
from typing import Any

import pandas as pd
import pypsa
import pytest
import yaml
from snakemake.utils import update_config

ROOT = Path(__file__).resolve().parents[1]


@cache
def _config() -> dict[str, Any]:
    """The configuration of a run without scenario overrides."""
    config: dict[str, Any] = {}
    for name in ("config.default.yaml", "config.de.yaml", "config.at.yaml"):
        update_config(config, yaml.safe_load((ROOT / "config" / name).read_text()))
    return config


@cache
def _modify_prenetwork_de() -> ModuleType:
    """The PyPSA-DE script; its folder is no valid package name."""
    path = ROOT / "scripts" / "pypsa-de" / "modify_prenetwork.py"
    spec = importlib.util.spec_from_file_location("modify_prenetwork_de", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _setting(path: str) -> Any:
    value = _config()
    for key in path.split("."):
        value = value[key]
    return value


# Kept: these settings shape Austrian heat supply or the hourly profile.
KEPT = {
    "sector.cluster_heat_buses": True,
    "sector.heat_vent": {"urban central": True, "urban decentral": True, "rural": True},
    "sector.boilers": True,
    "sector.oil_boilers": False,
    "sector.biomass_boiler": True,
    "sector.solar_thermal": True,
    "sector.time_dep_hp_cop": True,
    "sector.heat_pump_sink_T_individual_heating": 55.0,
    "existing_capacities.default_heating_lifetime": 20,
    "energy.energy_totals_year": 2023,
}
# Neutralised for the annual sum of the Austrian heat Loads.
NEUTRALISED = {
    "sector.reduce_space_heat_exogenously": True,
    "sector.district_heating.district_heating_loss": 0.15,
    "sector.district_heating.potential": 0.3,
}


@pytest.mark.parametrize(("path", "value"), (KEPT | NEUTRALISED).items())
def test_heat_setting_is_unchanged(path: str, value: Any) -> None:
    assert _setting(path) == value


def test_austria_has_no_own_district_heating_temperatures() -> None:
    """The upstream fallback applies."""
    settings = _setting("sector.district_heating.supply_temperature_approximation")
    for key in ("max_forward_temperature_baseyear", "min_forward_temperature_baseyear"):
        assert "AT" not in settings[key]


def test_heat_pump_sources_are_unchanged() -> None:
    assert _setting("sector.heat_pump_sources") == {
        "urban central": ["air"],
        "urban decentral": ["air"],
        "rural": ["air", "ground"],
    }


def test_german_heat_rules_leave_austria_alone() -> None:
    assert set(_setting("new_decentral_fossil_boiler_ban")) == {"DE"}
    budgets = _setting("solving.constraints.decentral_heat_budgets")
    assert {country for budget in budgets.values() for country in budget} == {"DE"}


def test_water_pits_are_removed_before_their_first_year() -> None:
    """PyPSA-DE applies the first year of a technology in every country."""
    assert _setting("first_technology_occurrence")["Store"] == {
        "urban central water pits": 2035
    }
    n = pypsa.Network()
    n.add("Bus", "AT11 pits")
    n.add("Store", "AT11 pits", bus="AT11 pits", carrier="urban central water pits")
    remove = _modify_prenetwork_de().first_technology_occurrence
    occurrence = {"Store": {"urban central water pits": 2035}}
    remove(n, occurrence, 2035)
    assert len(n.stores) == 1
    remove(n, occurrence, 2030)
    assert n.stores.empty


def test_new_boilers_are_tied_to_the_heat_load() -> None:
    """
    PyPSA-DE ``fix_new_boiler_profiles`` in every country.

    ``update_new_boiler_profiles`` rebuilds the result from the final Loads.
    """
    n = pypsa.Network()
    n.set_snapshots(pd.RangeIndex(2))
    n.add("Bus", ["gas", "AT11 rural heat"])
    n.add("Load", "AT11 rural heat", bus="AT11 rural heat", p_set=[1.0, 4.0])
    n.add(
        "Link",
        "AT11 boiler",
        bus0="gas",
        bus1="AT11 rural heat",
        carrier="rural gas boiler",
        p_nom_extendable=True,
    )
    _modify_prenetwork_de().fix_new_boiler_profiles(n)
    for attr in ("p_min_pu", "p_max_pu"):
        assert n.links_t[attr]["AT11 boiler"].tolist() == [0.25, 1.0]
