# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests for the annual industry demand overrides (F-IN-01)."""

from types import SimpleNamespace

import pandas as pd
import pypsa
import pytest
from build_industrial_demand_overrides_at import SECTORS

from mods.demand.annual import apply_annual_demand_overrides
from mods.utils import network_config
from test.conftest import require_config

MAPPING = {"electricity": "industry electricity", "methane": "gas"}

# Provisional tolerance of the base-year checks per carrier and Bundesland until
# VC fixes it (F-VC-05-REQ-05); owner decision D5 on #272.
REFERENCE_RTOL = 0.01

# Rows where NEA and Energiebilanz place energy differently, with the largest
# absolute deviation explained (TWh); owner decision D7 on #272. The NEA books
# 90 TJ (0.025 TWh) petroleum coke to Chemie und Petrochemie in Lower Austria,
# the Energiebilanz of Lower Austria has no petroleum coke in that sector.
# Load energy allowed where the Energiebilanz reports none (rounding of the
# distribution), in TWh.
ZERO_REFERENCE_ATOL_TWH = 1e-6

KNOWN_DEVIATIONS_TWH = {("AT12", "coal for industry"): 0.03}

# Energiebilanz carrier -> Austrian industry Load carrier, written for this test
# independently of the build script. Coke is converted with the upstream factor.
REFERENCE_CARRIERS = {
    "Steinkohle": "coal for industry",
    "Braunkohle": "coal for industry",
    "Brenntorf": "coal for industry",
    "Petrolkoks": "coal for industry",
    "Koks": "coke",
    "Erdöl": "naphtha for industry",
    "Sonstiger Raffinerieeinsatz": "naphtha for industry",
    "Benzin": "naphtha for industry",
    "Petroleum": "naphtha for industry",
    "Diesel": "naphtha for industry",
    "Gasöl für Heizzwecke": "naphtha for industry",
    "Heizöl": "naphtha for industry",
    "Flüssiggas": "naphtha for industry",
    "Naphta": "naphtha for industry",
    "Sonstige": "naphtha for industry",
    "Raffinerie-Restgas": "naphtha for industry",
    "Wasserstoff": "H2 for industry",
    "Erdgas": "gas for industry",
    "Biogene Brenn- u  Treibstoffe": "solid biomass for industry",
    "Scheitholz": "solid biomass for industry",
    "Brennbare Abfälle": "solid biomass for industry",
    "Elektrische Energie": "industry electricity",
    "Fernwärme": "low-temperature heat for industry",
}
COAL_PER_COKE = 1.366


def network(weightings: list[float], dynamic: bool) -> pypsa.Network:
    """One region with an electricity Load (dynamic or static) and a gas Load."""
    n = pypsa.Network()
    n.set_snapshots(pd.date_range("2025-01-01", periods=len(weightings), freq="h"))
    n.snapshot_weightings.loc[:, :] = pd.Series(weightings, index=n.snapshots)
    for carrier in ("industry electricity", "gas"):
        n.add("Bus", f"AT111 {carrier}", location="AT111", carrier=carrier)
        n.add("Load", f"AT111 {carrier}", bus=f"AT111 {carrier}", carrier=carrier)
    if dynamic:
        n.loads_t.p_set = pd.DataFrame(
            {"AT111 industry electricity": range(1, len(weightings) + 1)},
            index=n.snapshots,
            dtype=float,
        )
    return n


def apply(n, tmp_path, rows: list[dict], horizon: int = 2025):
    path = tmp_path / "overrides.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    snakemake = SimpleNamespace(
        params=SimpleNamespace(
            mods={
                "demand": {
                    "enable": True,
                    "annual_demand_overrides": {
                        "enable": True,
                        "carrier_to_load_mapping": MAPPING,
                    },
                }
            }
        ),
        wildcards=SimpleNamespace(horizon=str(horizon)),
        input=SimpleNamespace(annual_demand_overrides=path),
    )
    apply_annual_demand_overrides(n, snakemake)


def row(carrier, twh, region="AT111"):
    return {
        "year": 2025,
        "region": region,
        "sector": "industry",
        "nea_sector": "Bau",
        "carrier": carrier,
        "value_TWh": twh,
    }


def annual_energy(n: pypsa.Network) -> pd.Series:
    weights = n.snapshot_weightings.generators
    energy = n.loads.p_set * weights.sum()
    dynamic = n.loads_t.p_set.mul(weights, axis=0).sum()
    energy.loc[dynamic.index] = dynamic
    return energy / 1e6


@pytest.mark.parametrize(
    "weightings",
    [[2190.0] * 4, [3.0] * 2920, [1.0, 5.0, 10.0, 8744.0], [1.0] * 8760],
    ids=["365H-like", "3H", "segmented", "1H"],
)
@pytest.mark.parametrize("dynamic", [True, False], ids=["profile", "flat"])
def test_annual_energy_independent_of_resolution(tmp_path, weightings, dynamic):
    """F-IN-01-REQ-05 criterion 1: the same annual energy at every resolution."""
    n = network(weightings, dynamic)
    apply(n, tmp_path, [row("electricity", 3.0), row("methane", 1.5)])
    energy = annual_energy(n)
    assert energy["AT111 industry electricity"] == pytest.approx(3.0)
    assert energy["AT111 gas"] == pytest.approx(1.5)


@pytest.mark.parametrize("dynamic", [True, False], ids=["profile", "flat"])
def test_part_of_a_year_gets_its_share_of_the_annual_target(tmp_path, dynamic):
    """One week of daily snapshots, as in the CI configuration."""
    n = network([24.0] * 7, dynamic)
    apply(n, tmp_path, [row("electricity", 8.76), row("methane", 4.38)])
    energy = annual_energy(n)
    assert energy["AT111 industry electricity"] == pytest.approx(8.76 * 168 / 8760)
    assert energy["AT111 gas"] == pytest.approx(4.38 * 168 / 8760)


def test_profile_is_rescaled_with_its_shape(tmp_path):
    n = network([2920.0] * 3, dynamic=True)  # one full year
    apply(n, tmp_path, [row("electricity", 0.03504)])  # twice the profile energy
    assert n.loads_t.p_set["AT111 industry electricity"].tolist() == pytest.approx(
        [2.0, 4.0, 6.0]
    )


def test_positive_target_without_load_stops(tmp_path):
    n = network([1.0, 1.0], dynamic=False)
    with pytest.raises(ValueError, match="No Load 'gas' in AT112"):
        apply(n, tmp_path, [row("methane", 1.0, region="AT112")])


def test_zero_target_without_load_is_skipped(tmp_path):
    n = network([1.0, 1.0], dynamic=False)
    loads = n.loads.copy()
    apply(n, tmp_path, [row("methane", 0.0, region="AT112")])
    pd.testing.assert_frame_equal(n.loads, loads)


def test_target_with_several_loads_stops(tmp_path):
    n = network([1.0, 1.0], dynamic=False)
    n.add("Load", "AT111 gas 2", bus="AT111 gas", carrier="gas")
    with pytest.raises(ValueError, match="Several Loads"):
        apply(n, tmp_path, [row("methane", 1.0)])


def test_profile_without_energy_stops(tmp_path):
    n = network([1.0, 1.0], dynamic=True)
    n.loads_t.p_set.loc[:, :] = 0.0
    with pytest.raises(ValueError, match="would set it to zero"):
        apply(n, tmp_path, [row("electricity", 1.0)])


def test_unmapped_carrier_stops(tmp_path):
    n = network([1.0, 1.0], dynamic=False)
    with pytest.raises(ValueError, match="carrier_to_load_mapping entry"):
        apply(n, tmp_path, [row("plasma", 1.0)])


def test_horizon_without_totals_stops(tmp_path):
    """
    A horizon never keeps the upstream Loads silently.

    Verifies F-IN-05-REQ-01.
    """
    n = network([1.0, 1.0], dynamic=False)
    with pytest.raises(ValueError, match="no rows for 2030"):
        apply(n, tmp_path, [row("methane", 1.0)], horizon=2030)


@pytest.mark.parametrize("dynamic", [True, False], ids=["profile", "flat"])
def test_upstream_path_does_not_reach_the_loads(tmp_path, dynamic):
    """
    Whatever energy the EU-wide path gives a Load, the total replaces it.

    Verifies F-IN-05-REQ-01.
    """
    loads = []
    for upstream in (1.0, 5.0):
        n = network([4380.0] * 2, dynamic)
        n.loads["p_set"] = upstream
        n.loads_t.p_set *= upstream
        apply(n, tmp_path, [row("electricity", 3.0), row("methane", 0.0)])
        loads.append(annual_energy(n))
    assert loads[0].to_dict() == pytest.approx(loads[1].to_dict())
    assert loads[0].to_dict() == pytest.approx(
        {"AT111 industry electricity": 3.0, "AT111 gas": 0.0}
    )


def reference(
    energiebilanz: pd.DataFrame, year: int, by: tuple[str, ...] = ("nuts", "load")
) -> pd.Series:
    """
    Austrian industry on the gate boundary from the Energiebilanz alone.

    Sectoral final energy of the 13 industry sectors, without Gichtgas,
    Kokereigas and ambient heat, plus non-energy use without bitumen and
    lubricants, plus blast-furnace input; coke in coal equivalent.
    """
    rows = energiebilanz[
        energiebilanz["year"].eq(year)
        & energiebilanz["nuts"].ne("AT")
        & energiebilanz["carrier"].isin(REFERENCE_CARRIERS)
        & energiebilanz["item"].isin(
            [
                "Energetischer Endverbrauch",
                "Nichtenergetischer Verbrauch",
                "Umwandlungseinsatz Hochofen",
            ]
        )
    ].copy()
    rows["load"] = rows["carrier"].map(REFERENCE_CARRIERS)
    coke = rows["load"].eq("coke")
    rows.loc[coke, "value_TWh"] *= COAL_PER_COKE
    rows.loc[coke, "load"] = "coal for industry"
    owner = {
        "Nichtenergetischer Verbrauch": "Chemie und Petrochemie",
        "Umwandlungseinsatz Hochofen": "Eisen- und Stahlerzeugung",
    }
    rows["sector"] = rows["item"].map(owner).fillna(rows["sector"])
    return rows.groupby(list(by))["value_TWh"].sum()


def read_energiebilanz(nc, project_root) -> pd.DataFrame:
    """Read the Energiebilanz table of the edition the networks were built with."""
    data = require_config(nc, "data", "energiebilanz-at")
    path = (
        project_root
        / "data"
        / "energiebilanz-at"
        / data["source"]
        / str(data["version"])
        / "energiebilanz_at.csv"
    )
    return pd.read_csv(path, keep_default_na=False)


def model_loads(n: pypsa.Network) -> pd.Series:
    regions = n.loads.bus.map(n.buses.location).fillna(n.loads.bus)
    austria = regions.str.startswith("AT") & n.loads.carrier.isin(
        set(REFERENCE_CARRIERS.values())
    )
    # energy of the modelled period, extrapolated to a year (the targets are annual)
    nyears = n.snapshot_weightings.generators.sum() / 8760
    energy = annual_energy(n)[austria] / nyears
    # low-temperature heat on a district-heat bus includes the network losses
    updates = network_config(n)["mods"].get("demand", {"enable": False})
    if updates["enable"] and updates["update_heat_nea"]["enable"]:
        heat = updates["update_heat_nea"]
        central = n.loads.bus[austria].map(n.buses.carrier).eq("urban central heat")
        energy[central] *= 1 - heat["district_heating_loss"]
    parent = regions[austria].map(lambda r: "AT33" if r == "AT333" else r[:4])
    return energy.groupby([parent, n.loads.carrier[austria]]).sum()


@pytest.mark.AT
def test_austrian_industry_loads_match_the_energy_balance(nc, project_root):
    """
    F-IN-01-REQ-07 criteria 1 and 2 [V], F-IN-01-REQ-02 criterion 1.

    The expected values come from the Energiebilanz, not from the NEA tables
    the build script reads, nor from its output.
    """
    require_config(nc, "mods", "demand", enable=False)
    override_config = require_config(
        nc, "mods", "demand", "annual_demand_overrides", enable=False
    )
    energiebilanz = read_energiebilanz(nc, project_root)

    checked = False
    for year, n in nc.networks.items():
        if int(year) != override_config["base_year"]:
            continue
        expected = reference(energiebilanz, int(year))
        actual = model_loads(n).reindex(expected.index, fill_value=0.0)
        national = pd.concat(
            [expected.groupby(level=1).sum(), actual.groupby(level=1).sum()],
            axis=1,
            keys=["reference", "model"],
        )
        per_land = pd.concat([expected, actual], axis=1, keys=["reference", "model"])
        known = per_land.index.isin(list(KNOWN_DEVIATIONS_TWH))
        explained = per_land[known]
        gap = (explained["model"] - explained["reference"]).abs()
        limit = pd.Series(KNOWN_DEVIATIONS_TWH).reindex(explained.index)
        assert gap.le(limit).all(), f"{year}: known deviation grew:\n{explained}"
        for table in (national, per_land[~known]):
            positive = table["reference"].gt(0)
            deviation = (table["model"] / table["reference"] - 1).abs()
            # a carrier without reference energy must have no Load energy either
            off = table[
                (positive & deviation.gt(REFERENCE_RTOL))
                | (~positive & table["model"].abs().gt(ZERO_REFERENCE_ATOL_TWH))
            ]
            assert off.empty, f"{year}: deviation above {REFERENCE_RTOL:.0%}:\n{off}"
        checked = True

    assert checked, "No network for the base year."


# NEFI carrier -> Austrian industry Load carrier, written for this test
# independently of the build script. Solar heat is produced behind the gate.
NEFI_LOADS = {
    "Electricity": "industry electricity",
    "Methane": "gas for industry",
    "Hydrogen": "H2 for industry",
    "Biomass": "solid biomass for industry",
    "Waste": "solid biomass for industry",
    "District Heating": "low-temperature heat for industry",
    "Coal and Coke": "coal for industry",
    "Oil": "naphtha for industry",
    "Oil Feedstock": "naphtha for industry",
}


def nefi_reference(
    table: pd.DataFrame, scenario: str, year: int, by: str = "load"
) -> pd.Series:
    """National energy per Load carrier or sector; oil feedstock always from POI."""
    names = table["variable"].str.split("|")
    carrier = names.str[-1]
    table = table.assign(load=carrier.map(NEFI_LOADS), sector=names.str[2])
    feedstock = carrier.eq("Oil Feedstock")
    rows = table[
        table["variable"].str.startswith("Demand|Industry|")
        & table["scenario"].eq(scenario).where(~feedstock, table["scenario"].eq("POI"))
    ]
    return rows.dropna(subset="load").groupby(by)[str(year)].sum()


@pytest.mark.AT
def test_austrian_industry_loads_follow_the_nefi_scenario(nc, project_root):
    """
    Every later horizon carries the scaled NEFI energy per Load carrier.

    The factor per sector comes from the Energiebilanz, not from the NEA tables
    the build script reads, so the comparison has the tolerance of the base year.

    Verifies F-IN-05-REQ-01.
    """
    require_config(nc, "mods", "demand", enable=False)
    settings = require_config(
        nc, "mods", "demand", "annual_demand_overrides", enable=False
    )
    table = pd.read_csv(project_root / "data" / "pypsa-at" / "nefi.csv")
    statistics = reference(
        read_energiebilanz(nc, project_root), settings["base_year"], ("sector",)
    ).rename(index=SECTORS.reset_index().set_index("energiebilanz")["nefi"])
    start = nefi_reference(table, settings["scenario"], settings["base_year"], "sector")
    factors = statistics.reindex(start.index) / start
    sector = table["variable"].str.split("|").str[2].map(factors)
    later = [y for y in nc.networks if int(y) > settings["base_year"]]
    assert later, "No network after the base year."
    for year in later:
        scaled = table.assign(**{year: table[year] * sector})
        expected = nefi_reference(scaled, settings["scenario"], int(year))
        actual = model_loads(nc.networks[year]).groupby(level=1).sum()
        actual = actual.reindex(expected.index, fill_value=0.0)
        assert actual.to_dict() == pytest.approx(
            expected.to_dict(), rel=REFERENCE_RTOL, abs=1e-3
        ), year
