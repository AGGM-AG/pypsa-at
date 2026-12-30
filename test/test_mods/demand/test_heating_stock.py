# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for mods/demand/heating_stock.py, the Austrian decentral heating stock."""

from types import SimpleNamespace

import pandas as pd
import pypsa
import pytest

from mods.demand.heating_stock import (
    PEAK_MARGIN,
    apply_heating_stock,
    make_empty_loads_static,
    move_gas_boilers,
)
from test.conftest import require_config

REGIONS = ["AT331", "AT333"]
SHARES = {
    "gas boiler": 0.3,
    "oil boiler": 0.1,
    "biomass boiler": 0.4,
    "air heat pump": 0.15,
    "resistive heater": 0.05,
}
VINTAGES = {2010: 0.6, 2025: 0.4}
# building heat and flat agriculture heat; the peak is the first hour
HEAT = [90.0, 40.0]
AGRICULTURE = 10.0


def network(year: int = 2025) -> pypsa.Network:
    """Two regions with the options and one existing vintage of PyPSA-Eur."""
    n = pypsa.Network()
    n.set_snapshots(pd.date_range("2013-01-01", periods=2, freq="h"))
    n.meta = {
        "heat": {
            "boiler_efficiencies": {
                "households": {"gas": 0.8, "oil": 0.5, "biomass": 0.75}
            }
        }
    }
    n.add("Bus", ["EU oil", "co2 atmosphere"])
    for region in [*REGIONS, "DE1"]:
        heat, power = f"{region} rural heat", f"{region} low voltage"
        tanks = f"{region} rural water tanks"
        n.add("Bus", heat, carrier="rural heat")
        n.add("Bus", [power, f"{region} gas", f"{region} biomass"])
        n.add("Bus", tanks, carrier="rural water tanks")
        n.add("Load", heat, bus=heat, carrier="rural heat", p_set=HEAT)
        n.add(
            "Load",
            f"{region} agriculture heat",
            bus=heat,
            carrier="agriculture heat",
            p_set=AGRICULTURE,
        )
        fuels = {"gas": f"{region} gas", "biomass": f"{region} biomass"}
        for fuel, bus in fuels.items():
            for age, extendable in ((2000, False), (year, True)):
                n.add(
                    "Link",
                    f"{region} rural {fuel} boiler-{age}",
                    bus0=bus,
                    bus1=heat,
                    bus2="co2 atmosphere",
                    carrier=f"rural {fuel} boiler",
                    efficiency=1.0,
                    efficiency2=0.2,
                    p_nom=0.0 if extendable else 7.0,
                    p_nom_extendable=extendable,
                    build_year=age,
                    lifetime=20.0,
                )
        n.add(
            "Link",
            f"{region} rural resistive heater-{year}",
            bus0=power,
            bus1=heat,
            carrier="rural resistive heater",
            efficiency=0.9,
            p_nom_extendable=True,
            build_year=year,
            lifetime=20.0,
        )
        n.add(
            "Link",
            f"{region} rural air heat pump-{year}",
            bus0=heat,
            bus1=power,
            carrier="rural air heat pump",
            efficiency=[0.5, 0.25],
            p_min_pu=-1.0,
            p_max_pu=0.0,
            p_nom_extendable=True,
            build_year=year,
            lifetime=18.0,
        )
        n.add(
            "Link",
            f"{region} rural water tanks charger-{year}",
            bus0=heat,
            bus1=tanks,
            carrier="rural water tanks charger",
            p_nom_extendable=True,
        )
        n.add(
            "Store",
            f"{region} rural water tanks-{year}",
            bus=tanks,
            carrier="rural water tanks",
            e_nom_extendable=True,
        )
        n.add(
            "Generator",
            f"{region} rural solar thermal collector-{year}",
            bus=heat,
            carrier="rural solar thermal",
            p_max_pu=[0.0, 0.5],
            p_nom_extendable=True,
            build_year=year,
            lifetime=20.0,
        )
    return n


@pytest.fixture
def costs() -> pd.DataFrame:
    """Technology data with the rows the oil boilers read."""
    return pd.DataFrame(
        {
            "efficiency": [0.9, 0.9, 0.0],
            "capital_cost": [10.0, 9.0, 0.0],
            "lifetime": [float("nan"), 20.0, 0.0],
            "CO2 intensity": [0.0, 0.0, 0.26],
        },
        index=["decentral oil boiler", "decentral gas boiler", "oil"],
    )


@pytest.fixture
def snakemake(tmp_path) -> SimpleNamespace:
    """Workflow object with the output of ``build_heating_stock_at``."""
    shares = [(r, "rural", t, s) for r in REGIONS for t, s in SHARES.items()]
    vintages = [
        (t, y, s) for t in [*SHARES, "solar thermal"] for y, s in VINTAGES.items()
    ]
    area = [(r, "rural", 2.0) for r in REGIONS]
    tables = {
        "heating_stock_shares": (
            shares,
            ["region", "heat_system", "technology", "share"],
        ),
        "heating_stock_vintages": (vintages, ["technology", "build_year", "share"]),
        "heating_stock_solar": (area, ["region", "heat_system", "area"]),
        "clustered_gas_network": (
            [("AT331", "DE1", 5.0)],
            ["bus0", "bus1", "p_nom"],
        ),
    }
    paths = {}
    for name, (rows, columns) in tables.items():
        paths[name] = str(tmp_path / f"{name}.csv")
        table = pd.DataFrame(rows, columns=columns)
        table.to_csv(paths[name], index=name == "clustered_gas_network")
    demand = {
        "enable": True,
        "update_heat_nea": {"enable": True},
        "heating_stock": {"enable": True},
    }
    return SimpleNamespace(
        input=SimpleNamespace(**paths),
        params=SimpleNamespace(
            mods={"demand": demand}, planning_horizons=[2025, 2030, 2050]
        ),
        wildcards=SimpleNamespace(horizon="2025"),
    )


@pytest.fixture
def n(snakemake, costs) -> pypsa.Network:
    """Network of the base year with the Austrian stock."""
    n = network()
    apply_heating_stock(n, snakemake, costs)
    return n


def heat_capacity(n: pypsa.Network, region: str) -> pd.Series:
    """Heat capacity per carrier of one region."""
    links = n.links.query("index.str.startswith(@region)")
    pump = links["carrier"].str.contains("heat pump")
    heat = links["p_nom"] * links["efficiency"].where(~pump, 1.0)
    return heat.groupby(links["carrier"].str.removeprefix("rural ")).sum()


class TestBaseYear:
    """The stock in the first planning horizon."""

    def test_capacities_equal_the_peak_with_the_given_shares(self, n):
        """Verifies F-HT-04-REQ-01: the peak includes agriculture heat."""
        both = heat_capacity(n, "AT331").add(heat_capacity(n, "AT333"), fill_value=0)
        expected = {tech: 200 * share for tech, share in SHARES.items()}
        assert both.to_dict() == pytest.approx(expected, rel=1e-4)
        for region in REGIONS:
            assert heat_capacity(n, region).sum() == pytest.approx(100 * PEAK_MARGIN)

    def test_no_option_and_no_old_vintage_is_left(self, n):
        """Verifies F-HT-04-REQ-02."""
        at = "index.str.startswith('AT')"
        links = n.links.query(at)
        assert not links["p_nom_extendable"].any()
        assert set(links["build_year"]) == set(VINTAGES)
        assert not n.generators.query(at)["p_nom_extendable"].any()
        assert n.stores.query(at).empty
        assert not n.links.query(at)["carrier"].str.contains("tanks").any()

    def test_other_countries_are_unchanged(self, n):
        """Technical check: the stock is Austrian only."""
        german = "index.str.startswith('DE1')"
        pd.testing.assert_frame_equal(
            n.links.query(german)[["p_nom", "p_nom_extendable", "efficiency"]],
            network().links.query(german)[["p_nom", "p_nom_extendable", "efficiency"]],
        )

    def test_gas_free_region_gets_biomass_instead_of_gas(self, n):
        """Verifies F-HT-04-REQ-03."""
        assert "gas boiler" not in heat_capacity(n, "AT333")
        assert heat_capacity(n, "AT333")["biomass boiler"] == pytest.approx(
            70, rel=1e-4
        )
        assert heat_capacity(n, "AT331")["gas boiler"] == pytest.approx(60, rel=1e-4)

    def test_oil_boilers_burn_oil(self, n):
        """Technical check: they start from the gas boilers of PyPSA-Eur."""
        oil = n.links.query("carrier == 'rural oil boiler'")
        assert oil["bus0"].eq("EU oil").all()
        assert oil["efficiency"].eq(0.5).all()
        assert oil["efficiency2"].eq(0.26).all()
        assert oil["lifetime"].eq(20.0).all()

    def test_heat_pumps_keep_their_profile(self, n):
        """Technical check: the efficiency depends on the outdoor temperature."""
        name = "AT331 rural air heat pump-2010"
        assert n.links_t.efficiency[name].tolist() == [0.5, 0.25]
        assert n.get_switchable_as_dense("Link", "p_min_pu")[name].eq(-1).all()

    def test_collectors_have_the_installed_area(self, n):
        """Verifies F-HT-04-REQ-01."""
        solar = n.generators.query("index.str.startswith('AT331')")
        assert solar["p_nom"].to_list() == pytest.approx([1.2, 0.8])
        assert n.generators_t.p_max_pu[solar.index].iloc[1].eq(0.5).all()

    def test_retiring_capacity_is_reported(self, n):
        """Verifies F-HT-04-REQ-05."""
        retiring = n.meta["heating_stock"]["retiring_mw"]
        assert retiring["gas boiler"] == pytest.approx(
            {"2030": 60 * 0.6, "2050": 60 * 0.4}, abs=0.1
        )


def test_later_horizons_keep_their_options(snakemake, costs):
    """Verifies F-HT-04-REQ-02: only the base year has no new heating."""
    snakemake.wildcards.horizon = "2030"
    n = network(2030)
    apply_heating_stock(n, snakemake, costs)
    pd.testing.assert_frame_equal(n.links, network(2030).links)


@pytest.mark.parametrize("block", ["heating_stock", "update_heat_nea"])
def test_disabled_stock_leaves_the_network_unchanged(snakemake, costs, block):
    """Verifies F-WF-02-REQ-01."""
    snakemake.params.mods["demand"][block]["enable"] = False
    n = network()
    apply_heating_stock(n, snakemake, costs)
    pd.testing.assert_frame_equal(n.links, network().links)


def test_empty_heat_loads_become_static():
    """Technical check: PyPSA-DE divides the Load profile by its peak."""
    n = network()
    n.loads_t.p_set["AT331 rural heat"] = 0.0
    make_empty_loads_static(n)
    assert "AT331 rural heat" not in n.loads_t.p_set
    assert n.loads.at["AT331 rural heat", "p_set"] == 0
    assert "AT333 rural heat" in n.loads_t.p_set


def test_exchange_needs_a_partner_region():
    """Verifies F-HT-04-REQ-03: gas boilers are moved, never dropped."""
    index = pd.MultiIndex.from_tuples(
        [("AT333", "rural")], names=["region", "heat_system"]
    )
    capacity = pd.DataFrame({"gas boiler": [1.0], "biomass boiler": [1.0]}, index)
    with pytest.raises(ValueError, match="No region can take"):
        move_gas_boilers(capacity, ["AT333"])


@pytest.fixture(scope="module")
def solved(nc) -> pypsa.NetworkCollection:
    """Solved networks of a run with the Austrian heating stock."""
    require_config(nc, "mods", "demand", "heating_stock", enable=False)
    require_config(nc, "mods", "demand", "update_heat_nea", enable=False)
    return nc


class TestSolvedNetworks:
    """The stock in the solved networks of a run."""

    @pytest.fixture
    def base(self, solved) -> pypsa.Network:
        """Solved network of the base year."""
        return solved.networks[min(solved.networks.index)]

    def test_no_new_decentral_heating_in_the_base_year(self, base):
        """Verifies F-HT-04-REQ-02."""
        decentral = (
            "index.str.startswith('AT') & (carrier.str.startswith('rural ') | "
            "carrier.str.startswith('urban decentral '))"
        )
        links = base.links.query(decentral).query("not carrier.str.contains('DAC')")
        assert not links.empty
        assert not links["p_nom_extendable"].any()
        assert not base.generators.query(decentral)["p_nom_extendable"].any()
        assert base.stores.query(decentral).empty

    def test_every_gas_and_oil_vintage_supplies_heat(self, base):
        """Verifies F-HT-04-REQ-02."""
        boilers = base.links.query(
            "index.str.startswith('AT') & p_nom > 0 & "
            "carrier.str.contains('gas boiler|oil boiler') & "
            "not carrier.str.contains('urban central')"
        )
        weights = base.snapshot_weightings.generators
        burnt = base.links_t.p0[boilers.index].mul(weights, axis=0).sum()
        hours = burnt / boilers["p_nom"]
        assert not hours.empty
        idle = hours[hours < 1]
        assert idle.empty, f"idle boilers: {idle.to_dict()}"
