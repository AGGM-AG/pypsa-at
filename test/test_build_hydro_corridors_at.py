from collections import defaultdict
from pathlib import Path
from typing import Any

import pandas as pd
import pytest
from pypsa import Network, NetworkCollection

from mods.constants import HYDRO_CARRIER_MAPPING
from mods.utils import (
    network_config,
    read_tyndp_zones,
    resolve_tyndp_locations,
    tyndp_proxies,
)
from scripts._helpers import load_costs
from scripts.add_electricity import load_and_aggregate_powerplants
from test.conftest import (
    TYNDP_ZONES_CSV,
    require_config,
    run_resource_path,
    tyndp_extract_table,
)

ZONES = read_tyndp_zones(TYNDP_ZONES_CSV)


def _reverse_dict(d: dict[Any, Any]) -> dict[Any, list[Any]]:
    rev = defaultdict(list)
    for key, value in d.items():
        rev[value].append(key)
    return dict(rev)


def _skip_without_hydro(n: Network) -> None:
    """Skip when the run models no hydro (the hydro writer writes no rows then)."""
    if "hydro" not in network_config(n)["electricity"]["renewable_carriers"]:
        pytest.skip("The run models no hydro.")


def _uses_klien_ror_corridor(n: Network) -> bool:
    """Whether the AT ror rows come from the KLIEN corridor."""
    return network_config(n)["mods"]["update_hydro_capacities_AT"]["enable"]


def _aggregated_powerplants(n: Network, root: Path) -> pd.DataFrame:
    """The power plants of the run, aggregated as the AT hydro update reads them."""
    config = network_config(n)
    cost_year = config["costs"].get("year") or config["planning_horizons"][-1]
    clustering = config["clustering"]
    return load_and_aggregate_powerplants(
        run_resource_path(n, root, "powerplants.csv"),
        load_costs(run_resource_path(n, root, f"costs_{cost_year}_processed.csv")),
        clustering["consider_efficiency_classes"],
        clustering["aggregation_strategies"],
        clustering["exclude_carriers"],
    )


def _expected_pemmdb(capacities: pd.DataFrame, nodes: list[str]) -> pd.Series:
    """PEMMDB values of the market nodes of one location as (component, carrier) rows."""
    hydro = capacities[
        (capacities["pemmdb_carrier"] == "Hydro")
        & capacities["market_node"].isin(nodes)
    ]
    mapped = pd.DataFrame(
        hydro["pemmdb_type"].map(HYDRO_CARRIER_MAPPING).tolist(),
        columns=["carrier", "variable", "sense"],
        index=hydro.index,
    )
    expected = hydro.join(mapped).dropna(subset=["variable"])
    expected = expected.groupby(["carrier", "variable"])["value"].sum().abs()
    expected = expected.reset_index()
    expected["component"] = expected["variable"].str.split("-").str[0]
    return expected.set_index(["component", "carrier"])["value"]


def test_hydro_rows_equal_pemmdb(nc: NetworkCollection, project_root: Path) -> None:
    """
    Every PEMMDB hydro row of the register equals its source (F-SC-02-REQ-01 crit. 6).

    Compared in the planning horizons that are PEMMDB years; the other horizons
    are interpolated (tested in ``test_corridor_register``). The AT ror rows of
    the KLIEN corridor are covered by ``test_hydro_rows_equal_klien_corridor``.
    """
    require_config(nc, "mods", "corridors", enable=False)
    n = nc[nc.index[0]]
    _skip_without_hydro(n)
    config = network_config(n)
    location_mapping = resolve_tyndp_locations(
        config["clustering"]["administrative"],
        config["mods"]["modify_nuts3_shapes"]["clustering"],
        ZONES,
    )
    to_tyndp = _reverse_dict(location_mapping)
    rows = pd.read_csv(run_resource_path(n, project_root, "corridors/hydro.csv"))
    capacities = tyndp_extract_table(n, project_root, "pemmdb_capacities")
    tyndp_years = set(capacities["year"].astype(int))
    years = [str(y) for y in config["planning_horizons"] if int(y) in tyndp_years]
    assert years, "no planning horizon is a PEMMDB year"
    compared = 0
    for _, row in rows.iterrows():
        location = row["location"].split("+")[0]
        assert not location.startswith("DE"), "German rows come from PyPSA-DE"
        if location.startswith("AT"):
            # Austria follows KLIEN, see test_hydro_rows_equal_klien_corridor
            assert _uses_klien_ror_corridor(n) and row["carrier"] == "ror"
            continue
        for year in years:
            expected = _expected_pemmdb(
                capacities[capacities["year"].astype(int) == int(year)],
                to_tyndp[location],
            )
            key = (row["component"], row["carrier"])
            assert row[year] == pytest.approx(expected[key]), (location, key, year)
            compared += 1
    assert compared


def test_hydro_rows_equal_klien_corridor(nc: NetworkCollection, run_resource) -> None:
    """
    The AT ror rows of the register equal the KLIEN corridor (F-SC-02-REQ-01 crit. 6).

    The corridor is ``klien_ror_corridor.csv`` built by
    ``build_klien_ror_corridor_at``, one row per Austrian region and horizon;
    no national AT ror row remains.
    """
    require_config(nc, "mods", "update_hydro_capacities_AT", enable=False)
    n = nc[nc.index[0]]
    _skip_without_hydro(n)
    corridor = run_resource(n, "klien_ror_corridor.csv")
    rows = run_resource(n, "corridors/hydro.csv")
    ror = rows[rows["carrier"] == "ror"].set_index("location")
    assert "AT" not in ror.index, "national AT ror row still present"
    for _, line in corridor.iterrows():
        assert ror.loc[line["region"], str(line["year"])] == pytest.approx(
            line["value"]
        )
        # the corridor must grow from the calibrated fleet, never shrink it
        assert line["value"] >= line["existing_ror_mw"]


def test_hydro_capacities_are_read_per_year_node_and_type():
    from build_hydro_corridors_at import extract_hydro_capacities_tyndp

    capacities = pd.DataFrame(
        {
            "market_node": ["CH00", "CH00", "CH00"],
            "pemmdb_carrier": ["Hydro", "Hydro", "Wind"],
            "pemmdb_type": [
                "Reservoir - Reservoir",
                "Reservoir - Turbine",
                "Onshore wind e-market",
            ],
            "quantity": ["e_nom", "p_nom", "p_nom"],
            "unit": ["MWh", "MW", "MW"],
            "value": [8913000.0, 8530.0, 100.0],
            "year": [2030, 2030, 2030],
        }
    )
    out = extract_hydro_capacities_tyndp(capacities)
    assert out.to_dict() == {
        ("2030", "CH00", "Reservoir - Reservoir"): 8913000.0,
        ("2030", "CH00", "Reservoir - Turbine"): 8530.0,
    }


def _corridor_snakemake(tmp_path, enabled: bool = True, years=(2025, 2030)):
    from types import SimpleNamespace

    corridor = tmp_path / "klien_ror_corridor.csv"
    pd.DataFrame(
        {
            "year": [2025, 2025, 2030, 2030],
            "region": ["AT121", "AT130", "AT121", "AT130"],
            "value": [5000.0, 1000.0, 5300.0, 1100.0],
        }
    ).to_csv(corridor, index=False)
    return SimpleNamespace(
        params=SimpleNamespace(
            update_hydro_capacities_AT=enabled, planning_horizons=list(years)
        ),
        input=SimpleNamespace(klien_ror_corridor=str(corridor)),
    )


def _sources() -> pd.Series:
    index = pd.MultiIndex.from_tuples(
        [
            ("2030", "AT", "ror", "Generator-p_nom", "max"),
            ("2040", "AT", "ror", "Generator-p_nom", "max"),
            ("2030", "AT", "hydro store", "Store-e_nom", "max"),
            ("2030", "RS", "ror", "Generator-p_nom", "max"),
            ("2040", "RS", "ror", "Generator-p_nom", "max"),
        ],
        names=["year", "region", "carrier", "variable", "sense"],
    )
    return pd.Series([7000.0, 8000.0, 5.0e5, 100.0, 200.0], index=index, name="value")


def test_klien_corridor_replaces_the_national_ror_rows(tmp_path):
    from build_hydro_corridors_at import apply_klien_hydro_buildout_at

    out = apply_klien_hydro_buildout_at(_sources(), _corridor_snakemake(tmp_path))

    regions = out.index.get_level_values("region")
    carriers = out.index.get_level_values("carrier")
    assert not ((regions == "AT") & (carriers == "ror")).any()
    assert out[("2030", "AT121", "ror", "Generator-p_nom", "max")] == pytest.approx(
        5300.0
    )
    assert out[("2025", "AT130", "ror", "Generator-p_nom", "max")] == pytest.approx(
        1000.0
    )
    # reservoir rows keep their PEMMDB value
    assert out[("2030", "AT", "hydro store", "Store-e_nom", "max")] == 5.0e5


def test_klien_corridor_disabled_keeps_the_national_row(tmp_path):
    from build_hydro_corridors_at import apply_klien_hydro_buildout_at

    out = apply_klien_hydro_buildout_at(
        _sources(), _corridor_snakemake(tmp_path, enabled=False)
    )

    assert out[("2030", "AT", "ror", "Generator-p_nom", "max")] == pytest.approx(7000.0)


def test_klien_corridor_without_a_horizon_fails(tmp_path):
    from build_hydro_corridors_at import apply_klien_hydro_buildout_at

    with pytest.raises(ValueError, match=r"no entry for \[2040\]"):
        apply_klien_hydro_buildout_at(
            _sources(), _corridor_snakemake(tmp_path, years=(2025, 2030, 2040))
        )


class TestToRegister:
    def _rows(self):
        from build_hydro_corridors_at import to_register

        return to_register(
            _sources(), [2025, 2030, 2035, 2040, 2050], tyndp_proxies(ZONES)
        ).set_index(["location", "carrier"])

    def test_rows_are_upper_capacity_bounds_at_port_zero(self):
        rows = self._rows()
        assert set(rows["accessor"]) == {"capacity"}
        assert set(rows["basis"]) == {"total"}
        assert set(rows["sense"]) == {"max"}
        assert set(rows["bus_carrier"]) == {""}
        assert rows.loc[("AT", "hydro store"), "component"] == "Store"

    def test_years_are_interpolated_not_padded(self):
        rows = self._rows()
        ror = rows.loc[("AT", "ror")]
        assert ror["2025"] == pytest.approx(7000.0)
        assert ror["2035"] == pytest.approx(7500.0)
        assert ror["2050"] == pytest.approx(8000.0)

    def test_serbia_and_kosovo_share_one_row(self):
        rows = self._rows()
        assert ("RS+XK", "ror") in rows.index
        assert ("RS", "ror") not in rows.index


def test_austria_and_germany_get_no_pemmdb_rows():
    from build_hydro_corridors_at import drop_skip_countries

    out = drop_skip_countries(_sources(), ["AT", "DE"])

    assert set(out.index.get_level_values("region")) == {"RS"}


def test_no_hydro_rows_without_hydro_in_the_run():
    from types import SimpleNamespace

    from build_hydro_corridors_at import main

    snakemake = SimpleNamespace(
        params=SimpleNamespace(
            planning_horizons=[2025, 2030], renewable_carriers=["solar", "onwind"]
        )
    )
    rows = main(snakemake)
    assert rows.empty
    assert list(rows.columns)[-2:] == ["2025", "2030"]
