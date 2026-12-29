# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
F-SC-08-REQ-01: the solved network carries its commit and the input tables reports read.

Unit tests run without a solved network; the tests on ``nc`` are AT integration
tests on a solved run.
"""

import ast
import re
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pypsa
import pytest

from evals.utils import get_energy_totals_domestic_share
from mods import prepare_solve
from mods.utils import (
    REPO_ROOT,
    REPORT_TABLE_READERS,
    attach_provenance_to_network_meta,
    attach_resources_to_network_meta,
    code_provenance,
    network_config,
)
from scripts._helpers import get_temporal_resolution

SOLVE_SCRIPT = REPO_ROOT / "scripts" / "solve_network.py"
SOLVE_RULES = REPO_ROOT / "rules" / "pypsa-at" / "solve.smk"
REPORT_CODE = REPO_ROOT / "evals"
# calls in solve_network.py that solve the model or write the network
SOLVE_CALLS = {
    "optimize_with_rolling_horizon",
    "create_optimization_model",
    "solve_network",
    "export_to_netcdf",
}


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A clean git working tree with one committed file and an origin remote."""
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "test@example.org")
    _git(tmp_path, "config", "user.name", "Test")
    (tmp_path / "tracked.txt").write_text("a\n")
    _git(tmp_path, "add", "tracked.txt")
    _git(tmp_path, "commit", "-q", "-m", "init")
    _git(tmp_path, "remote", "add", "origin", "https://github.com/someone/pypsa-at.git")
    return tmp_path


def _report_table_names() -> set[str]:
    """Names in ``REPORT_TABLES`` of the AT solve rule."""
    match = re.search(r"^REPORT_TABLES = (\[.*?\])$", SOLVE_RULES.read_text(), re.M)
    assert match, f"REPORT_TABLES not found in {SOLVE_RULES}"
    return set(ast.literal_eval(match.group(1)))


def _tables_reports_read() -> set[str]:
    """Tables the report code reads from ``n.meta["resources"]``."""
    pattern = re.compile(r"""meta\[["']resources["']\]\[["'](\w+)["']\]""")
    return {
        name
        for file in REPORT_CODE.rglob("*.py")
        for name in pattern.findall(file.read_text())
    }


# --- AC1, AC2: commit, repository URL, dirty flag ---


def test_provenance_names_the_commit_and_the_origin(repo):
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True
    ).stdout.strip()
    provenance = code_provenance(repo)
    assert provenance["commit"] == head
    assert provenance["repository"] == "https://github.com/someone/pypsa-at.git"


def test_clean_tree_is_not_dirty(repo):
    assert code_provenance(repo)["dirty"] is False


def test_changed_tracked_file_sets_dirty(repo):
    (repo / "tracked.txt").write_text("b\n")
    assert code_provenance(repo)["dirty"] is True


def test_untracked_file_does_not_set_dirty(repo):
    (repo / "untracked.txt").write_text("new\n")
    assert code_provenance(repo)["dirty"] is False


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        (
            "https://user:token@github.com/fork/pypsa-at.git",
            "https://github.com/fork/pypsa-at.git",
        ),
        (
            "ssh://user:secret@example.org/fork/pypsa-at.git",
            "ssh://example.org/fork/pypsa-at.git",
        ),
        (
            "https://example.org/fork/pypsa-at.git?private_token=secret",
            "https://example.org/fork/pypsa-at.git",
        ),
        (
            "git@github.com:fork/pypsa-at.git",
            "git@github.com:fork/pypsa-at.git",
        ),
    ],
)
def test_repository_url_has_no_credentials(repo, url, expected):
    _git(repo, "remote", "set-url", "origin", url)
    assert code_provenance(repo)["repository"] == expected


def test_provenance_is_attached_to_meta(repo):
    n = pypsa.Network()
    attach_provenance_to_network_meta(n, repo)
    assert n.meta["provenance"] == code_provenance(repo)


# --- AC5: a failed provenance step fails the solve rule ---


def test_provenance_fails_outside_a_git_tree(tmp_path):
    with pytest.raises(subprocess.CalledProcessError):
        code_provenance(tmp_path)


def test_provenance_fails_without_origin_remote(repo):
    _git(repo, "remote", "remove", "origin")
    with pytest.raises(subprocess.CalledProcessError):
        code_provenance(repo)


def test_prepare_solve_runs_before_the_solve():
    """The AT steps precede every solve and the export of the network."""
    tree = ast.parse(SOLVE_SCRIPT.read_text())
    lines: dict[str, list[int]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else func.id
            lines.setdefault(name, []).append(node.lineno)
    (attach,) = lines["prepare_solve"]
    solve_lines = [line for call in SOLVE_CALLS for line in lines.get(call, [])]
    assert solve_lines
    assert attach < min(solve_lines)


def _solve_snakemake(rounding: bool = False) -> SimpleNamespace:
    """A Snakemake stand-in with the params ``prepare_solve`` reads."""
    snakemake = _snakemake({})
    snakemake.params |= {
        "mods": {"projects": {"enable": True, "rounding": {"enable": rounding}}},
        "solving": {"options": {"post_discretization": {"enable": True}}},
        "result_licence": {"licence": "CC-BY-4.0"},
    }
    return snakemake


def test_prepare_solve_attaches_the_metadata():
    n = pypsa.Network()
    prepare_solve(n, _solve_snakemake())
    assert n.meta["provenance"]["commit"]
    assert n.meta["licence"] == {"licence": "CC-BY-4.0"}
    assert n.name == "PyPSA-AT Network 2030"


def test_prepare_solve_rejects_two_rounding_steps():
    with pytest.raises(ValueError, match="post_discretization"):
        prepare_solve(pypsa.Network(), _solve_snakemake(rounding=True))


# --- AC3, AC4: the tables reports read, and only those ---


def test_report_tables_are_the_tables_reports_read():
    assert _report_table_names() == _tables_reports_read()


def test_every_report_table_has_a_reader():
    assert set(REPORT_TABLE_READERS) == _report_table_names()


def test_report_code_reads_no_resources_folder():
    """Reports read input tables from the network, never from ``resources/``."""
    readers = [
        str(file.relative_to(REPO_ROOT))
        for file in REPORT_CODE.rglob("*.py")
        if re.search(r"""["']resources/|/ *["']resources["']""", file.read_text())
    ]
    assert not readers


def test_report_table_is_read_from_an_archived_network(tmp_path):
    """An evaluation reads ``energy_totals`` from the network after its source is gone."""
    source = tmp_path / "resources" / "energy_totals.csv"
    source.parent.mkdir()
    pd.DataFrame(
        {
            "country": ["AT", "AT", "DE"],
            "year": [2019, 2020, 2019],
            "total domestic aviation": [1.0, 2.0, 3.0],
            "total international aviation": [3.0, 2.0, 1.0],
        }
    ).to_csv(source, index=False)
    n = pypsa.Network()
    attach_resources_to_network_meta(n, _snakemake({"energy_totals": str(source)}))
    archive = tmp_path / "network.nc"
    n.export_to_netcdf(archive)
    source.unlink()

    table = pd.DataFrame.from_dict(
        pypsa.Network(archive).meta["resources"]["energy_totals"], orient="tight"
    )
    # the evaluation step of view_balance_co2 (evals/views/balances.py)
    share = get_energy_totals_domestic_share(table, kind="aviation")
    assert share.to_dict() == {"AT": 0.25, "DE": 0.75}


def test_table_without_reader_fails(tmp_path):
    snakemake = _snakemake({"unknown": str(tmp_path / "unknown.csv")})
    with pytest.raises(ValueError, match="unknown"):
        attach_resources_to_network_meta(pypsa.Network(), snakemake)


class _Params(dict):
    """Snakemake params: attribute and key access."""

    __getattr__ = dict.__getitem__


def _snakemake(report_tables: dict[str, str]) -> SimpleNamespace:
    """A Snakemake stand-in for the solve rule with the given report tables."""
    return SimpleNamespace(
        params=_Params(energy_totals_year=2019, report_tables=report_tables),
        wildcards=SimpleNamespace(horizon="2030"),
    )


# --- AT integration on a solved run ---


def test_solved_networks_carry_their_provenance(nc):
    """
    Every solved network names the commit and repository it was built from.

    Verifies F-SC-08-REQ-01.
    """
    for year, n in nc.networks.items():
        provenance = n.meta["provenance"]
        assert re.fullmatch(r"[0-9a-f]{40}", provenance["commit"]), year
        assert provenance["repository"], year
        assert isinstance(provenance["dirty"], bool), year


def test_solved_networks_carry_only_report_tables(nc):
    """
    The tables attached to a solved network are exactly the report tables.

    Verifies F-SC-08-REQ-01.
    """
    for year, n in nc.networks.items():
        assert set(n.meta["resources"]) == _report_table_names(), year


def test_solved_networks_record_their_temporal_resolution(nc):
    """The recorded resolution is the one the snapshots have (F-SP-04-REQ-01)."""
    for year, n in nc.networks.items():
        temporal = network_config(n)["clustering"]["temporal"]
        resolution = get_temporal_resolution(temporal)
        assert resolution is not None, year
        method, value = resolution
        if method == "segmentation":
            assert len(n.snapshots) == value, year
        else:
            assert method == "averaging", year
            hours = pd.Timedelta(value) / pd.Timedelta(hours=1)
            assert (n.snapshot_weightings["generators"] == hours).all(), year
