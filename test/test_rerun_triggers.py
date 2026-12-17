# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Rerun triggers for changes of AT code and AT configuration (F-WF-07).

- F-WF-07-REQ-01: every rule declares as input the AT code its script loads.
  The test imports each script, and the custom extra functionality of the
  solve, in a fresh interpreter and compares the AT files it loads with the
  declared inputs. Equality proves all three criteria: Snakemake reruns a job
  when a declared input is newer than its output, so a changed module plans
  exactly the rules that load it.
- F-WF-07-REQ-02: AT code reads configuration only through rule params. A
  static check bans ``snakemake.config`` in AT code, and a graph with a second
  scenario shows that its overrides reach the params of the rules that read
  them. Snakemake reruns a job whose params changed.

The graphs are built in a subprocess, see :mod:`test.workflow_graph`.
"""

import ast
import json
import subprocess
import sys
from functools import cache
from pathlib import Path
from typing import Any

import pytest
import yaml

from test.workflow_graph import ROOT, built_workflow, run_graph_module

TARGET = "all_at"
AT_CODE_DIRS = ("mods/", "scripts/pypsa-at/", "evals/")
CONFIGS = {
    "default": [],
    "ci": ["config/test/config.at10.yaml"],
}
SCENARIO = "F_WF_07_probe"
# Overrides of the probe scenario: {marker: (override, rules whose params carry it)}
OVERRIDES = {
    "0.123456": (
        {"mods": {"methane_pyrolysis": {"utilization_share": 0.123456}}},
        {"compose_network_at", "solve_network_at"},
    ),
    "0.654321": (
        {"biomass": {"share_sustainable_potential_available": {2040: 0.654321}}},
        {"compose_network_at"},
    ),
}


def _relative(path: str | Path) -> str:
    return Path(path).resolve().relative_to(ROOT).as_posix()


def _rule_entry(rule: Any, inputs: list[str], params: Any) -> dict[str, Any]:
    extra = getattr(params, "custom_extra_functionality", None)
    return {
        "rule": rule.name,
        "script": _relative(rule.script),
        "extra": _relative(extra) if extra else None,
        "code": sorted(f for f in inputs if f.startswith(AT_CODE_DIRS)),
    }


def _summarise(configfiles: list[str]) -> dict[str, Any]:
    """Scripts, declared AT code and params of the graph (runs in the subprocess)."""
    with built_workflow(configfiles, TARGET) as workflow:
        jobs = []
        for job in workflow.dag.jobs:
            if not job.rule.script:
                continue
            entry = _rule_entry(job.rule, [str(f) for f in job.input], job.params)
            entry["wildcards"] = dict(job.wildcards)
            entry["params"] = json.dumps(dict(job.params.items()), default=str)
            jobs.append(entry)
        # AT rules that this configuration defines but does not plan
        planned = {job["rule"] for job in jobs}
        static = [
            _rule_entry(rule, [f for f in rule.input if isinstance(f, str)], None)
            for rule in workflow.rules
            if rule.script
            and rule.name not in planned
            and _relative(rule.script).startswith(AT_CODE_DIRS)
        ]
        return {"jobs": jobs, "static": static}


@cache
def _graph(*configfiles: str) -> dict[str, Any]:
    return run_graph_module("test.test_rerun_triggers", list(configfiles))


PROBE = """
import importlib, runpy, sys
from pathlib import Path
root, script, extra = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
sys.path[:0] = [str(script.parent), str(root)]
runpy.run_path(str(script), run_name="f_wf_07_probe")
if extra:
    sys.path.append(str(Path(extra).parent))
    importlib.import_module(Path(extra).stem)
for module in list(sys.modules.values()):
    if getattr(module, "__file__", None):
        print(module.__file__)
"""


def _may_load_at_code(script: str) -> bool:
    """
    Whether a script may load AT code: AT scripts and upstream scripts with AT blocks.

    Upstream scripts load AT code only inside marked PyPSA-AT blocks. Many of
    them run code on import, so they cannot be probed.
    """
    text = (ROOT / script).read_text()
    return script.startswith(AT_CODE_DIRS) or "Block Maintained by PyPSA-AT" in text


@cache
def _loaded_at_code(script: str, extra: str | None) -> list[str]:
    """AT code files a script loads, measured in a fresh interpreter."""
    result = subprocess.run(
        [sys.executable, "-c", PROBE, str(ROOT), str(ROOT / script), extra or ""],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        pytest.fail(f"Importing {script} failed:\n{result.stderr[-3000:]}")
    files = set()
    for line in result.stdout.splitlines():
        path = Path(line).resolve()
        if path.is_relative_to(ROOT):
            files.add(path.relative_to(ROOT).as_posix())
    return sorted({f for f in files if f.startswith(AT_CODE_DIRS)} - {script})


@pytest.fixture(scope="module", params=list(CONFIGS))
def code_entries(request: pytest.FixtureRequest) -> list[dict[str, Any]]:
    """One entry per rule and distinct declared code of the graph."""
    graph = _graph(*CONFIGS[request.param])
    entries = {}
    for entry in graph["jobs"] + graph["static"]:
        entries[(entry["rule"], entry["extra"], *entry["code"])] = entry
    return list(entries.values())


# --------------------------------------------------------------------------
# F-WF-07-REQ-01: rules declare all AT code they load
# --------------------------------------------------------------------------


def test_rules_declare_the_at_code_they_load(
    code_entries: list[dict[str, Any]],
) -> None:
    errors = []
    for entry in code_entries:
        if not _may_load_at_code(entry["script"]):
            if entry["code"]:
                errors.append(f"{entry['rule']} declares {entry['code']}")
            continue
        loaded = set(_loaded_at_code(entry["script"], entry["extra"]))
        if entry["extra"]:
            loaded.add(entry["extra"])
        declared = set(entry["code"])
        if missing := sorted(loaded - declared):
            errors.append(f"{entry['rule']} does not declare {missing}")
        if superfluous := sorted(declared - loaded):
            errors.append(f"{entry['rule']} declares unloaded {superfluous}")
    assert not errors, "Declare AT code with at_code() in the rule:\n" + "\n".join(
        errors
    )


def test_solve_declares_the_extra_functionality(
    code_entries: list[dict[str, Any]],
) -> None:
    solves = [e for e in code_entries if e["rule"] == "solve_network_at"]
    assert solves
    for entry in solves:
        assert entry["extra"] == "scripts/pypsa-at/additional_functionality.py"
        assert entry["extra"] in entry["code"]
        assert "mods/constraints/eag.py" in entry["code"]


def test_mods_exports_resolve_to_their_submodule() -> None:
    """The lazy exports of ``mods`` load the module that ``at_code`` declares."""
    code = (
        "import importlib, mods, sys\n"
        "for name, module in mods._SUBMODULES.items():\n"
        "    assert getattr(mods, name) is getattr(importlib.import_module(module), name)\n"
        "print(sorted(mods.__all__) == sorted(mods._SUBMODULES))\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr[-3000:]
    assert result.stdout.strip() == "True"


def test_importing_mods_loads_no_submodule() -> None:
    code = "import mods, sys\nprint(sorted(m for m in sys.modules if m.startswith('mods.')))"
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True
    )
    assert result.stdout.strip() == "[]", result.stderr[-3000:]


# --------------------------------------------------------------------------
# F-WF-07-REQ-02: AT code reads configuration only through rule params
# --------------------------------------------------------------------------


def _at_code_files() -> list[Path]:
    files = [*ROOT.glob("mods/**/*.py"), *ROOT.glob("scripts/pypsa-at/*.py")]
    return sorted(files)


@pytest.mark.parametrize("path", _at_code_files(), ids=_relative)
def test_at_code_reads_no_job_config(path: Path) -> None:
    reads = [
        node.lineno
        for node in ast.walk(ast.parse(path.read_text()))
        if isinstance(node, ast.Attribute)
        and node.attr == "config"
        and isinstance(node.value, ast.Name)
        and node.value.id == "snakemake"
    ]
    assert not reads, (
        f"{_relative(path)} reads snakemake.config in lines {reads}; "
        "pass the value as a rule param instead"
    )


def _deep_merge(base: dict, override: dict) -> dict:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


@pytest.fixture(scope="module")
def scenario_graph(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    """CI graph with the CI scenario and a probe scenario that adds the overrides."""
    tmp = tmp_path_factory.mktemp("scenarios")
    ci = yaml.safe_load((ROOT / CONFIGS["ci"][0]).read_text())
    at = yaml.safe_load((ROOT / "config/config.at.yaml").read_text())
    scenarios = yaml.safe_load((ROOT / at["run"]["scenarios"]["file"]).read_text())
    base = ci["run"]["name"][0]
    probe = scenarios[base]
    for override, _ in OVERRIDES.values():
        probe = _deep_merge(probe, override)
    scenarios[SCENARIO] = probe
    (tmp / "scenarios.yaml").write_text(yaml.safe_dump(scenarios))
    run = {"name": [base, SCENARIO], "scenarios": {"file": str(tmp / "scenarios.yaml")}}
    (tmp / "config.yaml").write_text(yaml.safe_dump({"run": run}))
    return {"base": base, **_graph(*CONFIGS["ci"], str(tmp / "config.yaml"))}


def _params_per_run(graph: dict[str, Any], run: str) -> dict[tuple, str]:
    return {
        (
            job["rule"],
            *sorted((k, v) for k, v in job["wildcards"].items() if k != "run"),
        ): (job["params"])
        for job in graph["jobs"]
        if job["wildcards"].get("run") == run
    }


@pytest.mark.parametrize("marker", sorted(OVERRIDES))
def test_scenario_override_reaches_rule_params(
    scenario_graph: dict[str, Any], marker: str
) -> None:
    base = _params_per_run(scenario_graph, scenario_graph["base"])
    probe = _params_per_run(scenario_graph, SCENARIO)
    carrying = {key for key, params in probe.items() if marker in params}
    assert {key[0] for key in carrying} >= OVERRIDES[marker][1]
    for key in carrying:
        assert key in base, f"{key} exists only in the probe scenario"
        assert marker not in base[key]
        assert probe[key] != base[key], f"{key[0]} params do not change"


if __name__ == "__main__":
    print(json.dumps(_summarise(sys.argv[1:]), default=str))
