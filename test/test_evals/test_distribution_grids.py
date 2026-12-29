# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for evals/distribution_grids.py."""

import pypsa
import pytest

from evals.distribution_grids import distribution_grid_report


def _network(links: dict[str, tuple[str, float, float]]) -> pypsa.Network:
    """Solved network from {Link: (carrier, previous capacity, optimal capacity)}."""
    n = pypsa.Network()
    n.set_snapshots([0])
    for region in ["AT11", "DE1"]:
        for bus in [region, f"{region} low"]:
            n.add("Bus", bus, location=region, country=region[:2], carrier="AC")
    for name, (carrier, p_nom, p_nom_opt) in links.items():
        region = name.split()[0]
        n.add(
            "Link",
            name,
            bus0=region,
            bus1=f"{region} low",
            carrier=carrier,
            p_nom=p_nom,
            p_nom_opt=p_nom_opt,
            capital_cost=0 if "reversed" in name else 10,
            reversed="reversed" in name,
        )
    n.links["p_nom_extendable"] = n.links.p_nom != n.links.p_nom_opt
    return n


@pytest.fixture
def report():
    """Report of a gas grid that loses 60 MW and gets 20 MW back."""
    gas, power = "gas distribution grid", "electricity distribution grid"
    base = {
        "AT11 gas-1980": (gas, 60, 60),
        "AT11 gas-2020": (gas, 40, 40),
        "AT11 power-2025": (power, 0, 200),
        "AT11 power-reversed-2025": (power, 0, 200),
        "DE1 power-2025": (power, 0, 900),
    }
    later = {
        "AT11 gas-2020": (gas, 40, 40),
        "AT11 gas-2030": (gas, 0, 20),
        "AT11 power-2025": (power, 200, 200),
        "AT11 power-reversed-2025": (power, 200, 200),
        "AT11 power-2030": (power, 0, 50),
        "DE1 power-2025": (power, 900, 900),
    }
    nc = pypsa.NetworkCollection({"2025": _network(base), "2030": _network(later)})
    return distribution_grid_report(nc)


def test_gas_grid_reports_decommissioned_and_reinvested_capacity(report):
    """Verifies F-GG-09-REQ-03."""
    gas = report.loc[("gas distribution grid", "AT11")]
    assert gas["capacity_mw"].tolist() == [100, 60]
    assert gas["expanded_mw"].tolist() == [0, 20]
    assert gas["decommissioned_mw"].tolist() == [0, 60]


def test_electricity_grid_reports_capacity_expansion_and_cost(report):
    """Verifies F-TC-05-REQ-01: the reverse Links do not count as capacity."""
    power = report.loc[("electricity distribution grid", "AT11")]
    assert power["capacity_mw"].tolist() == [200, 250]
    assert power["expanded_mw"].tolist() == [200, 50]
    assert power["annual_cost_eur"].tolist() == [2000, 2500]


def test_report_covers_austria_only(report):
    """Technical check: the other countries have no gas distribution grid."""
    assert set(report.index.unique("location")) == {"AT11"}
