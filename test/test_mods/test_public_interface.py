# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Import boundary of ``mods/`` (F-EQ-20-REQ-07).

``tach`` checks the imports of the Python files with ``tach.toml``. These tests
cover what it cannot see: that its list equals ``mods.__all__``, the Snakemake
files, and imports of ``scripts/pypsa-at/`` scripts by their bare name.
"""

import ast
import re
from pathlib import Path

import tomllib

import mods

ROOT = Path(__file__).resolve().parents[2]


def test_public_names_resolve_and_match_tach() -> None:
    """F-EQ-20-REQ-07: tach exposes exactly the names of ``mods.__all__``."""
    config = tomllib.loads((ROOT / "tach.toml").read_text())
    (interface,) = config["interfaces"]
    assert sorted(interface["expose"]) == sorted(mods.__all__)
    assert all(hasattr(mods, name) for name in mods.__all__)


def test_snakemake_files_import_only_public_names() -> None:
    """F-EQ-20-REQ-07: rules import from ``mods``, not from its submodules."""
    files = [ROOT / "Snakefile", *(ROOT / "rules").rglob("*.smk")]
    private = re.compile(r"^\s*(?:from|import)\s+mods\.", re.MULTILINE)
    assert not [path.name for path in files if private.search(path.read_text())]


def test_mods_does_not_import_at_scripts() -> None:
    """F-EQ-20-REQ-07: ``mods/`` imports no script of ``scripts/pypsa-at/``."""
    scripts = {path.stem for path in (ROOT / "scripts/pypsa-at").glob("*.py")}
    found = set()
    for path in (ROOT / "mods").rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Import):
                found |= {alias.name for alias in node.names} & scripts
            elif isinstance(node, ast.ImportFrom):
                found |= {node.module} & scripts
    assert not found
