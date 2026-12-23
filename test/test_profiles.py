# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""F-WF-10-REQ-02: the workstation profile fits the rules it sizes."""

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def profile() -> dict:
    path = ROOT / "profiles" / "workstation" / "config.yaml"
    return yaml.safe_load(path.read_text())


def test_profile_sizes_existing_rules(profile):
    """A renamed rule must not leave its sizing behind unnoticed."""
    text = "\n".join(p.read_text() for p in (ROOT / "rules" / "pypsa-at").glob("*.smk"))
    rules = set(re.findall(r"^\s*(?:use )?rule .*?(\w+)(?: with)?:$", text, re.M))
    assert set(profile["set-resources"]) | set(profile["set-threads"]) <= rules


def test_requests_fit_the_machine(profile):
    limit = profile["resources"]["mem_mb"]
    assert all(r["mem_mb"] <= limit for r in profile["set-resources"].values())
    assert all(t <= profile["cores"] for t in profile["set-threads"].values())
