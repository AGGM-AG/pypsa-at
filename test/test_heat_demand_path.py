# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
The scenario names the Austrian heat-demand path (F-HT-01-REQ-01 AC1).

``sector.heat_demand_scenario`` selects the Heat Map rasters that
``build_heat_demand_at`` reads. The default stack uses Transition, and a
configuration that sets ``WEM`` runs the WEM sensitivity. Both are checked on
the ``all_at`` job graph, so the test proves the rasters each run reads.
"""

from pathlib import Path
from typing import Any

from test.workflow_graph import CONFIGS, graph

WEM_CONFIG = "test/test_data/config.heat_demand_wem.yaml"
RULE = "build_heat_demand_at"

# The 2021 base raster exists for WEM only and is read by both paths.
EXPECTED = {
    "Transition": ["Transition_2030.tif", "Transition_2050.tif", "WEM_2021.tif"],
    "WEM": ["WEM_2021.tif", "WEM_2030.tif", "WEM_2050.tif"],
}


def summarise(workflow: Any) -> dict[str, Any]:
    """Heat Map rasters per ``build_heat_demand_at`` job (graph subprocess)."""
    return {
        str(job.output[0]): sorted(Path(f).name for f in job.input.heatmaps)
        for job in workflow.dag.jobs
        if job.rule.name == RULE
    }


def _rasters(*configfiles: str) -> dict[str, list[str]]:
    rasters = graph(*configfiles)[__name__]
    assert rasters, f"no {RULE} job in the graph"
    return rasters


# The CI configuration switches the AT heat demand off, so only the default
# stack has ``build_heat_demand_at`` jobs.
def test_default_reads_transition_rasters() -> None:
    for output, rasters in _rasters(*CONFIGS["default"]).items():
        assert rasters == EXPECTED["Transition"], output


def test_wem_setting_reads_wem_rasters() -> None:
    for output, rasters in _rasters(*CONFIGS["default"], WEM_CONFIG).items():
        assert rasters == EXPECTED["WEM"], output
