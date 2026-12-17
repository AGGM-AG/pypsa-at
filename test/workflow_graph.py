# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Build the job graph of a workflow target for graph tests.

Snakemake keeps global state, so a graph test runs itself as a module in a
subprocess (:func:`run_graph_module`), calls :func:`built_workflow` there and
prints a JSON summary. Building the graph needs no data in
``data/`` or ``resources/`` and no network: the ``cached-http`` storage plugin
skips its remote checks.
"""

import json
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]


@contextmanager
def built_workflow(configfiles: list[str], target: str) -> Iterator[Any]:
    """Yield the Snakemake workflow with the job graph of ``target`` built."""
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
        workflow_api.dag(DAGSettings(targets={target}, forceall=True))
        workflow = workflow_api._workflow
        workflow._prepare_dag(
            forceall=True, ignore_incomplete=True, lock_warn_only=True
        )
        workflow._build_dag()
        yield workflow


def run_graph_module(module: str, configfiles: list[str]) -> dict[str, Any]:
    """Run a graph test module and return the JSON it prints last."""
    result = subprocess.run(
        [sys.executable, "-m", module, *configfiles],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        pytest.fail(f"Building the job graph failed:\n{result.stderr[-3000:]}")
    return json.loads(result.stdout.splitlines()[-1])
