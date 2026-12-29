# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for the NEA preparation script (F-IN-01-REQ-04 criterion 5)."""

import build_nea_at as bna
import pandas as pd
import pytest

CATEGORIES = [
    "Raumklima und Warmwasser",
    "Prozesswärme <200 °C",
    "Prozesswärme >200 °C",
    "Standmotoren",
    "Verkehr",
    "Beleuchtung und EDV",
    "Elektrochemie",
]
HEADER = ["Energieträger", *CATEGORIES, bna.ROW_TOTAL_COLUMN]
BLANK = [None] * 8

# Detail sectors in TJ per useful-energy category
DETAILS = {
    "Eisen- und Stahlerzeugung": {
        "Elektrische Energie": [3600, 7200, 10800, 14400, 0, 0, 0],
        "Erdgas": [0, 1800, 3600, 0, 0, 0, 0],
        "Gichtgas": [0, 0, 360, 0, 0, 0, 0],
        "Umgebungswärme etc.": [36, 0, 0, 0, 0, 0, 0],
    },
    "Eisenbahn": {
        "Diesel": [0, 0, 0, 0, 7200, 0, 0],
        "Elektrische Energie": [0, 0, 0, 0, 3600, 0, 0],
    },
    "Private Haushalte": {
        "Scheitholz": [3600, 0, 0, 0, 0, 0, 0],
    },
}
OTHER_CARRIERS = ["Umgebungswärme etc.", "Gichtgas", "Kokereigas", "Brenntorf"]
CARRIERS = ["Diesel", "Erdgas", "Elektrische Energie", "Scheitholz", *OTHER_CARRIERS]


def block(title: str, rows: dict[str, list[float]], share: bool = True) -> list:
    """Return the sheet rows of one sector block with published totals."""
    values = {c: rows.get(c, [0] * 7) for c in CARRIERS}
    other = [sum(values[c][i] for c in OTHER_CARRIERS) for i in range(7)]
    total = [sum(v[i] for v in values.values()) for i in range(7)]
    lines = [[title, *BLANK], HEADER]
    for carrier, cells in values.items():
        if carrier == OTHER_CARRIERS[0]:
            lines.append(["Sonstige Energieträger", *other, sum(other)])
        lines.append([carrier, *[c if c else "." for c in cells], sum(cells)])
    lines.append([bna.TOTAL_ROW, *total, sum(total)])
    if share:
        lines.append(["Anteil der Nutzenergiekategorie – in Prozent", *[None] * 8])
    return lines


def aggregate(details: dict, sectors: list[str]) -> dict[str, list[float]]:
    """Sum detail sectors per carrier and category."""
    result: dict[str, list[float]] = {}
    for sector in sectors:
        for carrier, cells in details[sector].items():
            current = result.setdefault(carrier, [0] * 7)
            result[carrier] = [a + b for a, b in zip(current, cells)]
    return result


def sheet(details: dict = DETAILS) -> pd.DataFrame:
    """Return a raw NEA year sheet with aggregates, details and a footnote."""
    names = list(details)
    lines = [["Nutzenergieanalyse Wien 2025", *BLANK], [None, *BLANK]]
    groups = {
        "Wirtschaftsbereiche insgesamt": names,
        "Produzierender Bereich insgesamt": names[:1],
        "Transport insgesamt": names[1:2],
        "Sonstige Wirtschaftsbereiche insgesamt": names[2:],
    }
    for title, members in groups.items():
        lines += block(title, aggregate(details, members)) + [[None, *BLANK]]
    for title, rows in details.items():
        lines += block(title, rows, share=title != names[-1])
        lines += [[None, *BLANK]]
    # the last block ends with a footnote instead of a share row and a blank
    lines[-1] = ["Q: STATISTIK AUSTRIA, Nutzenergieanalyse 2025.", *BLANK]
    return pd.DataFrame(lines)


def write(path, table: pd.DataFrame, year: int = 2025):
    with pd.ExcelWriter(path, engine="odf") as writer:
        pd.DataFrame([["Must be skipped"]]).to_excel(
            writer, sheet_name="Inhalt", header=False, index=False
        )
        table.to_excel(writer, sheet_name=f"NEA_{year}", header=False, index=False)
    return path


def read(tmp_path, table: pd.DataFrame, bundesland: str = "Wien"):
    return bna.read_workbook(write(tmp_path / "nea.ods", table), bundesland)


def test_read_workbook_keeps_detail_carriers(tmp_path):
    data, _ = read(tmp_path, sheet())
    result = pd.concat(data, ignore_index=True)

    steel = result[result["Bereich"].eq("Eisen- und Stahlerzeugung")]
    totals = steel.groupby("Energieträger")["value_TWh"].sum()
    # hand-computed: 36000 TJ electricity, 5400 TJ gas, 360 TJ Gichtgas
    assert totals["Elektrische Energie"] == pytest.approx(10.0)
    assert totals["Erdgas"] == pytest.approx(1.5)
    assert totals["Gichtgas"] == pytest.approx(0.1)
    assert "Sonstige Energieträger" not in set(result["Energieträger"])
    assert bna.TOTAL_ROW not in set(result["Energieträger"])
    assert set(result["Bereich"]) == set(DETAILS)
    assert set(result["Kategorie"]) == {
        "Produzierender Bereich",
        "Transport",
        "Sonstige Wirtschaftsbereiche",
    }
    assert result["NUTS-2 Code"].eq("AT13").all()
    assert result["year"].eq(2025).all()


def test_kept_rows_reproduce_the_published_total(tmp_path):
    data, _ = read(tmp_path, sheet())
    result = pd.concat(data, ignore_index=True)
    # hand-computed grand total of DETAILS in TJ: steel 41796, rail 10800,
    # households 3600
    assert result["value_TWh"].sum() * 3600 == pytest.approx(56196)


def test_dot_cells_read_as_zero(tmp_path):
    data, _ = read(tmp_path, sheet())
    result = pd.concat(data, ignore_index=True)
    rail_gas = result.query("Bereich == 'Eisenbahn' and Energieträger == 'Erdgas'")
    assert len(rail_gas) == 7
    assert rail_gas["value_TWh"].eq(0).all()


def test_excluded_rows_listed_with_energy_and_reason(tmp_path):
    _, excluded = read(tmp_path, sheet())
    excluded = pd.DataFrame(excluded)

    other = excluded.query(
        "Bereich == 'Eisen- und Stahlerzeugung' "
        "and Energieträger == 'Sonstige Energieträger'"
    )
    assert other["value_TWh"].item() == pytest.approx(396 / 3600)
    assert other["reason"].item().startswith("subtotal")
    aggregates = excluded[excluded["reason"].eq("aggregate of the detail sectors")]
    assert set(aggregates["Bereich"]) == set(bna.AGGREGATE_SECTORS)
    assert excluded["reason"].notna().all()


def test_non_numeric_cell_stops(tmp_path):
    table = sheet()
    row = table.index[table[0].eq("Erdgas")][-1]
    table.iloc[row, 2] = "n.v."
    with pytest.raises(ValueError, match="Non-numeric"):
        read(tmp_path, table)


def test_total_mismatch_stops(tmp_path):
    table = sheet()
    row = table.index[table[0].eq("Scheitholz")][-1]
    table.iloc[row, 1] = 3700  # carrier row no longer adds up to the block total
    table.iloc[row, 8] = 3700
    with pytest.raises(ValueError, match="do not reproduce the published total"):
        read(tmp_path, table)


def test_missing_total_row_stops(tmp_path):
    table = sheet()
    table = table[table[0].ne(bna.TOTAL_ROW)].reset_index(drop=True)
    with pytest.raises(ValueError, match="has no 'Energieträger insgesamt' row"):
        read(tmp_path, table)


def test_unknown_sector_stops(tmp_path):
    details = {**DETAILS}
    details["Raumfahrt"] = details.pop("Private Haushalte")
    with pytest.raises(ValueError, match="Unknown NEA sector 'Raumfahrt'"):
        read(tmp_path, sheet(details))


def shifted_split(tmp_path, bundesland: str):
    """Shift 5 TJ of steel gas from >200 °C to <200 °C in the detail block only."""
    table = sheet()
    row = table.index[table[0].eq("Erdgas")][-3]  # steel detail block
    table.iloc[row, 2] = 1805
    table.iloc[row, 3] = 3595
    return read(tmp_path, table, bundesland)


def test_split_deviation_stops_outside_known_cases(tmp_path):
    with pytest.raises(ValueError, match="do not reproduce"):
        shifted_split(tmp_path, "Wien")


def test_split_deviation_passes_for_known_cases(tmp_path, monkeypatch):
    monkeypatch.setattr(bna, "KNOWN_SPLIT_DEVIATIONS", {("Wien", 2025)})
    data, _ = shifted_split(tmp_path, "Wien")
    assert data


def edition(codes: list[str], years: list[int]) -> pd.DataFrame:
    return pd.DataFrame(
        [(code, year) for code in codes for year in years],
        columns=["NUTS-2 Code", "year"],
    )


def test_edition_check():
    nea = edition(list(bna.NUTS2_CODES.values()), [2024, 2025])
    bna.check_edition(nea, "2025-v1")
    with pytest.raises(ValueError, match="pins edition 2024-v1"):
        bna.check_edition(nea, "2024-v1")


def test_edition_check_stops_on_a_missing_bundesland():
    nea = edition(list(bna.NUTS2_CODES.values())[1:], [2024, 2025])
    with pytest.raises(ValueError, match="no rows for"):
        bna.check_edition(nea, "2025-v1")


def test_edition_check_stops_on_a_bundesland_without_the_newest_year():
    codes = list(bna.NUTS2_CODES.values())
    nea = pd.concat([edition(codes[1:], [2024, 2025]), edition(codes[:1], [2024])])
    with pytest.raises(ValueError, match=rf"misses years per region: {{'{codes[0]}'"):
        bna.check_edition(nea, "2025-v1")


def test_block_without_published_total_stops():
    kept = pd.DataFrame({"Standmotoren": [1.0], "Verkehr": [2.0]})
    total = pd.Series({"Standmotoren": 1.0})
    with pytest.raises(ValueError, match="NaN: no total"):
        bna.check_total(kept, total, "Wien 2025")


@pytest.mark.parametrize("version", ["2025", "v2025.1", "2025.1", "2025-1"])
def test_edition_version_needs_year_and_upload_number(version):
    nea = edition(list(bna.NUTS2_CODES.values()), [2025])
    with pytest.raises(ValueError, match="must have the form"):
        bna.check_edition(nea, version)


def test_later_upload_of_the_same_edition_passes():
    table = edition(list(bna.NUTS2_CODES.values()), [2025])
    assert bna.check_edition(table, "2025-v2") is None
