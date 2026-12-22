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


def _snakemake(tmp_path, *, enable=True, pemmdb=True, adjustments=None):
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
            adjustments=adjustments or {"electricity": False, "sector": False},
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
    main(_snakemake(tmp_path, enable=False, adjustments=adjustments))
