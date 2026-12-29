# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Joining the sources into the corridor register (F-SC-02-REQ-01)."""

from types import SimpleNamespace

import pandas as pd
import pytest
from build_corridors_at import main

HORIZONS = [2025, 2030]


def _source(path, location: str) -> str:
    pd.DataFrame(
        [
            {
                "location": location,
                "component": "Generator",
                "carrier": "ror",
                "bus_carrier": "",
                "accessor": "capacity",
                "basis": "total",
                "scope": "horizon",
                "sense": "max",
                "origin": "test",
                "2025": 1.0,
                "2030": 2.0,
            }
        ]
    ).to_csv(path, index=False)
    return str(path)


def _snakemake(tmp_path, *, enable=True, pemmdb=True, adjustments=None, nuclear=False):
    return SimpleNamespace(
        input=SimpleNamespace(
            hydro=_source(tmp_path / "hydro.csv", "AT"),
            pemmdb=_source(tmp_path / "pemmdb.csv", "CZ"),
            regulatory=_source(tmp_path / "regulatory.csv", "AT11"),
            projects=_source(tmp_path / "projects.csv", "AT12"),
        ),
        params=SimpleNamespace(
            planning_horizons=HORIZONS,
            corridors={"enable": enable, "tol": 0.1},
            pemmdb_enable=pemmdb,
            tyndp_enable=True,
            adjustments=adjustments or {"electricity": False, "sector": False},
            projects={"nuclear_from_projects": nuclear},
        ),
    )


def test_sources_are_joined(tmp_path):
    register = main(_snakemake(tmp_path))
    assert sorted(register["location"]) == ["AT", "AT11", "AT12", "CZ"]


def test_disabled_pemmdb_rows_are_left_out(tmp_path):
    register = main(_snakemake(tmp_path, pemmdb=False))
    assert sorted(register["location"]) == ["AT", "AT11", "AT12"]


def test_adjustments_next_to_the_register_fail(tmp_path):
    adjustments = {"electricity": {"Generator": {"onwind": {"p_nom_max": 2}}}}
    with pytest.raises(ValueError, match=r"\['electricity'\]"):
        main(_snakemake(tmp_path, adjustments=adjustments))


def test_adjustments_without_the_register_pass(tmp_path):
    adjustments = {"electricity": {"Generator": {"onwind": {"p_nom_max": 2}}}}
    register = main(_snakemake(tmp_path, enable=False, adjustments=adjustments))
    assert not register.empty


def _nuclear_source(path, origin: str) -> str:
    row = {
        "location": "All",
        "component": "Link",
        "carrier": "nuclear",
        "bus_carrier": "",
        "accessor": "capacity",
        "basis": "additions",
        "scope": "horizon",
        "sense": "max",
        "origin": origin,
        "2025": 0.0,
        "2030": 0.0,
    }
    pd.DataFrame([row]).to_csv(path, index=False)
    return str(path)


def test_nuclear_bound_twice_fails(tmp_path):
    """F-SC-06-REQ-03 c7: with nuclear from projects, no other row bounds nuclear."""
    sm = _snakemake(tmp_path, nuclear=True)
    sm.input.pemmdb = _nuclear_source(tmp_path / "pemmdb.csv", "mods.PEMMDB_corridors")
    sm.input.projects = _nuclear_source(
        tmp_path / "projects.csv", "mods.projects.nuclear_from_projects"
    )
    with pytest.raises(ValueError, match=r"\['mods.PEMMDB_corridors'\] bound nuclear"):
        main(sm)


def test_nuclear_project_row_alone_passes(tmp_path):
    sm = _snakemake(tmp_path, nuclear=True)
    sm.input.projects = _nuclear_source(
        tmp_path / "projects.csv", "mods.projects.nuclear_from_projects"
    )
    assert "nuclear" in set(main(sm)["carrier"])
