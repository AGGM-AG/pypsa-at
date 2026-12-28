# SPDX-FileCopyrightText: Contributors to PyPSA-AT <https://github.com/AGGM-AG/pypsa-at>
#
# SPDX-License-Identifier: MIT
import extract_kfz_bestand_at as kfz
import pandas as pd
import pytest

HEADER = [
    "Bundesland und Zulassungsbezirk",
    "Kfz insgesamt",
    "Pkw",
    "Motorräder1",
    "Lkw N1",
]


def raw_table(wien_pkw: int = 30) -> pd.DataFrame:
    """Sheet tab_7 read without a header: title, header, totals, districts, note."""
    rows = [
        [
            "Tabelle 7: Kfz-Bestand am 31.12.2025 nach Bundesland",
            None,
            None,
            None,
            None,
        ],
        HEADER,
        ["Österreich", 120, 90, 20, 10],
        ["Burgenland insgesamt", 50, 40, 5, 5],
        ["Eisenstadt", 20, 15, 5, "-"],
        [" Neusiedl am See ", 30, 25, "-", 5],
        ["Wien insgesamt", 70, 50, 15, 5],
        ["Innere Stadt", 60, wien_pkw + 10, 15, 5],
        ["Post", 10, 10, "-", "-"],
        ["Q: STATISTIK AUSTRIA, Kfz-Bestand.", None, None, None, None],
    ]
    return pd.DataFrame(rows)


def test_extract_writes_one_row_per_district_and_vehicle_type():
    result = kfz.extract(raw_table(), "2025")

    assert list(result.columns) == kfz.OUTPUT_COLUMNS
    assert set(result["vehicle_type"]) == {"Pkw", "Motorräder", "Lkw N1"}
    assert set(result["district"]) == {
        "Eisenstadt",
        "Neusiedl am See",
        "Innere Stadt",
        "Post",
    }
    assert (result["date"] == "2025-12-31").all()


def test_extract_keeps_special_districts_in_their_federal_state():
    result = kfz.extract(raw_table(), "2025").set_index(["district", "vehicle_type"])

    assert result.loc[("Post", "Pkw"), "federal_state"] == "Wien"
    assert result.loc[("Eisenstadt", "Lkw N1"), "vehicles"] == 0
    assert result.loc[("Innere Stadt", "Pkw"), "vehicles"] == 40


def test_extract_rejects_another_edition():
    with pytest.raises(ValueError, match="registry pins 2024"):
        kfz.extract(raw_table(), "2024")


def test_primary_download_skips_the_year_check():
    result = kfz.extract(raw_table(), None)
    pd.testing.assert_frame_equal(result, kfz.extract(raw_table(), "2025"))


def test_extract_rejects_districts_that_miss_their_total():
    with pytest.raises(ValueError, match="Wien insgesamt"):
        kfz.extract(raw_table(wien_pkw=31), "2025")
