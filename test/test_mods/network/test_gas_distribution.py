# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for mods/network/gas_distribution.py, the Austrian gas distribution grid."""

from types import SimpleNamespace

import pandas as pd
import pypsa
import pytest

from mods.constants import GAS_LOW_PRESSURE
from mods.network.gas_distribution import (
    GAS_DISTRIBUTION_COMPRESSOR,
    GAS_DISTRIBUTION_GRID,
    add_gas_distribution_grid,
    grid_costs,
    grid_vintages,
)
from test.conftest import require_config

STAND_IN = 1000.0
BOILER_COST = 200.0
# AT333 has no gas distribution grid
REGIONS = ["AT111", "AT112", "AT333"]
GRID_REGIONS = ["AT111", "AT112"]


@pytest.fixture
def costs() -> pd.DataFrame:
    """Technology data with the rows the mod reads."""
    return pd.DataFrame(
        {
            "investment": [500.0, 100.0, 0.0],
            "FOM": [3.0, 4.0, 0.0],
            "discount rate": [0.07, 0.07, 0.07],
            "lifetime": [50.0, 25.0, 40.0],
            "capital_cost": [0.0, 12.0, STAND_IN],
            "electricity-input": [float("nan"), 0.02, float("nan")],
        },
        index=[
            GAS_DISTRIBUTION_GRID,
            GAS_DISTRIBUTION_COMPRESSOR,
            "electricity distribution grid",
        ],
    )


@pytest.fixture
def snakemake(tmp_path) -> SimpleNamespace:
    """Workflow object with grid data for two regions and two build years."""
    path = tmp_path / "grid.csv"
    path.write_text(
        "# estimate\nregion,build_year,capacity_mw\n"
        "AT111,1980,60\nAT111,2020,40\nAT112,1980,20\nAT112,2020,80\n"
    )
    return SimpleNamespace(
        input=SimpleNamespace(gas_distribution_grid=str(path)),
        params=SimpleNamespace(
            mods={
                "gas_distribution_grid_AT": {
                    "enable": True,
                    "lifetime": 50,
                    "vintage_years": 5,
                }
            },
            sector={
                "gas_distribution_grid": True,
                "gas_distribution_grid_cost_factor": 1.0,
            },
            planning_horizons=[2025, 2030],
            admin_levels={"AT": 3, "DE": 3},
        ),
        wildcards=SimpleNamespace(horizon="2025"),
    )


def network(year: int) -> pypsa.Network:
    """Small network as upstream hands it over in a horizon."""
    n = pypsa.Network()
    n.set_snapshots([0])
    n.snapshot_weightings.loc[:, :] = 8760.0
    for region in [*REGIONS, "DE1"]:
        gas, heat = f"{region} gas", f"{region} rural heat"
        n.add("Bus", region, carrier="AC", location=region, country=region[:2])
        n.add("Bus", gas, carrier="gas", location=region, country=region[:2])
        n.add("Bus", heat, carrier="rural heat", location=region)
        n.add("Bus", f"{region} biogas", carrier="biogas", location=region)
        boiler = f"{region} rural gas boiler"
        link = {"bus0": gas, "bus1": heat, "carrier": "rural gas boiler"}
        n.add(
            "Link",
            f"{boiler}-{year}",
            **link,
            p_nom_extendable=True,
            capital_cost=BOILER_COST + STAND_IN,
            build_year=year,
            lifetime=20,
        )
        if year == 2025:
            # existing Links of the base year never carry the stand-in
            n.add(
                "Link",
                f"{boiler}-2020",
                **link,
                p_nom=50,
                capital_cost=BOILER_COST,
                build_year=2020,
                lifetime=20,
            )
        for carrier, bus0, bus1 in [
            ("biogas to gas", f"{region} biogas", gas),
            ("Sabatier", region, gas),
            ("CCGT", gas, region),
            ("urban central gas boiler", gas, heat),
        ]:
            n.add(
                "Link",
                f"{region} {carrier}-{year}",
                bus0=bus0,
                bus1=bus1,
                carrier=carrier,
                p_nom_extendable=True,
                build_year=year,
            )
    return n


def capacity(rows: list[tuple[str, int, float]]) -> pd.DataFrame:
    """Grid data from (region, build year, capacity) rows."""
    return pd.DataFrame(rows, columns=["region", "build_year", "capacity_mw"])


def test_grid_data_covers_austria_and_differs_in_age(project_root):
    """Verifies F-GG-09-REQ-01 and F-GG-09-REQ-03."""
    path = project_root / "data/pypsa-at/AGGM_gas_distribution_grid_AT35.csv"
    grid = pd.read_csv(path, comment="#")
    # the 35 NUTS 3 regions without Lungau and Osttirol
    assert grid.region.nunique() == 33
    assert not grid.region.isin(["AT321", "AT333"]).any()
    assert not grid.duplicated(["region", "build_year"]).any()
    assert (grid.capacity_mw > 0).all()
    # Vienna is older than Vorarlberg
    age = (grid.build_year * grid.capacity_mw).groupby(grid.region).sum()
    age /= grid.groupby("region").capacity_mw.sum()
    assert age["AT130"] < age["AT342"]


class TestGridVintages:
    """Tests for grid_vintages. Verify F-GG-09-REQ-03."""

    def test_build_years_join_the_vintage_that_ends_after_them(self):
        """Verifies F-GG-09-REQ-03."""
        rows = [("AT111", 2016, 1), ("AT111", 2020, 2), ("AT111", 2021, 4)]

        result = grid_vintages(capacity(rows), 2025, 50, 5)

        assert dict(zip(result.build_year, result.capacity_mw)) == {2020: 3, 2025: 4}

    @pytest.mark.parametrize(
        "lifetime, bin_years", [(50, 5), (40, 5), (48, 7), (30, 1)]
    )
    def test_no_capacity_retires_in_the_base_year(self, lifetime, bin_years):
        """Verifies F-GG-09-REQ-03: capacity in operation in 2025 is in the model."""
        rows = [("AT111", year, 1.0) for year in range(1950, 2026)]

        result = grid_vintages(capacity(rows), 2025, lifetime, bin_years)

        assert result.capacity_mw.sum() == len(rows)
        assert (result.build_year + lifetime > 2025).all()

    def test_build_year_after_the_base_year_fails(self):
        """Technical check: the capacity would otherwise be in operation too early."""
        with pytest.raises(ValueError, match="after the base year"):
            grid_vintages(capacity([("AT111", 2026, 1)]), 2025, 50, 5)


def test_existing_grid_pays_maintenance_and_replaced_grid_also_the_annuity(costs):
    """Verifies F-GG-09-REQ-02."""
    existing, replaced = grid_costs(costs, lifetime=50, nyears=1)

    assert existing == pytest.approx(15.0)
    # annuity factor of 7 % over 50 years
    assert replaced - existing == pytest.approx(500 * 0.0724598, rel=1e-4)
    # a short test period pays its share of a year
    assert grid_costs(costs, 50, 0.5)[1] == pytest.approx(replaced / 2)


class TestBaseYear:
    """The grid in the base year."""

    @pytest.fixture
    def n(self, snakemake, costs) -> pypsa.Network:
        """Base-year network with the grid."""
        n = network(2025)
        add_gas_distribution_grid(n, snakemake, costs)
        return n

    def test_every_region_with_a_grid_has_a_low_pressure_bus(self, n):
        """Verifies F-GG-09-REQ-01."""
        buses = n.buses.query("carrier == @GAS_LOW_PRESSURE")
        assert sorted(buses.location) == GRID_REGIONS
        assert (buses.country == "AT").all()

    def test_only_decentral_heating_and_biomethane_use_the_bus(self, n):
        """Verifies F-GG-09-REQ-01."""
        buses = n.buses.query("carrier == @GAS_LOW_PRESSURE").index  # noqa: F841
        assert set(n.links.query("bus0 in @buses").carrier) == {"rural gas boiler"}
        assert set(n.links.query("bus1 in @buses").carrier) == {
            "biogas to gas",
            GAS_DISTRIBUTION_GRID,
        }
        # new and existing boilers
        assert len(n.links.query("bus0 in @buses")) == 2 * len(GRID_REGIONS)

    def test_grid_has_the_existing_capacity_only(self, n):
        """Verifies F-GG-09-REQ-01 and F-GG-09-REQ-03."""
        grid = n.links.query("carrier == @GAS_DISTRIBUTION_GRID")
        assert not grid.p_nom_extendable.any()
        assert grid.groupby("location").p_nom.sum().to_dict() == {
            "AT111": 100,
            "AT112": 100,
        }
        assert grid.loc["AT111 gas distribution grid-1980", "p_nom"] == 60
        assert GAS_DISTRIBUTION_COMPRESSOR not in set(n.links.carrier)

    def test_stand_in_is_removed_once_and_only_where_the_grid_is(self, n):
        """Verifies F-GG-09-REQ-02."""
        boilers = n.links.query("carrier == 'rural gas boiler'").capital_cost
        assert boilers["AT111 rural gas boiler-2025"] == BOILER_COST
        assert boilers["AT111 rural gas boiler-2020"] == BOILER_COST
        for region in ["AT333", "DE1"]:
            assert boilers[f"{region} rural gas boiler-2025"] == BOILER_COST + STAND_IN

    def test_regions_without_a_grid_and_other_countries_are_unchanged(self, n):
        """Verifies F-GG-09-REQ-01."""
        others = "bus0.str.startswith('AT333') | bus0.str.startswith('DE1')"
        pd.testing.assert_frame_equal(
            n.links.query(others)[["bus0", "bus1"]],
            network(2025).links.query(others)[["bus0", "bus1"]],
        )


class TestLaterHorizon:
    """The grid after the base year."""

    @pytest.fixture
    def n(self, snakemake, costs) -> pypsa.Network:
        """Network of 2030 with the boilers of 2025 carried over."""
        previous = network(2025)
        add_gas_distribution_grid(previous, snakemake, costs)
        n = network(2030)
        carried = previous.links.query("carrier == 'rural gas boiler'")
        n.add("Link", carried.index, **carried.assign(p_nom_extendable=False))
        snakemake.wildcards.horizon = "2030"
        add_gas_distribution_grid(n, snakemake, costs)
        return n

    def test_one_expandable_grid_and_compressor_link_per_region(self, n):
        """Verifies F-GG-09-REQ-01 and F-GG-09-REQ-03."""
        for carrier in [GAS_DISTRIBUTION_GRID, GAS_DISTRIBUTION_COMPRESSOR]:
            links = n.links.query("carrier == @carrier")
            assert sorted(links.location) == GRID_REGIONS
            assert links.p_nom_extendable.all()
            assert (links.build_year == 2030).all()

    def test_carried_over_boilers_do_not_lose_the_stand_in_twice(self, n):
        """Verifies F-GG-09-REQ-02."""
        boilers = n.links.query(
            "carrier == 'rural gas boiler' & location_of_bus0 in @GRID_REGIONS",
            local_dict={"GRID_REGIONS": GRID_REGIONS},
            resolvers=[{"location_of_bus0": n.links.bus0.map(n.buses.location)}],
        )
        assert len(boilers) == 3 * len(GRID_REGIONS)
        assert (boilers.capital_cost == BOILER_COST).all()

    def test_compressor_draws_electricity_of_its_region(self, n):
        """Verifies F-GG-09-REQ-01."""
        compressor = n.links.loc["AT111 gas distribution compressor-2030"]
        assert compressor.bus0 == "AT111 gas low pressure"
        assert compressor.bus1 == "AT111 gas"
        assert compressor.bus2 == "AT111"
        assert compressor.efficiency2 == -0.02
        assert compressor.capital_cost == 12.0


def test_disabled_grid_leaves_the_network_unchanged(snakemake, costs):
    """Verifies F-WF-02-REQ-01: the switch restores the upstream network."""
    snakemake.params.mods["gas_distribution_grid_AT"]["enable"] = False
    n = network(2025)
    add_gas_distribution_grid(n, snakemake, costs)
    pd.testing.assert_frame_equal(n.links, network(2025).links)
    pd.testing.assert_frame_equal(n.buses, network(2025).buses)


def test_missing_stand_in_fails(snakemake, costs):
    """Technical check: a negative boiler cost would reward gas heating."""
    n = network(2025)
    n.links["capital_cost"] = BOILER_COST
    with pytest.raises(ValueError, match="stand-in"):
        add_gas_distribution_grid(n, snakemake, costs)


@pytest.fixture(scope="module")
def solved(nc) -> pypsa.NetworkCollection:
    """Solved networks of a run with the gas distribution grid."""
    require_config(nc, "mods", "gas_distribution_grid_AT", enable=False)
    return nc


class TestSolvedNetworks:
    """The grid in the solved networks of a run."""

    def test_low_pressure_consumers_draw_only_from_their_bus(self, solved):
        """Verifies F-GG-09-REQ-01."""
        for year, n in solved.networks.items():
            low = n.buses.query("carrier == @GAS_LOW_PRESSURE")
            regions = set(low.location)
            assert regions, f"no gas distribution grid in {year}"
            location = n.links.bus0.map(n.buses.location)
            boilers = n.links[location.isin(regions)].query(
                "carrier in ['rural gas boiler', 'urban decentral gas boiler']"
            )
            assert boilers.bus0.isin(low.index).all()
            large = n.links.query(
                "carrier.str.contains('gas for industry|CCGT|OCGT|urban central gas|SMR')"
            )
            assert not large.bus0.isin(low.index).any()
            synthetic = n.links.query("carrier in ['Sabatier', 'BioSNG', 'BioSNG CC']")
            assert not synthetic.bus1.isin(low.index).any()

    def test_grid_covers_the_peak_of_its_consumers(self, solved):
        """Verifies F-GG-09-REQ-01."""
        for year, n in solved.networks.items():
            grid = n.links.query("carrier == @GAS_DISTRIBUTION_GRID")
            capacity = grid.groupby("bus1").p_nom_opt.sum()
            low = capacity.index  # noqa: F841
            out = n.links.query("bus0 in @low").index
            into = n.links.query("bus1 in @low & carrier != @GAS_DISTRIBUTION_GRID")
            demand = n.links_t.p0[out].T.groupby(n.links.bus0).sum().T
            biomethane = -n.links_t.p1[into.index].T.groupby(n.links.bus1).sum().T
            peak = demand.sub(biomethane, fill_value=0).max()
            short = peak - capacity.reindex(peak.index, fill_value=0)
            assert short.max() <= 1e-3 * peak.max() + 1, f"{year}: {short.max()} MW"

    def test_no_compressor_in_the_base_year(self, solved):
        """Verifies F-GG-09-REQ-01."""
        years = sorted(solved.networks.index, key=int)
        first, *later = [solved.networks[year] for year in years]
        query = "carrier == @GAS_DISTRIBUTION_COMPRESSOR"
        assert first.links.query(query).empty
        for n in later:
            assert not n.links.query(query).empty

    def test_grid_does_not_grow_in_the_base_year_and_retires(self, solved):
        """Verifies F-GG-09-REQ-03."""
        base_year = min(int(year) for year in solved.networks.index)
        for year, n in solved.networks.items():
            grid = n.links.query("carrier == @GAS_DISTRIBUTION_GRID")
            assert (grid.build_year + grid.lifetime > int(year)).all()
            assert grid.p_nom_extendable.any() == (int(year) > base_year)

    def test_new_boilers_do_not_pay_the_stand_in(self, solved):
        """Verifies F-GG-09-REQ-02: only boilers off the low-pressure grid pay it."""
        for year, n in solved.networks.items():
            power = n.links.query(
                "carrier == 'electricity distribution grid' & build_year == @year",
                local_dict={"year": int(year)},
            )
            new = n.links.query(
                "carrier == 'rural gas boiler' & build_year == @year"
                " & bus0.str.startswith('AT')",
                local_dict={"year": int(year)},
            )
            if new.empty or power.empty:
                continue
            low = new.bus0.map(n.buses.carrier) == GAS_LOW_PRESSURE
            if low.all():
                continue
            # the reverse Links of the electricity grid cost nothing
            stand_in = power.capital_cost.max()
            surcharge = new.capital_cost[~low].median() - new.capital_cost[low].median()
            assert surcharge == pytest.approx(stand_in, rel=1e-3)
