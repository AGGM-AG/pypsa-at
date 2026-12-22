# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
The run prefix never changes behaviour (F-WF-12-REQ-02).

- No rule, ``mods`` module, AT script or test reads ``run.prefix`` to decide
  behaviour.
- The CI switch ``mods.ci`` is off by default and on in the CI test
  configuration, where it reduces the outputs of ``all_at``.
- Tests that relax in CI are listed in ``test/reference_values.py``.
- AT tests use the result folder they are given; without one they fall back
  to the newest folder and warn.

The ``all_at`` graphs are built once per test run, see
:mod:`test.workflow_graph`.
"""

import ast
import re
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import yaml

from test.conftest import result_path
from test.reference_values import CI_RELAXED_CHECKS
from test.workflow_graph import CONFIGS, ROOT
from test.workflow_graph import graph as build_graph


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
    }


def _graph(name: str) -> dict[str, Any]:
    return build_graph(*CONFIGS[name])[__name__]


# --------------------------------------------------------------------------
# Criterion 1: nothing reads the prefix to decide behaviour
# --------------------------------------------------------------------------

# files allowed to mention the prefix, and why that decides no behaviour
PREFIX_READERS = {
    "scripts/pypsa-at/configure_run.py": "writes the release prefix",
    "test/conftest.py": "run_resources_path locates the resources folder",
}
PREFIX_READ = re.compile(
    r"""\[["']run["']\]\[["']prefix["']\]"""
    r"""|["']run["'],\s*["']prefix["']"""
    r"""|(?<![.\w])run_prefix\b"""
    r"""|run\[["']prefix["']\]"""
    r"""|test-sector-myopic"""
)


def test_no_behaviour_reads_run_prefix() -> None:
    files = [
        *(ROOT / "rules/pypsa-at").glob("*.smk"),
        ROOT / "Snakefile",
        *(ROOT / "mods").rglob("*.py"),
        *(ROOT / "scripts/pypsa-at").glob("*.py"),
        *(ROOT / "test").rglob("*.py"),
    ]
    this_file = Path(__file__).resolve()
    readers = {
        str(path.relative_to(ROOT))
        for path in files
        if path.resolve() != this_file and PREFIX_READ.search(path.read_text())
    }
    assert readers <= set(PREFIX_READERS), readers - set(PREFIX_READERS)


# --------------------------------------------------------------------------
# Criteria 2 and 3: the CI switch selects CI behaviour
# --------------------------------------------------------------------------


def test_ci_switch_off_by_default() -> None:
    config = yaml.safe_load((ROOT / "config/config.at.yaml").read_text())
    assert config["mods"]["ci"] is False


def test_ci_switch_on_in_ci_configuration() -> None:
    for path in CONFIGS["ci"]:
        config = yaml.safe_load((ROOT / path).read_text())
        assert config["mods"]["ci"] is True, path


def test_default_run_produces_evaluations() -> None:
    graph = _graph("default")
    assert graph["ci"] is False
    assert graph["evaluation_jobs"]


def test_ci_run_skips_evaluations() -> None:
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


def test_listed_relaxations_name_existing_tests() -> None:
    """Every entry of the list belongs to a test that requests ``ci_relaxed``."""
    assert set(CI_RELAXED_CHECKS) <= _tests_requesting("ci_relaxed")


# --------------------------------------------------------------------------
# Criterion 4: tests use the result path they are given
# --------------------------------------------------------------------------


def test_tests_use_the_given_result_path(tmp_path: Path) -> None:
    config = SimpleNamespace(getoption=lambda name: str(tmp_path))
    assert result_path.__wrapped__(config) == tmp_path


def test_missing_result_path_falls_back_with_warning(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr("test.conftest.get_latest_results_folder", lambda: tmp_path)
    config = SimpleNamespace(getoption=lambda name: None)
    with pytest.warns(UserWarning, match="--result-path"):
        assert result_path.__wrapped__(config) == tmp_path
