# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""PEMMDB rows of the corridor register (F-SC-02-REQ-01 criterion 6)."""

from pathlib import Path

import pandas as pd
import pytest
from build_pemmdb_corridors_at import (
    TECHNOLOGIES,
    apply_proxies,
    bands_per_location,
    to_register,
)
from pypsa import NetworkCollection

from mods.utils import (
    network_config,
    read_tyndp_zones,
    resolve_tyndp_locations,
    tyndp_proxies,
)
from test.conftest import TYNDP_ZONES_CSV, require_config, run_resource_path

HORIZONS = [2025, 2030, 2035, 2040]
ZONES = read_tyndp_zones(TYNDP_ZONES_CSV)
PROXIES = tyndp_proxies(ZONES)


def _bands(records: list[tuple]) -> pd.DataFrame:
    return pd.DataFrame(
        records,
        columns=["location", "pypsa_eur_carrier", "year", "p_nom_min", "p_nom_max"],
    )


def _rows(records, locations):
    return to_register(_bands(records), locations, HORIZONS, PROXIES).set_index(
        ["location", "carrier", "sense"]
    )


class TestToRegister:
    def test_band_becomes_total_capacity_rows(self):
        rows = _rows(
            [
                ("CZ", "onwind", 2030, 100.0, 500.0),
                ("CZ", "onwind", 2040, 300.0, 900.0),
            ],
            ["CZ"],
        )
        upper = rows.loc[("CZ", "onwind", "max")]
        assert upper["accessor"] == "capacity"
        assert upper["basis"] == "total"
        assert upper["2035"] == pytest.approx(700.0)
        assert upper["2025"] == pytest.approx(500.0)
        assert rows.loc[("CZ", "onwind", "min"), "2040"] == pytest.approx(300.0)

    @pytest.mark.parametrize(
        "pemmdb, component, carrier, bus_carrier",
        [
            ("battery discharger", "Link", "battery discharger", "AC"),
            (
                "home battery discharger",
                "Link",
                "home battery discharger",
                "low voltage",
            ),
            ("nuclear", "Link", "nuclear", "AC"),
            ("H2 Electrolysis", "Link", "H2 Electrolysis", ""),
            ("solar(-hsat)", "Generator", "solar+solar-hsat", ""),
        ],
    )
    def test_measured_port_per_technology(
        self, pemmdb, component, carrier, bus_carrier
    ):
        rows = _rows([("CZ", pemmdb, 2030, 0.0, 50.0)], ["CZ"])
        row = rows.loc[("CZ", carrier, "max")]
        assert (row["component"], row["bus_carrier"]) == (component, bus_carrier)

    def test_zero_in_every_year_is_no_row(self):
        rows = _rows(
            [("CZ", "onwind", 2030, 0.0, 0.0), ("CZ", "onwind", 2040, 0.0, 0.0)], ["CZ"]
        )
        assert rows.empty

    def test_zero_lower_bound_is_no_row(self):
        rows = _rows([("CZ", "onwind", 2030, 0.0, 10.0)], ["CZ"])
        assert ("CZ", "onwind", "min") not in rows.index

    def test_locations_outside_the_run_get_no_row(self):
        rows = _rows(
            [("CZ", "onwind", 2030, 0.0, 10.0), ("FR", "onwind", 2030, 0.0, 10.0)],
            ["CZ"],
        )
        assert set(rows.index.get_level_values("location")) == {"CZ"}

    def test_serbia_and_kosovo_share_one_row(self):
        rows = _rows([("RS", "onwind", 2030, 0.0, 10.0)], ["RS"])
        assert ("RS+XK", "onwind", "max") in rows.index

    def test_northern_ireland_gets_no_electrolysis(self):
        rows = _rows([("GB1", "onwind", 2030, 0.0, 10.0)], ["GB1"])
        assert rows.loc[("GB1", "H2 Electrolysis", "max"), "2030"] == 0.0

    def test_corsica_keeps_the_zero_bands_of_tyndp(self):
        rows = _rows(
            [("FR1", "onwind", 2030, 0.0, 10.0), ("FR1", "solar rooftop", 2030, 0, 0)],
            ["FR1"],
        )
        for carrier in (
            "H2 Electrolysis",
            "battery discharger",
            "home battery discharger",
            "solar rooftop",
        ):
            assert rows.loc[("FR1", carrier, "max"), "2030"] == 0.0


def test_utility_solar_proxy_only_without_own_band():
    bands = _bands(
        [
            ("NL", "solar(-hsat)", 2030, 1.0, 20.0),
            ("BE", "solar(-hsat)", 2030, 0.0, 0.0),
            ("NO", "solar(-hsat)", 2030, 0.0, 3.0),
            ("SE", "solar(-hsat)", 2030, 5.0, 50.0),
        ]
    )
    out = apply_proxies(bands, ["BE", "NO"]).set_index("location")
    assert out.loc["BE", "p_nom_max"] == 20.0
    assert out.loc["NO", "p_nom_max"] == 3.0


def test_bands_are_summed_per_location():
    location_mapping = {"CZ00": "CZ", "DKE1": "DK1", "DKW1": "DK1"}
    bands = pd.DataFrame(
        {
            "bus": ["CZ00", "DKE1", "DKW1"],
            "pypsa_eur_carrier": ["onwind"] * 3,
            "pyear": [2030] * 3,
            "p_nom_min": [1.0, 2.0, 3.0],
            "p_nom_max": [10.0, 20.0, 30.0],
        }
    )
    bands = bands_per_location(bands, location_mapping).set_index("location")
    assert bands.loc["DK1", "p_nom_max"] == 50.0


def test_pemmdb_rows_equal_the_bands(nc: NetworkCollection, project_root: Path) -> None:
    """
    Every PEMMDB row equals the summed band of its location in a TYNDP year.

    Verifies F-SC-02-REQ-01.
    """
    require_config(nc, "mods", "PEMMDB_corridors", enable=False)
    n = nc[nc.index[0]]
    config = network_config(n)
    rows = pd.read_csv(run_resource_path(n, project_root, "corridors/pemmdb.csv"))
    bands = pd.read_csv(run_resource_path(n, project_root, "tyndp_trajectories.csv"))
    location_mapping = resolve_tyndp_locations(
        config["clustering"]["administrative"],
        config["mods"]["modify_nuts3_shapes"]["clustering"],
        ZONES,
    )
    bands = bands_per_location(bands, location_mapping)
    carriers = {carrier: pemmdb for pemmdb, (_, carrier, _) in TECHNOLOGIES.items()}
    years = [y for y in config["planning_horizons"] if y in set(bands["year"])]
    skip = tuple(config["mods"]["PEMMDB_corridors"]["skip_countries"])
    proxied = {"BE", "CH", "NO", "SI", "GB1"}
    compared = 0
    for _, row in rows.iterrows():
        location = row["location"].split("+")[0]
        assert not location.startswith(skip), row["location"]
        if location in proxied:
            continue
        column = "p_nom_max" if row["sense"] == "max" else "p_nom_min"
        band = bands[
            (bands["location"] == location)
            & (bands["pypsa_eur_carrier"] == carriers[row["carrier"]])
        ].set_index("year")[column]
        for year in years:
            assert row[str(year)] == pytest.approx(band[year]), (row["location"], year)
            compared += 1
    assert compared
