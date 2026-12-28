# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
TYNDP projects at the Austrian border (F-EG-05-REQ-01).

The fixture rows are the rows of the pinned TYNDP 2026 project list
(2026-11-11) for the projects that concern Austria.
"""

from pathlib import Path

import pandas as pd
import pytest
from build_tyndp_projects_at import (
    PROJECT_COLUMNS,
    check_projects,
    ntc_increases,
    read_projects,
    register_records,
)
from build_tyndp_transmission_trajectories_at import austrian_ntc_per_horizon

from mods.constraints.project_register import (
    apply_overrides,
    build_register,
    included_statuses,
    split_overrides,
)

DATA = Path(__file__).parent.parent / "data" / "pypsa-at"
LOCATIONS = pd.read_csv(DATA / "tyndp_project_locations.csv")
OVERRIDES = pd.read_csv(DATA / "project_overrides.csv")
PERMITTING, PLANNED, CONSIDERED = (
    "In Permitting",
    "Planned But Not Yet Permitting",
    "Under Consideration",
)
# id, country, year, status, cross-border, border, A-B, B-A, CAPEX (M EUR)
ROWS = [
    (47, "AT; DE", "2030", PLANNED, True, "AT00-DE00", "750", "250", 13.4),
    (187, "AT; DE", "2030", PERMITTING, True, "AT00-DE00", "2500", "2500", 495.0),
    (210, "AT; IT", "2029", PERMITTING, True, "AT00-ITN1", "150", "150", 139.6),
    (313, "AT; DE", "2027", PERMITTING, True, "AT00-DE00", "1400", "1400", 490.0),
    (325, "AT; SI", "2044", CONSIDERED, True, "AT00-SI00", "1000", "450", 328.0),
    (375, "AT; IT", "2036", PLANNED, True, "AT00-ITN1", "500", "500", 338.0),
    # domestic and German projects that raise an Austrian border
    (
        130,
        "DE",
        "2027",
        PERMITTING,
        False,
        "DE00-PL00I\nCZ00-DE00\nCZ00-PL00I\nAT00-CZ00",
        "150\n350\n0\n50",
        "250\n100\n150\n400",
        5250.0,
    ),
    (
        235,
        "DE",
        "2028",
        PERMITTING,
        False,
        "DE00-DKW1\nDE00-NL00\nDE00-FR00\nAT00-DE00",
        "550\n0\n1300\n0",
        "1750\n500\n300\n200",
        10600.0,
    ),
    (
        1052,
        "AT",
        "2034",
        PLANNED,
        False,
        "AT00-SI00\nAT00-ITN1",
        "1000\n500",
        "450\n500",
        2070.0,
    ),
    (1054, "AT", "2032", PLANNED, False, "AT00-DE00", "750", "250", 104.0),
    (1140, "AT", "2039", CONSIDERED, False, "AT00-DE00", "500", "600", 2166.0),
    # no increase at a border
    (1121, "AT", "2031", PLANNED, False, "ATInternal", "0", "0", 253.0),
]
# neighbour: 2025 reference and 2030 summary, out of / into Austria
REFERENCE = {
    "DE00": ((4900, 4900), (7300, 7300)),
    "ITN1": ((685, 265), (835, 415)),
    "SI00": ((950, 950), (950, 950)),
    "CZ00": ((900, 900), (900, 900)),
    "CH00": ((1200, 1200), (1200, 1200)),
}


def sheet(rows=ROWS) -> pd.DataFrame:
    """The project sheet with the header of the source, blanks included."""
    data = [(r[0], f"Project {r[0]}", *r[1:]) for r in rows]
    header = [f"{c} " if c == "Status" else c for c in PROJECT_COLUMNS]
    return pd.DataFrame(data, columns=header)


def investments(element: str = "ACTransmissionLine") -> pd.DataFrame:
    ids = [r[0] for r in ROWS]
    return pd.DataFrame(
        {
            "This investment belongs to project number…": ids,
            "Is Main Investment(s)": True,
            "Type of Element": element,
        }
    )


def projects(overrides: pd.DataFrame = OVERRIDES, rows=ROWS) -> pd.DataFrame:
    return apply_overrides(read_projects(sheet(rows)), split_overrides(overrides)[0])


def records(
    locations=LOCATIONS,
    element="ACTransmissionLine",
    overrides=OVERRIDES,
    countries=("AT", "DE", "IT", "SI"),
) -> pd.DataFrame:
    checked = check_projects(projects(overrides))
    return register_records(
        checked,
        investments(element),
        ntc_increases(checked),
        locations,
        0.7,
        "2026",
        list(countries),
    )


def test_projects_ending_outside_the_run_are_left_out():
    out = records(countries=("AT", "DE", "CH"))
    assert set(out["project_id"]) == {"TYNDP-47", "TYNDP-187", "TYNDP-313"}


def test_override_can_take_a_project_off_the_border():
    row = ("TYNDP-375", "cross_border", "False", "test")
    override = pd.DataFrame([row], columns=OVERRIDES.columns)
    assert "TYNDP-375" not in set(records(overrides=override)["project_id"])
    assert "TYNDP-375" in set(records()["project_id"])


def test_unclear_border_flag_fails_naming_the_project():
    row = ("TYNDP-375", "cross_border", "maybe", "test")
    with pytest.raises(ValueError, match="TYNDP-375.*maybe"):
        records(overrides=pd.DataFrame([row], columns=OVERRIDES.columns))


def reference_ntc(flip: str | None = None) -> pd.DataFrame:
    rows = []
    for node, (first, summary) in REFERENCE.items():
        for item, (out, into) in (("reference", first), ("summary", summary)):
            ends = ("AT00", node, out, into)
            if node == flip:
                ends = (node, "AT00", into, out)
            rows.append((2030, *ends, item))
    return pd.DataFrame(
        rows, columns=["year", "from_node", "to_node", "direct", "indirect", "item"]
    )


def ntc(horizons, statuses=("FID", "planned"), flip=None) -> pd.DataFrame:
    out = austrian_ntc_per_horizon(
        reference_ntc(flip), ntc_increases(projects()), set(statuses), horizons
    )
    return out.set_index(["TO NODE", "year"])[["direct_capacity", "indirect_capacity"]]


def test_border_projects_are_the_six_projects_of_the_pinned_edition():
    """Criteria 1, 3 and 8."""
    out = records().set_index("project_id")
    expected = {
        "TYNDP-47": ("AT334", "DE27", 750 / 0.7, 2030, 13.4e6),
        "TYNDP-187": ("AT311", "DE22", 2500 / 0.7, 2030, 495e6),
        "TYNDP-210": ("AT212", "IT0", 150 / 0.7, 2029, 139.6e6),
        "TYNDP-313": ("AT311", "DE22", 1400 / 0.7, 2027, 490e6),
        "TYNDP-325": ("AT213", "SI", 1000 / 0.7, 2044, 328e6),
        "TYNDP-375": ("AT333", "IT0", 500 / 0.7, 2036, 338e6),
    }
    assert set(out.index) == set(expected)
    columns = ["location0", "location1", "capacity", "commissioning_year", "cost"]
    for pid, (loc0, loc1, capacity, year, cost) in expected.items():
        row = out.loc[pid, columns]
        assert (row["location0"], row["location1"]) == (loc0, loc1), pid
        assert row["capacity"] == pytest.approx(capacity), pid
        assert row["commissioning_year"] == year, pid
        assert row["cost"] == pytest.approx(cost), pid


def test_register_normalizes_the_tyndp_statuses():
    """Criterion 1; the sourced override makes Isar - St. Peter an FID project."""
    register = build_register([records()], OVERRIDES.iloc[:0], 2025, 2026)
    status = register.set_index("project_id")["status"]
    assert status.to_dict() == {
        "TYNDP-47": "planned",
        "TYNDP-187": "planned",
        "TYNDP-210": "planned",
        "TYNDP-313": "FID",
        "TYNDP-325": "under_discussion",
        "TYNDP-375": "planned",
    }


def test_dc_project_is_a_link_with_the_increase_itself():
    out = records(element="DCTransmissionLine").set_index("project_id")
    assert out.at["TYNDP-187", "component"] == "Link"
    assert out.at["TYNDP-187", "capacity"] == 2500


def test_every_border_project_has_documented_locations():
    """Criterion 3."""
    assert LOCATIONS.notna().all(axis=None)
    assert LOCATIONS["project_id"].is_unique
    with pytest.raises(ValueError, match="TYNDP-47.*tyndp_project_locations"):
        records(locations=LOCATIONS[LOCATIONS["project_id"] != "TYNDP-47"])


def test_ntc_follows_every_project_that_names_an_austrian_border():
    """Criteria 4 and 7: values per horizon, projects without a component included."""
    out = ntc([2025, 2030, 2035, 2040, 2045, 2050])
    expected = {
        "DE00": [(4900, 4900), (9550, 9250)] + [(10300, 9500)] * 4,
        "ITN1": [(685, 265), (835, 415), (1335, 915)] + [(1835, 1415)] * 3,
        "SI00": [(950, 950)] * 2 + [(1950, 1400)] * 4,
        "CZ00": [(900, 900)] + [(950, 1300)] * 5,
        "CH00": [(1200, 1200)] * 6,
    }
    for node, values in expected.items():
        assert list(out.loc[node].itertuples(index=False, name=None)) == values, node


def test_under_discussion_projects_raise_the_ntc_only_when_included():
    """Criterion 4."""
    out = ntc([2040, 2045], ("FID", "planned", "under_discussion"))
    assert out.loc[("DE00", 2040)].tolist() == [10800, 10100]
    assert out.loc[("SI00", 2040)].tolist() == [1950, 1400]
    assert out.loc[("SI00", 2045)].tolist() == [2950, 1850]


@pytest.mark.parametrize("included", [True, False])
def test_included_statuses_follow_the_sector_switch(included):
    config = {"sectors": {"electricity": {"under_discussion": included}}}
    found = included_statuses(config, "electricity")
    assert found - {"under_discussion"} == {"FID", "planned"}
    assert ("under_discussion" in found) == included


def test_summary_of_2030_is_the_minimum_from_2030_on():
    """F-EG-06-REQ-01 criterion 2: without projects the reference grid holds."""
    out = austrian_ntc_per_horizon(
        reference_ntc(), ntc_increases(projects()), set(), [2025, 2030, 2050]
    ).set_index(["TO NODE", "year"])
    assert out.at[("DE00", 2025), "direct_capacity"] == 4900
    assert out.at[("DE00", 2030), "direct_capacity"] == 7300
    assert out.at[("DE00", 2050), "indirect_capacity"] == 7300


def test_border_orientation_of_the_reference_does_not_matter():
    pd.testing.assert_frame_equal(ntc([2030, 2040]), ntc([2030, 2040], flip="ITN1"))


def test_project_on_a_border_without_a_reference_fails():
    increases = ntc_increases(projects()).assign(to_node="FR00")
    with pytest.raises(ValueError, match="FR00"):
        austrian_ntc_per_horizon(reference_ntc(), increases, {"FID"}, [2030])


def test_border_entry_towards_austria_is_turned():
    row = (1, "AT; HU", "2030", PLANNED, True, "HU00-AT00", "100", "200", 1.0)
    out = ntc_increases(read_projects(sheet([row])))
    assert out.loc[0, ["from_node", "to_node", "direct", "indirect"]].tolist() == [
        "AT00",
        "HU00",
        200.0,
        100.0,
    ]


@pytest.mark.parametrize("position", range(2, 9))
def test_missing_value_fails_naming_the_project(position):
    """Criterion 6."""
    row = list(ROWS[0])
    row[position - 1 if position < 5 else position] = None
    with pytest.raises(ValueError, match="TYNDP-47"):
        check_projects(read_projects(sheet([tuple(row)])))


def test_override_supplies_a_missing_value():
    """Criterion 6."""
    row = list(ROWS[0])
    row[2] = None
    override = pd.DataFrame(
        [("TYNDP-47", "commissioning_year", "2031", "APG")], columns=OVERRIDES.columns
    )
    out = projects(override, [tuple(row)])
    check_projects(out)
    assert ntc_increases(out)["commissioning_year"].tolist() == [2031]


def test_unknown_status_fails_naming_the_project():
    row = list(ROWS[0])
    row[3] = "Cancelled"
    with pytest.raises(ValueError, match="TYNDP-47.*Cancelled"):
        check_projects(read_projects(sheet([tuple(row)])))


def test_missing_source_column_fails():
    with pytest.raises(ValueError, match="Border"):
        read_projects(sheet().drop(columns="Border"))


def test_unequal_border_entries_fail():
    row = (1, "AT", "2030", PLANNED, False, "AT00-DE00\nAT00-SI00", "1", "1 2", 1.0)
    with pytest.raises(ValueError, match="TYNDP-1: borders"):
        ntc_increases(read_projects(sheet([row])))
