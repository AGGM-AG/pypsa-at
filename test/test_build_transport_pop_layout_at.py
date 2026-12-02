# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for mapping nodes with regional car stock data to their own rows."""

import pandas as pd
import pytest
from build_transport_pop_layout_at import regionalise_pop_layout

from scripts.build_transport_demand import build_nodal_transport_data


@pytest.fixture
def pop_layout() -> pd.DataFrame:
    return pd.DataFrame(
        {"ct": ["AT", "AT", "DE"], "fraction": [0.4, 0.6, 1.0]},
        index=pd.Index(["AT11", "AT12", "DE1"], name="name"),
    )


@pytest.fixture
def transport_data_file(tmp_path) -> str:
    data = pd.DataFrame(
        {
            "country": ["AT", "AT11", "AT12", "DE"],
            "year": [2019] * 4,
            "number cars": [5e6, 1e6, 3e6, 4.8e7],
            "average fuel efficiency": [0.6, 0.6, 0.6, 0.7],
        }
    ).set_index(["country", "year"])
    path = tmp_path / "transport_data_raw.csv"
    data.to_csv(path)
    return str(path)


def test_regional_nodes_point_to_themselves(pop_layout):
    result = regionalise_pop_layout(pop_layout, pd.Index(["AT", "AT11", "AT12"]))

    assert result.loc[["AT11", "AT12"], "ct"].tolist() == ["AT11", "AT12"]
    assert result.loc[["AT11", "AT12"], "fraction"].tolist() == [1.0, 1.0]


def test_other_nodes_unchanged(pop_layout):
    result = regionalise_pop_layout(pop_layout, pd.Index(["AT11"]))

    assert result.loc["DE1"].tolist() == ["DE", 1.0]
    assert result.loc["AT12"].tolist() == ["AT", 0.6]


def test_input_not_modified(pop_layout):
    regionalise_pop_layout(pop_layout, pd.Index(["AT11"]))

    assert pop_layout.loc["AT11", "ct"] == "AT"


def test_upstream_takes_regional_car_stock(pop_layout, transport_data_file):
    regions = pd.read_csv(transport_data_file, index_col=[0, 1]).index.levels[0]
    layout = regionalise_pop_layout(pop_layout, regions)

    nodal = build_nodal_transport_data(transport_data_file, layout, 2019)

    assert nodal["number cars"].tolist() == pytest.approx([1e6, 3e6, 4.8e7])
