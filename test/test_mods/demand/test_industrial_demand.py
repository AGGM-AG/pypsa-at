# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for industrial demand profiles."""

from types import SimpleNamespace

import pandas as pd
import pypsa
import pytest

from mods.demand.industrial_demand import apply_industrial_demand_profiles
from test.conftest import require_config

SNAPSHOTS = pd.date_range("2030-01-01", periods=4, freq="3h")
SHAPE = [0.1, 0.2, 0.3, 0.4]


def _network(dynamic: bool) -> pypsa.Network:
    n = pypsa.Network()
    n.set_snapshots(SNAPSHOTS)
    n.snapshot_weightings.loc[:, :] = 3.0
    n.add("Bus", "AT0")
    # 10 MW mean power, flat static or as a time series
    p_set = pd.Series([5.0, 15.0, 5.0, 15.0], index=SNAPSHOTS) if dynamic else 10.0
    n.add(
        "Load",
        "AT0 industry electricity",
        bus="AT0",
        carrier="industry electricity",
        p_set=p_set,
    )
    return n


def _snakemake(tmp_path, year_share: float = 1.0) -> SimpleNamespace:
    profiles = pd.DataFrame(
        {
            "year": 2030,
            "region": "AT0",
            "carrier": "industry electricity",
            "snapshot": SNAPSHOTS,
            "value": [v * year_share for v in SHAPE],
        }
    )
    path = tmp_path / "industrial_demand_profiles.csv"
    profiles.to_csv(path, index=False)
    return SimpleNamespace(
        params=SimpleNamespace(mods={"industrial_demand_profiles": {"enable": True}}),
        input=SimpleNamespace(industrial_demand_profiles=str(path)),
        wildcards=SimpleNamespace(horizon="2030"),
    )


@pytest.mark.parametrize("year_share", [1.0, 7 / 365], ids=["full-year", "one-week"])
@pytest.mark.parametrize("dynamic", [False, True], ids=["static", "time-varying"])
def test_profile_keeps_annual_energy(tmp_path, dynamic, year_share):
    """The profile resource sums to the modelled share of the year."""
    n = _network(dynamic)
    apply_industrial_demand_profiles(n, _snakemake(tmp_path, year_share))

    name = "AT0 industry electricity"
    weights = n.snapshot_weightings.generators
    energy = (n.loads_t.p_set[name] * weights).sum()
    assert energy == pytest.approx(10.0 * weights.sum())
    assert n.loads_t.p_set[name].div(n.loads_t.p_set[name].sum()).tolist() == (
        pytest.approx(SHAPE)
    )
    assert n.loads.at[name, "p_set"] == 0


def test_industrial_loads_match_profiles(nc, run_resource):
    """
    Compare normalized solved industry Loads with the stored resource.

    Verifies F-IN-02-REQ-01.
    """
    config = require_config(nc, "mods", "industrial_demand_profiles", enable=False)
    load_carriers = set(config["carrier_mapping"].values())

    for year, network in nc.networks.items():
        profiles = run_resource(network, "industrial_demand_profiles.csv")
        profiles = profiles[profiles["year"].astype(str) == str(year)]
        expected = profiles.pivot(index="snapshot", columns="region", values="value")
        expected.index = pd.to_datetime(expected.index)
        expected = expected.div(expected.sum(), axis=1)

        loads = network.loads[network.loads.carrier.isin(load_carriers)]
        idx = loads[
            loads.index.map(lambda x: x.split(" ")[0]).isin(expected.columns)
        ].index
        actual = network.loads_t.p_set[idx]
        actual = actual.div(actual.sum(), axis=1)
        actual.columns = expected.columns

        pd.testing.assert_frame_equal(
            actual,
            expected,
            check_exact=False,
            atol=1e-9,
            check_names=False,
            check_index_type=False,  # pandas 3 parses strings to datetime64[us]
        )
