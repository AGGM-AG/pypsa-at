# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for mods/network/gas_free_regions.py, regions without a gas grid."""

from types import SimpleNamespace

import pandas as pd
import pypsa
import pytest

from mods.network.gas_free_regions import clear_gas_free_regions, gas_free_regions

REGIONS = ["AT331", "AT332", "AT333", "AT342", "DE1"]


@pytest.fixture
def snakemake(tmp_path) -> SimpleNamespace:
    """Workflow object with a gas network that does not reach AT333."""
    path = tmp_path / "gas_network.csv"
    path.write_text(
        ",bus0,bus1,p_nom\na,AT331,AT332,10\nb,AT332,DE1,10\n"
        "c,AT342,DE1,10\nd,AT333,DE1,0\n"
    )
    return SimpleNamespace(input=SimpleNamespace(clustered_gas_network=str(path)))


@pytest.fixture
def n() -> pypsa.Network:
    """Network with industrial demand, consumers, methane and a new pipeline."""
    n = pypsa.Network()
    n.set_snapshots(pd.date_range("2013-01-01", periods=2, freq="h"))
    n.snapshot_weightings.loc[:, :] = 4380.0
    for region in REGIONS:
        n.add("Bus", f"{region} gas", carrier="gas")
        n.add("Bus", [f"{region} heat", f"{region} gas for industry"])
        n.add(
            "Link",
            f"{region} gas for industry",
            bus0=f"{region} gas",
            bus1=f"{region} gas for industry",
            carrier="gas for industry",
            p_nom=float("inf"),
        )
        n.add(
            "Link",
            [f"{region} boiler", f"{region} Sabatier"],
            bus0=[f"{region} gas", f"{region} heat"],
            bus1=[f"{region} heat", f"{region} gas"],
            carrier=["rural gas boiler", "Sabatier"],
            p_nom_extendable=True,
        )
        n.add("Generator", f"{region} biogas", bus=f"{region} gas", carrier="biogas")
        n.add("Store", f"{region} store", bus=f"{region} gas", carrier="gas")
    n.add(
        "Link",
        "new pipeline",
        bus0="AT333 gas",
        bus1="AT332 gas",
        carrier="gas pipeline new",
        p_nom_extendable=True,
    )
    demand = {"AT331": 10.0, "AT332": 30.0, "AT342": 50.0, "DE1": 90.0}
    for region, value in demand.items():
        load = f"{region} gas for industry"
        n.add("Load", load, bus=load, carrier="gas for industry", p_set=value)
    load = "AT333 gas for industry"
    n.add("Load", load, bus=load, carrier="gas for industry", p_set=[4.0, 8.0])
    return n


def _demand(n: pypsa.Network) -> pd.DataFrame:
    """Demand per Load and snapshot."""
    return n.get_switchable_as_dense("Load", "p_set")


def test_gas_free_regions_have_no_existing_pipeline(snakemake):
    """Verifies F-GG-17-REQ-01."""
    path = snakemake.input.clustered_gas_network
    assert gas_free_regions(path, REGIONS) == ["AT333"]


def test_industrial_demand_moves_inside_the_bundesland(n, snakemake):
    """Verifies F-GG-17-REQ-01."""
    before = _demand(n)
    clear_gas_free_regions(n, snakemake)
    after = _demand(n)
    assert not after.columns.str.startswith("AT333").any()
    tyrol = after.columns.str.startswith("AT33")
    pd.testing.assert_series_equal(
        after.loc[:, tyrol].sum(axis=1),
        before.loc[:, before.columns.str.startswith("AT33")].sum(axis=1),
    )
    assert after["AT331 gas for industry"].tolist() == [11.0, 12.0]
    assert after["AT342 gas for industry"].tolist() == [50.0, 50.0]


def test_moved_demand_is_reported(n, snakemake):
    """Verifies F-GG-17-REQ-01."""
    clear_gas_free_regions(n, snakemake)
    moves = pd.DataFrame(n.meta["gas_free_regions"]["moved_industrial_gas"])
    assert set(moves["source"]) == {"AT333"}
    twh = moves.set_index("target")["twh"].to_dict()
    assert twh == pytest.approx({"AT331": 0.01314, "AT332": 0.03942})


def test_only_pipelines_stay_on_the_gas_bus(n, snakemake):
    """Verifies F-GG-17-REQ-01."""
    other = n.links.query("not index.str.startswith('AT333')").index
    clear_gas_free_regions(n, snakemake)
    ports = n.links[["bus0", "bus1"]]
    on_bus = n.links[ports.eq("AT333 gas").any(axis=1)]
    assert on_bus.index.tolist() == ["new pipeline"]
    assert not n.generators["bus"].eq("AT333 gas").any()
    assert not n.stores["bus"].eq("AT333 gas").any()
    assert other.isin(n.links.index).all()


def test_biogas_without_use_is_not_forced(n, snakemake):
    """Technical check: a minimum use without a consumer is infeasible."""
    for region in ["AT332", "AT333"]:
        n.add("Bus", f"{region} biogas")
        n.add(
            "Generator",
            f"{region} biogas unsustainable",
            bus=f"{region} biogas",
            e_sum_min=5e4,
            e_sum_max=5e4,
        )
    clear_gas_free_regions(n, snakemake)
    biogas = n.generators.filter(like="unsustainable", axis=0)
    assert biogas["e_sum_min"].tolist() == [5e4, 0.0]
    assert biogas["e_sum_max"].tolist() == [5e4, 5e4]
    assert n.meta["gas_free_regions"]["released_biogas_twh"] == pytest.approx(0.05)


def test_demand_without_a_target_fails(n, snakemake):
    """Verifies F-GG-17-REQ-01: demand is moved, never dropped."""
    n.remove("Load", ["AT331 gas for industry", "AT332 gas for industry"])
    with pytest.raises(ValueError, match="No region can take"):
        clear_gas_free_regions(n, snakemake)


class TestSolvedNetworks:
    """Gas-free regions in the solved networks of a run."""

    def test_no_methane_use_or_production(self, nc):
        """Verifies F-GG-17-REQ-01."""
        for year, n in nc.networks.items():
            regions = n.meta["gas_free_regions"]["regions"]
            assert regions, f"no gas-free region in {year}"
            buses = [f"{region} gas" for region in regions]
            on_bus = n.links.filter(regex=r"^bus\d+$").isin(buses).any(axis=1)
            carriers = n.links[on_bus]["carrier"]
            assert carriers.str.contains("pipeline").all(), f"{year}: {set(carriers)}"
            assert not n.generators["bus"].isin(buses).any(), year
            loads = n.loads["bus"].isin([f"{r} gas for industry" for r in regions])
            assert not loads.any(), year
