# SPDX-FileCopyrightText: 2025-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Unit tests for scripts/pypsa-at/build_tyndp_h2_imports_at.py."""

import pandas as pd
import pytest
from build_tyndp_h2_imports_at import build_h2_imports, landing_buses

ZONES = pd.DataFrame(
    {
        "market_node": ["ITh2", "DEh2", "NLh2", "UAh2"],
        "carrier": ["hydrogen"] * 4,
        "country": ["IT", "DE", "NL", "UA"],
        "zone": ["IT", "DE", "NL", "UA"],
        "scope": ["full", "border-only", "full", "full"],
    }
)

IMPORTS = pd.DataFrame(
    {
        "year": [2030, 2030, 2030, 2040],
        "corridor": [
            "TN-ITh2-LOW",
            "Ammonia_DE-DEh2-HIGH",
            "NO-NLh2-LOW",
            "TN-ITh2-LOW",
        ],
        "node_from": ["TN", "Ammonia_DE", "NO", "TN"],
        "node_to": ["ITh2", "DEh2", "NLh2", "ITh2"],
        "p_nom_mw": [2989.4, 500.0, 0.0, 3776.6],
        "offer_price_eur_per_mwh": [0.0, None, 0.0, 0.0],
        "energy_year_mwh": [2989.4 * 8760, 500.0 * 8760, 0.0, 3776.6 * 8760],
    }
)

LEVELS = {"DE": 3, "IT": 1}
BUSES = {"IT0", "IT1", "DE5", "NL"}


def test_landing_buses_follow_the_clustering():
    assert landing_buses({"DE": 3, "IT": 1}) == {"DE": "DE5", "IT": "IT1"}
    assert landing_buses({"DE": 1, "IT": 0}) == {"DE": "DE9"}
    assert landing_buses({"FR": 1}) == {"FR": "FR0"}


def test_build_h2_imports_selects_the_horizon_and_maps_the_landing_bus():
    out = build_h2_imports(IMPORTS, ZONES, 2030, ["IT", "DE", "NL"], LEVELS, BUSES)
    assert out["Corridor"].tolist() == [
        "TN-ITh2-LOW",
        "Ammonia_DE-DEh2-HIGH",
        "NO-NLh2-LOW",
    ]
    assert out["bus1"].tolist() == ["IT1", "DE5", "NL"]
    assert out["p_nom"].tolist() == [2989.4, 500.0, 0.0]
    assert out.loc[1, "marginal_cost"] == 0.0
    assert out.loc[0, "e_sum_max"] == pytest.approx(2989.4 * 8760)


def test_build_h2_imports_has_no_corridor_outside_the_tyndp_years():
    out = build_h2_imports(IMPORTS, ZONES, 2025, ["IT", "DE", "NL"], LEVELS, BUSES)
    assert out.empty
    assert list(out.columns) == [
        "Corridor",
        "bus0",
        "bus1",
        "p_nom",
        "marginal_cost",
        "e_sum_max",
    ]


def test_build_h2_imports_drops_countries_outside_the_run():
    out = build_h2_imports(IMPORTS, ZONES, 2030, ["IT", "NL"], LEVELS, BUSES)
    assert "DE5" not in set(out["bus1"])


def test_build_h2_imports_fails_on_a_landing_node_without_a_zone():
    imports = IMPORTS.assign(node_to=["XXh2", "DEh2", "NLh2", "ITh2"])
    with pytest.raises(ValueError, match="XXh2"):
        build_h2_imports(imports, ZONES, 2030, ["IT", "DE", "NL"], LEVELS, BUSES)


def test_build_h2_imports_fails_on_a_landing_bus_outside_the_network():
    with pytest.raises(ValueError, match="IT1"):
        build_h2_imports(
            IMPORTS, ZONES, 2030, ["IT", "DE", "NL"], LEVELS, {"DE5", "NL"}
        )
