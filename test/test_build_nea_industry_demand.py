# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for the Austrian industry base year on the gate boundary (F-IN-01)."""

from pathlib import Path

import build_industrial_demand_overrides_at as bni
import pandas as pd
import pytest

ROOT = Path(__file__).parent.parent
OWN_USE = "Verbrauch des Sektors Energie Hochofen"
# 4 coking coal + 1 injected coal + (1 + 2) furnace coke + 1 NEA coke - 3 made on site
STEEL_COAL = 6.0


def nea_row(parent, sector, carrier, twh, category="Produzierender Bereich"):
    return {
        "NUTS-2 Code": parent,
        "year": 2025,
        "Kategorie": category,
        "Bereich": sector,
        "Nutzenergiekategorie": "Standmotoren",
        "Energieträger": carrier,
        "value_TWh": twh,
    }


def eb_row(nuts, item, carrier, tj):
    return {
        "land": "x",
        "nuts": nuts,
        "year": 2025,
        "item": item,
        "sector": "",
        "carrier": carrier,
        "value_TWh": tj / 3600,
    }


@pytest.fixture
def nea():
    return pd.DataFrame(
        [
            nea_row("AT11", "Chemie und Petrochemie", "Elektrische Energie", 10),
            nea_row("AT11", "Bau", "Elektrische Energie", 8),
            nea_row("AT11", "Eisen- und Stahlerzeugung", "Koks", 1),
            nea_row("AT11", "Eisen- und Stahlerzeugung", "Gichtgas", 3),
            nea_row("AT11", "Eisen- und Stahlerzeugung", "Kokereigas", 2),
            nea_row("AT11", "Papier und Druck", "Umgebungswärme etc.", 4),
            nea_row("AT11", "Papier und Druck", "Brennbare Abfälle", 0.5),
            nea_row("AT13", "Bau", "Erdgas", 6),
            nea_row("AT13", "Private Haushalte", "Erdgas", 100, "Sonstige"),
        ]
    )


@pytest.fixture
def energiebilanz():
    return pd.DataFrame(
        [
            eb_row("AT11", "Nichtenergetischer Verbrauch", "Naphta", 7200),
            eb_row("AT11", "Nichtenergetischer Verbrauch", "Erdgas", 3600),
            eb_row("AT11", "Nichtenergetischer Verbrauch", "Bitumen", 36000),
            eb_row("AT11", "Nichtenergetischer Verbrauch", "Schmiermittel", 3600),
            eb_row("AT11", "Umwandlungseinsatz Hochofen", "Koks", 3600),
            eb_row("AT11", "Umwandlungseinsatz Kokerei", "Steinkohle", 14400),
            eb_row("AT11", "Umwandlungsausstoß Kokerei", "Koks", 10800),
            eb_row("AT11", "Umwandlungsausstoß Kokerei", "Kokereigas", 99999),
            eb_row("AT11", OWN_USE, "Steinkohle", 3600),
            eb_row("AT11", OWN_USE, "Koks", 7200),
            eb_row("AT11", OWN_USE, "Erdgas", 99999),
            eb_row("AT", "Nichtenergetischer Verbrauch", "Naphta", 99999),
            eb_row("AT11", "Energetischer Endverbrauch", "Erdgas", 99999),
        ]
    )


@pytest.fixture
def keys():
    return pd.DataFrame(
        {
            "Chemical industry": [3, 1, 0, 0],
            "Iron and steel": [1, 0, 0, 0],
            "Paper and printing": [0, 1, 0, 0],
            "population": [1, 3, 2, 2],
            "Other non-classified": [1, 3, 2, 2],
        },
        index=["AT111", "AT112", "AT131", "AT132"],
    )


@pytest.fixture
def result(nea, energiebilanz, keys):
    return bni.build_demand(
        nea, energiebilanz, keys, [2025], "Produzierender Bereich", None
    )


def totals(table, by):
    return table.groupby(by)["value_TWh"].sum()


def test_national_totals_per_carrier(result):
    """Hand-computed gate boundary of the fixture in TWh."""
    demand, _ = result
    expected = pd.Series(
        {
            "coal": STEEL_COAL,
            "electricity": 18.0,
            "hydrogen": 0.0,
            "low-temperature heat": 0.0,
            "methane": 6.0 + 1.0,  # NEA Bau + non-energy gas
            "naphtha": 2.0,  # non-energy naphtha
            "solid biomass": 0.0,
            "waste": 0.5,
        }
    )
    pd.testing.assert_series_equal(
        totals(demand, "carrier"), expected, check_names=False
    )


def test_unused_carriers_are_zero_in_every_region(result):
    """
    A region without a row would keep the upstream Load.

    Verifies F-IN-01-REQ-07.
    """
    demand, _ = result
    hydrogen = demand.query("carrier == 'hydrogen'")
    assert set(hydrogen["region"]) == {"AT111", "AT112", "AT131", "AT132"}
    assert hydrogen["value_TWh"].eq(0).all()


def test_behind_the_gate_and_not_burned_items_are_in_no_load(result):
    demand, excluded = result
    assert totals(demand, "carrier").sum() == pytest.approx(STEEL_COAL + 27.5)
    reasons = excluded.set_index("source_carrier")["reason"]
    for carrier in ["Gichtgas", "Kokereigas", "Umgebungswärme etc."]:
        assert reasons[carrier] == bni.BEHIND_THE_GATE
    for carrier in ["Bitumen", "Schmiermittel"]:
        assert reasons[carrier] == bni.NOT_BURNED


def test_own_use_of_other_fuels_and_national_rows_are_not_read(result):
    """Verifies F-IN-07-REQ-01."""
    demand, _ = result
    assert demand["value_TWh"].max() < 99999 / 3600


def test_table_without_the_furnace_own_use_stops(nea, energiebilanz, keys):
    """
    The 2025-v1 table lacks the row and would lose 12 TWh without a message.

    Verifies F-IN-01-REQ-07.
    """
    old = energiebilanz.query("item != @OWN_USE")
    with pytest.raises(ValueError, match="lacks the items"):
        bni.build_demand(nea, old, keys, [2025], "Produzierender Bereich")


def test_gate_items_booked_to_their_sector(result):
    demand, _ = result
    per_sector = totals(demand, ["nea_sector", "carrier"])
    assert per_sector[("Chemie und Petrochemie", "naphtha")] == pytest.approx(2.0)
    assert per_sector[("Eisen- und Stahlerzeugung", "coal")] == pytest.approx(
        STEEL_COAL
    )
    assert demand["sector"].eq("industry").all()


def test_distribution_keeps_bundesland_totals(result):
    demand, _ = result
    per_parent = demand.groupby(demand["region"].str[:4])["value_TWh"].sum()
    assert per_parent["AT11"] == pytest.approx(STEEL_COAL + 18 + 0.5 + 1 + 2)
    assert per_parent["AT13"] == pytest.approx(6.0)


def test_sector_keys_split_within_bundesland(result):
    demand, _ = result
    chem = demand.query("nea_sector == 'Chemie und Petrochemie'")
    electricity = chem.query(
        "carrier == 'electricity' and region.str.startswith('AT11')"
    ).set_index("region")
    assert electricity["value_TWh"].to_dict() == pytest.approx(
        {"AT111": 7.5, "AT112": 2.5}
    )


def test_missing_key_stops_without_fallback(nea, energiebilanz, keys):
    keys = keys.drop(columns="Other non-classified")
    with pytest.raises(ValueError, match="No distribution key"):
        bni.build_demand(nea, energiebilanz, keys, [2025], "Produzierender Bereich")


def test_missing_key_uses_configured_fallback(nea, energiebilanz, keys):
    keys = keys.assign(**{"Other non-classified": [1, 3, 0, 0]})
    demand, _ = bni.build_demand(
        nea, energiebilanz, keys, [2025], "Produzierender Bereich", "population"
    )
    bau = demand.query(
        "nea_sector == 'Bau' and carrier == 'methane' and region.str.startswith('AT13')"
    )
    assert bau.set_index("region")["value_TWh"].to_dict() == pytest.approx(
        {"AT131": 3.0, "AT132": 3.0}
    )


def test_unmapped_nea_carrier_stops(nea, energiebilanz, keys):
    nea.loc[0, "Energieträger"] = "Plasma"
    with pytest.raises(ValueError, match=r"NEA carriers without mapping: \['Plasma'\]"):
        bni.build_demand(nea, energiebilanz, keys, [2025], "Produzierender Bereich")


def test_unmapped_energiebilanz_carrier_with_energy_stops(nea, energiebilanz, keys):
    energiebilanz.loc[0, "carrier"] = "Plasma"
    with pytest.raises(ValueError, match="Energiebilanz carriers without mapping"):
        bni.build_demand(nea, energiebilanz, keys, [2025], "Produzierender Bereich")


def test_unmapped_sector_stops(nea, energiebilanz, keys):
    nea.loc[0, "Bereich"] = "Raumfahrt"
    with pytest.raises(ValueError, match="NEA sectors without mapping"):
        bni.build_demand(nea, energiebilanz, keys, [2025], "Produzierender Bereich")


def test_missing_year_stops(nea, energiebilanz, keys):
    with pytest.raises(ValueError, match="no 'Produzierender Bereich' data for 2030"):
        bni.build_demand(nea, energiebilanz, keys, [2030], "Produzierender Bereich")


def test_sector_table_lists_every_nea_sector_once():
    """F-IN-01-REQ-08 criteria 1 and 2: the 13 sectors of NEA Table 4."""
    nea_sectors = [
        "Eisen- und Stahlerzeugung",
        "Chemie und Petrochemie",
        "Nicht-Eisen Metalle",
        "Steine und Erden, Glas",
        "Fahrzeugbau",
        "Maschinenbau",
        "Bergbau",
        "Nahrungs- und Genussmittel, Tabak",
        "Papier und Druck",
        "Holzverarbeitung",
        "Bau",
        "Textil und Leder",
        "Sonstiger Produzierender Bereich",
    ]
    assert sorted(bni.SECTORS.index) == sorted(nea_sectors)
    assert bni.SECTORS.index.is_unique
    assert bni.SECTORS["nefi"].is_unique
    assert bni.SECTORS["energiebilanz"].is_unique


def test_sector_table_matches_both_statistics():
    import build_energiebilanz_at as beb
    import build_nea_at as bna

    industry = {
        s for s, c in bna.SECTOR_TO_CATEGORY.items() if c == "Produzierender Bereich"
    }
    assert set(bni.SECTORS.index) == industry
    assert set(bni.SECTORS["energiebilanz"]) == set(beb.INDUSTRY_SECTORS)


def test_sector_sums_reproduce_the_nea_total(nea):
    """F-IN-01-REQ-08 criterion 3, before the gate conversion; waste on its own line."""
    rows = bni.nea_rows(nea, 2025, "Produzierender Bereich")
    assert rows["value_TWh"].sum() == pytest.approx(34.5)
    kept, excluded = bni.map_carriers(rows, bni.NEA_CARRIERS, "r", "NEA")
    assert kept["value_TWh"].sum() + excluded["value_TWh"].sum() == pytest.approx(34.5)
    assert "waste" in set(kept["carrier"])


def test_coke_is_booked_as_coal():
    """F-IN-01-REQ-07 criterion 4: coke is no carrier of its own."""
    import yaml

    config = yaml.safe_load((ROOT / "config" / "config.at.yaml").read_text())
    mapping = config["demand"]["carrier_to_load_mapping"]["industry"]
    assert "coke" not in mapping
    produced = set(bni.NEA_CARRIERS.values()) | set(bni.ENERGIEBILANZ_CARRIERS.values())
    assert "coke" not in produced
    assert produced - {None} <= set(mapping)


def test_base_year_reads_no_nefi_input():
    """F-IN-01-REQ-09 criterion 2: the base-year rule reads NEA and Energiebilanz only."""
    rules = (ROOT / "rules" / "pypsa-at" / "build_sector.smk").read_text()
    rule = rules.split("rule build_industrial_demand_overrides_at:")[1]
    inputs = rule.split("output:")[0]
    assert "nefi" not in inputs.lower()
    assert "nea_at" in inputs
    assert "energiebilanz_at" in inputs


def test_bundesland_without_the_year_stops(nea, energiebilanz, keys):
    older = nea.loc[nea["NUTS-2 Code"].eq("AT13")].assign(year=2024)
    nea = pd.concat([nea.loc[nea["NUTS-2 Code"].ne("AT13")], older])
    with pytest.raises(ValueError, match=r"NEA 2025 has no rows for .*\['AT13'\]"):
        bni.build_demand(nea, energiebilanz, keys, [2025], "Produzierender Bereich")


def test_bundesland_without_gate_items_in_the_year_stops(nea, energiebilanz, keys):
    extra = energiebilanz.iloc[[0]].assign(nuts="AT13", year=2024)
    energiebilanz = pd.concat([energiebilanz, extra])
    with pytest.raises(ValueError, match=r"Energiebilanz 2025 has no rows"):
        bni.build_demand(nea, energiebilanz, keys, [2025], "Produzierender Bereich")
