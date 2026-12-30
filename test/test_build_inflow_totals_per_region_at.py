import build_inflow_totals_per_region_at as build
import pandas as pd

from mods.utils import read_tyndp_zones, resolve_tyndp_locations
from test.conftest import TYNDP_ZONES_CSV

ZONES = read_tyndp_zones(TYNDP_ZONES_CSV)
TYNDP_LOCATIONS = resolve_tyndp_locations(
    {"DK": 1, "ES": 1, "FR": 1, "GB": 1, "IT": 1}, ZONES
)


def _inflow(node, technology, year, wscenario, value):
    return {
        "market_node": node,
        "technology": technology,
        "year": year,
        "wscenario": wscenario,
        "value": value,
        "unit": "MWh/a",
    }


def _capacity(node, type_, year, value):
    return {
        "market_node": node,
        "pemmdb_carrier": "Hydro",
        "pemmdb_type": type_,
        "quantity": "p_nom",
        "unit": "MW",
        "value": value,
        "year": year,
    }


def test_extract_inflow_totals_tyndp_takes_the_weather_mean_of_the_first_year():
    inflows = pd.DataFrame(
        [
            _inflow("FR00", "HRR", 2030, 1, 10.0),
            _inflow("FR00", "HRR", 2030, 2, 30.0),
            _inflow("FR00", "HPI", 2030, 1, 4.0),
            _inflow("FR00", "HPI", 2030, 2, 6.0),
            _inflow("FR00", "HRI", 2030, 1, 100.0),
            _inflow("FR00", "HOL", 2030, 1, 7.0),
            # a later TYNDP year is not read
            _inflow("FR00", "HRR", 2040, 1, 999.0),
        ]
    )
    capacities = pd.DataFrame(
        [
            _capacity("FR00", "Run of River - Turbine", 2030, 50.0),
            _capacity("FR00", "Pondage - Turbine", 2030, 5.0),
            _capacity("FR00", "Reservoir - Turbine", 2030, 500.0),
            _capacity("FR00", "Run of River - Turbine", 2040, 999.0),
        ]
    )
    inflow_df, market_info_df = build.extract_inflow_totals_tyndp(inflows, capacities)
    assert inflow_df.loc["FR00"].to_dict() == {"PHS": 7.0, "hydro": 100.0, "ror": 25.0}
    assert market_info_df.loc["FR00"].to_dict() == {
        "Run of River - MW": 50.0,
        "Pondage - MW": 5.0,
    }


def test_process_inflow_per_region_groups_nodes_by_location():
    inflow_df = pd.DataFrame(
        {"ror": [1.0, 2.0, 10.0], "hydro": [5.0, 6.0, 30.0], "PHS": [7.0, 8.0, 40.0]},
        index=["DE00", "DEKF_OFF", "FR00"],
    )
    market_info_df = pd.DataFrame(
        {"Run of River - MW": [100, 200, 300], "Pondage - MW": [1, 2, 3]},
        index=["DE00", "DEKF_OFF", "FR00"],
    )

    result_inflow_df, result_market_info_df = build.process_inflow_per_region(
        inflow_df,
        market_info_df,
        TYNDP_LOCATIONS,
    )

    expected_inflow_df = pd.DataFrame(
        {"ror": [3.0, 10.0], "hydro": [11.0, 30.0], "PHS": [15.0, 40.0]},
        index=["DE", "FR0"],
    )
    expected_market_info_df = pd.DataFrame(
        {"Run of River - MW": [300, 300], "Pondage - MW": [3, 3]},
        index=["DE", "FR0"],
    )

    pd.testing.assert_frame_equal(
        result_inflow_df.sort_index().sort_index(axis=1),
        expected_inflow_df.sort_index().sort_index(axis=1),
    )
    pd.testing.assert_frame_equal(
        result_market_info_df.sort_index(),
        expected_market_info_df.sort_index(),
    )


def test_corsica_shares_the_french_inflow_by_capacity():
    inflow_df = pd.DataFrame(
        {"ror": [0.0], "hydro": [100.0], "PHS": [0.0]}, index=["FR0"]
    )
    market_info_df = pd.DataFrame(
        {"Run of River - MW": [0.0], "Pondage - MW": [0.0]}, index=["FR0"]
    )
    ppl = pd.DataFrame(
        {"bus": ["FR0", "FR1"], "carrier": "hydro", "p_nom": [30.0, 10.0]}
    )
    inflow, mapping = build.normalize_ror(
        inflow_df, ppl, market_info_df, build.INFLOW_PROXIES
    )
    out = build.distribute_inflow_to_powerplants(inflow, ppl, mapping)
    hydro = out[out["carrier"] == "hydro"].set_index("bus")["inflow"]
    assert hydro.to_dict() == {"FR0": 75.0, "FR1": 25.0}


def test_normalize_ror_normalizes_country_ror_inflow_using_powerplant_capacity():
    inflow_df = pd.DataFrame(
        {
            "ror": [1000.0],
            "hydro": [5000.0],
            "PHS": [2000.0],
        },
        index=["AT"],
    )

    ppl = pd.DataFrame(
        {
            "bus": ["AT01", "AT02", "AT03"],
            "carrier": ["ror", "ror", "hydro"],
            "p_nom": [10.0, 30.0, 100.0],
        }
    )

    market_info_df = pd.DataFrame(
        {
            "Run of River - MW": [100.0],
            "Pondage - MW": [300.0],
        },
        index=["AT"],
    )

    result_inflow, region_to_country_mapping = build.normalize_ror(
        inflow_df,
        ppl,
        market_info_df,
        {"XK": "RS"},
    )

    expected_inflow = pd.Series(
        [100.0, 5000.0, 2000.0],
        index=pd.MultiIndex.from_tuples(
            [
                ("AT", "ror"),
                ("AT", "hydro"),
                ("AT", "PHS"),
            ],
            names=["country", "carrier"],
        ),
        name="inflow",
    )

    pd.testing.assert_series_equal(
        result_inflow.sort_index(),
        expected_inflow.sort_index(),
    )

    assert region_to_country_mapping["AT01"] == "AT"
    assert region_to_country_mapping["AT02"] == "AT"
    assert region_to_country_mapping["AT03"] == "AT"


def test_normalize_ror_drops_the_energy_without_pemmdb_capacity():
    """FI in TYNDP 2026: run-of-river inflow, but no PEMMDB run-of-river capacity."""
    inflow_df = pd.DataFrame({"ror": [13.0e6], "hydro": [5.0e6]}, index=["FI"])
    ppl = pd.DataFrame(
        {"bus": ["FI0", "FI0"], "carrier": ["ror", "hydro"], "p_nom": [1200.0, 3000.0]}
    )
    market_info_df = pd.DataFrame(
        {"Run of River - MW": [0.0], "Pondage - MW": [0.0]}, index=["FI"]
    )
    result, _ = build.normalize_ror(inflow_df, ppl, market_info_df, {})
    assert result.loc[("FI", "ror")] == 0.0
    assert result.loc[("FI", "hydro")] == 5.0e6


def test_distribute_inflow_to_powerplants_distributes_by_capacity_share():
    inflow = pd.Series(
        [100.0, 5000.0, 2000.0],
        index=pd.MultiIndex.from_tuples(
            [
                ("AT", "ror"),
                ("AT", "hydro"),
                ("AT", "PHS"),
            ],
            names=["country", "carrier"],
        ),
        name="inflow",
    )

    powerplants_df = pd.DataFrame(
        {
            "bus": ["AT01", "AT02", "AT03", "AT04"],
            "carrier": ["ror", "ror", "hydro", "PHS"],
            "p_nom": [10.0, 30.0, 100.0, 50.0],
        }
    )

    region_to_country_mapping = {
        "AT01": "AT",
        "AT02": "AT",
        "AT03": "AT",
        "AT04": "AT",
    }

    result = build.distribute_inflow_to_powerplants(
        inflow,
        powerplants_df,
        region_to_country_mapping,
    )

    expected = pd.DataFrame(
        {
            "bus": ["AT01", "AT02", "AT03", "AT04"],
            "carrier": ["ror", "ror", "hydro", "PHS"],
            "inflow": [25.0, 75.0, 5000.0, 2000.0],
        }
    )

    result = result.sort_values(["bus", "carrier"]).reset_index(drop=True)
    expected = expected.sort_values(["bus", "carrier"]).reset_index(drop=True)

    pd.testing.assert_frame_equal(result, expected)


def test_apply_hydro_inflow_targets_replaces_at_rows_only():
    from build_inflow_totals_per_region_at import apply_hydro_inflow_targets

    distributed = pd.DataFrame(
        {
            "bus": ["AT121", "AT121", "AT121", "AT122", "DE2", "DE2"],
            "carrier": ["ror", "hydro", "PHS", "ror", "ror", "hydro"],
            "inflow": [100.0, 10.0, 5.0, 50.0, 300.0, 30.0],
        }
    )
    targets = pd.DataFrame(
        {
            "bus": ["AT121", "AT121", "AT123"],
            "carrier": ["ror", "hydro", "ror"],
            "inflow": [200.0, 40.0, 7.0],
        }
    )

    out = apply_hydro_inflow_targets(distributed, targets).set_index(
        ["bus", "carrier"]
    )["inflow"]

    assert out[("AT121", "ror")] == 200.0
    assert out[("AT121", "hydro")] == 40.0
    assert out[("AT121", "PHS")] == 5.0  # carrier without targets untouched
    assert out[("AT122", "ror")] == 0.0  # AT region without target -> zero
    assert out[("AT122", "hydro")] == 0.0
    assert out[("AT123", "ror")] == 7.0  # target for a region without fleet row
    assert out[("DE2", "ror")] == 300.0 and out[("DE2", "hydro")] == 30.0


def test_apply_hydro_inflow_targets_empty_targets_is_noop():
    from build_inflow_totals_per_region_at import apply_hydro_inflow_targets

    distributed = pd.DataFrame(
        {"bus": ["AT121"], "carrier": ["ror"], "inflow": [100.0]}
    )
    empty = pd.DataFrame(columns=["bus", "carrier", "rav_gwh", "year_factor", "inflow"])

    assert apply_hydro_inflow_targets(distributed, empty).equals(distributed)
