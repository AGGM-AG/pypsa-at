# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
F-OT-02-REQ-02: one TYNDP edition and scenario per run, recorded in the network.

The unit tests run without a solved network; the test on ``nc`` is an AT
integration test on a solved run.
"""

import re
from pathlib import Path

import pypsa
from pypsa import NetworkCollection

from mods.utils import (
    TYNDP_NO_SCENARIO,
    attach_tyndp_to_network_meta,
    network_config,
    tyndp_tables_read,
)
from test.conftest import require_config

ROOT = Path(__file__).parents[1]
AT_RULES = sorted((ROOT / "rules" / "pypsa-at").glob("*.smk"))
# the extract itself is shared by every run and built from the base config
SHARED_RULES = {"build_tyndp_extract_at", "retrieve_tyndp_extract_at"}


def _mods(**enabled: bool) -> dict:
    blocks = [
        "tyndp",
        "tyndp_lower_bounds",
        "tyndp_cross_border_flow_limits",
        "tyndp_h2_imports",
    ]
    mods = {block: {"enable": enabled.get(block, True)} for block in blocks}
    mods["tyndp"] |= {"edition": 2026, "scenario": "NT+"}
    return mods


SECTOR = {"h2_topology_tyndp": True}


def test_meta_records_edition_and_scenario_per_table():
    n = pypsa.Network()
    attach_tyndp_to_network_meta(n, _mods(), SECTOR)
    assert n.meta["tyndp"] == {
        "enable": True,
        "edition": "2026",
        "datasets": {
            "pemmdb_capacities": "NT+",
            "hydro_inflows": TYNDP_NO_SCENARIO,
            "ntc": TYNDP_NO_SCENARIO,
            "h2_imports": TYNDP_NO_SCENARIO,
        },
    }


def test_meta_lists_no_table_without_tyndp_data():
    n = pypsa.Network()
    attach_tyndp_to_network_meta(n, _mods(tyndp=False), SECTOR)
    assert n.meta["tyndp"]["datasets"] == {}
    assert n.meta["tyndp"]["enable"] is False


def test_tables_follow_the_toggles():
    mods = _mods(
        tyndp_lower_bounds=False,
        tyndp_cross_border_flow_limits=False,
        tyndp_h2_imports=False,
    )
    assert tyndp_tables_read(mods, SECTOR) == ["pemmdb_capacities", "hydro_inflows"]


def _rules() -> dict[str, str]:
    """Every AT rule and its text."""
    rules = {}
    for path in AT_RULES:
        parts = re.split(r"^\s*rule (\w+):", path.read_text(), flags=re.M)
        rules |= dict(zip(parts[1::2], parts[2::2]))
    return rules


def test_every_reader_of_the_extract_gets_the_run_scenario():
    """
    A scenario override reaches every TYNDP resource (criterion 3).

    Every AT rule that reads a table of the extract passes the run's
    ``mods.tyndp`` block, resolved per scenario, to its script, which selects
    the rows of that edition and scenario and fails without them.
    """
    readers = {
        name: text
        for name, text in _rules().items()
        if 'tyndp_extract("' in text and name not in SHARED_RULES
    }
    assert readers, "no AT rule reads the TYNDP extract"
    missing = [
        name
        for name, text in readers.items()
        if 'tyndp=config_provider("mods", "tyndp")' not in text
    ]
    assert not missing, f"Rules without the run's mods.tyndp: {missing}"


def test_solved_network_records_the_tyndp_data(nc: NetworkCollection) -> None:
    """
    The solved network records the TYNDP edition and scenario of its run.

    Verifies F-OT-02-REQ-02.
    """
    require_config(nc, "mods", "tyndp", enable=False)
    for name in nc.index:
        n = nc[name]
        tyndp = network_config(n)["mods"]["tyndp"]
        meta = n.meta["tyndp"]
        assert meta["edition"] == str(tyndp["edition"])
        assert meta["datasets"]["pemmdb_capacities"] == tyndp["scenario"]
