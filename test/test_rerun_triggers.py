# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Rerun triggers for changes of AT code and AT configuration (F-WF-07).

- F-WF-07-REQ-01: every rule declares as input the AT code its script loads.
  The test imports each script that reaches AT code, and the custom extra
  functionality of the solve, and compares the AT files it loads with the
  declared inputs. Equality proves all three criteria: Snakemake reruns a job
  when a declared input is newer than its output, so a changed module plans
  exactly the rules that load it.
- F-WF-07-REQ-02: AT code reads configuration only through rule params. A
  static check bans ``snakemake.config`` in AT code, a call graph checks that
  every param the AT code of a rule reads is a param of that rule, and a graph
  with a second scenario shows that its overrides reach the params of the
  rules that read them. Snakemake reruns a job whose params changed.

The ``all_at`` graphs are built once per test run, see :mod:`test.workflow_graph`.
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

from test.workflow_graph import CONFIGS, ROOT
from test.workflow_graph import graph as build_graph

AT_CODE_DIRS = ("mods/", "scripts/pypsa-at/", "evals/")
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
    extra = extra if isinstance(extra, str) else None
    return {
        "rule": rule.name,
        "script": _relative(rule.script),
        "extra": _relative(extra) if extra else None,
        "code": sorted(f for f in inputs if f.startswith(AT_CODE_DIRS)),
        "param_names": sorted(params.keys()),
    }


def summarise(workflow: Any) -> dict[str, Any]:
    """Scripts, declared AT code and params of the graph (runs in the subprocess)."""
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
        _rule_entry(rule, [f for f in rule.input if isinstance(f, str)], rule.params)
        for rule in workflow.rules
        if rule.script
        and rule.name not in planned
        and _relative(rule.script).startswith(AT_CODE_DIRS)
    ]
    return {"jobs": jobs, "static": static}


def _code_entries(summary: dict[str, Any]) -> list[dict[str, Any]]:
    """One entry per rule and distinct declared code of a graph summary."""
    entries = {}
    for entry in summary["jobs"] + summary["static"]:
        entries[(entry["rule"], entry["extra"], *entry["code"])] = entry
    return list(entries.values())


def _imports(path: Path) -> set[str]:
    """Module names a file imports, anywhere in the file."""
    names = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            names |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            names.add(node.module)
            names |= {f"{node.module}.{alias.name}" for alias in node.names}
    return names


@cache
def _may_load_at_code(script: str) -> bool:
    """
    Whether a script reaches AT code through its repository imports.

    Follows imports statically, with the import path of a script job (the
    script's folder and the project root), so upstream scripts that load AT
    code only through other upstream modules are probed as well. Scripts that
    reach no AT code are not imported: many upstream scripts run on import.
    """
    search = (ROOT / script).parent, ROOT
    todo, seen = [ROOT / script], set()
    while todo:
        path = todo.pop()
        if path in seen:
            continue
        seen.add(path)
        if path.relative_to(ROOT).as_posix().startswith(AT_CODE_DIRS):
            return True
        for name in _imports(path):
            parts = name.split(".")
            for i in range(1, len(parts) + 1):
                for base in search:
                    candidate = base.joinpath(*parts[:i])
                    for source in (
                        candidate.with_suffix(".py"),
                        candidate / "__init__.py",
                    ):
                        if source.is_file():
                            todo.append(source)
    return False


# Imports each script, and the extra functionality the way solve_network.py
# does, in one interpreter. Third-party packages stay loaded between scripts;
# repository modules are dropped after each, so every script loads them anew.
PROBE = """
import importlib, json, runpy, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve()
def repo_modules():
    return {
        name: Path(module.__file__).resolve()
        for name, module in list(sys.modules.items())
        if getattr(module, "__file__", None)
        and Path(module.__file__).resolve().is_relative_to(root)
        and not Path(module.__file__).resolve().is_relative_to(root / ".pixi")
    }
results, path = [], list(sys.path)
for script, extra in json.loads(sys.argv[2]):
    script = root / script
    sys.path[:] = [str(script.parent), str(root), *path]
    runpy.run_path(str(script), run_name="f_wf_07_probe")
    if extra:
        sys.path.append(str((root / extra).parent))
        importlib.import_module(Path(extra).stem)
    loaded = repo_modules()
    results.append(sorted(p.relative_to(root).as_posix() for p in loaded.values()))
    for name in loaded:
        del sys.modules[name]
print(json.dumps(results))
"""


@cache
def _loaded_at_code() -> dict[tuple[str, str | None], set[str]]:
    """AT code each probed script loads, for the graphs of all ``CONFIGS``."""
    pairs = sorted(
        {
            (entry["script"], entry["extra"])
            for configfiles in CONFIGS.values()
            for entry in _code_entries(build_graph(*configfiles)[__name__])
            if entry["extra"] or _may_load_at_code(entry["script"])
        },
        key=str,
    )
    result = subprocess.run(
        [sys.executable, "-c", PROBE, str(ROOT), json.dumps(pairs)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        pytest.fail(f"Importing the scripts failed:\n{result.stderr[-3000:]}")
    loaded = json.loads(result.stdout.splitlines()[-1])
    return {
        (script, extra): {f for f in files if f.startswith(AT_CODE_DIRS)} - {script}
        for (script, extra), files in zip(pairs, loaded)
    }


@pytest.fixture
def code_entries(workflow_graph: dict[str, Any]) -> list[dict[str, Any]]:
    return _code_entries(workflow_graph[__name__])


# --------------------------------------------------------------------------
# F-WF-07-REQ-01: rules declare all AT code they load
# --------------------------------------------------------------------------


def test_rules_declare_the_at_code_they_load(
    code_entries: list[dict[str, Any]],
) -> None:
    errors = []
    for entry in code_entries:
        if not entry["extra"] and not _may_load_at_code(entry["script"]):
            if entry["code"]:
                errors.append(f"{entry['rule']} declares {entry['code']}")
            continue
        loaded = set(_loaded_at_code()[entry["script"], entry["extra"]])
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


def _is_params(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Attribute)
        and node.attr == "params"
        and isinstance(node.value, ast.Name)
        and node.value.id == "snakemake"
    )


def _param_reads(node: ast.AST) -> set[str]:
    """Names read as ``snakemake.params.X`` or ``snakemake.params["X"]``."""
    names = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Attribute) and _is_params(child.value):
            names.add(child.attr)
        elif (
            isinstance(child, ast.Subscript)
            and _is_params(child.value)
            and isinstance(child.slice, ast.Constant)
        ):
            names.add(child.slice.value)
    return names - {"get", "items", "keys"}


def _referenced(node: ast.AST, aliases: dict[str, str]) -> set[str]:
    """Names a node references, import aliases resolved to the imported name."""
    names = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Name):
            names.add(child.id)
        elif isinstance(child, ast.Attribute):
            names.add(child.attr)
    return names | {aliases[name] for name in names if name in aliases}


def _params_read_by(entry: dict[str, Any]) -> set[str]:
    """
    Params that the code a rule runs reads, by a call graph over function names.

    Starts at the module-level code of the script (its ``__main__`` block
    included) and the extra functionality, and follows every function of the
    loaded files that a reached function refers to by name.
    """
    files = [entry["script"], *entry["code"]]
    functions: dict[str, list[ast.AST]] = {}
    aliases: dict[str, str] = {}
    for file in files:
        for node in ast.walk(ast.parse((ROOT / file).read_text())):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                functions.setdefault(node.name, []).append(node)
            elif isinstance(node, ast.ImportFrom):
                aliases |= {a.asname: a.name for a in node.names if a.asname}
    tree = ast.parse((ROOT / entry["script"]).read_text())
    module_code = ast.Module(
        body=[
            n for n in tree.body if not isinstance(n, ast.FunctionDef | ast.ClassDef)
        ],
        type_ignores=[],
    )
    reads = _param_reads(module_code)
    todo = _referenced(module_code, aliases)
    if entry["extra"]:
        todo.add(Path(entry["extra"]).stem)
    seen = set()
    while todo:
        name = todo.pop()
        if name in seen or name not in functions:
            continue
        seen.add(name)
        for function in functions[name]:
            reads |= _param_reads(function)
            todo |= _referenced(function, aliases)
    return reads


def test_rules_provide_the_params_their_at_code_reads(
    code_entries: list[dict[str, Any]],
) -> None:
    """Every ``snakemake.params`` name the AT code of a rule reads is a param of it."""
    errors = []
    for entry in code_entries:
        if not entry["script"].startswith(AT_CODE_DIRS) and not entry["code"]:
            continue
        if missing := sorted(_params_read_by(entry) - set(entry["param_names"])):
            errors.append(f"{entry['rule']} lacks params {missing}")
    assert not errors, "\n".join(errors)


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
    graph = build_graph(*CONFIGS["ci"], str(tmp / "config.yaml"))
    return {"base": base, **graph[__name__]}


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
