# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for the per-horizon aviation factor and the BEV DSM start year."""

from types import SimpleNamespace

import pandas as pd
import pypsa
import pytest

from mods.demand.transport import apply_aviation_demand_factor, apply_bev_dsm_start_year

FACTORS = {2025: 1.1, 2030: 1.2}


def _snakemake(horizon: int, **params) -> SimpleNamespace:
    return SimpleNamespace(
        params=SimpleNamespace(**params),
        wildcards=SimpleNamespace(horizon=str(horizon)),
    )


@pytest.fixture
def network() -> pypsa.Network:
    n = pypsa.Network()
    n.set_snapshots(pd.date_range("2025-01-01", periods=2, freq="h"))
    n.add("Bus", ["AT0", "AT0 EV battery", "EU kerosene"])
    n.add(
        "Load",
        "AT0 kerosene for aviation",
        bus="EU kerosene",
        carrier="kerosene for aviation",
        p_set=10.0,
    )
    n.add("Load", "AT0 land transport EV", bus="AT0 EV battery", p_set=[1.0, 2.0])
    n.add(
        "Load",
        "AT0 time-varying kerosene",
        bus="EU kerosene",
        carrier="kerosene for aviation",
        p_set=[4.0, 6.0],
    )
    n.add("Store", "AT0 EV battery", bus="AT0 EV battery", carrier="EV battery")
    n.add("Link", "AT0 V2G", bus0="AT0 EV battery", bus1="AT0", carrier="V2G")
    n.add(
        "Link",
        "AT0 BEV charger",
        bus0="AT0",
        bus1="AT0 EV battery",
        carrier="BEV charger",
    )
    return n


class TestAviationDemandFactor:
    def test_scales_static_and_dynamic_kerosene_loads(self, network):
        cfg = {"enable": True, "factor": FACTORS}
        apply_aviation_demand_factor(
            network, _snakemake(2030, aviation_demand_factor=cfg)
        )

        assert network.loads.at["AT0 kerosene for aviation", "p_set"] == pytest.approx(
            12.0
        )
        assert network.loads_t.p_set["AT0 time-varying kerosene"].tolist() == (
            pytest.approx([4.8, 7.2])
        )

    def test_leaves_other_loads_untouched(self, network):
        cfg = {"enable": True, "factor": FACTORS}
        apply_aviation_demand_factor(
            network, _snakemake(2025, aviation_demand_factor=cfg)
        )

        assert network.loads_t.p_set["AT0 land transport EV"].tolist() == [1.0, 2.0]

    def test_disabled_does_nothing(self, network):
        cfg = {"enable": False, "factor": FACTORS}
        apply_aviation_demand_factor(
            network, _snakemake(2030, aviation_demand_factor=cfg)
        )

        assert network.loads.at["AT0 kerosene for aviation", "p_set"] == 10.0

    def test_missing_horizon_raises(self, network):
        cfg = {"enable": True, "factor": FACTORS}
        with pytest.raises(ValueError, match="2040"):
            apply_aviation_demand_factor(
                network, _snakemake(2040, aviation_demand_factor=cfg)
            )


class TestBevDsmStartYear:
    def test_removes_ev_battery_and_v2g_before_start_year(self, network):
        cfg = {"enable": True, "year": 2030}
        apply_bev_dsm_start_year(network, _snakemake(2025, bev_dsm_start_year=cfg))

        assert "AT0 EV battery" not in network.stores.index
        assert "AT0 V2G" not in network.links.index
        assert "AT0 BEV charger" in network.links.index

    def test_keeps_dsm_from_start_year(self, network):
        cfg = {"enable": True, "year": 2030}
        apply_bev_dsm_start_year(network, _snakemake(2030, bev_dsm_start_year=cfg))

        assert "AT0 EV battery" in network.stores.index
        assert "AT0 V2G" in network.links.index

    def test_disabled_keeps_dsm(self, network):
        cfg = {"enable": False, "year": 2030}
        apply_bev_dsm_start_year(network, _snakemake(2025, bev_dsm_start_year=cfg))

        assert "AT0 EV battery" in network.stores.index
