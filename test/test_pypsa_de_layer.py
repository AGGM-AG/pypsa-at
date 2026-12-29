# SPDX-FileCopyrightText: Contributors to PyPSA-AT <https://github.com/AGGM-AG/pypsa-at>
#
# SPDX-License-Identifier: MIT
"""Behaviour that PyPSA-AT relies on in the imported PyPSA-DE layer (F-EQ-11)."""

import importlib.util
from pathlib import Path

import pandas as pd
import pypsa
import pytest
import yaml

ROOT = Path(__file__).parent.parent


@pytest.fixture(scope="module")
def modify_prenetwork():
    """Load the module by path: its directory is not a valid package name."""
    path = ROOT / "scripts" / "pypsa-de" / "modify_prenetwork.py"
    spec = importlib.util.spec_from_file_location("modify_prenetwork_de", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_drop_hvc_to_air_only_in_germany(modify_prenetwork):
    n = pypsa.Network()
    n.add("Bus", ["DE4 0 waste", "AT111 waste", "co2 atmosphere"])
    n.add(
        "Link",
        "DE4 0 HVC to air",
        bus0="DE4 0 waste",
        bus1="co2 atmosphere",
        carrier="HVC to air",
    )
    n.add(
        "Link",
        "AT111 HVC to air",
        bus0="AT111 waste",
        bus1="co2 atmosphere",
        carrier="HVC to air",
    )
    n.add(
        "Link",
        "DE4 0 waste CHP",
        bus0="DE4 0 waste",
        bus1="co2 atmosphere",
        carrier="waste CHP",
    )

    modify_prenetwork.drop_hvc_to_air_in_de(n)

    assert set(n.links.index) == {"AT111 HVC to air", "DE4 0 waste CHP"}


def test_waste_is_regional():
    """Without regional waste buses no link starts with DE and the German rule is void."""
    config = {}
    for name in ("config.default.yaml", "config.de.yaml", "config.at.yaml"):
        text = (ROOT / "config" / name).read_text(encoding="utf-8")
        config.update(yaml.safe_load(text).get("sector") or {})

    assert config["waste_spatial"] is True


def test_custom_costs_use_one_discount_rate():
    """No custom cost file brings back a lower rate for single technologies."""
    costs = {}
    for name in ("config.default.yaml", "config.de.yaml", "config.at.yaml"):
        text = (ROOT / "config" / name).read_text(encoding="utf-8")
        costs.update(yaml.safe_load(text).get("costs") or {})

    records = pd.concat(pd.read_csv(ROOT / file) for file in costs["custom_cost_fn"])
    rates = records.loc[records["parameter"] == "discount rate", "value"].astype(float)

    assert not rates.empty
    assert (rates == 0.07).all()
