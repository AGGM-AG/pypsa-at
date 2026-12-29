# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Upstream contracts and workarounds of upstream defects (F-EQ-05).

A test marked ``upstream_contract`` pins upstream behaviour that PyPSA-AT relies
on (F-EQ-05-REQ-01). A test marked ``upstream_workaround`` fails when a PyPSA-AT
workaround of an upstream defect stops having an effect or conflicts with the
upstream fix (F-EQ-05-REQ-02). The marker arguments are the ledger:

    pixi run pytest -m "upstream_contract or upstream_workaround" -v

lists every contract and workaround, and its result is the status of an
upstream update. Workarounds in ``mods/`` are tested next to their code.
"""

import ast
import sys
import textwrap
from pathlib import Path
from types import SimpleNamespace

import geopandas as gpd
import pandas as pd
import pypsa
import pytest
from build_osm_network import _merge_lines_over_virtual_buses
from cluster_network import update_bus_coordinates
from shapely.geometry import LineString, MultiPolygon, Point, box

from test.conftest import check_upstream_markers

ROOT = Path(__file__).resolve().parents[1]


def main_calls(path: str) -> list[tuple[int, str]]:
    """
    Calls in the ``if __name__ == "__main__":`` block of a script, in source order.

    Each call is ``(line, callee)``, with the callee as written, e.g.
    ``n.optimize.solve_model``. Comments and code outside the block do not count.
    """
    tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
    main = next(
        node
        for node in tree.body
        if isinstance(node, ast.If) and "__main__" in ast.unparse(node.test)
    )
    calls = [
        (node.lineno, ast.unparse(node.func))
        for stmt in main.body
        for node in ast.walk(stmt)
        if isinstance(node, ast.Call)
    ]
    return sorted(calls)


def first_call(calls: list[tuple[int, str]], callee: str) -> int:
    """Line of the first call whose callee is ``callee`` or starts with ``callee.``."""
    lines = [
        line for line, name in calls if name == callee or name.startswith(f"{callee}.")
    ]
    assert lines, f"no call of {callee} in the main block"
    return lines[0]


def last_call(calls: list[tuple[int, str]], callee: str) -> int:
    """Line of the last call of ``callee``, as in :func:`first_call`."""
    lines = [
        line for line, name in calls if name == callee or name.startswith(f"{callee}.")
    ]
    assert lines, f"no call of {callee} in the main block"
    return lines[-1]


@pytest.mark.upstream_contract(
    domain="WF",
    behaviour="compose_network applies the temporal aggregation before the sector "
    "components are added",
    at_code="mods.prepare_sector_network in scripts/compose_network.py",
)
def test_compose_aggregates_before_at_sector_components():
    calls = main_calls("scripts/compose_network.py")
    assert first_call(calls, "apply_temporal_aggregation") < first_call(
        calls, "add_sector_components_at"
    )


@pytest.mark.upstream_contract(
    domain="WF",
    behaviour="compose_network adjusts costs and potentials, then sanitises the "
    "network, so AT modifications can run last",
    at_code="mods.modify_prenetwork in scripts/compose_network.py",
)
def test_compose_runs_at_modifications_last():
    calls = main_calls("scripts/compose_network.py")
    at = first_call(calls, "apply_pypsa_at_modifications")
    assert last_call(calls, "maybe_adjust_costs_and_potentials") < at
    assert at < first_call(calls, "sanitize_custom_columns")


@pytest.mark.upstream_contract(
    domain="WF",
    behaviour="solve_network writes n.meta as set before the solve into the solved "
    "network",
    at_code="mods.prepare_solve in scripts/solve_network.py",
)
def test_solve_writes_meta_set_before_the_solve():
    calls = main_calls("scripts/solve_network.py")
    at = first_call(calls, "prepare_solve")
    assert at < first_call(calls, "n.optimize")
    assert at < first_call(calls, "n.export_to_netcdf")


class TestMainCalls:
    """The contract helpers see active calls only."""

    def test_commented_call_does_not_count(self, tmp_path, monkeypatch):
        script = tmp_path / "s.py"
        script.write_text(
            'if __name__ == "__main__":\n    # prepare_solve(n)\n    n.optimize()\n'
        )
        monkeypatch.setattr(sys.modules[__name__], "ROOT", tmp_path)
        with pytest.raises(AssertionError, match="no call of prepare_solve"):
            first_call(main_calls("s.py"), "prepare_solve")

    def test_call_outside_main_does_not_count(self, tmp_path, monkeypatch):
        script = tmp_path / "s.py"
        script.write_text(
            'def f():\n    prepare_solve(n)\n\nif __name__ == "__main__":\n    f()\n'
        )
        monkeypatch.setattr(sys.modules[__name__], "ROOT", tmp_path)
        assert main_calls("s.py") == [(5, "f")]


@pytest.mark.upstream_workaround(
    domain="SP",
    upstream="PyPSA/pypsa-eur#2147",
    location="scripts/cluster_network.py:update_bus_coordinates",
    removal="upstream takes the bus coordinates from the busmap region again",
)
class TestClusterNetworkBusCoordinates:
    """
    Buses take the coordinates of their busmap region (PyPSA-Eur #2147).

    Region A has a main polygon and a small island next to region B. A bus on
    the island belongs to A. Matched against the largest polygons only, it
    would take the coordinates of B.
    """

    @pytest.fixture
    def admin_shapes(self, tmp_path):
        main_a = box(10.0, 47.0, 11.0, 48.0)
        island_a = box(12.02, 47.4, 12.06, 47.44)
        region_b = box(12.1, 47.0, 13.1, 48.0)
        shapes = gpd.GeoDataFrame(
            {"admin": ["A", "B"]},
            geometry=[MultiPolygon([main_a, island_a]), region_b],
            crs="EPSG:4326",
        )
        path = tmp_path / "admin_shapes.geojson"
        shapes.to_file(path, driver="GeoJSON")
        return str(path)

    def test_island_bus_keeps_its_region(self, admin_shapes):
        n = pypsa.Network()
        n.add("Bus", ["main", "island"], x=[10.5, 12.04], y=[47.5, 47.42])
        busmap = pd.Series({"main": "A", "island": "A"})
        update_bus_coordinates(n, busmap, admin_shapes)
        assert n.buses.loc["island", "x"] == n.buses.loc["main", "x"]
        assert n.buses.loc["island", "y"] == n.buses.loc["main", "y"]
        assert 10.0 < n.buses.loc["island", "x"] < 11.0


@pytest.mark.upstream_workaround(
    domain="EG",
    upstream="none filed",
    location="scripts/build_osm_network.py:_merge_lines_over_virtual_buses",
    removal="upstream adds the missing columns before reordering the merged lines",
)
class TestOsmRelationLineColumns:
    """Merged lines get the columns that relation lines add."""

    def test_merge_keeps_extra_columns_of_relation_lines(self):
        geometry = [
            LineString([(10, 47), (10.5, 47)]),
            LineString([(10.5, 47), (11, 47)]),
        ]
        lines = gpd.GeoDataFrame(
            {"line_id": ["l1", "l2"], "contains": [["r1"], ["r2"]]},
            geometry=geometry,
            crs="EPSG:4326",
        )
        buses = gpd.GeoDataFrame(
            {"bus_id": ["b0", "virtual", "b1"]},
            geometry=[Point(10, 47), Point(10.5, 47), Point(11, 47)],
            crs="EPSG:4326",
        )
        merged_lines_map = gpd.GeoDataFrame(
            {
                "line_id": ["merged"],
                "contains_lines": [["l1", "l2"]],
                "contains_buses": [["virtual"]],
            },
            geometry=[LineString([(10, 47), (11, 47)])],
            crs="EPSG:4326",
        )
        lines_merged, _ = _merge_lines_over_virtual_buses(
            lines.assign(relation_tag="x"), buses, merged_lines_map
        )
        assert list(lines_merged["line_id"]) == ["merged"]
        assert "relation_tag" in lines_merged.columns


@pytest.mark.upstream_workaround(
    domain="CA",
    upstream="none filed",
    location="rules/retrieve.smk:retrieve_instrat_co2_prices",
    removal="upstream writes date as the first column of the CO2 price file",
)
class TestInstratCo2PriceColumnOrder:
    """
    The Instrat CO2 prices are written with "date" as the first column.

    The workaround lives in the ``run:`` block of an upstream rule. The test
    runs the marked lines of that block on a response with "price" first.
    """

    @staticmethod
    def marked_block() -> str:
        lines = (ROOT / "rules/retrieve.smk").read_text(encoding="utf-8").splitlines()
        start = next(i for i, line in enumerate(lines) if "Instrat API changed" in line)
        end = next(i for i in range(start, len(lines)) if "END: Block" in lines[i])
        return textwrap.dedent("\n".join(lines[start:end]))

    def test_written_csv_reads_with_date_as_index(self, tmp_path):
        df = pd.DataFrame({"price": [80.0, 81.5], "date": ["2026-01-01", "2026-01-02"]})
        output = {"csv": tmp_path / "prices.csv"}
        exec(self.marked_block(), {"df": df, "output": output})
        prices = pd.read_csv(output["csv"], index_col=0)
        assert prices.index.name == "date"
        assert list(prices["price"]) == [80.0, 81.5]


class TestUpstreamMarkerArguments:
    """A contract or workaround without its ledger arguments fails the collection."""

    @staticmethod
    def item(mark):
        return SimpleNamespace(
            nodeid="t::x", iter_markers=lambda name: [mark] if mark.name == name else []
        )

    def test_complete_workaround_passes(self):
        mark = pytest.mark.upstream_workaround(
            domain="GG", upstream="#1", location="x.py", removal="fixed"
        ).mark
        assert check_upstream_markers([self.item(mark)]) is None

    def test_missing_removal_condition_fails(self):
        mark = pytest.mark.upstream_workaround(
            domain="GG", upstream="#1", location="x.py"
        ).mark
        with pytest.raises(pytest.UsageError, match="removal"):
            check_upstream_markers([self.item(mark)])

    def test_empty_behaviour_fails(self):
        mark = pytest.mark.upstream_contract(
            domain="GG", behaviour=" ", at_code="x"
        ).mark
        with pytest.raises(pytest.UsageError, match="behaviour"):
            check_upstream_markers([self.item(mark)])
