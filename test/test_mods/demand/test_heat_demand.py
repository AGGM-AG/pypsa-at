# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Integration test for recalibrated heat demand loads."""

import logging
from collections.abc import Callable
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pypsa
import pytest
from pypsa import NetworkCollection

from mods.constants import AGRICULTURE_HEAT, DISTRICT_HEAT, INDUSTRY_HEAT
from mods.demand.heat_demand import (
    HOURS_PER_YEAR,
    apply_heat_demand,
    boiler_efficiencies,
    degree_day_ratio,
)
from test.conftest import require_config
from test.references import heat as references

logger = logging.getLogger(__name__)
BASE_YEAR = 2025


def _heat_config(nc: NetworkCollection) -> dict:
    """The heat block of ``mods.demand``; skips when the feature is off."""
    require_config(nc, "mods", "demand", enable=False)
    return require_config(nc, "mods", "demand", "update_heat_nea", enable=False)


def _annual_heat(network: pypsa.Network, loss: float) -> pd.Series:
    """Annual energy per Load; district-heat Loads net of the network losses."""
    weights = network.snapshot_weightings["generators"]
    annual = network.loads.p_set * weights.sum()
    dynamic = network.loads_t.p_set.mul(weights, axis=0).sum()
    annual.loc[dynamic.index] = dynamic
    central = network.loads.bus.map(network.buses.carrier).eq(DISTRICT_HEAT)
    annual[central] *= 1 - loss
    return annual


def _years(network: pypsa.Network) -> float:
    """Length of the modelled period; the CI configuration covers one week."""
    return network.snapshot_weightings["generators"].sum() / HOURS_PER_YEAR


def _regions(network: pypsa.Network) -> pd.Series:
    return network.loads.bus.map(network.buses.location).fillna(network.loads.bus)


def _at_heat_loads(
    nc: NetworkCollection, run_resource: Callable[..., pd.DataFrame]
) -> pd.Series:
    """Annual Austrian building heat per horizon and region, net of network losses."""
    loads = {}
    for year, network in nc.networks.items():
        demand = run_resource(network, "heat_demand_nea_at.csv")
        # the Heat Map path covers buildings only
        carriers = set(demand["carrier"]) - {AGRICULTURE_HEAT}
        regions = _regions(network)
        heat = regions.str.startswith("AT") & network.loads.carrier.isin(carriers)
        annual = _annual_heat(network, network.meta["heat"]["district_heating_loss"])
        annual /= _years(network)
        loads[int(year)] = annual[heat].groupby(regions[heat]).sum()
    return pd.concat(loads, names=["year", "region"])


def test_heat_loads_match_recalibrated_input(nc, run_resource):
    """F-HT-02-REQ-06 AC1, -REQ-08 AC1, -REQ-09 AC1/AC3: Loads in every horizon."""
    loss = _heat_config(nc)["district_heating_loss"]
    for year, network in nc.networks.items():
        demand = run_resource(network, "heat_demand_nea_at.csv")
        expected = (
            demand.query(f"year == {year}")
            .groupby(["region", "carrier"])["value"]
            .sum()
        )
        actual = _annual_heat(network, loss) / _years(network)
        actual = actual.groupby([_regions(network), network.loads.carrier]).sum()
        actual = actual.reindex(expected.index).fillna(0)

        pd.testing.assert_series_equal(
            actual,
            expected,
            check_names=False,
            check_exact=False,
            rtol=1e-6,
            atol=1e-6,
        )


def test_heat_profiles_are_complete(nc, run_resource):
    """F-HT-02-REQ-04 AC4/AC6: no NaN, no flat Load, every new boiler can run."""
    _heat_config(nc)
    for year, network in nc.networks.items():
        carriers = run_resource(network, "heat_demand_nea_at.csv")["carrier"].unique()
        loads = network.loads.index[
            _regions(network).str.startswith("AT")
            & network.loads.carrier.isin(carriers)
        ]
        p_set = network.loads_t.p_set.reindex(columns=loads).fillna(0.0)
        assert network.loads.p_set[loads].eq(0).all(), f"{year}: static heat Load"
        supplied = p_set.columns[p_set.sum() > 0]
        flat = supplied[p_set[supplied].std() / p_set[supplied].mean() < 1e-3]
        assert flat.empty, f"{year}: flat heat Loads {list(flat)}"

        limits = network.links_t.p_max_pu
        assert not limits.isna().any().any(), f"{year}: NaN in p_max_pu"
        boilers = network.links.index[
            network.links.carrier.str.contains("boiler")
            & network.links.bus1.isin(supplied)
        ].intersection(limits.columns)
        idle = boilers[limits[boilers].max() == 0]
        assert idle.empty, f"{year}: boilers that can never run {list(idle)}"


def test_district_heat_follows_the_share_table(nc, run_resource):
    """
    F-HT-03-REQ-01 AC2/AC3, -REQ-02 AC1/AC3 on the solved networks.

    The buses, the Loads and the recorded shares agree, and no share falls.
    """
    config = _heat_config(nc)
    path = config["district_heat_share"][config["scenario"]]
    shares = {}
    for year, network in sorted(nc.networks.items(), key=lambda item: int(item[0])):
        potential = run_resource(network, "district_heat_potential_at.csv")
        expected = potential.query("has_network and potential_share > 0")["region"]
        buses = network.buses.query("carrier == @DISTRICT_HEAT").location
        assert set(buses[buses.str.startswith("AT")]) == set(expected), year

        carriers = [DISTRICT_HEAT, "urban decentral heat", "rural heat"]
        regions = _regions(network)
        heat = regions.str.startswith("AT") & network.loads.carrier.isin(carriers)
        annual = _annual_heat(network, network.meta["heat"]["district_heating_loss"])
        annual = annual[heat].groupby([regions[heat], network.loads.carrier[heat]])
        annual = annual.sum().unstack(fill_value=0.0)
        share = annual[DISTRICT_HEAT] / annual.sum(axis=1)
        recorded = network.meta["heat"]["district_heat"]["regional_share"]
        assert share.to_dict() == pytest.approx(recorded), year
        if int(year) in path:
            national = annual[DISTRICT_HEAT].sum() / annual.sum(axis=None)
            assert national == pytest.approx(path[int(year)]), year
        shares[int(year)] = share
    assert (pd.DataFrame(shares).diff(axis=1).iloc[:, 1:] >= -1e-9).all(axis=None)


def test_existing_boilers_are_split_like_the_decentral_loads(nc, run_resource):
    """
    F-HT-03-REQ-01 AC3: boilers and heat Loads have the same urban share.

    Read from the stock table, because the network drops assets below the
    capacity threshold. Upstream assigns heat pumps by their source instead: air
    to urban and ground to rural areas. No existing boiler is on a bus without a
    Load.
    """
    config = _heat_config(nc)
    year = min(nc.networks.index, key=int)
    network = nc.networks[year]
    stock = run_resource(
        network,
        f"existing_heating_distribution_{year}.csv",
        header=[0, 1],
        index_col=0,
    )
    stock = stock.loc[
        stock.index.str.startswith("AT"),
        stock.columns.get_level_values(1).str.endswith("boiler"),
    ]
    stock = stock.T.groupby(level=0).sum().T
    urban = stock.filter(like="urban decentral").sum(axis=1)
    stock_share = urban / (urban + stock.filter(like="rural").sum(axis=1))

    heat = run_resource(network, "heat_demand_nea_at.csv").query(f"year == {year}")
    heat = heat.pivot(index="region", columns="carrier", values="value")
    urban = heat.filter(like="urban decentral").sum(axis=1)
    load_share = urban / (urban + heat.filter(like="rural").sum(axis=1))
    assert stock_share.to_dict() == pytest.approx(load_share.to_dict(), abs=1e-6)

    boilers = network.links[
        network.links.bus1.str.match(r"AT.* (rural|urban decentral) heat$")
        & network.links.carrier.str.contains("boiler")
        & (network.links.build_year < config["base_year"])
    ]
    assert len(boilers)
    # the rural bus also supplies agriculture, in Vienna nothing else
    p_set = network.get_switchable_as_dense("Load", "p_set")
    demand = p_set.sum().groupby(network.loads["bus"]).sum()
    demand = demand.reindex(boilers.bus1.unique(), fill_value=0.0)
    assert (demand > 0).all(), demand[demand <= 0].index.to_list()


def test_district_heat_next_to_fgw(nc, run_resource, record_property):
    """
    F-HT-03-REQ-01 AC4: share of useful heat next to the share of dwellings.

    The distance to FGW is reported and never fails; only the model share has to
    be a share.
    """
    _heat_config(nc)
    report = {"FGW 2024, share of dwellings": references.FGW_2024_DWELLINGS_SHARE}
    for year, network in nc.networks.items():
        heat = run_resource(network, "heat_demand_nea_at.csv")
        heat = heat.query(f"year == {year} and carrier != @AGRICULTURE_HEAT")
        central = heat.query("carrier == @DISTRICT_HEAT")["value"].sum()
        report[f"model {year}, share of useful heat"] = round(
            central / heat["value"].sum(), 3
        )
        assert 0 < report[f"model {year}, share of useful heat"] < 1
    record_property("district_heat_vs_fgw", report)
    logger.info(f"Austrian district heat: {report}")


def test_heat_inputs_are_recorded(nc):
    """F-HT-02-REQ-01 AC2, -REQ-08 AC2: ``n.meta`` names the inputs."""
    config = _heat_config(nc)
    data = require_config(nc, "data")
    for _, network in nc.networks.items():
        meta = network.meta["heat"]
        assert meta["nea"] == {
            "version": data["nea-at"]["version"],
            "year": config["base_year"],
        }
        assert meta["heat_map"]["scenario"] == config["scenario"]
        assert meta["district_heating_loss"] == config["district_heating_loss"]
        assert set(meta["boiler_efficiencies"]) == {"households", "services"}


def test_useful_heat_uses_the_efficiency_of_the_existing_boilers(nc):
    """F-HT-02-REQ-06 AC2: the same efficiency as the existing-stock Links."""
    config = _heat_config(nc)
    network = nc.networks[min(nc.networks.index, key=int)]
    efficiencies = network.meta["heat"]["boiler_efficiencies"]["households"]
    links = network.links[
        network.links.bus1.str.match(r"AT.* (rural|urban decentral) heat$")
        & (network.links.build_year < config["base_year"])
    ]
    for boiler, efficiency in efficiencies.items():
        stock = links[links.carrier.str.endswith(f"{boiler} boiler")]
        assert stock.efficiency.to_numpy() == pytest.approx(efficiency), boiler


def test_base_year_heat_next_to_the_heat_map(
    nc: NetworkCollection,
    run_resource: Callable[..., pd.DataFrame],
    record_property: Callable[[str, object], None],
) -> None:
    """F-HT-02-REQ-06 AC3: reported, never failing."""
    config = _heat_config(nc)
    loads = _at_heat_loads(nc, run_resource).groupby("year").sum() / 1e6
    if BASE_YEAR not in loads.index:
        pytest.skip(f"the run has no {BASE_YEAR} horizon")
    assert loads[BASE_YEAR] > 0
    report = {
        f"model {BASE_YEAR} TWh, weather year of the run": round(loads[BASE_YEAR], 1),
        "Heat Map 2021 TWh": references.HEAT_MAP_2021_USEFUL_HEAT_TWH,
        "degree days": config["degree_days"],
    }
    record_property("heat_2025_vs_heat_map_2021", report)
    logger.info(f"Austrian useful heat of households and services: {report}")


def test_heat_loads_follow_heat_map_ratio(
    nc: NetworkCollection, run_resource: Callable[..., pd.DataFrame]
) -> None:
    """F-HT-01-REQ-02 AC1: Load(h) = Load(2025) x Heat Map ratio(h / 2025) per region."""
    _heat_config(nc)
    loads = _at_heat_loads(nc, run_resource)
    years = loads.index.unique("year")
    if BASE_YEAR not in years or len(years) < 2:
        pytest.skip(f"the run needs {BASE_YEAR} and a later horizon")
    network = next(n for y, n in nc.networks.items() if int(y) == BASE_YEAR)
    raster = run_resource(network, "heat_demand_at.csv").set_index(["year", "region"])[
        "value"
    ]
    for year in years.drop(BASE_YEAR):
        expected = (
            loads.loc[BASE_YEAR] * raster.loc[year] / raster.loc[BASE_YEAR]
        ).loc[loads.loc[year].index]
        pd.testing.assert_series_equal(
            loads.loc[year], expected, check_names=False, rtol=1e-6
        )


def test_heat_path_against_uba_rep0995(
    nc: NetworkCollection,
    run_resource: Callable[..., pd.DataFrame],
    record_property: Callable[[str, object], None],
) -> None:
    """
    F-HT-01-REQ-01 AC3: the Austrian heat path next to UBA REP-0995, never failing.

    Reports the model's Austrian heat Load per horizon relative to 2025 next to
    the UBA building final energy (WEM, WAM) relative to 2023. The energy bases
    differ, see ``test/references/heat.py``.
    """
    _heat_config(nc)
    loads = _at_heat_loads(nc, run_resource).groupby("year").sum()
    if BASE_YEAR not in loads.index:
        pytest.skip(f"the run has no {BASE_YEAR} horizon")
    report = pd.DataFrame(
        {
            "model TWh": loads / 1e6,
            "model ratio to 2025": loads / loads.loc[BASE_YEAR],
            **{
                f"UBA {scenario} ratio to 2023": pd.Series(
                    references.uba_ratios(scenario)
                ).reindex(loads.index)
                for scenario in references.UBA_REP0995_BUILDINGS_PJ
            },
        }
    )
    assert report["model TWh"].gt(0).all()
    record_property("heat_path_vs_uba_rep0995", report.to_dict())
    logger.info(
        "Austrian heat path (space heat + hot water, Heat Map) vs. UBA REP-0995 "
        f"building final energy (all end uses); plausibility only:\n{report.round(3).to_string()}"
    )


# --------------------------------------------------------------------------
# Synthetic networks
# --------------------------------------------------------------------------

LOSS = 0.2
SYSTEMS = ("urban central heat", "urban decentral heat", "rural heat")
WEIGHTINGS = {
    "365H": [365.0] * 24,
    "3H": [3.0] * 2920,
    "segmented": [1.0, 5.0, 10.0, 8744.0],
    "1H": [1.0] * 8760,
}


def _heat_network(
    weightings: list[float], shares: dict[str, float], scale: float = 1.0
) -> pypsa.Network:
    """
    One region as upstream builds it: all heat Loads share one shape.

    ``shares`` gives the upstream share per heat system (0: all-zero Load) and
    ``scale`` any upstream factor on the annual demand.
    """
    n = pypsa.Network()
    n.set_snapshots(pd.date_range("2030-01-01", periods=len(weightings), freq="h"))
    n.snapshot_weightings.loc[:, :] = np.repeat([weightings], 3, axis=0).T
    shape = pd.Series(2 + np.sin(np.arange(len(weightings))), index=n.snapshots)
    n.add("Bus", "AT211 gas", location="AT211", carrier="gas")
    for system in SYSTEMS:
        bus = f"AT211 {system}"
        n.add("Bus", bus, location="AT211", carrier=system)
        n.add(
            "Load", bus, bus=bus, carrier=system, p_set=shape * shares[system] * scale
        )
        if system != DISTRICT_HEAT:
            # as PyPSA-DE leaves it after fix_new_boiler_profiles
            n.add(
                "Link",
                f"{bus} gas boiler-2030",
                bus0="AT211 gas",
                bus1=bus,
                carrier=f"{system.removesuffix(' heat')} gas boiler",
                p_nom_extendable=True,
                p_min_pu=shape * 0.0,
                p_max_pu=shape * 0.0,
            )
    n.add(
        "Load",
        "AT211 farm",
        bus="AT211 rural heat",
        carrier=AGRICULTURE_HEAT,
        p_set=9.0,
    )
    n.add(
        "Load",
        "AT211 industry",
        bus=f"AT211 {DISTRICT_HEAT}",
        carrier=INDUSTRY_HEAT,
        p_set=4.0,
    )
    return n


TARGETS = {
    "urban central heat": 80.0,
    "urban decentral heat": 40.0,
    "rural heat": 20.0,
    AGRICULTURE_HEAT: 10.0,
}


def _apply(
    n: pypsa.Network, tmp_path, enable: bool = True, targets=TARGETS, group: bool = True
) -> None:
    table = pd.DataFrame(
        {"year": 2030, "region": "AT211", "carrier": targets, "value": targets}
    )
    table["carrier"] = table.index
    path = tmp_path / "heat_demand_nea_at.csv"
    table.to_csv(path, index=False)
    names = [
        f"{b} {s} space efficiency"
        for b in ("gas", "oil", "biomass")
        for s in ("residential", "services")
    ]
    index = pd.MultiIndex.from_tuples([("AT", 2023)], names=["country", "year"])
    efficiencies = tmp_path / "heating_efficiencies.csv"
    pd.DataFrame(0.8, index=index, columns=names).to_csv(efficiencies)
    settings = {
        "enable": enable,
        "scenario": "Transition",
        "base_year": 2025,
        "district_heating_loss": LOSS,
        "degree_days": {2013: 110.0, 2025: 100.0},
        "agriculture_scenario": "WAM",
        "district_heat_share": {"Transition": {2030: 0.3, 2050: 0.4}},
    }
    shares = tmp_path / "district_heat_share_at.csv"
    pd.DataFrame(
        {"region": "AT211", "year": [2030, 2040], "district": [0.3, 0.35], "urban": 0.5}
    ).to_csv(shares, index=False)
    apply_heat_demand(
        n,
        SimpleNamespace(
            params=SimpleNamespace(
                mods={"demand": {"enable": group, "update_heat_nea": settings}},
                sector={"cluster_heat_buses": True},
                energy_totals_year=2023,
                nea_at_version="2025-v1",
                heat_map_version="unknown",
                district_heat_version="unknown",
            ),
            wildcards=SimpleNamespace(horizon="2030"),
            input=SimpleNamespace(
                heat_demand_nea_at=path,
                heating_efficiencies=efficiencies,
                district_heat_share_at=shares,
            ),
        ),
    )


def _energy(n: pypsa.Network) -> pd.Series:
    """Annual energy per Load carrier, district heat with its losses."""
    return _annual_heat(n, loss=0.0).groupby(n.loads.carrier).sum()


EXPECTED = TARGETS | {DISTRICT_HEAT: TARGETS[DISTRICT_HEAT] / (1 - LOSS)}
KAERNTEN = {"urban central heat": 1.0, "urban decentral heat": 0.0, "rural heat": 2.0}


@pytest.mark.parametrize("weightings", WEIGHTINGS.values(), ids=WEIGHTINGS)
def test_targets_are_met_at_every_resolution(tmp_path, weightings):
    """F-HT-02-REQ-04 AC3, F-HT-02-REQ-08 AC1."""
    n = _heat_network(weightings, KAERNTEN)
    industry = _energy(n)[INDUSTRY_HEAT]
    _apply(n, tmp_path)
    energy = _energy(n)
    assert energy[list(EXPECTED)].to_dict() == pytest.approx(EXPECTED)
    assert energy[INDUSTRY_HEAT] * (1 - LOSS) == pytest.approx(industry)


@pytest.mark.parametrize(
    "missing",
    ["urban central heat", "urban decentral heat", "rural heat"],
)
def test_load_without_upstream_demand_gets_the_regional_profile(tmp_path, missing):
    """
    F-HT-02-REQ-04 AC4/AC6: the profile equals the one upstream would give.

    The first case is a district-heat Load without upstream district heat, the
    second one is Kärnten today.
    """
    shares = dict.fromkeys(SYSTEMS, 1.0)
    complete = _heat_network(WEIGHTINGS["365H"], shares)
    n = _heat_network(WEIGHTINGS["365H"], shares | {missing: 0.0})
    _apply(complete, tmp_path)
    _apply(n, tmp_path)
    pd.testing.assert_frame_equal(
        n.loads_t.p_set[complete.loads_t.p_set.columns], complete.loads_t.p_set
    )
    assert n.loads_t.p_set[f"AT211 {missing}"].std() > 0


def test_agriculture_heat_follows_the_rural_heat_load(tmp_path):
    """F-HT-02-REQ-09: rural profile instead of a flat Load."""
    n = _heat_network(WEIGHTINGS["365H"], dict.fromkeys(SYSTEMS, 1.0))
    _apply(n, tmp_path)
    p_set = n.loads_t.p_set
    ratio = p_set["AT211 farm"] / p_set["AT211 rural heat"]
    assert ratio.to_numpy() == pytest.approx(10.0 / 20.0)


def test_new_boilers_follow_the_final_loads(tmp_path):
    """F-HT-02-REQ-04 AC4: new boilers can run where only AT sets a Load."""
    n = _heat_network(WEIGHTINGS["365H"], KAERNTEN)
    _apply(n, tmp_path, targets=TARGETS | {"rural heat": 0.0})
    for attr in ("p_min_pu", "p_max_pu"):
        limits = n.links_t[attr]
        assert not limits.isna().any().any()
        load = n.loads_t.p_set["AT211 urban decentral heat"]
        pd.testing.assert_series_equal(
            limits["AT211 urban decentral heat gas boiler-2030"],
            load / load.max(),
            check_names=False,
        )
        assert limits["AT211 rural heat gas boiler-2030"].eq(0).all()


@pytest.mark.parametrize("scale", [0.71, 1.15, 3.0])
def test_upstream_factors_do_not_change_austrian_heat(tmp_path, scale):
    """
    F-HT-02-REQ-01 AC3: neutralised upstream settings stay neutralised.

    ``reduce_space_heat_exogenously_factor``, ``district_heating_loss`` and
    ``district_heating.progress`` only scale or shift the upstream Loads.
    """
    reference = _heat_network(WEIGHTINGS["365H"], dict.fromkeys(SYSTEMS, 1.0))
    shares = {"urban central heat": 2.0, "urban decentral heat": 0.5, "rural heat": 1.0}
    changed = _heat_network(WEIGHTINGS["365H"], shares, scale)
    _apply(reference, tmp_path)
    _apply(changed, tmp_path)
    pd.testing.assert_frame_equal(changed.loads_t.p_set, reference.loads_t.p_set)


def test_part_of_a_year_gets_its_share(tmp_path):
    n = _heat_network([24.0] * 73, dict.fromkeys(SYSTEMS, 1.0))
    _apply(n, tmp_path)
    assert _energy(n)["rural heat"] == pytest.approx(20.0 / 5)


@pytest.mark.parametrize(
    ("group", "enable"), [(True, False), (False, True)], ids=["update", "group"]
)
def test_disabled_block_keeps_the_upstream_loads(tmp_path, group, enable):
    """F-HT-02-REQ-04 AC5, F-WF-02-REQ-01 AC5: either toggle switches it off."""
    n = _heat_network(WEIGHTINGS["365H"], KAERNTEN)
    before = n.copy()
    _apply(n, tmp_path, enable=enable, group=group)
    pd.testing.assert_frame_equal(n.loads_t.p_set, before.loads_t.p_set)
    pd.testing.assert_series_equal(n.loads.p_set, before.loads.p_set)
    assert n.meta["heat"] == {"enable": False}


def test_missing_load_fails(tmp_path):
    n = _heat_network(WEIGHTINGS["365H"], KAERNTEN)
    n.remove("Load", "AT211 farm")
    with pytest.raises(ValueError, match="missing from network"):
        _apply(n, tmp_path)


def test_region_without_any_profile_fails(tmp_path):
    n = _heat_network(WEIGHTINGS["365H"], dict.fromkeys(SYSTEMS, 0.0))
    with pytest.raises(ValueError, match="No heat profile"):
        _apply(n, tmp_path)


def test_meta_records_the_heat_inputs(tmp_path):
    """F-HT-02-REQ-01 AC2; the record survives the export to netCDF."""
    n = _heat_network(WEIGHTINGS["365H"], KAERNTEN)
    _apply(n, tmp_path)
    n.export_to_netcdf(tmp_path / "n.nc")
    meta = pypsa.Network(tmp_path / "n.nc").meta["heat"]
    assert meta["nea"] == {"version": "2025-v1", "year": 2025}
    assert meta["heat_map"] == {"version": "unknown", "scenario": "Transition"}
    assert meta["district_heating_loss"] == LOSS
    assert meta["degree_days"] == {"2013": 110.0, "2025": 100.0}
    assert meta["boiler_efficiencies"]["services"]["gas"] == 0.8
    assert meta["district_heat"] == {
        "version": "unknown",
        "national_share": {"2030": 0.3, "2050": 0.4},
        "regional_share": {"AT211": 0.3},
    }


def test_load_without_demand_is_static(tmp_path):
    """
    The PyPSA-DE profile constraint divides by the peak of every hourly Load.

    Technical check for F-HT-03-REQ-01 AC2, which allows such regions. A region whose urban fraction equals its district-heat share has no urban
    decentral heat, but may have boilers from an earlier horizon.
    """
    n = _heat_network(WEIGHTINGS["365H"], dict.fromkeys(SYSTEMS, 0.3))
    _apply(n, tmp_path, targets={**TARGETS, "urban decentral heat": 0.0})
    load = "AT211 urban decentral heat"
    assert load not in n.loads_t.p_set
    assert n.loads.p_set[load] == 0
    limits = n.links_t.p_max_pu[f"{load} gas boiler-2030"]
    assert limits.eq(0).all()


def test_degree_day_ratio():
    degree_days = {"2013": 110.0, 2025: 100.0}
    assert degree_day_ratio(degree_days, 2025, [2013]) == pytest.approx(1.1)
    assert degree_day_ratio(degree_days, 2025, [2025]) == 1.0
    with pytest.raises(ValueError, match="2019"):
        degree_day_ratio(degree_days, 2025, [2019])


@pytest.mark.parametrize(("clustered", "services"), [(True, 0.7), (False, 0.6)])
def test_services_take_the_efficiency_of_their_boilers(clustered, services):
    efficiencies = pd.Series(
        {
            f"{b} {s} space efficiency": value
            for b in ("gas", "oil", "biomass")
            for s, value in (("residential", 0.7), ("services", 0.6))
        }
    )
    result = boiler_efficiencies(efficiencies, clustered)
    assert result["households"]["oil"] == 0.7
    assert result["services"]["oil"] == services
