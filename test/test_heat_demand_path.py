# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
The scenario names the Austrian heat-demand path (F-HT-01-REQ-01 AC1).

``mods.demand.update_heat_nea.scenario`` selects the Heat Map rasters that
``build_heat_demand_at`` reads. The default stack uses Transition, and a
configuration that sets ``WEM`` runs the WEM sensitivity, e.g.
``snakemake --config 'mods={demand: {update_heat_nea: {scenario: WEM}}}'``. Both are checked
on the ``all_at`` job graph, so the test proves the rasters each run reads.
"""

from pathlib import Path
from typing import Any

import pytest
import yaml

from test.workflow_graph import CONFIGS, ROOT, graph

RULE = "build_heat_demand_at"

# The 2021 base raster exists for WEM only and is read by both paths.
EXPECTED = {
    "Transition": ["Transition_2030.tif", "Transition_2050.tif", "WEM_2021.tif"],
    "WEM": ["WEM_2021.tif", "WEM_2030.tif", "WEM_2050.tif"],
}


def summarise(workflow: Any) -> dict[str, Any]:
    """Heat Map rasters per ``build_heat_demand_at`` job (graph subprocess)."""
    return {
        str(job.output[0]): sorted(Path(f).name for f in job.input.heatmaps)
        for job in workflow.dag.jobs
        if job.rule.name == RULE
    }


def _rasters(*configfiles: str) -> dict[str, list[str]]:
    rasters = graph(*configfiles)[__name__]
    assert rasters, f"no {RULE} job in the graph"
    return rasters


# The CI configuration switches the AT heat demand off, so only the default
# stack has ``build_heat_demand_at`` jobs.
def test_default_reads_transition_rasters() -> None:
    for output, rasters in _rasters(*CONFIGS["default"]).items():
        assert rasters == EXPECTED["Transition"], output


def test_wem_setting_reads_wem_rasters(tmp_path: Path) -> None:
    wem = tmp_path / "heat_demand_wem.yaml"
    wem.write_text(
        yaml.safe_dump({"mods": {"demand": {"update_heat_nea": {"scenario": "WEM"}}}})
    )
    for output, rasters in _rasters(*CONFIGS["default"], str(wem)).items():
        assert rasters == EXPECTED["WEM"], output


# Keys that moved into mods.demand.update_heat_nea: {retired path: new key}
RETIRED_KEYS = {
    ("demand", "heat"): "mods.demand.update_heat_nea.enable",
    ("sector", "heat_demand_scenario"): "mods.demand.update_heat_nea.scenario",
}
CONFIG_FILES = sorted((ROOT / "config").rglob("*.yaml"))


def _retired_keys(settings: dict[str, Any]) -> list[str]:
    """Retired heat keys that ``settings`` sets, with their replacement."""
    found = []
    for path, new_key in RETIRED_KEYS.items():
        value: Any = settings
        for key in path:
            value = value.get(key) if isinstance(value, dict) else None
        if value is not None:
            found.append(f"{'.'.join(path)}: use {new_key}")
    return found


@pytest.mark.parametrize(
    "path", CONFIG_FILES, ids=[str(f.relative_to(ROOT)) for f in CONFIG_FILES]
)
def test_no_config_file_sets_a_retired_key(path: Path) -> None:
    """F-HT-02-REQ-04 AC5: in no configuration file and no scenario override."""
    settings = yaml.safe_load(path.read_text()) or {}
    scenarios = [value for value in settings.values() if isinstance(value, dict)]
    found = [key for part in (settings, *scenarios) for key in _retired_keys(part)]
    assert not found, f"{path.relative_to(ROOT)} sets retired keys: {found}"


@pytest.mark.parametrize("path", RETIRED_KEYS, ids=".".join)
def test_retired_key_is_found(path: tuple[str, str]) -> None:
    """The check above sees every retired key, also when its value is false."""
    section, key = path
    assert _retired_keys({section: {key: False}})
