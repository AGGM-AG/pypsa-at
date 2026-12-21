# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Format of the corridor register (F-SC-02-REQ-01 criteria 1, 2, 5)."""

import numpy as np
import pandas as pd
import pytest

from mods.constraints.corridor_register import (
    KEY_COLUMNS,
    concat_registers,
    corridor_rows,
    interpolate_to_horizons,
    read_register,
    row_name,
    validate_register,
)

HORIZONS = [2025, 2030, 2035, 2040]


def _row(**overrides) -> dict:
    row = {
        "location": "AT",
        "component": "Generator",
        "carrier": "ror",
        "bus_carrier": "AC",
        "accessor": "capacity",
        "basis": "total",
        "scope": "horizon",
        "sense": "max",
        "origin": "test",
    } | {str(year): 10.0 for year in HORIZONS}
    return row | overrides


def _register(*rows) -> pd.DataFrame:
    return pd.DataFrame(list(rows))


class TestInterpolation:
    def test_linear_between_source_years(self):
        values = pd.Series({2030: 10.0, 2040: 30.0})
        result = interpolate_to_horizons(values, HORIZONS)
        assert result[2035] == pytest.approx(20.0)

    def test_nearest_value_outside_source_years(self):
        values = pd.Series({2030: 10.0, 2035: 30.0})
        result = interpolate_to_horizons(values, HORIZONS)
        assert result[2025] == 10.0
        assert result[2040] == 30.0

    def test_missing_source_value_is_no_point(self):
        values = pd.Series({2030: 10.0, 2035: np.nan, 2040: 30.0})
        result = interpolate_to_horizons(values, HORIZONS)
        assert result[2035] == pytest.approx(20.0)

    def test_no_source_value_gives_no_bound(self):
        result = interpolate_to_horizons(pd.Series({2030: np.nan}), HORIZONS)
        assert result.isna().all()

    def test_source_years_given_as_strings(self):
        result = interpolate_to_horizons(
            pd.Series({"2030": 1.0, "2040": 3.0}), HORIZONS
        )
        assert result[2035] == pytest.approx(2.0)


class TestCorridorRows:
    def test_long_records_become_one_row_per_key(self):
        long = pd.DataFrame(
            {
                "location": ["AT", "AT", "CH"],
                "carrier": ["ror", "ror", "ror"],
                "year": [2030, 2040, 2030],
                "value": [10.0, 20.0, 5.0],
            }
        )
        defaults = {
            "component": "Generator",
            "bus_carrier": "AC",
            "accessor": "capacity",
            "basis": "total",
            "scope": "horizon",
            "sense": "max",
            "origin": "test",
        }
        rows = corridor_rows(long, HORIZONS, defaults).set_index("location")
        assert list(rows.columns) == KEY_COLUMNS[1:] + [str(y) for y in HORIZONS]
        assert rows.loc["AT", "2035"] == pytest.approx(15.0)
        assert rows.loc["AT", "2025"] == 10.0
        assert rows.loc["CH", "2040"] == 5.0

    def test_missing_key_column_fails(self):
        long = pd.DataFrame({"location": ["AT"], "year": [2030], "value": [1.0]})
        with pytest.raises(ValueError, match="lack the key columns"):
            corridor_rows(long, HORIZONS)


class TestValidation:
    def test_valid_register_passes_and_is_typed(self):
        register = validate_register(_register(_row()), HORIZONS)
        assert register["2030"].dtype == float
        assert register.loc[0, "location"] == "AT"

    def test_horizon_column_missing(self):
        register = _register(_row()).drop(columns="2035")
        with pytest.raises(ValueError, match="lacks the columns"):
            validate_register(register, HORIZONS)

    def test_extra_column(self):
        register = _register(_row() | {"2045": 1.0})
        with pytest.raises(ValueError, match="neither key columns"):
            validate_register(register, HORIZONS)

    def test_negative_value(self):
        with pytest.raises(ValueError, match="must not be negative"):
            validate_register(_register(_row(**{"2030": -1.0})), HORIZONS)

    def test_empty_cell_is_no_bound(self):
        register = validate_register(_register(_row(**{"2030": None})), HORIZONS)
        assert np.isnan(register.loc[0, "2030"])

    def test_duplicate_key(self):
        with pytest.raises(ValueError, match="same key"):
            validate_register(_register(_row(), _row(**{"2030": 3.0})), HORIZONS)

    @pytest.mark.parametrize(
        "overrides, message",
        [
            ({"accessor": "peak"}, "unknown accessor"),
            ({"basis": "net"}, "unknown basis"),
            ({"scope": "year"}, "unknown scope"),
            ({"sense": "<="}, "unknown sense"),
            ({"component": "Generator+Bus"}, "unknown component"),
            ({"carrier": "ror+"}, "empty carrier"),
            ({"location": "AT<-DE", "accessor": "transmission"}, "'<-' is not allowed"),
            (
                {"accessor": "transmission", "component": "Link"},
                "needs a directed location",
            ),
            (
                {"location": "AT->DE", "component": "Link", "accessor": "supply"},
                "not defined on a directed location",
            ),
            (
                {"location": "AT->DE", "component": "Link", "accessor": "capacity"},
                "needs '<->'",
            ),
            (
                {
                    "location": "AT<->DE",
                    "component": "Link",
                    "accessor": "transmission",
                    "scope": "snapshot",
                    "sense": "min",
                },
                "upper bound in both directions",
            ),
            (
                {
                    "location": "AT->AT",
                    "component": "Link",
                    "accessor": "transmission",
                },
                "disjoint",
            ),
            (
                {
                    "location": "All->All",
                    "component": "Link",
                    "accessor": "transmission",
                },
                "disjoint",
            ),
            (
                {
                    "location": "AT->DE",
                    "component": "Generator",
                    "accessor": "transmission",
                },
                "branch components",
            ),
            (
                {
                    "location": "AT->DE",
                    "component": "Link",
                    "accessor": "transmission",
                    "bus_carrier": "",
                },
                "needs a bus_carrier",
            ),
            ({"accessor": "storage_level", "component": "Store"}, "Store at snapshot"),
            (
                {
                    "accessor": "storage_level",
                    "component": "StorageUnit",
                    "scope": "snapshot",
                },
                "Store at snapshot",
            ),
            ({"scope": "snapshot"}, "horizon scope only"),
            ({"basis": "additions", "accessor": "supply"}, "for 'capacity' only"),
        ],
    )
    def test_invalid_rows(self, overrides, message):
        with pytest.raises(ValueError, match=message):
            validate_register(_register(_row(**overrides)), HORIZONS)

    def test_directed_rows_with_lists_and_all(self):
        rows = [
            _row(location="AT->DE+CH", component="Link+Line", accessor="transmission"),
            _row(location="All<->AT", component="Line", accessor="transmission"),
            _row(
                location="AT<->DE", component="Line", accessor="capacity", sense="min"
            ),
        ]
        assert len(validate_register(_register(*rows), HORIZONS)) == 3


def test_row_name_separates_directions():
    forward = pd.Series(_row(location="AT->DE", accessor="transmission"))
    backward = pd.Series(_row(location="DE->AT", accessor="transmission"))
    assert row_name(forward, 2030) != row_name(backward, 2030)
    assert row_name(forward, 2030).endswith(" 2030")


def test_empty_bus_carrier_named_with_placeholder():
    row = pd.Series(_row(bus_carrier=""))
    assert "  " not in row_name(row, 2030)


def test_concat_rejects_same_key_from_two_sources():
    part = _register(_row())
    with pytest.raises(ValueError, match="same key"):
        concat_registers([part, part], HORIZONS)


def test_concat_of_no_rows():
    register = concat_registers([], HORIZONS)
    assert register.empty
    assert list(register.columns) == KEY_COLUMNS + [str(y) for y in HORIZONS]


def test_read_register_round_trip(tmp_path):
    path = tmp_path / "corridors.csv"
    register = concat_registers([_register(_row(bus_carrier=""))], HORIZONS)
    register.to_csv(path, index=False)
    assert read_register(path, HORIZONS).compare(register).empty
