# SPDX-FileCopyrightText: Contributors to PyPSA-AT <https://github.com/AGGM-AG/pypsa-at>
#
# SPDX-License-Identifier: MIT
import extract_statistik_at_regions_at as regions
import pandas as pd
import pytest


@pytest.fixture
def sheet():
    """Sheet Gemeinden: a plain row, a split municipality and the footnote."""
    return pd.DataFrame(
        {
            "Bundeslandkennziffer": [6, 6, None, None, "Q: STATISTIK AUSTRIA."],
            "Bundesland": ["Steiermark", "Steiermark", None, None, None],
            "NUTS3-Code": ["AT221", "AT221", None, None, None],
            "NUTS3": ["Graz", "Graz", None, None, None],
            "Kennziffer Bezirk": [601.0, 602.0, None, None, None],
            "Name Bezirk": ["Graz(Stadt)", "Deutschlandsberg", None, None, None],
            "Gerichtsbezirks kennziffer": [None, "631, 641", "631", "641", None],
            "Gerichtsbezirksname": ["Graz", "Ost, West", "Ost", "West", None],
            "Gemeinde kennziffer": [60101.0, 60201.0, None, None, None],
            "Gemeindename": ["Graz", "Split", None, None, None],
            "Status": ["SR", "M", None, None, None],
            "PLZ Gemeindeamt": [8010.0, 8530.0, None, None, None],
            "Fläche in ha 01.01.2025": [12756.0, 500.0, 300.0, 200.0, None],
            "Bevölkerungszahl 01.01.2025": [300000.0, 900.0, 600.0, 300.0, None],
        }
    )


def test_extract_writes_one_row_per_indicator_and_date(sheet):
    result = regions.extract(sheet, "2025")

    assert list(result.columns) == regions.OUTPUT_COLUMNS
    assert set(zip(result["indicator"], result["date"])) == {
        ("area_ha", "2025-01-01"),
        ("population", "2025-01-01"),
    }


def test_extract_keeps_one_row_per_judicial_district(sheet):
    population = regions.extract(sheet, "2025").query("indicator == 'population'")

    # The row with an empty judicial district and the row listing two are dropped;
    # the rows per judicial district inherit the municipality by forward fill.
    assert population["district_name_judicial"].tolist() == ["Ost", "West"]
    assert population["municipality_name"].tolist() == ["Split", "Split"]
    assert population["value"].tolist() == [600.0, 300.0]


def test_extract_rejects_another_edition(sheet):
    with pytest.raises(ValueError, match="registry pins 2024"):
        regions.extract(sheet, "2024")


def test_primary_download_skips_the_year_check(sheet):
    result = regions.extract(sheet, None)
    pd.testing.assert_frame_equal(result, regions.extract(sheet, "2025"))


def test_extract_rejects_unknown_columns(sheet):
    with pytest.raises(ValueError, match="Unknown column"):
        regions.extract(sheet.assign(Extra=1), "2025")
