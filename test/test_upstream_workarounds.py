# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Tests of the PyPSA-AT workarounds of upstream defects (F-EQ-05-REQ-02).

Every workaround in ``data/pypsa-at/upstream/workarounds.csv`` names a test that
fails when the workaround stops having an effect or conflicts with the upstream
fix. The tests of this file cover the workarounds inside upstream files; a
workaround in ``mods/`` is tested next to its code.
"""

import ast
import csv
import textwrap
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pypsa
import pytest
from build_osm_network import _merge_lines_over_virtual_buses
from cluster_network import update_bus_coordinates
from shapely.geometry import LineString, MultiPolygon, Point, box

ROOT = Path(__file__).resolve().parents[1]
WORKAROUNDS = ROOT / "data/pypsa-at/upstream/workarounds.csv"
LEDGER = ROOT / "data/pypsa-at/upstream/contract_ledger.csv"


def read_rows(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_name_exists(node_id: str) -> bool:
    """Whether a pytest node id ``file::Class::test`` names an existing test."""
    file, *names = node_id.split("::")
    tree = ast.parse((ROOT / file).read_text(encoding="utf-8"))
    scope = tree.body
    for name in names:
        match = [n for n in scope if getattr(n, "name", None) == name]
        if not match:
            return False
        scope = getattr(match[0], "body", [])
    return True


test_name_exists.__test__ = False  # a helper, not a test


class TestRegisters:
    """The workaround list and the contract ledger are complete (F-EQ-05)."""

    def test_every_workaround_has_its_fields(self):
        for row in read_rows(WORKAROUNDS):
            empty = [key for key, value in row.items() if not value.strip()]
            assert not empty, f"{row['id']} has empty fields {empty}"

    def test_every_workaround_names_an_existing_test(self):
        for row in read_rows(WORKAROUNDS):
            assert test_name_exists(row["test"]), f"{row['id']}: {row['test']}"

    def test_every_workaround_location_exists(self):
        for row in read_rows(WORKAROUNDS):
            path = row["location"].split(":")[0]
            assert (ROOT / path).is_file(), f"{row['id']}: {path}"

    def test_every_ledger_row_has_its_fields(self):
        for row in read_rows(LEDGER):
            empty = [key for key, value in row.items() if not value.strip()]
            assert not empty, f"{row['id']} has empty fields {empty}"

    def test_every_workaround_is_a_ledger_row(self):
        ledger = {row["id"] for row in read_rows(LEDGER)}
        for row in read_rows(WORKAROUNDS):
            assert row["id"] in ledger, row["id"]


class TestClusterNetworkBusCoordinates:
    """
    W01: buses take the coordinates of their busmap region (PyPSA-Eur #2147).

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


class TestOsmRelationLineColumns:
    """W02: merged lines get the columns that relation lines add."""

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


class TestInstratCo2PriceColumnOrder:
    """
    W03: the Instrat CO2 prices are written with "date" as the first column.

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
