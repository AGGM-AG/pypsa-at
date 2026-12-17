# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Upstream rule interception by ``use rule … as …_at`` plus ``ruleorder`` (F-WF-03).

The tests build the job graph of ``all_at`` for the default configuration and
the CI configuration and check the AT rule files against it:

- F-WF-03-REQ-01: overrides live in the AT file named after their upstream
  module and are included after it.
- F-WF-03-REQ-02: AT rule names end in ``_at``, ``ruleorder`` only ranks rules
  that produce the same output, and overrides keep the upstream inputs.
- F-WF-03-REQ-03: the overrides required by the enabled features are planned,
  and their upstream rules are not.

Snakemake keeps global state, so the graph is built in a subprocess that runs
this file as a script and returns a JSON summary. Building the graph needs no
data in ``data/`` or ``resources/`` and no network: the ``cached-http`` storage
plugin skips its remote checks.
"""

import json
import re
import subprocess
import sys
from collections.abc import Callable
from functools import cache
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
AT_RULE_DIR = "rules/pypsa-at"
TARGET = "all_at"

CONFIGS = {
    "default": [],
    "ci": ["config/test/config.at10.yaml"],
}

USE_RULE = re.compile(r"^\s*use rule (\w+) as (\w+)", re.MULTILINE)
RULE_DEF = re.compile(r"^\s*(?:rule|checkpoint) (\w+)\s*:", re.MULTILINE)
RULEORDER = re.compile(r"^\s*ruleorder:\s*([\w\s>]+?)\s*(?:#.*)?$", re.MULTILINE)
INCLUDE = re.compile(r'^\s*include:\s*"([^"]+)"', re.MULTILINE)

# Overrides of rules that only PyPSA-DE defines (no PyPSA-Eur root rule). They
# live in the AT file of their workflow phase. Owner decision 2026-12-17.
PHASE_FILE_EXCEPTIONS = {
    "build_wasserstoff_kernnetz_at": "build_sector.smk",
}

# Upstream inputs an override drops on purpose: {override: {input: reason}}.
DROPPED_INPUTS: dict[str, dict[str, str]] = {}


def _always(config: dict[str, Any]) -> bool:
    return True


def _nea_transport(config: dict[str, Any]) -> bool:
    return config["demand"]["transport"]["use_nea_demand"]


def _kernnetz(config: dict[str, Any]) -> bool:
    return config["wasserstoff_kernnetz"]["enable"]


def _klien_onwind(config: dict[str, Any]) -> bool:
    clustering = config["clustering"]
    return (
        clustering["mode"] == "administrative"
        and clustering["administrative"].get("AT") == 2
    )


# F-WF-03-REQ-03: AT rules that features require, the upstream rules they
# replace (empty for new AT steps) and the condition that enables them.
REQUIRED_AT_RULES: list[tuple[str, list[str], Callable[[dict[str, Any]], bool]]] = [
    ("base_network_at", ["base_network"], _always),
    ("build_nuts3_shapes_at", ["build_nuts3_shapes"], _always),
    ("modify_nuts3_shapes_at", ["build_nuts3_shapes"], _always),
    ("build_powerplants_at", ["build_powerplants"], _always),
    ("overwrite_powerplants_at", ["build_powerplants"], _always),
    ("build_renewable_profiles_onwind_raw_at", ["build_renewable_profiles"], _always),
    (
        "build_renewable_profiles_onwind_klien_at",
        ["build_renewable_profiles"],
        _always,
    ),
    ("determine_availability_matrix_onwind_nuts3_at", [], _klien_onwind),
    ("build_renewable_profiles_onwind_nuts3_at", [], _klien_onwind),
    ("cluster_gas_network_at", ["cluster_gas_network"], _always),
    ("modify_brownfield_gas_network_at", ["cluster_gas_network"], _always),
    ("build_transport_demand_at", ["build_transport_demand"], _nea_transport),
    ("build_wasserstoff_kernnetz_at", ["build_wasserstoff_kernnetz"], _kernnetz),
    ("compose_network_at", ["compose_network_de", "compose_network"], _always),
    ("solve_network_at", ["solve_network_de", "solve_network"], _always),
]


# --------------------------------------------------------------------------
# Static parsing of the rule files
# --------------------------------------------------------------------------


def _smk_files() -> list[Path]:
    return sorted(p for p in (ROOT / "rules").rglob("*.smk"))


def _is_at_file(path: Path) -> bool:
    return path.parent == ROOT / AT_RULE_DIR


@cache
def _at_rules() -> dict[str, Path]:
    """Every rule defined in ``rules/pypsa-at`` and the file it is in."""
    rules = {}
    for path in (ROOT / AT_RULE_DIR).glob("*.smk"):
        text = path.read_text()
        for name in RULE_DEF.findall(text):
            rules[name] = path
        for _, name in USE_RULE.findall(text):
            rules[name] = path
    return rules


@cache
def _parents() -> dict[str, str]:
    """``{child: parent}`` of every ``use rule parent as child`` in ``rules/``."""
    parents = {}
    for path in _smk_files():
        for parent, child in USE_RULE.findall(path.read_text()):
            parents[child] = parent
    return parents


@cache
def _definition_files() -> dict[str, Path]:
    """File of every rule defined in ``rules/`` (``rule`` or ``use rule``)."""
    files = {}
    for path in _smk_files():
        text = path.read_text()
        for name in RULE_DEF.findall(text):
            files.setdefault(name, path)
        for _, name in USE_RULE.findall(text):
            files.setdefault(name, path)
    return files


@cache
def _at_ruleorders() -> list[list[str]]:
    """Every ``ruleorder`` chain in ``rules/pypsa-at``, highest priority first."""
    chains = []
    for path in (ROOT / AT_RULE_DIR).glob("*.smk"):
        for clause in RULEORDER.findall(path.read_text()):
            chains.append([name.strip() for name in clause.split(">")])
    return chains


def _root(rule: str) -> str:
    """Follow ``use rule`` inheritance to the rule that defines it first."""
    parents = _parents()
    while rule in parents:
        rule = parents[rule]
    return rule


def _upstream_rules_of(at_rule: str) -> list[str]:
    """Upstream rules an AT rule overrides by inheritance or ``ruleorder``."""
    at_rules = _at_rules()
    upstream = []
    parent = _parents().get(at_rule)
    if parent is not None and parent not in at_rules:
        upstream.append(parent)
    for chain in _at_ruleorders():
        if at_rule in chain:
            lower = chain[chain.index(at_rule) + 1 :]
            upstream += [r for r in lower if r not in at_rules]
    return list(dict.fromkeys(upstream))


# --------------------------------------------------------------------------
# Job graph, built in a subprocess
# --------------------------------------------------------------------------


def _build_graph(configfiles: list[str]) -> dict[str, Any]:
    """Build the ``all_at`` graph and summarise it (runs in the subprocess)."""
    from snakemake.api import SnakemakeApi
    from snakemake.settings.types import (
        ConfigSettings,
        DAGSettings,
        OutputSettings,
        ResourceSettings,
        StorageSettings,
    )
    from snakemake_interface_common.plugin_registry.plugin import TaggedSettings
    from snakemake_interface_storage_plugins.registry import StoragePluginRegistry

    # The API does not read plugin settings from environment variables.
    http_plugin = StoragePluginRegistry().get_plugin("cached-http")
    http_settings = TaggedSettings()
    http_settings.register_settings(http_plugin.settings_cls(skip_remote_checks=True))

    with SnakemakeApi(OutputSettings()) as api:
        workflow_api = api.workflow(
            resource_settings=ResourceSettings(),
            config_settings=ConfigSettings(configfiles=[Path(f) for f in configfiles]),
            storage_settings=StorageSettings(),
            storage_provider_settings={"cached-http": http_settings},
            snakefile=ROOT / "Snakefile",
            workdir=ROOT,
        )
        workflow_api.dag(DAGSettings(targets={TARGET}, forceall=True))
        workflow = workflow_api._workflow
        workflow._prepare_dag(
            forceall=True, ignore_incomplete=True, lock_warn_only=True
        )
        workflow._build_dag()

        at_rules = _at_rules()
        upstream_rules = [r for r in workflow.rules if r.name not in at_rules]

        jobs = []
        for job in workflow.dag.jobs:
            name = job.rule.name
            entry = {
                "rule": name,
                "wildcards": dict(job.wildcards),
                "inputs": sorted(job.input._names),
                "outputs": [str(f) for f in job.output],
            }
            if name in at_rules:
                entry["upstream_producers"] = sorted(
                    {
                        rule.name
                        for rule in upstream_rules
                        for f in job.output
                        if rule.is_producer(str(f))
                    }
                )
                parent = _parents().get(name)
                if parent is not None:
                    expanded = workflow.get_rule(parent).expand_input(job.wildcards)
                    entry["parent_inputs"] = sorted(expanded[0]._names)
            jobs.append(entry)

        static = {}
        for name in at_rules:
            if not workflow.is_rule(name):  # defined only under a config switch
                continue
            rule = workflow.get_rule(name)
            static[name] = {
                "inputs": sorted(rule.input._names),
                "outputs": [str(f) for f in rule.output],
            }
        for name in {r for chain in _at_ruleorders() for r in chain}:
            if not workflow.is_rule(name):
                continue
            rule = workflow.get_rule(name)
            static.setdefault(name, {"outputs": [str(f) for f in rule.output]})
        for name in set(_parents().values()):
            if workflow.is_rule(name):
                static.setdefault(name, {})["inputs"] = sorted(
                    workflow.get_rule(name).input._names
                )

        return {
            "config": workflow.config,
            "jobs": jobs,
            "static": static,
            "ruleorder": [list(chain) for chain in workflow._ruleorder.order],
        }


@cache
def _graph(name: str) -> dict[str, Any]:
    result = subprocess.run(
        [sys.executable, __file__, *CONFIGS[name]],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        pytest.fail(f"Building the {TARGET} graph failed:\n{result.stderr[-3000:]}")
    return json.loads(result.stdout.splitlines()[-1])


@pytest.fixture(scope="session", params=list(CONFIGS))
def graph(request: pytest.FixtureRequest) -> dict[str, Any]:
    return _graph(request.param)


def _jobs_of(graph: dict[str, Any], rule: str) -> list[dict[str, Any]]:
    return [job for job in graph["jobs"] if job["rule"] == rule]


# --------------------------------------------------------------------------
# F-WF-03-REQ-01: AT rule files mirror the upstream modules they override
# --------------------------------------------------------------------------


def _overrides() -> dict[str, list[str]]:
    """AT rules that override at least one upstream rule."""
    return {
        rule: upstream for rule in _at_rules() if (upstream := _upstream_rules_of(rule))
    }


def test_overrides_exist() -> None:
    assert _overrides(), "No AT override found: is the rule file parser broken?"


@pytest.mark.parametrize("at_rule", sorted(_overrides()))
def test_override_lives_in_file_of_upstream_module(at_rule: str) -> None:
    at_file = _at_rules()[at_rule].name
    if at_rule in PHASE_FILE_EXCEPTIONS:
        assert at_file == PHASE_FILE_EXCEPTIONS[at_rule]
        return
    definition_files = _definition_files()
    for upstream in _overrides()[at_rule]:
        root_file = definition_files[_root(upstream)]
        assert not _is_at_file(root_file)
        assert at_file == root_file.name, (
            f"{at_rule} overrides {upstream} from {root_file.relative_to(ROOT)}, "
            f"so it belongs in {AT_RULE_DIR}/{root_file.name}, not {at_file}"
        )


def test_at_rule_files_are_included_after_upstream_counterparts() -> None:
    includes = INCLUDE.findall((ROOT / "Snakefile").read_text())
    for path in sorted({_at_rules()[rule] for rule in _overrides()}):
        at_include = f"{AT_RULE_DIR}/{path.name}"
        upstream_include = f"rules/{path.name}"
        assert at_include in includes
        assert upstream_include in includes, f"{path.name} has no upstream module"
        assert includes.index(upstream_include) < includes.index(at_include)


# --------------------------------------------------------------------------
# F-WF-03-REQ-02: overrides by rule inheritance and the _at suffix
# --------------------------------------------------------------------------


def test_at_rule_names_end_in_at() -> None:
    wrong = sorted(rule for rule in _at_rules() if not rule.endswith("_at"))
    assert not wrong, f"Rules in {AT_RULE_DIR} without the _at suffix: {wrong}"


def _ancestors(rule: str) -> set[str]:
    """Rules that ``rule`` inherits from with ``use rule``, transitively."""
    parents = _parents()
    ancestors = set()
    while rule in parents:
        rule = parents[rule]
        ancestors.add(rule)
    return ancestors


def test_upstream_rules_are_overridden_by_inheritance() -> None:
    """
    Every upstream rule that an AT rule ranks below is overridden by inheritance.

    An AT rule that inherits with ``use rule`` ranks only above its own
    ancestors. An AT step without inheritance that writes the final file of an
    upstream rule (e.g. ``modify_nuts3_shapes_at``) needs that upstream rule
    redirected to another output by an ``_at`` override
    (``build_nuts3_shapes_at``).
    """
    redirected = {
        parent
        for rule in _at_rules()
        if rule in _parents()
        for parent in _ancestors(rule)
    }
    for rule, upstream in _overrides().items():
        ancestors = _ancestors(rule)
        for upstream_rule in upstream:
            if ancestors:
                assert upstream_rule in ancestors, (
                    f"{rule} ranks above {upstream_rule}, which it does not inherit "
                    f"from (it inherits from {sorted(ancestors)})"
                )
            else:
                assert upstream_rule in redirected, (
                    f"{rule} ranks above {upstream_rule}, but no AT rule overrides "
                    f"{upstream_rule} with use rule ... as ..._at"
                )


def _producible(graph: dict[str, Any], high: str, low: str) -> bool:
    jobs = _jobs_of(graph, high)
    if jobs:
        return any(low in job["upstream_producers"] for job in jobs)
    static = graph["static"]
    return bool(set(static[high]["outputs"]) & set(static[low]["outputs"]))


def test_ruleorder_only_between_rules_with_shared_output() -> None:
    """A ruleorder ranks an AT rule only above rules that make the same file."""
    for chain in _at_ruleorders():
        for i, high in enumerate(chain[:-1]):
            for low in chain[i + 1 :]:
                if high not in _at_rules() or low in _at_rules():
                    continue
                assert any(_producible(_graph(c), high, low) for c in CONFIGS), (
                    f"ruleorder {high} > {low}: the rules share no output"
                )


def test_at_rules_without_ruleorder_have_distinct_outputs(
    graph: dict[str, Any],
) -> None:
    """AT rules outside every ruleorder write files no upstream rule makes."""
    ranked = {rule for chain in _at_ruleorders() for rule in chain}
    for job in graph["jobs"]:
        if job["rule"] in _at_rules() and job["rule"] not in ranked:
            assert not job["upstream_producers"], (
                f"{job['rule']} writes {job['outputs']}, which "
                f"{job['upstream_producers']} can also produce: add a ruleorder "
                "or change the output"
            )


def test_ruleorders_are_registered(graph: dict[str, Any]) -> None:
    registered = {tuple(chain) for chain in graph["ruleorder"]}
    for chain in _at_ruleorders():
        assert tuple(chain) in registered


def test_overrides_keep_upstream_inputs(graph: dict[str, Any]) -> None:
    """Inputs of an ``_at`` override contain every upstream input it keeps."""
    for rule in sorted(r for r in _at_rules() if r in _parents()):
        allowed = set(DROPPED_INPUTS.get(rule, {}))
        jobs = _jobs_of(graph, rule)
        static = graph["static"]
        if jobs:
            pairs = [(set(j["parent_inputs"]), set(j["inputs"])) for j in jobs]
        elif rule not in static:  # defined only under a config switch
            continue
        else:
            pairs = [
                (set(static[_parents()[rule]]["inputs"]), set(static[rule]["inputs"]))
            ]
        for parent_inputs, inputs in pairs:
            dropped = parent_inputs - inputs - allowed
            assert not dropped, (
                f"{rule} drops the upstream inputs {sorted(dropped)} of "
                f"{_parents()[rule]}; keep them or list them in DROPPED_INPUTS"
            )


# --------------------------------------------------------------------------
# F-WF-03-REQ-03: required AT overrides appear in the graph of all_at
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("at_rule", "upstream", "enabled"),
    REQUIRED_AT_RULES,
    ids=[rule for rule, _, _ in REQUIRED_AT_RULES],
)
def test_required_at_rules_replace_upstream_rules(
    graph: dict[str, Any],
    at_rule: str,
    upstream: list[str],
    enabled: Callable[[dict[str, Any]], bool],
) -> None:
    if not enabled(graph["config"]):
        pytest.skip(f"feature of {at_rule} is not enabled in this configuration")
    jobs = _jobs_of(graph, at_rule)
    assert jobs, f"{at_rule} is required but not in the graph of {TARGET}"
    for upstream_rule in upstream:
        for job in jobs:
            fallback = [
                other
                for other in _jobs_of(graph, upstream_rule)
                if other["wildcards"] == job["wildcards"]
            ]
            assert not fallback, (
                f"{upstream_rule} runs for {job['wildcards']} although "
                f"{at_rule} replaces it"
            )


def test_required_table_covers_every_override() -> None:
    listed = {rule for rule, _, _ in REQUIRED_AT_RULES}
    # Overrides that build extra outputs and replace no upstream file.
    side_rules = {"base_network_release_at"}
    missing = set(_overrides()) - listed - side_rules
    assert not missing, f"Add these overrides to REQUIRED_AT_RULES: {sorted(missing)}"


if __name__ == "__main__":
    print(json.dumps(_build_graph(sys.argv[1:]), default=str))
