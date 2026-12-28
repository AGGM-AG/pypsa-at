# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
The ``all_at`` job graph, built once per configuration and test run.

Snakemake keeps global state, so :func:`graph` builds the graph in a
subprocess (``python -m test.workflow_graph``). There every module in
``SUMMARISERS`` reduces the workflow to the JSON its tests need; the result is
cached for the test run. The session fixture ``workflow_graph`` in
``test/conftest.py`` serves it per configuration. Building the graph needs no
data in ``data/`` or ``resources/`` and no network: the storage plugins skip
their remote checks, and the subprocess refuses every connection. Without that, a
slow host counts as a missing input, and Snakemake falls back to upstream rules.
"""

import importlib
import json
import os
import socket
import subprocess
import sys
from collections.abc import Iterable, Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from functools import cache
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
TARGET = "all_at"

# Configurations the graph tests check: {name: extra config files}
CONFIGS = {
    "default": [],
    # the CI run on the reduced test network
    "ci": ["config/test/config.at10.yaml"],
}

# Test modules with a ``summarise(workflow) -> dict`` function
SUMMARISERS = (
    "test.test_rule_interception",
    "test.test_rerun_triggers",
    "test.test_feature_toggles",
    "test.test_heat_demand_path",
    "test.test_data_archives",
    "test.test_data_licences",
)


def _skip_http_checks() -> None:
    """
    Let every file of the ``http`` storage plugin exist without asking its host.

    ``cached-http`` has the setting ``skip_remote_checks`` for this; the
    ``http`` plugin, which serves all other hosts, has none and no timeout.
    """
    from snakemake_storage_plugin_http import StorageObject

    async def inventory(self, cache) -> None:
        return None

    StorageObject.inventory = inventory
    StorageObject.exists = lambda self: True
    StorageObject.mtime = lambda self: 0
    StorageObject.size = lambda self: 0


def _refuse_network() -> None:
    """Fail every host lookup, so a new remote check fails on every machine."""

    def refuse(host, *args, **kwargs):
        raise OSError(f"The job graph must build without network, not ask {host}.")

    socket.getaddrinfo = refuse


@contextmanager
def built_workflow(configfiles: list[str], target: str = TARGET) -> Iterator[Any]:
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

    _skip_http_checks()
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


@cache
def graph(*configfiles: str) -> dict[str, Any]:
    """Summaries of the ``all_at`` graph per module in ``SUMMARISERS``."""
    result = subprocess.run(
        [sys.executable, "-m", "test.workflow_graph", *configfiles],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        pytest.fail(f"Building the job graph failed:\n{result.stderr[-3000:]}")
    return json.loads(result.stdout.splitlines()[-1])


def graphs(configsets: Iterable[tuple[str, ...]]) -> list[dict[str, Any]]:
    """
    :func:`graph` for several configurations, built in parallel subprocesses.

    Configurations already built in this test run come from the cache.
    """
    configsets = [tuple(files) for files in configsets]
    unique = list(dict.fromkeys(configsets))
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 1) as pool:
        built = dict(zip(unique, pool.map(lambda files: graph(*files), unique)))
    return [built[files] for files in configsets]


def _summarise(configfiles: list[str]) -> dict[str, Any]:
    with built_workflow(configfiles) as workflow:
        return {
            module: importlib.import_module(module).summarise(workflow)
            for module in SUMMARISERS
        }


if __name__ == "__main__":
    _refuse_network()
    print(json.dumps(_summarise(sys.argv[1:]), default=str))
