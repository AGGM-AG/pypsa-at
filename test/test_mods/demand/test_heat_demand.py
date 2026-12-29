# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Integration test for recalibrated heat demand loads."""

import logging
from collections.abc import Callable

import pandas as pd
import pytest
from pypsa import NetworkCollection

from test.conftest import require_config
from test.references import heat as references

logger = logging.getLogger(__name__)
BASE_YEAR = 2025


def test_heat_loads_match_recalibrated_input(nc, run_resource):
    """The Austrian heat Loads equal the recalibrated heat demand (F-HT-02-REQ-06)."""
    apply_at_demand = require_config(nc, "demand", "heat", "apply_at_demand")
    if not apply_at_demand:
        pytest.skip("No at heat demand applied.")
    for year, network in nc.networks.items():
        demand = run_resource(network, "heat_demand_nea_at.csv")
        expected = (
            demand[demand["year"].eq(int(year))]
            .groupby(["region", "carrier"])["value"]
            .sum()
        )

        regions = network.loads.bus.map(network.buses.location).fillna(
            network.loads.bus
        )
        weights = network.snapshot_weightings["generators"]
        actual = network.loads.p_set * weights.sum()
        dynamic = network.loads_t.p_set.mul(weights, axis=0).sum()
        actual.loc[dynamic.index] = dynamic
        actual = actual.groupby([regions, network.loads.carrier]).sum()
        actual = actual.reindex(expected.index).fillna(0)

        pd.testing.assert_series_equal(
            actual,
            expected,
            check_names=False,
            check_exact=False,
            rtol=1e-6,
            atol=1e-6,
        )


def _at_heat_loads(
    nc: NetworkCollection, run_resource: Callable[..., pd.DataFrame]
) -> pd.Series:
    """Annual Austrian heat Load per horizon and region, summed over heat carriers."""
    loads = {}
    for year, network in nc.networks.items():
        carriers = run_resource(network, "heat_demand_nea_at.csv")["carrier"].unique()
        heat = network.loads.index[network.loads.carrier.isin(carriers)]
        regions = network.loads.bus.map(network.buses.location).fillna(
            network.loads.bus
        )[heat]
        heat = heat[regions.str.startswith("AT")]
        weights = network.snapshot_weightings["generators"]
        annual = network.loads.p_set[heat] * weights.sum()
        dynamic = heat.intersection(network.loads_t.p_set.columns)
        annual.loc[dynamic] = network.loads_t.p_set[dynamic].mul(weights, axis=0).sum()
        loads[int(year)] = annual.groupby(regions[heat]).sum()
    return pd.concat(loads, names=["year", "region"])


def test_heat_loads_follow_heat_map_ratio(
    nc: NetworkCollection, run_resource: Callable[..., pd.DataFrame]
) -> None:
    """F-HT-01-REQ-02 AC1: Load(h) = Load(2025) x Heat Map ratio(h / 2025) per region."""
    require_config(nc, "demand", "heat", apply_at_demand=False)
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
    require_config(nc, "demand", "heat", apply_at_demand=False)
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


def _heat_network():
    """Two-snapshot network with a dynamic, an all-zero and a static heat load."""
    import pypsa

    n = pypsa.Network()
    n.set_snapshots(pd.date_range("2030-01-01", periods=2, freq="h"))
    n.snapshot_weightings.loc[:, :] = 2.0
    for carrier in ("urban central heat", "urban decentral heat", "rural heat"):
        bus = f"AT211 {carrier}"
        n.add("Bus", bus, location="AT211", carrier=carrier)
        n.add("Load", bus, bus=bus, carrier=carrier)
    n.loads_t.p_set = pd.DataFrame(
        {
            "AT211 urban central heat": [1.0, 3.0],
            "AT211 urban decentral heat": [0.0, 0.0],
        },
        index=n.snapshots,
    )
    return n


def test_apply_heat_demand_scales_profiles_and_fills_zero_profiles(tmp_path):
    """Targets are met for scaled, all-zero (upstream) and static loads."""
    from types import SimpleNamespace

    from mods.demand.heat_demand import apply_heat_demand

    targets = pd.DataFrame(
        {
            "year": 2030,
            "region": "AT211",
            "carrier": ["urban central heat", "urban decentral heat", "rural heat"],
            "value": [80.0, 40.0, 20.0],
        }
    )
    path = tmp_path / "heat_demand_nea_at.csv"
    targets.to_csv(path, index=False)
    snakemake = SimpleNamespace(
        params=SimpleNamespace(apply_at_heat_demand=True),
        wildcards=SimpleNamespace(horizon="2030"),
        input=SimpleNamespace(heat_demand_nea_at=path),
    )

    n = _heat_network()
    apply_heat_demand(n, snakemake)

    weights = n.snapshot_weightings.generators
    actual = n.loads.p_set * weights.sum()
    dynamic = n.loads_t.p_set.mul(weights, axis=0).sum()
    actual.loc[dynamic.index] = dynamic
    expected = targets.set_index("carrier")["value"].rename(lambda c: f"AT211 {c}")

    pd.testing.assert_series_equal(
        actual.loc[expected.index],
        expected,
        check_names=False,
        check_index_type=False,
    )
    # the shape of the scaled profile is kept, the all-zero profile is dropped
    assert n.loads_t.p_set["AT211 urban central heat"].tolist() == [10.0, 30.0]
    assert "AT211 urban decentral heat" not in n.loads_t.p_set.columns
