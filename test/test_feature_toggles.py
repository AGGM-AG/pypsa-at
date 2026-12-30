# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Feature toggles switch the graph and the code together (F-WF-02).

- F-WF-02-REQ-01: every block under ``mods`` is a mapping with ``enable`` first,
  every ``enable`` key and every other key under ``mods`` is read by AT code.
- F-WF-02-REQ-02: toggle-dependent inputs are selected with ``branch()`` and
  their consumers read the same key. Three toggle modes (every toggle on, every
  toggle off, a mixed set) build the ``all_at`` graph of the CI configuration:
  the AT rules of a mode are the rules of the all-on mode minus only the rules
  of the disabled features, and no lower rule of an AT ``ruleorder`` produces a
  file of its ``_at`` rule.

The toggles outside ``mods`` (``industry.*.enable``, ``demand.*``) take part in
the modes until their blocks move into ``mods`` (F-WF-01-REQ-02).
"""

import ast
import re
from functools import cache
from importlib import import_module
from pathlib import Path
from typing import Any

import pytest
import yaml

from test.test_data_licences import restricted_sources
from test.test_rule_interception import _at_ruleorders, _at_rules
from test.workflow_graph import CONFIGS, ROOT
from test.workflow_graph import graphs as build_graphs

AT_CONFIG = ROOT / "config" / "config.at.yaml"
AT_PYTHON_DIRS = ["mods", "scripts/pypsa-at"]
# Rule files whose config reads count as AT code reads.
AT_RULE_FILES = [
    ROOT / "Snakefile",
    *sorted((ROOT / "rules" / "pypsa-at").glob("*.smk")),
    *sorted((ROOT / "rules" / "open-tyndp").glob("*.smk")),
]

# Toggles outside ``mods``; they move into ``mods`` with F-WF-01-REQ-02.
OUTSIDE_TOGGLES: dict[str, tuple[str, ...]] = {
    "demand_profiles": ("industry", "demand_profiles", "enable"),
    "annual_demand_overrides": ("industry", "annual_demand_overrides", "enable"),
    "use_nea_demand": ("demand", "transport", "use_nea_demand"),
}

# Blocks under ``mods`` that switch no model feature and are off by default:
# {block: reason}. They take no part in the toggle modes.
NO_FEATURE = {
    "paid_study": "makes a validation test strict instead of changing the model",
}

# Keys under a mods block that AT code reads by iteration, not by name.
DYNAMIC_KEYS: dict[str, set[str]] = {}

# Blocks whose ``enable`` AT code reads by iterating a registry, not by name:
# {registry: function that reads ``enable`` of every block of the registry}.
REGISTRY_TOGGLES: dict[str, str] = {
    # the regulatory floors of the corridor register (F-RG-08)
    "mods.constraints.regulatory.REGISTER_FLOORS": "regulatory_rows",
}

# Blocks under ``mods`` that group feature blocks: next to ``enable`` they hold
# one block per feature (F-WF-02-REQ-01 AC5).
GROUPS = ("demand",)

# Blocks that also need the toggle of another block: {block: other block}. The
# effective toggle is the conjunction of both. TYNDP data need mods.tyndp
# (F-OT-02-REQ-06), the members of a group need the group.
GATED_BY = dict.fromkeys(
    (
        "PEMMDB_corridors",
        "tyndp_lower_bounds",
        "tyndp_cross_border_flow_limits",
        "tyndp_h2_imports",
        "projects",
    ),
    "tyndp",
) | {"heating_stock": "update_heat_nea"}


@cache
def _registry_blocks() -> dict[str, str]:
    """Blocks read through a registry -> the function that reads them."""
    blocks = {}
    for registry, function in REGISTRY_TOGGLES.items():
        module, name = registry.rsplit(".", 1)
        for block in getattr(import_module(module), name):
            blocks[block] = f"{module}.{function}"
    return blocks


# AT rules that belong to features: {rule: toggles that need it}. A rule may
# leave the graph only when every toggle that needs it is off, and it must
# leave the graph then.
FEATURE_RULES: dict[str, set[str]] = {
    "build_electricity_base_load_at": {"electricity_base_load"},
    "retrieve_energiemosaik_at": {"electricity_base_load"},
    "build_heat_demand_at": {"update_heat_nea"},
    "build_district_heat_potential_at": {"update_heat_nea"},
    "modify_district_heat_share_at": {"update_heat_nea"},
    "retrieve_district_heat_areas_transition_2050_90_55_at": {"update_heat_nea"},
    "retrieve_district_heat_networks_at": {"update_heat_nea"},
    "recalibrate_heat_demand_at": {"update_heat_nea"},
    "retrieve_heat_demand_at": {"update_heat_nea"},
    "build_heating_stock_at": {"heating_stock"},
    "build_industrial_demand_overrides_at": {"annual_demand_overrides"},
    "build_energiebilanz_at": {"annual_demand_overrides"},
    "retrieve_energiebilanz_at": {"annual_demand_overrides"},
    "build_industrial_demand_profiles_at": {"demand_profiles"},
    "build_kfz_bestand_at": {"use_nea_demand"},
    "retrieve_kfz_bestand_at": {"use_nea_demand"},
    "extract_kfz_bestand_at": {"use_nea_demand"},
    "build_transport_demand_at": {"use_nea_demand"},
    "build_transport_pop_layout_at": {"use_nea_demand"},
    "patch_transport_demand_at": {"use_nea_demand"},
    "build_tyndp_extract_at": {"tyndp"},
    "retrieve_tyndp_extract_at": {"tyndp"},
    "retrieve_tyndp_projects_at": {"projects"},
    "build_tyndp_projects_at": {"projects"},
    "build_tyndp_transmission_trajectories_at": {
        "tyndp_lower_bounds",
        "tyndp_cross_border_flow_limits",
    },
    "build_tyndp_trajectories_at": {"PEMMDB_corridors"},
    "build_tyndp_h2_imports_at": {"tyndp_h2_imports"},
    "build_pemmdb_corridors_at": {"PEMMDB_corridors"},
    "check_corridors_at": {"corridors"},
    "build_hydro_inflow_targets_at": {"update_hydro_capacities_AT"},
    "build_anlagenregister_at": {"update_gas_capacities_AT"},
    "build_gas_calibration_targets_at": {"update_gas_capacities_AT"},
    "build_klien_ror_corridor_at": {"update_hydro_capacities_AT"},
    "build_nea_at": {
        "annual_demand_overrides",
        "update_heat_nea",
        "electricity_base_load",
        "use_nea_demand",
    },
    "retrieve_nea_at": {
        "annual_demand_overrides",
        "update_heat_nea",
        "electricity_base_load",
        "use_nea_demand",
    },
}

# Toggle-dependent inputs: (rule, input) -> toggle that selects them.
TOGGLE_INPUTS: dict[tuple[str, str], str] = {
    ("compose_network_at", "industrial_demand_profiles"): "demand_profiles",
    ("compose_network_at", "annual_demand_overrides"): "annual_demand_overrides",
    ("compose_network_at", "tyndp_trajectories"): "PEMMDB_corridors",
    ("compose_network_at", "tyndp_transmission_trajectories"): "tyndp_lower_bounds",
    ("build_tyndp_transmission_trajectories_at", "ntc_projects"): "projects",
    ("build_project_register_at", "tyndp_projects"): "projects",
    ("compose_network_at", "nuts3_buildings"): "klien_potential_limits",
    ("compose_network_at", "nuts3_ground"): "klien_potential_limits",
    ("compose_network_at", "nuts3_wind"): "klien_potential_limits",
    ("compose_network_at", "h2_imports_tyndp"): "tyndp_h2_imports",
    ("compose_network_at", "heat_demand_nea_at"): "update_heat_nea",
    ("compose_network_at", "district_heat_share_at"): "update_heat_nea",
    ("compose_network_at", "heating_stock_shares"): "heating_stock",
    ("compose_network_at", "heating_stock_solar"): "heating_stock",
    ("compose_network_at", "heating_stock_vintages"): "heating_stock",
    ("compose_network_at", "electricity_base_load_at"): "electricity_base_load",
    (
        "solve_network_at",
        "tyndp_transmission_trajectories",
    ): "tyndp_cross_border_flow_limits",
    ("solve_network_at", "corridors"): "corridors",
    ("validate_pypsa_at", "corridors_check"): "corridors",
    ("build_corridors_at", "pemmdb"): "PEMMDB_corridors",
    ("compose_network_at", "klien_ror_corridor"): "update_hydro_capacities_AT",
    ("overwrite_powerplants_at", "anlagenregister_nuts3"): "update_gas_capacities_AT",
    ("overwrite_powerplants_at", "gas_targets"): "update_gas_capacities_AT",
    (
        "build_hydro_corridors_at",
        "klien_ror_corridor",
    ): "update_hydro_capacities_AT",
    (
        "build_inflow_totals_per_region_at",
        "hydro_inflow_targets",
    ): "update_hydro_capacities_AT",
    ("build_inflow_totals_per_region_at", "hydro_inflows"): "tyndp",
    ("build_inflow_totals_per_region_at", "pemmdb_capacities"): "tyndp",
    ("build_hydro_corridors_at", "pemmdb_capacities"): "tyndp",
}

# Consumers of toggle-dependent inputs: (file, function, input, guard) where
# ``guard`` is the param or the mods block the early return of the function
# tests.
CONSUMERS: list[tuple[str, str, str, str]] = [
    (
        "scripts/pypsa-at/build_tyndp_transmission_trajectories_at.py",
        "main",
        "ntc_projects",
        "projects",
    ),
    (
        "scripts/pypsa-at/build_project_register_at.py",
        "main",
        "tyndp_projects",
        "projects",
    ),
    (
        "scripts/pypsa-at/overwrite_powerplants_at.py",
        "gas_powerplants_AT",
        "anlagenregister_nuts3",
        "update_gas_capacities_AT",
    ),
    (
        "scripts/pypsa-at/overwrite_powerplants_at.py",
        "gas_powerplants_AT",
        "gas_targets",
        "update_gas_capacities_AT",
    ),
    (
        "mods/network/hydro.py",
        "add_ror_vintages",
        "klien_ror_corridor",
        "update_hydro_capacities_AT",
    ),
    (
        "scripts/pypsa-at/build_hydro_corridors_at.py",
        "apply_klien_hydro_buildout_at",
        "klien_ror_corridor",
        "update_hydro_capacities_AT",
    ),
    (
        "scripts/pypsa-at/build_inflow_totals_per_region_at.py",
        "<module>",
        "hydro_inflow_targets",
        "update_hydro_capacities_AT",
    ),
    (
        "scripts/pypsa-at/build_inflow_totals_per_region_at.py",
        "<module>",
        "hydro_inflows",
        "tyndp",
    ),
    (
        "scripts/pypsa-at/build_hydro_corridors_at.py",
        "main",
        "pemmdb_capacities",
        "tyndp",
    ),
    (
        "mods/demand/industrial_demand.py",
        "apply_industrial_demand_profiles",
        "industrial_demand_profiles",
        "demand_profiles",
    ),
    (
        "mods/demand/heating_stock.py",
        "apply_heating_stock",
        "heating_stock_shares",
        "heating_stock",
    ),
    (
        "mods/demand/heating_stock.py",
        "apply_heating_stock",
        "heating_stock_solar",
        "heating_stock",
    ),
    (
        "mods/demand/heating_stock.py",
        "apply_heating_stock",
        "heating_stock_vintages",
        "heating_stock",
    ),
    (
        "mods/demand/annual.py",
        "apply_annual_demand_overrides",
        "annual_demand_overrides",
        "annual_demand_overrides",
    ),
    (
        "mods/network/pemmdb.py",
        "register_pemmdb_nuclear",
        "tyndp_trajectories",
        "PEMMDB_corridors",
    ),
    (
        "mods/network/electricity.py",
        "apply_tyndp_transmission_lower_bounds",
        "tyndp_transmission_trajectories",
        "tyndp_lower_bounds",
    ),
    (
        "mods/network/potentials.py",
        "apply_klien_potential_limits",
        "nuts3_wind",
        "klien_potential_limits_enable",
    ),
    ("mods/network/h2.py", "add_h2_imports", "h2_imports_tyndp", "tyndp_h2_imports"),
    (
        "mods/demand/heat_demand.py",
        "apply_heat_demand",
        "heat_demand_nea_at",
        "update_heat_nea",
    ),
    (
        "mods/demand/heat_demand.py",
        "apply_heat_demand",
        "district_heat_share_at",
        "update_heat_nea",
    ),
    (
        "mods/demand/electricity.py",
        "apply_electricity_base_load",
        "electricity_base_load_at",
        "electricity_base_load",
    ),
    (
        "mods/constraints/tyndp.py",
        "constraint_ntc_flow_limits",
        "tyndp_transmission_trajectories",
        "tyndp_cross_border_flow_limits",
    ),
    (
        "mods/constraints/corridors.py",
        "constraint_corridors",
        "corridors",
        "corridors",
    ),
    (
        "scripts/pypsa-at/build_corridors_at.py",
        "main",
        "pemmdb",
        "pemmdb_enable",
    ),
]

# Rule params that carry a toggle under another name: param -> toggle path.
TOGGLE_PARAMS: dict[str, tuple[str, ...]] = {
    "klien_potential_limits_enable": ("mods", "klien_potential_limits", "enable"),
    "pemmdb_enable": ("mods", "PEMMDB_corridors", "enable"),
}


# --------------------------------------------------------------------------
# Configuration and code
# --------------------------------------------------------------------------


@cache
def _at_config() -> dict[str, Any]:
    return yaml.safe_load(AT_CONFIG.read_text())


def _block_paths() -> dict[str, tuple[str, ...]]:
    """Every block under ``mods``, the members of groups included: {name: path}."""
    mods = _at_config()["mods"]
    paths = {name: ("mods", name) for name in mods}
    for group in GROUPS:
        for name in mods[group]:
            if name != "enable":
                paths[name] = ("mods", group, name)
    return paths


def _mods() -> dict[str, Any]:
    """Every block under ``mods``, the members of groups included: {name: block}."""
    blocks = {}
    for name, path in _block_paths().items():
        blocks[name] = _at_config()
        for key in path:
            blocks[name] = blocks[name][key]
    return blocks


def _toggles() -> dict[str, tuple[str, ...]]:
    """Every toggle: {name: config path}."""
    toggles = {
        name: (*_block_paths()[name], "enable")
        for name, block in _mods().items()
        if isinstance(block, dict) and name not in NO_FEATURE
    }
    return toggles | OUTSIDE_TOGGLES


@cache
def _python_files() -> list[Path]:
    return sorted(f for d in AT_PYTHON_DIRS for f in (ROOT / d).rglob("*.py"))


@cache
def _at_text() -> str:
    """
    Code of all AT files that may read configuration, without comments and docstrings.

    Python files contribute their string constants and attribute names, so a key
    named only in a comment or docstring does not count as read. Rule files are
    not valid Python; they lose their comments and triple-quoted strings.
    """
    parts = []
    for path in _python_files():
        tree = ast.parse(_source(path))
        docstrings = {
            id(node.body[0].value)
            for node in ast.walk(tree)
            if isinstance(
                node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
            )
            and node.body
            and isinstance(node.body[0], ast.Expr)
            and isinstance(node.body[0].value, ast.Constant)
        }
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if id(node) not in docstrings:
                    parts.append(f'"{node.value}"')
            elif isinstance(node, ast.Attribute):
                parts.append(f".{node.attr}")
            elif isinstance(node, ast.keyword) and node.arg:
                parts.append(f'"{node.arg}"')
    for path in AT_RULE_FILES:
        code = re.sub(r'"""[\s\S]*?"""', "", _source(path))
        parts.append(re.sub(r"#[^\n]*", "", code))
    return "\n".join(parts)


@cache
def _source(path: Path) -> str:
    return path.read_text()


@cache
def _functions() -> list[tuple[Path, ast.FunctionDef, str]]:
    found = []
    for path in _python_files():
        source = path.read_text()
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.FunctionDef):
                found.append((path, node, ast.get_source_segment(source, node)))
    return found


def _bound_params(path: tuple[str, ...]) -> list[str]:
    """Rule params bound to the config value at ``path``."""
    keys = r",\s*".join(f'"{k}"' for k in path)
    pattern = re.compile(rf"(\w+)=config_provider\(\s*{keys}\s*,?\s*\)")
    return sorted(
        {m.group(1) for f in AT_RULE_FILES for m in pattern.finditer(f.read_text())}
    )


def _reads_param(name: str) -> bool:
    pattern = re.compile(rf"params(\.{name}\b|\[\s*[\"']{name}[\"']\s*\])")
    return any(pattern.search(f.read_text()) for f in _python_files())


def _toggle_reads(func: ast.FunctionDef, source: str, token: str) -> list[ast.AST]:
    """
    Nodes in ``func`` that read the toggle ``token``.

    ``token`` is a mods block, read as ``...[token]["enable"]`` (also through a
    variable assigned from it), or a param that carries the toggle.
    """
    word = re.compile(rf"\b{re.escape(token)}\b")

    def text(node: ast.AST) -> str:
        return ast.get_source_segment(source, node) or ""

    derived = {
        t.id
        for n in ast.walk(func)
        if isinstance(n, ast.Assign) and word.search(text(n.value))
        for t in n.targets
        if isinstance(t, ast.Name)
    }

    def on_block(node: ast.AST) -> bool:
        return bool(word.search(text(node))) or (
            isinstance(node, ast.Name) and node.id in derived
        )

    reads = []
    for n in ast.walk(func):
        if (
            isinstance(n, ast.Subscript)
            and isinstance(n.slice, ast.Constant)
            and n.slice.value == "enable"
            and on_block(n.value)
        ):
            reads.append(n)
        elif (
            isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and n.func.attr == "get"
            and n.args
            and isinstance(n.args[0], ast.Constant)
            and n.args[0].value == "enable"
            and on_block(n.func.value)
        ):
            reads.append(n)
        elif isinstance(n, ast.Attribute) and n.attr == token:
            reads.append(n)
        elif (
            isinstance(n, ast.Subscript)
            and isinstance(n.slice, ast.Constant)
            and n.slice.value == token
            and text(n.value).endswith("params")
        ):
            reads.append(n)
    return reads


# --------------------------------------------------------------------------
# F-WF-02-REQ-01: one enable toggle per feature
# --------------------------------------------------------------------------


@pytest.mark.parametrize("block", list(_mods()))
def test_mods_block_starts_with_enable(block: str) -> None:
    value = _mods()[block]
    assert isinstance(value, dict), f"mods.{block} is a scalar, not a block"
    assert list(value)[0] == "enable", f"mods.{block} does not start with enable"
    assert isinstance(value["enable"], bool), f"mods.{block}.enable is no boolean"


def test_groups_hold_only_feature_blocks() -> None:
    """A group has no settings of its own besides ``enable`` (F-WF-02-REQ-01 AC5)."""
    for group in GROUPS:
        members = {k: v for k, v in _mods()[group].items() if k != "enable"}
        assert members and all(isinstance(v, dict) for v in members.values())


def test_no_scalar_under_mods() -> None:
    scalars = [k for k, v in _mods().items() if not isinstance(v, dict)]
    assert not scalars, f"Scalars directly under mods: {scalars}"


@pytest.mark.parametrize("block", list(_mods()))
def test_enable_is_read_by_its_feature(block: str) -> None:
    by_param = [
        p for p in _bound_params((*_block_paths()[block], "enable")) if _reads_param(p)
    ]
    by_function = [
        f"{path.relative_to(ROOT)}:{node.name}"
        for path, node, text in _functions()
        if block in text
        and any(
            isinstance(r, (ast.Subscript, ast.Call))
            and not (isinstance(r, ast.Subscript) and r.slice.value == block)
            for r in _toggle_reads(node, _source(path), block)
        )
    ]
    # Input functions in the rule files (not parseable as Python).
    by_rule_function = [
        f"{f.relative_to(ROOT)}:{m.group(1)}"
        for f in AT_RULE_FILES
        for m in re.finditer(r"^def (\w+)\(.*?(?=^\S)", f.read_text(), re.M | re.S)
        if re.search(rf'config_provider\("mods", "{block}"\)', m.group(0))
        and '["enable"]' in m.group(0)
    ]
    by_registry = []
    if block in _registry_blocks():
        module, function = _registry_blocks()[block].rsplit(".", 1)
        path = ROOT / Path(*module.split(".")).with_suffix(".py")
        node = next(
            f
            for f in ast.walk(ast.parse(_source(path)))
            if getattr(f, "name", "") == function
        )
        if '["enable"]' in (ast.get_source_segment(_source(path), node) or ""):
            by_registry.append(f"{path.relative_to(ROOT)}:{function}")
    assert by_param or by_function or by_rule_function or by_registry, (
        f"No AT code reads mods.{block}.enable"
    )


@pytest.mark.parametrize(
    ("block", "key"),
    [(b, k) for b, v in _mods().items() if isinstance(v, dict) for k in v],
)
def test_mods_key_is_read(block: str, key: str) -> None:
    if key in DYNAMIC_KEYS.get(block, set()):
        pytest.skip(f"mods.{block}.{key} is read by iteration")
    text = _at_text()
    assert re.search(rf"\b{re.escape(block)}\b", text), f"mods.{block} is never read"
    assert re.search(rf"[\"']{re.escape(key)}[\"']|\.{re.escape(key)}\b", text), (
        f"mods.{block}.{key} is never read"
    )


# --------------------------------------------------------------------------
# F-WF-02-REQ-02: a toggle switches the graph and the code together (static)
# --------------------------------------------------------------------------


def test_toggle_inputs_use_branch() -> None:
    """Conditional inputs are written with branch(), not with if/else."""
    inline = re.compile(r"\bif config_provider\(")
    offenders = [
        f"{f.relative_to(ROOT)}:{i}"
        for f in sorted((ROOT / "rules" / "pypsa-at").glob("*.smk"))
        for i, line in enumerate(f.read_text().splitlines(), 1)
        if inline.search(line)
    ]
    assert not offenders, f"Select toggle inputs with branch(): {offenders}"


def _reads_input(node: ast.AST, name: str) -> bool:
    return (
        isinstance(node, ast.Attribute)
        and node.attr == name
        and isinstance(node.value, ast.Attribute)
        and node.value.attr == "input"
    )


@pytest.mark.parametrize(
    ("path", "function", "input_name", "guard"),
    CONSUMERS,
    ids=[f"{fn}-{name}" for _, fn, name, _ in CONSUMERS],
)
def test_consumer_reads_the_same_toggle(
    path: str, function: str, input_name: str, guard: str
) -> None:
    """
    The consumer tests its toggle before it reads the input.

    The test is an early return before the read or an ``if`` around it.
    """
    source = (ROOT / path).read_text()
    tree = ast.parse(source)
    # "<module>": the script reads its inputs at module level
    node = (
        tree
        if function == "<module>"
        else next(
            n
            for n in ast.walk(tree)
            if isinstance(n, ast.FunctionDef) and n.name == function
        )
    )
    reads = [n.lineno for n in ast.walk(node) if _reads_input(n, input_name)]
    assert reads, f"{function} does not read snakemake.input.{input_name}"
    start = getattr(node, "lineno", 1)
    head = "\n".join(source.splitlines()[start - 1 : min(reads) - 1])

    def returns_early(n: ast.If) -> bool:
        return n.lineno < min(reads) and any(isinstance(b, ast.Return) for b in n.body)

    def encloses_read(n: ast.If) -> bool:
        return any(_reads_input(m, input_name) for b in n.body for m in ast.walk(b))

    toggle_reads = {id(r) for r in _toggle_reads(node, source, guard)}
    guards = [
        n
        for n in ast.walk(node)
        if isinstance(n, ast.If)
        and (returns_early(n) or encloses_read(n))
        and any(id(m) in toggle_reads for m in ast.walk(n.test))
    ]
    assert re.search(rf"\b{guard}\b", head), f"{function} does not read {guard}"
    assert guards, f"{function} reads {input_name} without testing {guard}"

    # The guard is the toggle that selects the input, by name or by a param
    # bound to it.
    selecting = {t for (_, name), t in TOGGLE_INPUTS.items() if name == input_name}
    if guard in TOGGLE_PARAMS:
        path = TOGGLE_PARAMS[guard]
        assert guard in _bound_params(path), (
            f"param {guard} is not bound to {'.'.join(path)}"
        )
        assert any(_toggles()[t] == path for t in selecting), (
            f"{input_name} is selected by {selecting}, not by {'.'.join(path)}"
        )
    else:
        assert guard in selecting, f"{input_name} is selected by {selecting}"


# --------------------------------------------------------------------------
# F-WF-02-REQ-02: three toggle modes (graph)
# --------------------------------------------------------------------------


def _mode_values(mode: str) -> dict[str, bool]:
    names = sorted(_toggles())
    if mode == "all_on":
        values = dict.fromkeys(names, True)
    elif mode == "all_off":
        values = dict.fromkeys(names, False)
    elif mode == "groups_off":  # the group toggle alone switches its members off
        values = {name: name not in GROUPS for name in names}
    else:  # mixed: every second toggle off, in alphabetical order
        values = {name: i % 2 == 0 for i, name in enumerate(names)}
    return values


def _effective(values: dict[str, bool], toggle: str) -> bool:
    """A toggle's effective value: a gated block also needs the other toggle."""
    gate = GATED_BY.get(toggle)
    group = _toggles()[toggle][1] if len(_toggles()[toggle]) == 4 else None
    return values[toggle] and all(values[t] for t in (gate, group) if t)


def _overlay(values: dict[str, bool]) -> dict[str, Any]:
    overlay: dict[str, Any] = {}
    for name, value in values.items():
        *parents, leaf = _toggles()[name]
        node = overlay
        for key in parents:
            node = node.setdefault(key, {})
        node[leaf] = value
    return overlay


def summarise(workflow: Any) -> dict[str, Any]:
    """This module's summary of the ``all_at`` graph (runs in the subprocess)."""
    at_rules = set(_at_rules())
    jobs = [
        {
            "rule": job.rule.name,
            "inputs": {
                name: [str(f) for f in job.input[slice(*span)]]
                for name, span in job.input._names.items()
            },
        }
        for job in workflow.dag.jobs
        if job.rule.name in {r for r, _ in TOGGLE_INPUTS} | at_rules
    ]
    fallbacks = []
    for chain in _at_ruleorders():
        for i, high in enumerate(chain):
            if high not in at_rules or not workflow.is_rule(high):
                continue
            for low in chain[i + 1 :]:
                for job in workflow.dag.jobs:
                    if job.rule.name != low:
                        continue
                    fallbacks += [
                        f"{low} -> {f}"
                        for f in job.output
                        if workflow.get_rule(high).is_producer(str(f))
                    ]
    return {
        "at_rules": sorted({j.rule.name for j in workflow.dag.jobs} & at_rules),
        "jobs": jobs,
        "fallbacks": fallbacks,
        "h2_topology_tyndp": workflow.config["sector"]["h2_topology_tyndp"],
        "restricted_sources": restricted_sources(workflow),
    }


MODES = ["all_on", "all_off", "mixed", "groups_off"]


def test_default_config_enables_every_toggle() -> None:
    """New features default to ``enable: true``; the all-on mode is the default config."""
    disabled = []
    for name, path in _toggles().items():
        value: Any = _at_config()
        for key in path:
            value = value[key]
        if value is not True:
            disabled.append(".".join(path))
    assert not disabled, f"Toggles not true in config/config.at.yaml: {disabled}"


@pytest.fixture(scope="session")
def graphs(tmp_path_factory: pytest.TempPathFactory) -> dict[str, dict[str, Any]]:
    """
    Graph summary per toggle mode.

    The all-on mode is the default configuration (see
    ``test_default_config_enables_every_toggle``), whose graph the other graph
    tests use as well. All graphs of the test run are built in parallel.
    """
    folder = tmp_path_factory.mktemp("toggle_modes")
    configsets = {"all_on": tuple(CONFIGS["default"])}
    for mode in MODES[1:]:
        overlay = folder / f"{mode}.yaml"
        overlay.write_text(yaml.safe_dump(_overlay(_mode_values(mode))))
        configsets[mode] = (*CONFIGS["default"], str(overlay))
    # also build the other shared configurations now, in the same batch
    others = [tuple(files) for files in CONFIGS.values()]
    built = build_graphs([*configsets.values(), *others])
    return {mode: summary[__name__] for mode, summary in zip(configsets, built)}


@pytest.mark.parametrize("mode", MODES)
def test_mode_plans_baseline_minus_disabled_features(
    graphs: dict[str, dict[str, Any]], mode: str
) -> None:
    values = _mode_values(mode)
    baseline = set(graphs["all_on"]["at_rules"])
    planned = set(graphs[mode]["at_rules"])
    assert not planned - baseline, f"AT rules beyond the baseline: {planned - baseline}"
    for rule in sorted(baseline - planned):
        toggles = FEATURE_RULES.get(rule)
        assert toggles, f"{rule} left the graph but belongs to no feature"
        assert not any(_effective(values, t) for t in toggles), (
            f"{rule} left the graph although {toggles} is on"
        )
    for rule, toggles in FEATURE_RULES.items():
        if not any(_effective(values, t) for t in toggles):
            assert rule not in planned, f"{rule} runs although {toggles} is off"


@pytest.mark.parametrize("mode", MODES)
def test_mode_has_no_upstream_fallback(
    graphs: dict[str, dict[str, Any]], mode: str
) -> None:
    assert not graphs[mode]["fallbacks"], graphs[mode]["fallbacks"]


@pytest.mark.parametrize("mode", MODES)
def test_toggle_inputs_follow_their_toggle(
    graphs: dict[str, dict[str, Any]], mode: str
) -> None:
    values = _mode_values(mode)
    graph = graphs[mode]
    for (rule, name), toggle in TOGGLE_INPUTS.items():
        jobs = [j for j in graph["jobs"] if j["rule"] == rule]
        needed = FEATURE_RULES.get(rule)
        if needed and not any(_effective(values, t) for t in needed):
            assert not jobs, f"{rule} runs although {needed} is off"
            continue
        assert jobs, f"{rule} is not planned"
        expected = _effective(values, toggle)
        if name == "h2_imports_tyndp":
            expected = expected and graph["h2_topology_tyndp"]
        for job in jobs:
            present = bool(job["inputs"].get(name))
            assert present == expected, (
                f"{rule}.{name} present={present}, but {toggle}={values[toggle]}"
            )


@pytest.mark.parametrize("mode", MODES)
def test_restricted_sources_follow_their_toggle(
    graphs: dict[str, dict[str, Any]], mode: str
) -> None:
    """The licence check knows which restricted sources a run reads."""
    sources = graphs[mode]["restricted_sources"]
    assert sources["declared"] == sources["planned"]


def test_modes_switch_every_toggle() -> None:
    on, off, mixed = (_mode_values(m) for m in ("all_on", "all_off", "mixed"))
    assert all(on.values()) and not any(off.values())
    assert any(mixed.values()) and not all(mixed.values())
