# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Licences of the data files AGGM adds and of the results (F-DA-09).

- REQ-01, REQ-02: registry rows and REUSE entries of the files in ``data/pypsa-at/``.
- REQ-03: the licence of a result follows from the sources the run reads.
- REQ-04: a paid study stops when it reads a source without commercial use.

The graph tests compare the sources the configuration declares as read with the
files the ``all_at`` jobs read; ``test_feature_toggles`` does it for the toggle
modes.
"""

import copy
import fnmatch
import subprocess
import sys
from functools import cache
from pathlib import Path
from typing import Any

import pypsa
import pytest
import tomllib
import yaml
from pydantic import ValidationError
from snakemake.utils import update_config

from mods.data_licences import (
    RESULT_LICENCE,
    attach_licence_to_network_meta,
    check_paid_study,
    read_licences,
    restricted_sources_read,
    result_licence,
)
from mods.utils import network_config
from scripts.lib.validation.config import find_invalid_entries, validate_config
from test.workflow_graph import CONFIGS, ROOT, graph

DATA_AT = "data/pypsa-at/"
BLOB = "https://github.com/AGGM-AG/pypsa-at/blob/main/"
ENERGIEMOSAIK_LICENCE = "CC-BY-NC-SA-3.0-AT"
POPULATION_KEY = {"mods": {"electricity_base_load": {"distribution_key": "population"}}}
PAID = {"mods": {"paid_study": {"enable": True}}}

# Files in data/pypsa-at/ that hold AGGM modelling decisions: they need no
# registry row and no REUSE entry (F-DA-01-REQ-01, F-DA-09-REQ-02). Any other
# file there is a data source.
MODELLING_DECISIONS = {
    "custom_costs.csv",
    "electricity_network_overrides.csv",
    "gas_powerplant_overrides_AT.csv",
    "grenzkraftwerke_AT.csv",
    "hydro_catchment_corrections_AT.csv",
    "hydro_diversion_overrides_AT.csv",
    "hydro_duplicate_plants_AT.csv",
    "hydro_technology_reclassification_AT.csv",
    "missing_hydro_plants_AT.csv",
    "pemmdb_technology_map.csv",
    "project_overrides.csv",
    "projects.csv",
    "tyndp_project_locations.csv",
    "tyndp_technology_map.csv",
    "tyndp_zones.csv",
}
# Data files PyPSA-AT adds outside data/pypsa-at/
OTHER_DATA_FILES = {"test/test_data/gas_calibration_targets_AT.csv"}


def restricted_sources(workflow: Any) -> dict[str, list[str]]:
    """Restricted sources the configuration declares and the jobs read."""
    licences = read_licences()
    inputs = {str(f) for job in workflow.dag.jobs for f in job.input}
    restricted = {
        dataset: row["url"].removeprefix(BLOB)
        if row["archive_status"] == "repository"
        else f"data/{dataset}/"
        for dataset, row in licences.items()
        if row["licence_passes_on"] == "yes" or row["commercial_use"] != "yes"
    }
    return {
        "declared": [r["dataset"] for r in restricted_sources_read(workflow.config)],
        "planned": sorted(
            dataset
            for dataset, path in restricted.items()
            if any(f.startswith(path) for f in inputs)
        ),
    }


def summarise(workflow: Any) -> dict[str, Any]:
    """This module's summary of the ``all_at`` graph (runs in the subprocess)."""
    return {
        "restricted_sources": restricted_sources(workflow),
        "result_licences": [
            {"run": job.wildcards.get("run"), **job.params.result_licence}
            for job in workflow.dag.jobs
            if job.rule.name == "solve_network_at"
        ],
    }


@cache
def _default_config() -> dict:
    config: dict = {}
    for file in ["config.default.yaml", "config.de.yaml", "config.at.yaml"]:
        update_config(config, yaml.safe_load((ROOT / "config" / file).read_text()))
    return config


def _config(*overrides: dict) -> dict:
    config = copy.deepcopy(_default_config())
    for override in overrides:
        update_config(config, copy.deepcopy(override))
    return config


def _licences(**changes: dict[str, str]) -> dict[str, dict[str, str]]:
    """The registry rows with the changed columns per dataset (``_`` for ``-``)."""
    licences = read_licences()
    for name, columns in changes.items():
        licences[name.replace("_", "-")] |= columns
    return licences


def _unrestricted() -> dict[str, dict[str, str]]:
    """The registry with commercial use of every source but Energiemosaik."""
    return {
        name: row if name == "energiemosaik-at" else row | {"commercial_use": "yes"}
        for name, row in read_licences().items()
    }


# --- REQ-01, REQ-02: files in the repository ---------------------------------


def _tracked(*paths: str) -> set[str]:
    out = subprocess.run(
        ["git", "ls-files", *paths],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return set(out.stdout.splitlines())


def _repository_files() -> dict[str, dict[str, str]]:
    return {
        row["url"].removeprefix(BLOB): row
        for row in read_licences().values()
        if row["archive_status"] == "repository"
    }


def _reuse(path: str) -> dict[str, Any] | None:
    """The last matching ``REUSE.toml`` entry, which wins (REUSE 3.3)."""
    annotations = tomllib.loads((ROOT / "REUSE.toml").read_text())["annotations"]
    matches = [
        a for a in annotations if any(fnmatch.fnmatchcase(path, p) for p in a["path"])
    ]
    return matches[-1] if matches else None


def test_every_at_file_is_registered_or_a_modelling_decision() -> None:
    decisions = {DATA_AT + name for name in MODELLING_DECISIONS}
    registry = {DATA_AT + "versions.csv"}
    assert _tracked(DATA_AT) == decisions | registry | set(_repository_files())


def test_every_data_file_has_a_reuse_entry() -> None:
    """REQ-02 criterion 1: an entry of its own, not one of an upstream pattern."""
    files = {DATA_AT + "versions.csv", *_repository_files(), *OTHER_DATA_FILES}
    for file in sorted(files):
        entry = _reuse(file)
        assert entry, f"{file} has no entry in REUSE.toml"
        assert file in entry["path"], f"{file} is covered by {entry['path']}"


@pytest.mark.parametrize("path", sorted(_repository_files()))
def test_reuse_entry_agrees_with_the_registry(path: str) -> None:
    licence = _repository_files()[path]["license"]
    expected = {"permission requested": "LicenseRef-permission-requested"}
    entry = _reuse(path)
    assert entry
    assert entry["SPDX-License-Identifier"] == expected.get(licence, licence)


def test_every_reuse_licence_has_its_text() -> None:
    """REQ-02 criterion 2."""
    annotations = tomllib.loads((ROOT / "REUSE.toml").read_text())["annotations"]
    used = {a["SPDX-License-Identifier"] for a in annotations}
    texts = {path.stem for path in (ROOT / "LICENSES").glob("*.txt")}
    assert used <= texts


# --- REQ-03: licence of the result -------------------------------------------


def test_result_with_energiemosaik_carries_its_licence() -> None:
    """Criterion 2, F-ED-03-REQ-03 criterion 2."""
    licence = result_licence(_config())
    assert licence["licence"] == ENERGIEMOSAIK_LICENCE
    assert [s["dataset"] for s in licence["sources"]] == ["energiemosaik-at"]
    assert "Energiemosaik" in licence["sources"][0]["attribution"]


@pytest.mark.parametrize(
    "override",
    [POPULATION_KEY, {"mods": {"electricity_base_load": {"enable": False}}}],
    ids=["population key", "feature off"],
)
def test_result_without_marked_source_is_cc_by(override: dict) -> None:
    """Criterion 1."""
    licence = result_licence(_config(override))
    assert licence["licence"] == RESULT_LICENCE == "CC-BY-4.0"
    assert licence["sources"] == []


def test_metadata_lists_sources_without_commercial_permission() -> None:
    """Criterion 4: also in a run licensed CC-BY-4.0."""
    licence = result_licence(_config(POPULATION_KEY))
    assert licence["licence"] == "CC-BY-4.0"
    listed = {s["dataset"]: s["license"] for s in licence["no_commercial_permission"]}
    expected = {
        name: row["license"]
        for name, row in read_licences().items()
        if row["commercial_use"] != "yes" and name != "energiemosaik-at"
    }
    assert expected
    assert listed == expected
    with_key = result_licence(_config())["no_commercial_permission"]
    assert {s["dataset"] for s in with_key} == {*expected, "energiemosaik-at"}


def test_a_newly_marked_source_counts_as_read() -> None:
    licences = _licences(osm={"licence_passes_on": "yes"})
    licence = result_licence(_config(), licences)
    assert licence["licence"] == f"{ENERGIEMOSAIK_LICENCE} AND ODbL-1.0"
    assert [s["dataset"] for s in licence["sources"]] == ["energiemosaik-at", "osm"]


def test_licence_survives_the_network_file(tmp_path: Path) -> None:
    n = pypsa.Network()
    licence = result_licence(_config(PAID))
    attach_licence_to_network_meta(n, licence)
    n.export_to_netcdf(tmp_path / "n.nc")
    assert pypsa.Network(tmp_path / "n.nc").meta["licence"] == licence


@pytest.fixture(scope="module")
def population_overlay(tmp_path_factory: pytest.TempPathFactory) -> str:
    path = tmp_path_factory.mktemp("licences") / "population.yaml"
    path.write_text(yaml.safe_dump(POPULATION_KEY))
    return str(path)


@pytest.mark.parametrize("name", CONFIGS)
def test_declared_sources_are_the_planned_ones(name: str) -> None:
    sources = graph(*CONFIGS[name])[__name__]["restricted_sources"]
    assert "energiemosaik-at" in sources["planned"]
    assert sources["declared"] == sources["planned"]


def test_solve_rule_carries_the_licence() -> None:
    licences = graph(*CONFIGS["default"])[__name__]["result_licences"]
    assert licences
    expected = result_licence(_config())
    assert all(entry.items() >= expected.items() for entry in licences)


def test_population_key_gives_a_cc_by_run(population_overlay: str) -> None:
    summary = graph(population_overlay)[__name__]
    sources = summary["restricted_sources"]
    assert "energiemosaik-at" not in sources["planned"]
    assert sources["declared"] == sources["planned"]
    assert {entry["licence"] for entry in summary["result_licences"]} == {"CC-BY-4.0"}


def _scenario_overlay(folder: Path, scenarios: dict[str, dict]) -> str:
    """Config overlay that runs the given scenarios from a file of its own."""
    file = folder / "scenarios.yaml"
    file.write_text(yaml.safe_dump(scenarios))
    overlay = folder / "config.yaml"
    run = {"name": list(scenarios), "scenarios": {"enable": True, "file": str(file)}}
    overlay.write_text(yaml.safe_dump({"run": run}))
    return str(overlay)


def test_each_scenario_carries_its_own_licence(tmp_path: Path) -> None:
    overlay = _scenario_overlay(tmp_path, {"nc": {}, "clean": POPULATION_KEY})
    entries = graph(overlay)[__name__]["result_licences"]
    assert {(entry["run"], entry["licence"]) for entry in entries} == {
        ("nc", ENERGIEMOSAIK_LICENCE),
        ("clean", "CC-BY-4.0"),
    }


def test_solved_networks_state_their_licence(nc: Any) -> None:
    """Criteria 1 and 2, REQ-04 criterion 4 on a solved run."""
    for year, n in nc.networks.items():
        block = network_config(n)["mods"]["electricity_base_load"]
        marked = block["enable"] and block["distribution_key"] == "energiemosaik"
        licence = n.meta["licence"]
        expected = ENERGIEMOSAIK_LICENCE if marked else "CC-BY-4.0"
        assert licence["licence"] == expected, year
        assert bool(licence["sources"]) == marked, year
        expected_list = result_licence(network_config(n))["no_commercial_permission"]
        assert expected_list, year
        assert licence["no_commercial_permission"] == expected_list, year
        assert (
            licence["paid_study"] is network_config(n)["mods"]["paid_study"]["enable"]
        ), year


# --- REQ-04: paid study ------------------------------------------------------


def test_paid_study_names_every_blocked_source() -> None:
    """Criterion 1."""
    with pytest.raises(ValueError, match=r"mods\.paid_study\.enable") as error:
        check_paid_study({"run_a": _config(PAID)})
    blocked = {
        name for name, r in read_licences().items() if r["commercial_use"] != "yes"
    }
    assert blocked >= {"energiemosaik-at", "wind-production-at", "gas-storage-at"}
    assert all(f"run 'run_a': {name} " in str(error.value) for name in blocked)


def test_paid_study_fails_with_the_energiemosaik_key() -> None:
    """F-ED-03-REQ-02 criterion 4, independent of the other blocked sources."""
    licences = _unrestricted()
    with pytest.raises(ValueError, match="energiemosaik-at"):
        check_paid_study({"r": _config(PAID)}, licences)
    check_paid_study({"r": _config(PAID, POPULATION_KEY)}, licences)


def test_paid_study_checks_every_run() -> None:
    configs = {"free": _config(), "paid": _config(PAID)}
    with pytest.raises(ValueError, match="run 'paid'") as error:
        check_paid_study(configs)
    assert "run 'free'" not in str(error.value)


def test_unclear_answer_counts_as_not_allowed() -> None:
    licences = _unrestricted() | {
        "osm": read_licences()["osm"] | {"commercial_use": "unknown"}
    }
    with pytest.raises(ValueError, match="osm"):
        check_paid_study({"r": _config(PAID, POPULATION_KEY)}, licences)


def test_setting_is_off_by_default() -> None:
    """Criterion 2."""
    assert _default_config()["mods"]["paid_study"] == {"enable": False}
    check_paid_study({"r": _config()})


@pytest.mark.parametrize("scenario", [False, True], ids=["base config", "scenario"])
def test_workflow_stops_before_the_first_job(tmp_path: Path, scenario: bool) -> None:
    """Criterion 1: the Snakefile fails while it is parsed."""
    if scenario:
        overlay = _scenario_overlay(tmp_path, {"free": {}, "paid": PAID})
    else:
        overlay = str(tmp_path / "paid.yaml")
        Path(overlay).write_text(yaml.safe_dump(PAID))
    result = subprocess.run(
        [sys.executable, "-m", "test.workflow_graph", overlay],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
    assert "mods.paid_study.enable is true" in result.stderr
    assert "energiemosaik-at" in result.stderr
    if scenario:
        assert "run 'paid'" in result.stderr
        assert "run 'free'" not in result.stderr
    assert "Building DAG of jobs" not in result.stderr


def test_setting_is_a_documented_model_field() -> None:
    """Criterion 3."""
    config = validate_config({})
    assert config.mods.paid_study.enable is False
    field = type(config.mods.paid_study).model_fields["enable"]
    assert "stops before the first job" in field.description
    assert "commercial_use" in field.description


@pytest.mark.parametrize("block", [{"enable": "yes"}, {"enabled": True}])
def test_wrong_setting_is_rejected(block: dict) -> None:
    with pytest.raises(ValidationError, match="paid_study"):
        validate_config({"mods": {"paid_study": block}})


def test_other_mods_blocks_stay_valid() -> None:
    validate_config(_default_config())
    assert "mods.paid_study" not in find_invalid_entries(_default_config())
