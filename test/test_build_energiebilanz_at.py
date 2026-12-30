# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for the Energiebilanz preparation script (F-IN-01-REQ-03, -04, -07)."""

import gzip
from pathlib import Path

import build_energiebilanz_at as beb
import pandas as pd
import pytest

YEARS = [2004, 2005]

# TJ per carrier sheet and kept row; everything else is "."
VALUES = {
    "Koks": {
        "Umwandlungseinsatz Hochofen": 300,
        "Umwandlungsausstoß Kokerei": 250,
        "Verbrauch des Sektors Energie Hochofen": 280,
    },
    "Steinkohle": {
        "Umwandlungseinsatz Kokerei": 400,
        "Verbrauch des Sektors Energie Hochofen": 160,
    },
    "Naphta": {"Nichtenergetischer Verbrauch": 100},
    "Bitumen": {"Nichtenergetischer Verbrauch": 40},
    "Erdgas": {
        "Nichtenergetischer Verbrauch": 30,
        ("Energetischer Endverbrauch", "Chemie und Petrochemie"): 70,
    },
}


def carrier_sheet(values: dict) -> pd.DataFrame:
    """Return a raw carrier sheet with the balance and the sector block."""

    def row(label, key=None):
        value = values.get(key or label, ".")
        return [label, value, value]

    lines = [
        ["Österreich – Carrier", None, None],
        [None, None, None],
        [beb.BALANCE_TITLE, *YEARS],
        ["Lager1", 1, 1],
        ["Umwandlungseinsatz", ".", "."],
        row("Kokerei", "Umwandlungseinsatz Kokerei"),
        row("Hochofen", "Umwandlungseinsatz Hochofen"),
        ["Umwandlungsausstoß", ".", "."],
        row("Kokerei", "Umwandlungsausstoß Kokerei"),
        ["Hochofen", ".", "."],
        ["Verbrauch des Sektors Energie", ".", "."],
        row("Nichtenergetischer Verbrauch"),
        ["Energetischer Endverbrauch", ".", "."],
        [None, None, None],
        [beb.SECTOR_TITLE, *YEARS],
        [None, None, None],
        *[
            row(sector, ("Energetischer Endverbrauch", sector))
            for sector in beb.INDUSTRY_SECTORS
        ],
        [None, None, None],
        [beb.OWN_USE_TITLE, *YEARS],
        ["Kokerei", 5, 5],
        row("Hochofen", beb.FURNACE_OWN_USE),
        ["Q: STATISTIK AUSTRIA, Energiebilanz 2005.", None, None],
    ]
    return pd.DataFrame(lines)


def grand_total() -> dict:
    total: dict = {}
    for values in VALUES.values():
        for key, value in values.items():
            total[key] = total.get(key, 0) + value
    return total


def write(path, sheets: dict[str, pd.DataFrame]):
    with pd.ExcelWriter(path, engine="odf") as writer:
        for name, table in sheets.items():
            table.to_excel(writer, sheet_name=name, header=False, index=False)
    return path


def workbook_sheets(values: dict = VALUES, total: dict | None = None) -> dict:
    sheets = {"Inhalt": pd.DataFrame([["Inhalt"]])}
    for carrier in beb.CARRIERS:
        sheets[carrier] = carrier_sheet(values.get(carrier, {}))
    sheets[beb.TOTAL_SHEET] = carrier_sheet(total or grand_total())
    return sheets


@pytest.fixture(scope="module")
def table(tmp_path_factory):
    path = write(tmp_path_factory.mktemp("eb") / "eb.ods", workbook_sheets())
    return beb.read_workbook(path, "Oberoesterreich")


def value(table, item, carrier, sector=""):
    rows = table.query(
        "item == @item and carrier == @carrier and sector == @sector and year == 2005"
    )
    return rows["value_TWh"].item() * 3600


def test_kept_rows_per_carrier(table):
    assert value(table, "Umwandlungseinsatz Hochofen", "Koks") == 300
    assert value(table, "Umwandlungsausstoß Kokerei", "Koks") == 250
    assert value(table, "Verbrauch des Sektors Energie Hochofen", "Koks") == 280
    assert value(table, "Verbrauch des Sektors Energie Hochofen", "Steinkohle") == 160
    assert value(table, "Umwandlungseinsatz Kokerei", "Steinkohle") == 400
    assert value(table, "Nichtenergetischer Verbrauch", "Naphta") == 100
    assert value(table, "Nichtenergetischer Verbrauch", "Bitumen") == 40
    assert (
        value(table, "Energetischer Endverbrauch", "Erdgas", "Chemie und Petrochemie")
        == 70
    )


def test_dots_are_zero_and_years_start_2005(table):
    assert value(table, "Nichtenergetischer Verbrauch", "Koks") == 0
    assert table["year"].min() == beb.FIRST_YEAR


def test_land_code_and_carrier_names(table):
    assert table["nuts"].eq("AT31").all()
    assert table["land"].eq("Oberoesterreich").all()
    assert "Gesamtenergiebilanz" not in set(table["carrier"])
    assert "Elektrische Energie" in set(table["carrier"])


def test_every_industry_sector_kept(table):
    sectors = set(table.loc[table["item"].eq(beb.FINAL_ENERGY), "sector"])
    assert sectors == set(beb.INDUSTRY_SECTORS)


def test_carriers_not_adding_up_stop(tmp_path):
    total = grand_total()
    total["Nichtenergetischer Verbrauch"] += 100  # 100 TJ more than the carriers
    path = write(tmp_path / "eb.ods", workbook_sheets(total=total))
    with pytest.raises(ValueError, match="do not add up"):
        beb.read_workbook(path, "Wien")


def test_missing_sheet_stops(tmp_path):
    sheets = workbook_sheets()
    sheets.pop("Naphta")
    with pytest.raises(ValueError, match="sheets missing"):
        beb.read_workbook(write(tmp_path / "eb.ods", sheets), "Wien")


def test_non_numeric_cell_stops(tmp_path):
    sheets = workbook_sheets()
    sheets["Naphta"].iloc[11, 2] = "n.v."
    with pytest.raises(ValueError, match="Non-numeric"):
        beb.read_workbook(write(tmp_path / "eb.ods", sheets), "Wien")


def test_edition_check(table, monkeypatch):
    monkeypatch.setattr(beb, "NUTS_CODES", {"Oberoesterreich": "AT31"})
    beb.check_edition(table, "2005-v1")
    with pytest.raises(ValueError, match="pins edition 2025-v1"):
        beb.check_edition(table, "2025-v1")


def test_edition_check_stops_on_a_missing_land(table):
    with pytest.raises(ValueError, match="Energiebilanz data has no rows for"):
        beb.check_edition(table, "2005-v1")


def test_aggregate_without_published_value_stops():
    parts = pd.Series({"a": 1.0, "b": 2.0})
    with pytest.raises(ValueError, match="do not add up"):
        beb.check(parts, pd.Series({"a": 1.0}), "Wien")


def test_blast_furnace_fuel_matches_eurostat():
    """
    Both rows of the furnaces add up to the Eurostat input of blast furnaces.

    Verifies F-IN-01-REQ-07.
    """
    tables = sorted(Path("data/energiebilanz-at").glob("*/*/energiebilanz_at.csv"))
    balances = sorted(Path("data/eurostat_balances").glob("*/*/*nrg_bal_c.tsv.gz"))
    if not tables or not balances:
        pytest.skip("no Energiebilanz or Eurostat balance in data/")
    table = pd.read_csv(tables[-1], keep_default_na=False).query(
        "nuts == 'AT' & item.str.endswith('Hochofen') & carrier in ['Steinkohle', 'Koks']"
    )
    if beb.FURNACE_OWN_USE not in set(table["item"]):
        pytest.skip("the Energiebilanz in data/ is older than 2025-v2")
    actual = table.groupby("year")["value_TWh"].sum() * 3600

    with gzip.open(balances[-1], "rt") as file:
        header = next(file).split("\t")
        row = next(line for line in file if line.startswith("A,TI_BF_E,TOTAL,TJ,AT\t"))
    values = pd.Series(row.split("\t")[1:], index=[int(y) for y in header[1:]])
    expected = values.str.split().str[0].astype(float)
    # the two sources agree from 2017 on; before, Eurostat reports 0.6 to 14 % more
    years = [y for y in actual.index if y >= 2017 and y in expected.index]
    assert years
    assert actual[years].to_dict() == pytest.approx(expected[years].to_dict(), rel=0.01)
