# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Run naming and result-folder identity (F-WF-12) on the workflow and the tests.

- F-WF-12-REQ-02: the explicit CI switch ``mods.ci`` reduces the outputs of
  ``all_at``, the AT tests relax only the checks listed in
  ``test/reference_values.py``, and they read only the result folder they are
  given.
- F-WF-12-REQ-03: every solve writes the effective configuration into the
  result folder, equal to ``n.meta`` of the solved network.

The parse-time prefix check and the switch itself are unit-tested in
``test/test_mods/test_run_prefix.py``. The ``all_at`` graphs are built once
per test run, see :mod:`test.workflow_graph`.
"""

import ast
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import yaml

from mods.run_prefix import resolution_token
from mods.utils import network_config
from test.conftest import result_path
from test.reference_values import CI_RELAXED_CHECKS
from test.workflow_graph import CONFIGS, ROOT
from test.workflow_graph import graph as build_graph

SOLVE_RULE = "solve_network_at"


def summarise(workflow: Any) -> dict[str, Any]:
    """Summary of the built ``all_at`` graph (runs in the graph subprocess)."""
    return {
        "ci": workflow.config["mods"]["ci"],
        "evaluation_jobs": sorted(
            str(f)
            for job in workflow.dag.jobs
            for f in job.output
            if "evaluation/" in str(f)
        ),
        "solve_outputs": {
            job.wildcards["horizon"]: dict(job.output.items())
            for job in workflow.dag.jobs
            if job.rule.name == SOLVE_RULE
        },
    }


def _graph(name: str) -> dict[str, Any]:
    return build_graph(*CONFIGS[name])[__name__]


# --------------------------------------------------------------------------
# F-WF-12-REQ-02: the CI switch, not the prefix, selects CI behaviour
# --------------------------------------------------------------------------


def test_default_run_produces_evaluations() -> None:
    graph = _graph("default")
    assert graph["ci"] is False
    assert graph["evaluation_jobs"]


def test_ci_switch_skips_evaluations() -> None:
    """Criterion 3: with the switch, the CI run produces the reduced outputs."""
    graph = _graph("ci")
    assert graph["ci"] is True
    assert not graph["evaluation_jobs"]


def _tests_requesting(fixture: str) -> set[str]:
    """Names of the test functions in ``test/`` with ``fixture`` as argument."""
    names = set()
    for path in (ROOT / "test").rglob("test_*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                if fixture in {arg.arg for arg in node.args.args}:
                    names.add(node.name)
    return names


def test_ci_relaxes_only_listed_checks() -> None:
    """Criterion 3: the tests relaxed in CI are exactly the listed ones."""
    assert _tests_requesting("ci_relaxed") == set(CI_RELAXED_CHECKS)


def test_tests_need_the_result_path() -> None:
    """Criterion 4: without --result-path the AT tests fail, never guess."""
    config = SimpleNamespace(getoption=lambda name: None)
    with pytest.raises(pytest.fail.Exception, match="--result-path"):
        result_path.__wrapped__(config)


def test_tests_use_the_given_result_path(tmp_path: Path) -> None:
    config = SimpleNamespace(getoption=lambda name: str(tmp_path))
    assert result_path.__wrapped__(config) == tmp_path


# --------------------------------------------------------------------------
# F-WF-12-REQ-03: a result folder keeps its effective configuration
# --------------------------------------------------------------------------


@pytest.mark.parametrize("name", list(CONFIGS))
def test_every_solve_writes_its_configuration(name: str) -> None:
    """Criterion 1: each horizon's solve writes the configuration file."""
    solves = _graph(name)["solve_outputs"]
    assert solves
    for horizon, outputs in solves.items():
        assert outputs["config"].endswith(f"/configs/config.{horizon}.yaml")
        assert (
            Path(outputs["config"]).parent.parent
            == Path(outputs["network"]).parent.parent
        )


def _plain(config: dict) -> Any:
    """The configuration as plain JSON types, for comparison."""
    return json.loads(json.dumps(config, default=str))


def test_result_folder_configuration_matches_network(nc, result_path) -> None:
    """Criteria 1 and 3: the file exists and equals ``n.meta``."""
    for horizon, n in nc.networks.items():
        path = result_path / "configs" / f"config.{horizon}.yaml"
        assert path.is_file(), f"{path} is missing"
        stored = yaml.safe_load(path.read_text())
        assert _plain(stored) == _plain(network_config(n))


def test_resolution_readable_from_result_folder(nc, result_path) -> None:
    """Criterion 2: the resolution follows from the file, no network needed."""
    for horizon, n in nc.networks.items():
        path = result_path / "configs" / f"config.{horizon}.yaml"
        stored = yaml.safe_load(path.read_text())
        token = resolution_token(stored["clustering"]["temporal"])
        assert token in stored["run"]["prefix"].split("-")
        assert token == resolution_token(network_config(n)["clustering"]["temporal"])
