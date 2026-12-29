import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from plotly import graph_objects as go

from evals.constants import DataModel
from evals.fileio import Exporter
from evals.plots.components import (
    BarTraceStyler,
    FileExporter,
    LayoutStyler,
    TimeSeriesStyler,
    empty_input,
)
from evals.plots.timeseries import ESMTimeSeriesChart
from evals.utils import (
    apply_cutoff,
    custom_sort,
    filter_by,
    get_trade_type,
    get_unit,
    insert_index_level,
    prettify_number,
    rename_aggregate,
    scale,
    split_location_carrier,
    temporal_resolution_label,
    to_duration_curve,
    trade_mask,
)


@pytest.fixture(scope="module")
def simple_data_frame():
    """Produce a simple data frame."""
    df = pd.DataFrame({"A": [1, 2], "B": [3, 4]}, index=["1", "2"])
    df.columns.name = "columns"
    df.index.name = "index"
    return df


@pytest.fixture(scope="module")
def df_buses():
    """Produce a valid multiport data frame."""
    return pd.DataFrame(
        {
            "bus0": ["DE0 0", "GB0 0", "FR0 0"],
            "bus1": ["DE0 0", "GB1 0", "GB0 0"],
        }
    )


@pytest.fixture(scope="module")
def df_multi_index():
    """Produce a simple data frame with a multiindex."""
    midx = pd.MultiIndex.from_product(
        [["A", "B"], ["1", "2", "3"]], names=["idx1", "idx2"]
    )
    return pd.DataFrame(data={"col": [*range(6)]}, index=midx)


@pytest.fixture(scope="module")
def ser_multi_index():
    """Produce a simple series with a multiindex."""
    midx = pd.MultiIndex.from_product(
        [["A", "B"], ["1", "2", "3"]], names=["idx1", "idx2"]
    )
    return pd.Series(data=[*range(6)], index=midx, name="col")


@pytest.fixture(scope="module")
def df_sort():
    """Produce a data frame for sorting."""
    return pd.DataFrame({"A": ["a", "b", "c", "d"]})


def df_locations():
    """Produce a data frame to test location aggregation."""
    idx = [
        ("FR0", "A"),
        ("AT11", "A"),
        ("AT12", "A"),
        ("AT333", "B"),
        ("DE1", "A"),
        ("DE2", "A"),
        ("DE3", "A"),
        ("DE4", "A"),
        ("DE5", "A"),
        ("", "A"),
    ]
    return pd.DataFrame(
        {"a": [*range(len(idx))]},
        index=pd.MultiIndex.from_tuples(idx, names=["location", "carrier"]),
    )


def df_metric(name="foo", unit="(bar)"):
    """Return a data frame with correct metric format."""
    midx = pd.MultiIndex.from_tuples(
        [("a", "b", "c", "d")], names=DataModel.YEAR_IDX_NAMES
    )
    df = pd.DataFrame({f"{name} {unit}": 1}, index=midx)
    df.columns.name = DataModel.METRIC
    if name:
        df.attrs["name"] = name
    if unit:
        df.attrs["unit"] = unit
    return df


@pytest.mark.parametrize(
    ("axis", "pos", "expected_index"),
    [
        (
            0,
            0,
            pd.MultiIndex.from_tuples(
                [("VAL", "1"), ("VAL", "2")], names=["NAME", "index"]
            ),
        ),
        (
            1,
            0,
            pd.MultiIndex.from_tuples(
                [("VAL", "A"), ("VAL", "B")], names=["NAME", "columns"]
            ),
        ),
        (
            0,
            1,
            pd.MultiIndex.from_tuples(
                [("1", "VAL"), ("2", "VAL")], names=["index", "NAME"]
            ),
        ),
        (
            1,
            1,
            pd.MultiIndex.from_tuples(
                [("A", "VAL"), ("B", "VAL")], names=["columns", "NAME"]
            ),
        ),
    ],
)
def test_insert_index_level(axis, pos, expected_index, simple_data_frame):
    """
    Test the insert_index_level function.

    This function tests the behavior of the insert_index_level function
    to ensure it correctly modifies the index or columns of a DataFrame
    or Series based on the provided parameters.
    """
    result = insert_index_level(simple_data_frame, "VAL", "NAME", axis, pos)
    idx = result.index if axis == 0 else result.columns
    assert idx.equals(expected_index)


@pytest.mark.parametrize(
    ("input_str", "expected_output"),
    [
        # Happy path tests
        pytest.param("prefix (C)", "C", id="single_unit"),
        pytest.param("prefix (°C)", "°C", id="unit_with_unicode"),
        pytest.param("prefix (kW/€)", "kW/€", id="unit_with_slash"),
        pytest.param("prefix (MW) suffix", "MW", id="unit_with_prefix_and_suffix"),
        pytest.param("(TWh) suffix", "TWh", id="unit_with_suffix"),
        pytest.param("No unit here", "", id="no_parentheses"),
        pytest.param("Multiple ($) in (€) string", "€", id="multiple_parentheses"),
        pytest.param("Empty parentheses ()", "", id="empty_parentheses"),
        pytest.param("Nested (parentheses (inner))", "inner", id="nested_parentheses"),
        pytest.param("Trailing (unit) text", "unit", id="trailing_text"),
        pytest.param("Only opening (parenthesis", "", id="only_opening_parenthesis"),
        pytest.param("Only closing parenthesis)", "", id="only_closing_parenthesis"),
        pytest.param("Mismatched )parentheses(", "", id="mismatched_parentheses"),
    ],
)
def test_get_unit(input_str, expected_output):
    """
    Test the get_unit function.

    This test verifies that the get_unit function correctly extracts the
    unit from a given input string. The unit must be enclosed in
    parentheses, and if multiple sets of parentheses are present, the
    last one will be returned. The test covers various scenarios,
    including happy paths, edge cases, and error cases.
    """
    result = get_unit(input_str)
    assert result == expected_output


@pytest.mark.parametrize(
    ("bus_a", "bus_b", "expected"),
    [
        # Happy path tests
        pytest.param("AT0 1 H2", "AT0 1 H2", "local", id="same_region"),
        pytest.param("AT0 1 H2", "AT0 2 H2", "domestic", id="same_country"),
        pytest.param("AT0 1 H2", "DE0 1 H2", "foreign", id="different_country"),
        # Edge cases
        pytest.param("AT0 1 H2", "AT0 1 AC", "local", id="different_carrier"),
        pytest.param("", "AT0 1 H2", "", id="empty_bus_a"),
        pytest.param("AT0 1 H2", "", "", id="empty_bus_b"),
        pytest.param("", "", "", id="empty_both_buses"),
        # Error cases
        pytest.param("InvalidBus1", "AT0 1 H2", "", id="invalid_bus_a"),
        pytest.param("AT0 1 H2", "InvalidBus2", "", id="invalid_bus_b"),
        pytest.param("InvalidBus1", "InvalidBus2", "", id="invalid_both_buses"),
    ],
)
def test_get_trade_type(bus_a, bus_b, expected):
    """
    Test the get_trade_type function.

    This test verifies that the get_trade_type function correctly
    determines the trade type between two buses based on their region
    substrings. The function should return one of the following trade
    types: 'local', 'domestic', 'foreign', or an empty string.
    """
    result = get_trade_type(str(bus_a), str(bus_b))
    assert result == expected


@pytest.mark.parametrize(
    ("trade_type", "buses", "expected"),
    [
        # Happy path tests
        pytest.param(
            "local", ("bus0", "bus1"), pd.Series([True, False, False]), id="local_trade"
        ),
        pytest.param(
            "domestic",
            ("bus0", "bus1"),
            pd.Series([False, True, False]),
            id="domestic_trade",
        ),
        pytest.param(
            "foreign",
            ("bus0", "bus1"),
            pd.Series([False, False, True]),
            id="foreign_trade",
        ),
        # Error cases
        pytest.param("invalid", ("bus0", "bus1"), ValueError, id="invalid_trade_type"),
        pytest.param("local", ("bus0", "bus1"), KeyError, id="missing_bus1_column"),
    ],
)
def test_trade_mask(trade_type, buses, expected, df_buses):
    """
    Test the trade_mask function.

    This test verifies that the trade_mask function correctly generates
    a mask for different trade types based on the provided component
    data frame and bus identifiers. The expected results are compared
    against the actual output from the function.
    """
    # sourcery skip: no-conditionals-in-tests
    if isinstance(expected, pd.Series):
        result = trade_mask(df_buses, str(trade_type), buses)
        pd.testing.assert_series_equal(result, expected)
    else:
        with pytest.raises(expected):
            trade_mask(df_buses.drop("bus1", axis=1), str(trade_type), buses)


@pytest.mark.parametrize(
    ("exclude", "kwargs", "expected"),
    [
        # Happy path tests
        pytest.param(
            False,
            {"idx1": "A", "idx2": "1"},
            {("A", "1"): {"col": 0}},
            id="idx1_is_A_and_idx2_is_1",
        ),
        pytest.param(
            False,
            {"idx2": ["1", "3"]},
            {
                ("A", "1"): {"col": 0},
                ("A", "3"): {"col": 2},
                ("B", "1"): {"col": 3},
                ("B", "3"): {"col": 5},
            },
            id="idx2_is_1_or_3",
        ),
        pytest.param(
            True,
            {"idx1": "A", "idx2": ["1", "2"]},
            {
                ("A", "3"): {"col": 2},
                ("B", "1"): {"col": 3},
                ("B", "2"): {"col": 4},
                ("B", "3"): {"col": 5},
            },
            id="idx1_is_not_A_and_idx2_is_not_1_or_2",
        ),
        # edge cases
        pytest.param(
            True,
            {"idx1": ["A", "B"], "idx2": ["1", "2", "3"]},
            pd.DataFrame(
                columns=["col"],
                index=pd.MultiIndex.from_tuples([], names=["idx1", "idx2"]),
                dtype=np.int64,
            ),
            id="exclude_all",
        ),
        pytest.param(
            False,
            {"idx1": ["A", "B"], "idx2": ["1", "2", "3"]},
            {
                ("A", "1"): {"col": 0},
                ("A", "2"): {"col": 1},
                ("A", "3"): {"col": 2},
                ("B", "1"): {"col": 3},
                ("B", "2"): {"col": 4},
                ("B", "3"): {"col": 5},
            },
            id="include_all",
        ),
        # Error cases
        pytest.param(
            False,
            {"invalid": None},
            pd.errors.UndefinedVariableError,
            id="df_invalid_key",
        ),
        pytest.param(False, {}, ValueError, id="empty_query"),
    ],
)
def test_filter_by_data_frame(exclude, kwargs, expected, df_multi_index):
    """
    Test the filter_by function for DataFrame filtering.

    This test verifies that the filter_by function correctly filters
    a DataFrame based on specified index values and conditions.
    It checks both the expected output when filtering is successful
    and verifies that the appropriate exceptions are raised for
    invalid inputs.
    """
    # sourcery skip: no-conditionals-in-tests
    if not isinstance(expected, pd.DataFrame) and expected in (
        pd.errors.UndefinedVariableError,
        ValueError,
    ):
        with pytest.raises(expected):
            filter_by(df_multi_index, bool(exclude), **dict(kwargs))
    else:
        result = filter_by(df_multi_index, bool(exclude), **dict(kwargs))
        if isinstance(expected, dict):
            expected = pd.DataFrame.from_dict(expected, orient="index")
            expected.index.names = ["idx1", "idx2"]
        # skipping index type checking, because I couldn't construct the
        # expected index type.
        pd.testing.assert_frame_equal(result, expected, check_index_type=False)


@pytest.mark.parametrize(
    ("exclude", "kwargs", "expected"),
    [
        # Happy path tests
        pytest.param(
            False,
            {"idx1": "A", "idx2": "1"},
            {("A", "1"): 0},
            id="idx1_is_A_and_idx2_is_1",
        ),
        pytest.param(
            False,
            {"idx2": ["1", "3"]},
            {
                ("A", "1"): 0,
                ("A", "3"): 2,
                ("B", "1"): 3,
                ("B", "3"): 5,
            },
            id="idx2_is_1_or_3",
        ),
        pytest.param(
            True,
            {"idx1": "A", "idx2": ["1", "2"]},
            {("A", "3"): 2, ("B", "1"): 3, ("B", "2"): 4, ("B", "3"): 5},
            id="idx1_is_not_A_and_idx2_is_not_1_or_2",
        ),
        # edge cases
        pytest.param(
            True,
            {"idx1": ["A", "B"], "idx2": ["1", "2", "3"]},
            pd.Series(
                data=[],
                index=pd.MultiIndex.from_tuples([], names=["idx1", "idx2"]),
                dtype=np.int64,
                name="col",
            ),
            id="exclude_all",
        ),
        pytest.param(
            False,
            {"idx1": ["A", "B"], "idx2": ["1", "2", "3"]},
            {
                ("A", "1"): 0,
                ("A", "2"): 1,
                ("A", "3"): 2,
                ("B", "1"): 3,
                ("B", "2"): 4,
                ("B", "3"): 5,
            },
            id="include_all",
        ),
        # Error cases
        pytest.param(
            False,
            {"invalid": None},
            pd.errors.UndefinedVariableError,
            id="df_invalid_key",
        ),
    ],
)
def test_filter_by_series(exclude, kwargs, expected, ser_multi_index):
    """
    Test the filter_by function for Series filtering.

    This test verifies that the filter_by function correctly filters
    a Series based on specified index values and conditions.
    It checks both the expected output when filtering is successful
    and verifies that the appropriate exceptions are raised for
    invalid inputs.
    """
    # sourcery skip: no-conditionals-in-tests
    if (
        not isinstance(expected, pd.Series)
        and expected == pd.errors.UndefinedVariableError
    ):
        with pytest.raises(expected):
            filter_by(ser_multi_index, bool(exclude), **dict(kwargs))
    else:
        result = filter_by(ser_multi_index, bool(exclude), **dict(kwargs))
        if isinstance(expected, dict):
            expected = pd.Series(expected, name="col")
            expected.index.names = ["idx1", "idx2"]
        # couldn't construct the expected index type.
        pd.testing.assert_series_equal(result, expected, check_index_type=False)


@pytest.mark.parametrize(
    ("values", "ascending", "expected"),
    [
        # Happy path tests
        pytest.param(
            ("d", "c", "b"),
            False,
            pd.DataFrame({"A": ["a", "b", "c", "d"]}, index=[0, 1, 2, 3]),
            id="descending",
        ),
        pytest.param(
            ("d", "c", "b"),
            True,
            pd.DataFrame({"A": ["d", "c", "b", "a"]}, index=[3, 2, 1, 0]),
            id="ascending",
        ),
        pytest.param(
            ("c", "b"),
            False,
            pd.DataFrame({"A": ["a", "d", "b", "c"]}, index=[0, 3, 1, 2]),
            id="mixed_descending",
        ),
        pytest.param(
            ("c", "b"),
            True,
            pd.DataFrame({"A": ["c", "b", "a", "d"]}, index=[2, 1, 0, 3]),
            id="mixed_ascending",
        ),
        # Edge cases
        pytest.param(
            (),
            False,
            pd.DataFrame({"A": ["a", "b", "c", "d"]}, index=[0, 1, 2, 3]),
            id="empty_values",
        ),
        pytest.param(
            ("c",),
            False,
            pd.DataFrame({"A": ["a", "b", "d", "c"]}, index=[0, 1, 3, 2]),
            id="single_value_descending",
        ),
        pytest.param(
            ("c",),
            True,
            pd.DataFrame({"A": ["c", "a", "b", "d"]}, index=[2, 0, 1, 3]),
            id="single_value_ascending",
        ),
    ],
)
def test_custom_sort_happy_and_edge_cases(values, ascending, expected, df_sort):
    """
    Test the custom_sort function with various inputs.

    This test verifies that the custom_sort function correctly sorts
    a DataFrame based on specified values and order. It includes
    happy path tests, edge cases, and ensures that the function
    behaves as expected under different scenarios.
    """
    result = custom_sort(df_sort, "A", values, bool(ascending))
    pd.testing.assert_frame_equal(result, expected)


@pytest.mark.parametrize(
    ("values", "by", "expected"),
    [
        pytest.param(("a", "c", "b"), "invalid", KeyError, id="invalid_column"),
    ],
)
def test_custom_sort_error_cases(values, by, expected, df_sort):
    """
    Test the behavior of custom_sort with invalid input.

    This test checks that custom_sort raises the appropriate exception
    when an invalid column name is specified. It ensures that the
    function behaves correctly in error scenarios.
    """
    with pytest.raises(expected):
        custom_sort(df_sort, by, values, True)


@pytest.mark.parametrize(
    ("df", "year", "expected"),
    [
        # Happy path tests
        pytest.param(
            pd.DataFrame(columns=pd.to_datetime(["2015", "2016", "2017"])),
            2024,
            pd.DataFrame(columns=pd.to_datetime(["2024", "2024", "2024"])),
            id="year",
        ),
        # Edge cases
        pytest.param(
            pd.DataFrame(),
            2024,
            pd.DataFrame(),
            id="empty_dataframe",
        ),
        pytest.param(
            pd.DataFrame(columns=pd.to_datetime(["2015"])),
            2024,
            pd.DataFrame(columns=pd.to_datetime(["2024"])),
            id="single_column",
        ),
        pytest.param(
            pd.DataFrame(columns=["A", "B", "C"]),
            2024,
            pd.DataFrame(columns=["A", "B", "C"]),
            id="non_datetime_columns",
        ),
    ],
)
def test_fix_snapshots(df, year, expected):
    """
    Test the fix_snapshots function with various inputs.

    This test verifies that the fix_snapshots function correctly adjusts
    the timestamps in the DataFrame column labels to the specified year.
    It includes happy path tests, edge cases, and ensures that the
    function handles different scenarios appropriately.
    """
    result = ESMTimeSeriesChart.fix_snapshots(df, year)
    pd.testing.assert_frame_equal(result, expected)


def test_to_duration_curve():
    """Values per row are sorted descending with cumulative hours as columns."""
    df = pd.DataFrame(
        {"row": range(12)},
        index=pd.date_range("2020-01-01", periods=12, freq="732h"),
    ).T

    result = to_duration_curve(df)

    assert result.columns[-1] == 8784  # hours in the (leap) year, exclusive
    assert result.loc["row"].tolist() == list(range(11, -1, -1))


def test_to_duration_curve_raises_on_non_equidistant_snapshots():
    """A ValueError is raised when the datetime snapshots are not equidistant."""
    df = pd.DataFrame(
        {"row": range(12)},
        index=pd.date_range("2020-01-01", periods=12, freq="MS"),
    ).T

    with pytest.raises(
        ValueError, match="The datetime snapshots in the DataFrame are not equidistant"
    ):
        to_duration_curve(df)


@pytest.mark.parametrize(
    ("index", "names", "expected"),
    [
        # Happy path tests
        pytest.param(
            pd.MultiIndex.from_tuples(
                [("A", "B", "AT0 0 H2")], names=["lvl1", "lvl2", "lvl3"]
            ),
            ["lvl1", "lvl2", "loc", "carr"],
            pd.MultiIndex.from_tuples(
                [("A", "B", "AT0 0", "H2")], names=["lvl1", "lvl2", "loc", "carr"]
            ),
            id="single_entry",
        ),
        pytest.param(
            pd.MultiIndex.from_tuples(
                [("A", "B", "DE1 1 AC"), ("C", "D", "DE1 2 DC")],
                names=["lvl1", "lvl2", "lvl3"],
            ),
            ["lvl1", "lvl2", "loc", "carr"],
            pd.MultiIndex.from_tuples(
                [("A", "B", "DE1 1", "AC"), ("C", "D", "DE1 2", "DC")],
                names=["lvl1", "lvl2", "loc", "carr"],
            ),
            id="multiple_entries",
        ),
        # Edge cases
        pytest.param(
            pd.MultiIndex.from_tuples(
                [("A", "B", "CH4")], names=["lvl1", "lvl2", "lvl3"]
            ),
            ["lvl1", "lvl2", "loc", "carr"],
            pd.MultiIndex.from_tuples(
                [("A", "B", "", "CH4")],
                names=["lvl1", "lvl2", "loc", "carr"],
            ),
            id="no_location",
        ),
        pytest.param(
            pd.MultiIndex.from_tuples(
                [("A", "B", "AT0 0")], names=["lvl1", "lvl2", "lvl3"]
            ),
            ["lvl1", "lvl2", "loc", "carr"],
            pd.MultiIndex.from_tuples(
                [("A", "B", "AT0 0", "")], names=["lvl1", "lvl2", "loc", "carr"]
            ),
            id="no_carrier",
        ),
        pytest.param(
            pd.MultiIndex.from_tuples([("A", "B", "")], names=["lvl1", "lvl2", "lvl3"]),
            ["lvl1", "lvl2", "loc", "carr"],
            pd.MultiIndex.from_tuples(
                [("A", "B", "", "")], names=["lvl1", "lvl2", "loc", "carr"]
            ),
            id="emtpy_string",
        ),
        pytest.param(
            pd.MultiIndex.from_tuples([("AT0 0 AC",)], names=["lvl1"]),
            ["loc", "carr"],
            pd.MultiIndex.from_tuples([("AT0 0", "AC")], names=["loc", "carr"]),
            id="no_prefix",
        ),
        pytest.param(
            pd.MultiIndex.from_tuples(
                [("A", "AT0 0 H2", "B")], names=["lvl1", "lvl2", "lvl3"]
            ),
            ["lvl1", "loc", "carr", "lvl2"],
            pd.MultiIndex.from_tuples(
                [("A", "AT0 0 H2", "", "B")],
                names=[
                    "lvl1",
                    "loc",
                    "carr",
                    "lvl2",
                ],
            ),
            id="with_suffix",
        ),
    ],
)
def test_split_location_carrier(index, names, expected):
    """
    Test the split_location_carrier function with various inputs.

    This test verifies that the split_location_carrier function
    correctly splits the location and carrier from the innermost
    level of a MultiIndex. It includes happy path tests, edge
    cases, and ensures that the function handles different
    scenarios appropriately.
    """
    result = split_location_carrier(index, names)
    pd.testing.assert_index_equal(result, expected)


@pytest.mark.parametrize(
    ("df", "to_unit", "expected"),
    [
        # Happy path tests
        pytest.param(
            pd.DataFrame(
                {
                    "base (Wh)": [-1, 0, 1],
                    "kilo (kWh)": [-1, 0, 1],
                    "mega (MWh)": [-1, 0, 1],
                    "giga (GWh)": [-1, 0, 1],
                    "terra (TWh)": [-1, 0, 1],
                },
                dtype=float,
            ),
            "TWh",
            pd.DataFrame(
                {
                    "base (TWh)": [-1e-12, 0e-12, 1e-12],
                    "kilo (TWh)": [-1e-9, 0e-9, 1e-9],
                    "mega (TWh)": [-1e-6, 0e-6, 1e-6],
                    "giga (TWh)": [-1e-3, 0e-3, 1e-3],
                    "terra (TWh)": [-1e0, 0e0, 1e0],
                },
                dtype=float,
            ),
            id="energy_up",
        ),
        pytest.param(
            pd.DataFrame(
                {
                    "base (W)": [-1, 0, 1],
                    "kilo (kW)": [-1, 0, 1],
                    "mega (MW)": [-1, 0, 1],
                    "giga (GW)": [-1, 0, 1],
                    "terra (TW)": [-1, 0, 1],
                },
                dtype=float,
            ),
            "W",
            pd.DataFrame(
                {
                    "base (W)": [-1, 0, 1],
                    "kilo (W)": [-1e3, 0e3, 1e3],
                    "mega (W)": [-1e6, 0e6, 1e6],
                    "giga (W)": [-1e9, 0e9, 1e9],
                    "terra (W)": [-1e12, 0e12, 1e12],
                },
                dtype=float,
            ),
            id="power_down",
        ),
        # Edge cases
        pytest.param(
            pd.DataFrame({"base (W)": [None, np.nan]}),
            "MW",
            pd.DataFrame({"base (MW)": [None, np.nan]}),
            id="nan_values",
        ),
        # Error cases
        pytest.param(
            pd.DataFrame({"base (W)": [1]}), "MWh", ValueError, id="power_to_energy"
        ),
        pytest.param(
            pd.DataFrame({"base (kWh)": [1]}), "TW", ValueError, id="energy_to_power"
        ),
        pytest.param(
            pd.DataFrame({"base (kWh)": [1], "base (kW)": [1]}),
            "TWh",
            ValueError,
            id="mixed_power_and_energy",
        ),
        pytest.param(
            pd.DataFrame({"base (kW)": [1]}),
            "",
            KeyError,
            id="empty_to_unit",
        ),
        pytest.param(
            pd.DataFrame({"base (Wh)": [1]}), "invalid", KeyError, id="invalid_unit"
        ),
    ],
)
def test_scale(df, to_unit, expected):
    """
    Test the behavior of the scale function with various inputs.

    This test verifies that the scale function correctly scales the
    metric columns of a DataFrame to the specified unit. It includes
    happy path tests, edge cases, and ensures that the function
    handles different scenarios appropriately.
    """
    if not isinstance(expected, pd.DataFrame):
        with pytest.raises(expected):
            scale(df, to_unit)
    else:
        result = scale(df, to_unit)
        pd.testing.assert_frame_equal(result, expected)
        assert result.attrs.get("unit", "") == to_unit


@pytest.mark.parametrize(
    ("mapper", "level", "agg", "expected"),
    [
        # Happy path tests
        pytest.param(
            {"A": "C", "B": "C"},
            "idx1",
            "sum",
            pd.DataFrame({"col": {("C", "1"): 3.0, ("C", "2"): 5.0, ("C", "3"): 7.0}}),
            id="rename_agg_sum",
        ),
        # Edge cases
        pytest.param({}, "idx1", "mean", None, id="empty_mapper"),
        pytest.param({"stinky": "fish"}, "idx1", "mean", None, id="fishy_mapper"),
        pytest.param({"1": "1", "2": "2"}, "idx2", "max", None, id="identity_mapper"),
        pytest.param(
            {"A": "C", "B": "C"},
            "idx1",
            ["min", "max"],
            pd.DataFrame(
                {
                    ("col", "min"): {("C", "1"): 0, ("C", "2"): 1, ("C", "3"): 2},
                    ("col", "max"): {("C", "1"): 3, ("C", "2"): 4, ("C", "3"): 5},
                }
            ),
            id="multiple_aggregations",
        ),
        # Error cases
        pytest.param({"A": "C"}, "invalid", "sum", KeyError, id="invalid_level"),
        pytest.param({"A": "C"}, "idx1", "invalid", AttributeError, id="invalid_agg"),
    ],
)
def test_apply_mapping(mapper, level, agg, expected, df_multi_index):
    """Test the apply_mapping functions."""
    # sourcery skip: no-conditionals-in-tests
    expected_errors = (KeyError, AttributeError)
    if not isinstance(expected, pd.DataFrame) and expected in expected_errors:
        with pytest.raises(expected):
            rename_aggregate(df_multi_index, mapper, level, agg)
    else:
        # simplify parameters
        expected = df_multi_index if expected is None else expected
        expected.index.names = ["idx1", "idx2"]
        result = rename_aggregate(df_multi_index, mapper, level, agg)
        # the apply_mapping function does not preserve data types!
        pd.testing.assert_frame_equal(result, expected, check_dtype=False)


@pytest.mark.parametrize(
    ("df", "limit", "drop", "expected"),
    [
        # Happy path tests
        pytest.param(
            pd.DataFrame({"A": [0.1, 0.5, 1.0], "B": [-0.1, -0.5, -1.0]}),
            0.5,
            True,
            pd.DataFrame({"A": [0.5, 1.0], "B": [-0.5, -1.0]}, index=[1, 2]),
            id="replace_drop",
        ),
        pytest.param(
            pd.DataFrame({"A": [0.1, 0.5, 1.0], "B": [-0.1, -0.5, -1.0]}),
            0.5,
            False,
            pd.DataFrame({"A": [np.nan, 0.5, 1.0], "B": [np.nan, -0.5, -1.0]}),
            id="replace_keep",
        ),
        pytest.param(
            pd.DataFrame({"A": [0.1, 0.5, 1.0], "B": [-1.0, -0.5, -1.0]}),
            0.5,
            False,
            pd.DataFrame({"A": [np.nan, 0.5, 1.0], "B": [-1.0, -0.5, -1.0]}),
            id="replace_drop_no_rows",
        ),
        pytest.param(
            pd.DataFrame({"A": [0.1, 0.5, 1.0], "B": [-1.0, -0.5, -1.0]}),
            -0.6,
            True,
            pd.DataFrame({"A": [np.nan, 1.0], "B": [-1.0, -1.0]}, index=[0, 2]),
            id="negative_limit",
        ),
        # Edge cases
        pytest.param(
            pd.DataFrame({"A": [0.0, 0.0, 0.0], "B": [0.0, 0.0, 0.0]}),
            0.1,
            True,
            pd.DataFrame({"A": {}, "B": {}}),
            id="replace_drop_all",
        ),
        pytest.param(
            pd.DataFrame({"A": [0.0, 0.0, 0.0], "B": [0.0, 0.0, 0.0]}),
            0.1,
            False,
            pd.DataFrame(
                {"A": [np.nan, np.nan, np.nan], "B": [np.nan, np.nan, np.nan]}
            ),
            id="replace_keep_all",
        ),
        pytest.param(
            pd.DataFrame({"A": [0.1, 0.5, 1.0], "B": [-1.0, -0.5, -1.0]}),
            0.1,
            True,
            pd.DataFrame({"A": [0.1, 0.5, 1.0], "B": [-1.0, -0.5, -1.0]}),
            id="replace_none",
        ),
        pytest.param(pd.DataFrame(), 0.0, True, pd.DataFrame(), id="empty_input"),
        pytest.param(
            pd.DataFrame({"A": [0.1, 0.5, 1.0], "B": [-1.0, -0.5, -1.0]}),
            np.inf,
            True,
            pd.DataFrame({"A": {}, "B": {}}),
            id="infinity_limit",
        ),
        pytest.param(
            pd.DataFrame({"A": [0.1, 0.5, 1.0], "B": [-1.0, -0.5, -1.0]}),
            np.nan,
            True,
            pd.DataFrame({"A": [0.1, 0.5, 1.0], "B": [-1.0, -0.5, -1.0]}),
            id="nan_limit",
        ),
    ],
)
def test_apply_cutoff(df, limit, drop, expected):
    """Tests the apply_cutoff function."""
    result = apply_cutoff(df, limit, drop)
    pd.testing.assert_frame_equal(result, expected, check_index_type=False)


@pytest.mark.parametrize(
    ("x", "expected"),
    [
        pytest.param(0.0, "0.0"),
        pytest.param(0.5, "0.5"),
        pytest.param(1.0, "1.0"),
        pytest.param(1.5, "1.5"),
        pytest.param(10.0, "10"),
        pytest.param(10.05, "10"),
        pytest.param(10.09, "10"),
        pytest.param(1.4499999, "1.4"),
        pytest.param(1.499999, "1.5"),
        pytest.param(0.15, "0.1"),
        pytest.param(9.499999, "9.5"),
        pytest.param(9.5, "9.5"),
        pytest.param(10.449999, "10"),
        pytest.param(10.49999, "10"),
        pytest.param(10.5, "10"),
        pytest.param(99.49, "99"),
        pytest.param(99.5, "100"),
    ],
)
def test_prettify_numer(x, expected):
    result = prettify_number(x)
    assert result == expected


# ---------------------------------------------------------------------------
# FileExporter.construct_file_name
# ---------------------------------------------------------------------------


@pytest.fixture
def minimal_exporter():
    """Return a FileExporter with metric_name='capacity' and a placeholder cfg."""
    cfg = SimpleNamespace(file_name_template="", unit="GW")
    return FileExporter(cfg, metric_name="capacity")


@pytest.mark.parametrize(
    ("template", "groupby", "idx", "expected"),
    [
        pytest.param(
            "capacity_heat_production_{location}",
            ["location"],
            "AT",
            "capacity_heat_production_AT",
            id="string_idx_no_year",
        ),
        pytest.param(
            "capacity_ac_production_{location}",
            ["location"],
            "DE",
            "capacity_ac_production_DE",
            id="string_idx_no_year_de",
        ),
        pytest.param(
            "balance_carbon_{location}",
            ["location"],
            ("AT",),
            "balance_carbon_AT",
            id="tuple_idx_no_year",
        ),
        pytest.param(
            "timeseries_electricity_{location}_{year}",
            ["location", "year"],
            ("AT", 2030),
            "timeseries_electricity_AT_2030",
            id="tuple_idx_with_year",
        ),
        pytest.param(
            "sankey_{location}_{year}",
            ["location", "year"],
            ("AT", 2040),
            "sankey_AT_2040",
            id="tuple_idx_sankey",
        ),
        pytest.param(
            "{metric}_{year}",
            ["year"],
            2030,
            "capacity_2030",
            id="int_scalar_idx",
        ),
        pytest.param(
            "balance_carbon_{location}",
            ["location"],
            "Austria",
            "balance_carbon_AT",
            id="alias_substitution",
        ),
        pytest.param(
            "balance_carbon_{location}",
            ["location"],
            "XY99",
            "balance_carbon_XY99",
            id="unknown_location_passthrough",
        ),
    ],
)
def test_file_exporter_construct_file_name(
    template, groupby, idx, expected, minimal_exporter
):
    """
    Test FileExporter.construct_file_name for all idx scalar/tuple variants.

    Covers:
    - string scalar idx (location-only templates)
    - int scalar idx (year-only template)
    - 1-tuple and 2-tuple idx (with and without year)
    - ALIAS_LOCATION_REV substitution
    - unknown locations passed through unchanged
    """
    minimal_exporter.cfg.file_name_template = template
    result = minimal_exporter.construct_file_name(groupby, idx)
    assert result == expected


# ---------------------------------------------------------------------------
# LayoutStyler
# ---------------------------------------------------------------------------


@pytest.fixture
def minimal_layout_cfg():
    """Return a minimal cfg for LayoutStyler."""
    return SimpleNamespace(
        legend_header="Carrier",
        title_font_size=20,
        font_size=14,
        legend_font_size=12,
        xaxis_title="Year",
        yaxes_showgrid=False,
        yaxes_visible=False,
        footnotes=("", ""),
    )


def test_layout_styler_set_base_layout(minimal_layout_cfg):
    """LayoutStyler.set_base_layout applies height and font_family to the figure."""
    fig = go.Figure()
    LayoutStyler(minimal_layout_cfg).set_base_layout(fig)
    assert fig.layout.height == 800
    assert fig.layout.font.family == "Calibri"


def test_layout_styler_apply_does_not_raise(minimal_layout_cfg):
    """LayoutStyler.apply completes without error for an empty figure."""
    fig = go.Figure()
    LayoutStyler(minimal_layout_cfg).apply(fig)


# ---------------------------------------------------------------------------
# BarTraceStyler
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("width", [0.6, 0.8])
def test_bar_trace_styler_apply_sets_width(width):
    """BarTraceStyler.apply configures bar trace width correctly."""
    fig = go.Figure(go.Bar(x=[1, 2], y=[3, 4]))
    BarTraceStyler(width=width).apply(fig, unit="GW")
    assert fig.data[0].width == width


# ---------------------------------------------------------------------------
# empty_input
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("df", "expected"),
    [
        pytest.param(pd.DataFrame(), True, id="empty_dataframe"),
        pytest.param(
            pd.DataFrame({"a": [float("nan"), float("nan")]}),
            True,
            id="all_nan",
        ),
        pytest.param(
            pd.DataFrame({"a": [float("nan"), 1.0]}),
            False,
            id="one_non_nan",
        ),
    ],
)
def test_empty_input(df, expected):
    """empty_input returns True for empty/all-NaN frames, False otherwise."""
    assert empty_input(df) is expected


# ---------------------------------------------------------------------------
# FileExporter — error case and file I/O
# ---------------------------------------------------------------------------


def test_construct_file_name_mismatched_lengths_raises(minimal_exporter):
    """construct_file_name raises ValueError when groupby and idx lengths differ."""
    minimal_exporter.cfg.file_name_template = "{location}_{year}"
    with pytest.raises(ValueError):
        minimal_exporter.construct_file_name(["location", "year"], ("AT",))


def test_file_exporter_to_json_writes_expected_keys(tmp_path):
    """to_json writes a file containing the expected top-level JSON keys."""
    import json

    (tmp_path / "JSON").mkdir()
    cfg = SimpleNamespace(
        file_name_template="{location}",
        unit="GW",
        database_plot_type="bar",
        database_bus_carrier="AC",
        database_specifier="",
    )
    exporter = FileExporter(cfg, metric_name="capacity")
    fig = go.Figure()
    path = exporter.to_json(
        fig,
        location="AT",
        year=2030,
        output_path=tmp_path,
        groupby=["location"],
        idx="AT",
    )
    assert path.exists()
    data = json.loads(path.read_text())
    assert set(data.keys()) == {
        "location",
        "year",
        "plot_type",
        "bus_carrier",
        "specifier",
        "plotly_dict",
    }
    assert data["location"] == "AT"
    assert data["year"] == 2030


def test_file_exporter_to_json_year_none(tmp_path):
    """to_json correctly stores year=None in the JSON payload."""
    import json

    (tmp_path / "JSON").mkdir()
    cfg = SimpleNamespace(
        file_name_template="{location}",
        unit="GW",
        database_plot_type="bar",
        database_bus_carrier="AC",
        database_specifier="",
    )
    exporter = FileExporter(cfg, metric_name="capacity")
    fig = go.Figure()
    path = exporter.to_json(
        fig,
        location="AT",
        year=None,
        output_path=tmp_path,
        groupby=["location"],
        idx="AT",
    )
    data = json.loads(path.read_text())
    assert data["year"] is None


def test_file_exporter_to_html_writes_file(tmp_path):
    """to_html writes an HTML file at the expected path."""
    (tmp_path / "HTML").mkdir()
    cfg = SimpleNamespace(
        file_name_template="{location}",
        unit="GW",
        database_plot_type="bar",
        database_bus_carrier="AC",
        database_specifier="",
    )
    exporter = FileExporter(cfg, metric_name="capacity")
    fig = go.Figure()
    path = exporter.to_html(fig, output_path=tmp_path, groupby=["location"], idx="AT")
    assert path.exists()
    assert path.suffix == ".html"
    assert "AT" in path.stem


# ---------------------------------------------------------------------------
# TimeSeriesStyler
# ---------------------------------------------------------------------------


@pytest.fixture
def minimal_ts_cfg():
    """Return a minimal cfg for TimeSeriesStyler."""
    return SimpleNamespace(yaxis_color="#333333")


def test_time_series_styler_style_inflexible_demand(minimal_ts_cfg):
    """style_inflexible_demand overrides fill, stackgroup, and legendrank on the matching trace."""
    fig = go.Figure()
    fig.add_scatter(
        x=[0, 1],
        y=[1.0, 2.0],
        name="Inflexible Demand",
        fill="tozeroy",
        stackgroup="supply",
    )
    TimeSeriesStyler(minimal_ts_cfg).style_inflexible_demand(fig)
    trace = fig.data[0]
    assert trace.fill is None
    assert trace.fillcolor is None
    assert trace.stackgroup is None
    assert trace.legendrank == 2000


def test_time_series_styler_style_axes_and_layout(minimal_ts_cfg):
    """style_axes_and_layout sets title text, y-axis unit, and key axis properties."""
    fig = go.Figure()
    TimeSeriesStyler(minimal_ts_cfg).style_axes_and_layout(
        fig, title="Electricity 2030", unit="MWh"
    )
    assert fig.layout.title.text == "Electricity 2030"
    assert fig.layout.yaxis.title.text == "MWh"
    assert fig.layout.yaxis.gridcolor == "gainsboro"
    assert fig.layout.xaxis.ticklabelmode == "period"


@pytest.mark.parametrize(
    ("temporal", "expected"),
    [
        ({"averaging": "365h", "segmentation": False}, "365H"),
        ({"averaging": "3h"}, "3H"),
        ({"averaging": "1D"}, "24H"),
        ({"averaging": "1W"}, "168H"),
        ({"averaging": False, "segmentation": 1460}, "1460seg"),
        ({"averaging": False, "segmentation": False}, "1H"),
    ],
)
def test_temporal_resolution_label(temporal, expected):
    assert temporal_resolution_label(temporal) == expected


@pytest.mark.parametrize(
    "temporal",
    [
        {"averaging": "365h", "segmentation": 1460},
        {"averaging": "1ME"},
        {"averaging": "1MS"},
        {"representative": 3},
    ],
)
def test_temporal_resolution_label_rejects_unsupported_settings(temporal):
    with pytest.raises(ValueError, match="No resolution label"):
        temporal_resolution_label(temporal)


def test_run_json_names_the_segmented_resolution(tmp_path):
    folder = tmp_path / "scenario" / "evaluation"
    (folder / "JSON").mkdir(parents=True)
    config = {
        "clustering": {"temporal": {"averaging": False, "segmentation": 1460}},
        "mods": {"modify_nuts3_shapes": {"clustering": "AT35DE5"}},
    }
    Exporter.write_run_json(folder, config)
    run = json.loads((folder / "JSON" / "run.json").read_text())
    assert run["scenario"] == "scenario - AT35DE5 1460seg"
