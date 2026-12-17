# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for the run prefix, its resolution token and the CI switch (F-WF-12)."""

import re
from pathlib import Path

import pytest
import yaml
from configure_run import resolution_token as release_resolution_token

from mods.run_prefix import check_run_prefix, normalize_ci_switch, resolution_token

ROOT = Path(__file__).parents[2]


def _temporal(averaging=False, segmentation=False, representative=False) -> dict:
    return {
        "averaging": averaging,
        "segmentation": segmentation,
        "representative": representative,
    }


def _config(prefix: str, **temporal) -> dict:
    return {
        "run": {"prefix": prefix},
        "clustering": {"temporal": _temporal(**temporal)},
    }


@pytest.mark.parametrize(
    "temporal, expected",
    [
        (_temporal(averaging="365h"), "365H"),
        (_temporal(averaging="3h"), "3H"),
        (_temporal(averaging="24h"), "24H"),
        (_temporal(averaging="1D"), "24H"),
        (_temporal(segmentation=1460), "1460seg"),
        (_temporal(), "1H"),
    ],
)
def test_resolution_token(temporal, expected):
    assert resolution_token(temporal) == expected


@pytest.mark.parametrize(
    "temporal",
    [_temporal(averaging="30min"), _temporal(representative=12)],
)
def test_resolution_token_rejects_resolutions_without_token(temporal):
    with pytest.raises(ValueError, match="no resolution token"):
        resolution_token(temporal)


@pytest.mark.parametrize(
    "method, value",
    [("averaging", "3h"), ("averaging", "365h"), ("segmentation", 1460)],
)
def test_release_token_matches_parse_time_token(method, value):
    """The standalone run helper spells the token like the parse-time check."""
    assert release_resolution_token(method, value) == resolution_token(
        _temporal(**{method: value})
    )


@pytest.mark.parametrize(
    "prefix, temporal",
    [
        ("feat-gas-storage-365H", {"averaging": "365h"}),
        ("2026.12.0-3H", {"averaging": "3h"}),
        ("fix-heat-1460seg", {"segmentation": 1460}),
        ("1H-main", {}),
    ],
)
def test_check_run_prefix_accepts_token(prefix, temporal):
    check_run_prefix(_config(prefix, **temporal))


@pytest.mark.parametrize(
    "prefix, temporal",
    [
        ("feat-gas-storage", {"averaging": "365h"}),
        ("feat-gas-storage-3H", {"averaging": "365h"}),
        ("feat-gas-storage-365h", {"averaging": "365h"}),
        ("feat-gas-storage365H", {"averaging": "365h"}),
    ],
)
def test_check_run_prefix_names_both_values(prefix, temporal):
    """F-WF-12-REQ-01 criterion 4: the error names prefix and token."""
    with pytest.raises(ValueError) as error:
        check_run_prefix(_config(prefix, **temporal))
    assert f"'{prefix}'" in str(error.value)
    assert "'365H'" in str(error.value)


@pytest.mark.parametrize(
    "value, expected",
    [(True, True), (False, False), ("true", True), ("True", True), ("false", False)],
)
def test_normalize_ci_switch(value, expected):
    config = {"mods": {"ci": value}}
    normalize_ci_switch(config)
    assert config["mods"]["ci"] is expected


@pytest.mark.parametrize("value", ["yes", "1", 1, None])
def test_normalize_ci_switch_rejects_other_values(value):
    with pytest.raises(ValueError, match="mods.ci must be true or false"):
        normalize_ci_switch({"mods": {"ci": value}})


def test_ci_switch_is_off_by_default():
    """F-WF-12-REQ-02 criterion 2: no committed configuration switches CI on."""
    config = yaml.safe_load((ROOT / "config/config.at.yaml").read_text())
    assert config["mods"]["ci"] is False
    for path in (ROOT / "config").rglob("*.yaml"):
        mods = (yaml.safe_load(path.read_text()) or {}).get("mods") or {}
        assert "ci" not in mods or path.name == "config.at.yaml", path


def test_ci_task_sets_switch_on_command_line():
    """F-WF-12-REQ-02 criterion 2: the CI run passes the switch explicitly."""
    pixi = (ROOT / "pixi.toml").read_text()
    task = re.search(r'integration-tests = """(.*?)"""', pixi, re.DOTALL).group(1)
    assert "--config 'mods={ci: true}'" in task


@pytest.mark.parametrize(
    "configfiles",
    [
        ["config/config.at.yaml"],
        ["config/config.at.yaml", "config/test/config.at10.yaml"],
    ],
)
def test_committed_prefixes_carry_their_token(configfiles):
    """The default and the CI configuration pass the parse-time check."""
    config = {}
    for configfile in configfiles:
        overlay = yaml.safe_load((ROOT / configfile).read_text())
        config["run"] = {**config.get("run", {}), **overlay.get("run", {})}
        temporal = overlay.get("clustering", {}).get("temporal", {})
        config["temporal"] = {**config.get("temporal", _temporal()), **temporal}
    check_run_prefix(
        {"run": config["run"], "clustering": {"temporal": config["temporal"]}}
    )


# Files that read run.prefix, and why. Reading the prefix to decide behaviour
# is not allowed (F-WF-12-REQ-02 criterion 1); locating a folder is.
PREFIX_READERS = {
    "mods/run_prefix.py": "the token check of F-WF-12-REQ-01 criterion 4",
    "scripts/pypsa-at/configure_run.py": "writes the release prefix",
    "test/conftest.py": "run_resources_path locates the resources folder",
    "test/test_run_identity.py": "checks the token in the stored prefix",
}
PREFIX_READ = re.compile(
    r"""\[["']run["']\]\[["']prefix["']\]"""
    r"""|["']run["'],\s*["']prefix["']"""
    r"""|(?<![.\w])run_prefix\b"""
    r"""|run\[["']prefix["']\]"""
    r"""|test-sector-myopic"""
)


def test_no_behaviour_reads_run_prefix():
    """F-WF-12-REQ-02 criterion 1: rules, mods, AT scripts and tests."""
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
