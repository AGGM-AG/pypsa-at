# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
F-SP-04-REQ-01: one active method in ``clustering.temporal`` sets the resolution.

The overrides are merged onto the committed configuration stack, as an extra
config file or a scenario entry is.
"""

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError
from snakemake.utils import update_config

from scripts._helpers import get_temporal_resolution
from scripts.lib.validation.config.clustering import _TemporalConfig

ROOT = Path(__file__).resolve().parents[1]
STACK = ("config.default.yaml", "config.de.yaml", "config.at.yaml")


@pytest.fixture(scope="module")
def committed_temporal() -> dict:
    """``clustering.temporal`` of the committed stack."""
    config: dict = {}
    for name in STACK:
        update_config(config, yaml.safe_load((ROOT / "config" / name).read_text()))
    return config["clustering"]["temporal"]


@pytest.mark.parametrize(
    ("override", "expected"),
    [
        ({}, ("averaging", "365h")),
        ({"averaging": "3h"}, ("averaging", "3h")),
        ({"averaging": False, "segmentation": 1460}, ("segmentation", 1460)),
    ],
    ids=["365H", "3H", "1460seg"],
)
def test_override_sets_the_resolution(committed_temporal, override, expected):
    temporal = _TemporalConfig(**committed_temporal | override).model_dump()
    assert get_temporal_resolution(temporal) == expected


def test_two_active_methods_are_rejected(committed_temporal):
    with pytest.raises(ValidationError, match="only one of averaging, segmentation"):
        _TemporalConfig(**committed_temporal | {"segmentation": 1460})
