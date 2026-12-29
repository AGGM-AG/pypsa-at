# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Shared infrastructure project register (F-SC-06-REQ-01, F-SC-06-REQ-03)."""

import numpy as np
import pandas as pd
import pytest

from mods.constants import PROJECT_STATUS_MAP
from mods.constraints.project_register import (
    PROJECT_REGISTER_COLUMNS,
    apply_overrides,
    build_register,
    project_corridor_rows,
)

HORIZONS = [2025, 2030, 2035, 2040, 2045]
BASE_YEAR = 2025
NO_OVERRIDES = pd.DataFrame(columns=["project_id", "field", "value", "reference"])


def record(**overrides) -> dict:
    base = {
        "project_id": "P1",
        "name": "Pumped storage 1",
        "class": "non-grid",
        "technology": "PHS discharger",
        "component": "Link",
        "location": "AT33",
        "location0": "",
        "location1": "",
        "capacity": 100.0,
        "unit": "MW",
        "commissioning_year": 2030,
        "cost": np.nan,
        "source": "AGGM",
        "edition": "2026",
        "source_status": "FID",
    }
    return base | overrides


def records(*rows) -> pd.DataFrame:
    return pd.DataFrame(list(rows), columns=PROJECT_REGISTER_COLUMNS)


def register(*rows, overrides=NO_OVERRIDES) -> pd.DataFrame:
    return build_register([records(*rows)], overrides, BASE_YEAR)


def config(**sectors) -> dict:
    default = {"bounds": True, "under_discussion": False}
    return {
        "enable": True,
        "last_restricted_year": 2040,
        "last_restricted_year_co2": 2035,
        "nuclear_from_projects": False,
        "sectors": {
            name: default | sectors.get(name, {})
            for name in ("electricity", "methane", "hydrogen", "co2")
        },
    }


def rows_of(reg: pd.DataFrame, cfg: dict | None = None) -> pd.DataFrame:
    return project_corridor_rows(reg, HORIZONS, cfg or config())


def values(rows: pd.DataFrame, carrier: str, location: str) -> list[float]:
    row = rows[(rows["carrier"] == carrier) & (rows["location"] == location)]
    assert len(row) == 1
    return [row.iloc[0][str(year)] for year in HORIZONS]


# --- REQ-01 ---------------------------------------------------------------


def test_empty_sources_give_an_empty_register():
    reg = build_register([records()], NO_OVERRIDES, BASE_YEAR)
    assert reg.empty
    assert {"status", "brownfield"} <= set(reg.columns)


@pytest.mark.parametrize(
    ("source_status", "status"), sorted(PROJECT_STATUS_MAP.items())
)
def test_status_is_normalized_and_source_status_kept(source_status, status):
    """Criterion 2."""
    reg = register(record(source_status=source_status))
    assert reg.at[0, "status"] == status
    assert reg.at[0, "source_status"] == source_status
    assert status in {"FID", "planned", "under_discussion"}


def test_unknown_source_status_fails():
    with pytest.raises(ValueError, match=r"PROJECT_STATUS_MAP.*\['P1'\]"):
        register(record(source_status="maybe"))


def test_missing_columns_fail():
    with pytest.raises(ValueError, match="lack the columns"):
        build_register(
            [records(record()).drop(columns="edition")], NO_OVERRIDES, BASE_YEAR
        )


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"technology": "unicorn"}, "PROJECT_SECTORS"),
        ({"class": "maybe"}, "class not in"),
        ({"component": "Line"}, "non-grid projects need a component"),
        ({"location": ""}, "non-grid projects need a location"),
        ({"unit": "MWh"}, "power unit"),
        ({"component": "Store", "technology": "PHS store"}, "energy unit"),
        ({"capacity": 0}, "positive"),
        ({"source": ""}, "without source"),
        ({"edition": ""}, "without edition"),
        (
            {
                "class": "grid",
                "technology": "AC",
                "component": "Line",
                "location0": "AT33",
            },
            "location0 and location1",
        ),
        (
            {
                "class": "grid",
                "technology": "AC",
                "component": "Line",
                "location0": "AT33",
                "location1": "AT33",
            },
            "two different end locations",
        ),
    ],
)
def test_broken_records_fail_naming_the_project(change, message):
    """Criterion 1: one schema for every source."""
    with pytest.raises(ValueError, match=message):
        register(record(**change))


def test_identical_records_count_once():
    reg = register(record(), record())
    assert len(reg) == 1


def test_conflicting_records_fail():
    """Criterion 4."""
    with pytest.raises(ValueError, match=r"conflicting records.*'P1': \['capacity'\]"):
        register(record(), record(capacity=200.0))


def test_conflicting_records_from_two_sources_fail():
    """Criterion 4: the same project from two sources with different years."""
    other = record(source="TYNDP", edition="2024", commissioning_year=2033)
    with pytest.raises(ValueError, match="conflicting records"):
        register(record(), other)


def test_missing_commissioning_year_fails_naming_the_project():
    """Criterion 5."""
    with pytest.raises(ValueError, match=r"no commissioning year.*\['P1'\]"):
        register(record(commissioning_year=np.nan))


def test_override_supplies_the_commissioning_year():
    """Criterion 5."""
    overrides = pd.DataFrame(
        [("P1", "commissioning_year", "2032", "APG NEP 2025")],
        columns=NO_OVERRIDES.columns,
    )
    reg = register(record(commissioning_year=np.nan), overrides=overrides)
    assert reg.at[0, "commissioning_year"] == 2032


@pytest.mark.parametrize(
    ("override", "message"),
    [
        (("P1", "commissioning_year", "2032", ""), "reference"),
        (("P9", "commissioning_year", "2032", "x"), "unknown projects"),
        (("P1", "colour", "red", "x"), "unknown fields"),
        (("P1", "project_id", "P2", "x"), "unknown fields"),
    ],
)
def test_broken_overrides_fail(override, message):
    with pytest.raises(ValueError, match=message):
        apply_overrides(
            records(record()), pd.DataFrame([override], columns=NO_OVERRIDES.columns)
        )


def test_override_twice_fails():
    row = ("P1", "commissioning_year", "2032", "x")
    twice = pd.DataFrame([row, row], columns=NO_OVERRIDES.columns)
    with pytest.raises(ValueError, match="twice"):
        apply_overrides(records(record()), twice)


def test_overrides_of_several_fields_keep_other_projects():
    overrides = pd.DataFrame(
        [("P1", "source_status", "planned", "x"), ("P1", "capacity", "250", "x")],
        columns=NO_OVERRIDES.columns,
    )
    reg = register(
        record(), record(project_id="P2", capacity=70.0), overrides=overrides
    ).set_index("project_id")
    assert reg["status"].to_dict() == {"P1": "planned", "P2": "FID"}
    assert reg["capacity"].astype(float).to_dict() == {"P1": 250.0, "P2": 70.0}


def test_project_at_or_before_the_base_year_is_brownfield():
    """Criterion 6: marked and excluded from the bounds."""
    reg = register(
        record(project_id="old", commissioning_year=2025),
        record(project_id="new", commissioning_year=2030),
    )
    assert reg.set_index("project_id")["brownfield"].to_dict() == {
        "old": True,
        "new": False,
    }
    assert values(rows_of(reg), "PHS discharger", "AT33") == [0, 100, 100, 100, 100]


def test_corridor_with_two_project_sources_fails():
    """Criterion 7: one source of projects per corridor."""
    other = record(project_id="P2", source="TYNDP", edition="2024")
    with pytest.raises(ValueError, match=r"PHS discharger AT33.*\['AGGM', 'TYNDP'\]"):
        register(record(), other)


def test_grid_corridor_with_two_sources_fails_in_either_orientation():
    """Criterion 7 for grid corridors, independent of the orientation."""
    line = {
        "class": "grid",
        "technology": "AC",
        "component": "Line",
        "location": "",
        "location0": "AT12",
        "location1": "HU",
    }
    one = record(project_id="L1", **line)
    two = record(
        project_id="L2",
        source="TYNDP",
        **line | {"location0": "HU", "location1": "AT12"},
    )
    with pytest.raises(ValueError, match="AC AT12<->HU"):
        register(one, two)


# --- REQ-03 ---------------------------------------------------------------


def test_projects_add_up_per_horizon_as_a_step_function():
    """Criterion 1: additions max row, every horizon at or after commissioning."""
    reg = register(
        record(project_id="P1", commissioning_year=2028),
        record(project_id="P2", commissioning_year=2030, capacity=0.05, unit="GW"),
        record(project_id="P3", commissioning_year=2033, source_status="planned"),
    )
    rows = rows_of(reg)
    assert len(rows) == 1
    row = rows.iloc[0]
    assert row[
        ["component", "accessor", "basis", "scope", "sense", "origin"]
    ].tolist() == [
        "Link",
        "capacity",
        "additions",
        "horizon",
        "max",
        "mods.projects",
    ]
    assert values(rows, "PHS discharger", "AT33") == [0, 150, 250, 250, 250]


def test_rows_per_technology_and_location():
    """Criterion 1: aggregated by technology and location."""
    reg = register(
        record(project_id="P1"),
        record(project_id="P2", location="AT34"),
        record(project_id="P3", technology="PHS charger"),
    )
    rows = rows_of(reg)
    assert sorted(zip(rows["carrier"], rows["location"])) == [
        ("PHS charger", "AT33"),
        ("PHS discharger", "AT33"),
        ("PHS discharger", "AT34"),
    ]


def test_planned_capacity_only_raises_the_upper_bound():
    """Criteria 2, 3: no lower-bound row is written."""
    reg = register(
        record(project_id="F"), record(project_id="P", source_status="planned")
    )
    rows = rows_of(reg)
    assert set(rows["sense"]) == {"max"}


@pytest.mark.parametrize(("include", "expected"), [(False, 100), (True, 150)])
def test_under_discussion_counts_only_when_included(include, expected):
    """Criterion 4."""
    reg = register(
        record(project_id="F"),
        record(project_id="U", capacity=50.0, source_status="under_consideration"),
    )
    cfg = config(electricity={"under_discussion": include})
    assert values(rows_of(reg, cfg), "PHS discharger", "AT33")[1] == expected


def test_no_bound_after_the_last_restricted_year():
    """Criterion 5: restricted up to and including 2040."""
    reg = register(record(technology="ror", component="Generator", location="AT11"))
    vals = values(rows_of(reg), "ror", "AT11")
    assert vals[:4] == [0, 100, 100, 100]
    assert np.isnan(vals[4])


def test_last_restricted_year_need_not_be_a_horizon():
    """Criterion 5: 2032 restricts 2030 only."""
    reg = register(record(technology="ror", component="Generator", location="AT11"))
    cfg = config() | {"last_restricted_year": 2032}
    vals = values(rows_of(reg, cfg), "ror", "AT11")
    assert vals[:2] == [0, 100]
    assert all(np.isnan(vals[2:]))


def test_hydrogen_follows_the_shared_last_restricted_year():
    """Criterion 5: electricity, methane and hydrogen share one key, not the CO2 key."""
    reg = register(
        record(technology="H2 Store", component="Store", location="AT12", unit="MWh")
    )
    cfg = config() | {"last_restricted_year": 2030, "last_restricted_year_co2": 2045}
    vals = values(rows_of(reg, cfg), "H2 Store", "AT12")
    assert vals[1] == 100
    assert all(np.isnan(vals[2:]))


@pytest.mark.parametrize(
    ("technology", "component", "location", "unit"),
    [
        ("PHS discharger", "Link", "AT33", "MW"),
        ("hydro store", "Store", "AT33", "MWh"),
        ("gas", "Store", "DE1", "MWh"),
    ],
)
def test_storage_hydro_and_gas_storage_are_bound_in_every_horizon(
    technology, component, location, unit
):
    """Criterion 5: no last restricted year."""
    reg = register(
        record(technology=technology, component=component, location=location, unit=unit)
    )
    assert values(rows_of(reg), technology, location) == [0, 100, 100, 100, 100]


def test_storage_hydro_outside_austria_follows_the_last_restricted_year():
    reg = register(record(location="CH"))
    assert np.isnan(values(rows_of(reg), "PHS discharger", "CH")[4])


def test_austrian_electrolysis_is_not_bounded():
    """Criterion 5: F-H2-05-REQ-01."""
    electrolysis = {"technology": "H2 Electrolysis", "component": "Link"}
    reg = register(
        record(project_id="AT", location="AT31", **electrolysis),
        record(project_id="DE", location="DE1", **electrolysis),
    )
    rows = rows_of(reg)
    assert rows["location"].tolist() == ["DE1"]


def test_disabled_sector_bounds_give_no_rows():
    """Criterion 5."""
    reg = register(record())
    assert rows_of(reg, config(electricity={"bounds": False})).empty


def test_disabled_register_gives_no_rows():
    reg = register(record())
    assert rows_of(reg, config() | {"enable": False}).empty


def test_technology_without_projects_is_unbounded():
    """Criterion 6: only technologies with projects get rows."""
    rows = rows_of(register(record()))
    assert set(rows["carrier"]) == {"PHS discharger"}


def test_grid_projects_get_no_corridor_rows():
    """Grid projects enter as components (REQ-02), not as bounds (REQ-01 c7)."""
    reg = register(
        record(
            **{
                "class": "grid",
                "technology": "AC",
                "component": "Line",
                "location": "",
                "location0": "AT12",
                "location1": "HU",
            }
        )
    )
    assert rows_of(reg).empty


# --- nuclear (D7) ---------------------------------------------------------


def nuclear(**overrides) -> dict:
    base = {"technology": "nuclear", "component": "Link", "location": "CZ"}
    return record(**base | overrides)


def test_nuclear_follows_its_fid_projects_in_every_horizon():
    """Criteria 6, 7: one All row with the FID capacity; planned raises nothing."""
    reg = register(
        nuclear(project_id="N1", commissioning_year=2033),
        nuclear(project_id="N2", location="PL", source_status="planned"),
    )
    rows = rows_of(reg, config() | {"nuclear_from_projects": True})
    assert rows["origin"].tolist() == ["mods.projects.nuclear_from_projects"]
    assert values(rows, "nuclear", "All") == [0, 0, 100, 100, 100]


def test_nuclear_without_projects_does_not_expand():
    """Criterion 6: the row is 0 in every horizon."""
    rows = rows_of(register(record()), config() | {"nuclear_from_projects": True})
    assert values(rows, "nuclear", "All") == [0, 0, 0, 0, 0]


def test_nuclear_projects_give_no_row_with_the_switch_off():
    """D7: the PEMMDB band stays the only nuclear bound."""
    rows = rows_of(register(nuclear()), config() | {"nuclear_from_projects": False})
    assert rows.empty
