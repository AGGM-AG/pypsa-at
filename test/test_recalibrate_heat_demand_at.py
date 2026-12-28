import json
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest
import recalibrate_heat_demand_at as module

ONE = dict.fromkeys(("gas", "oil", "biomass"), 1.0)
NO_CORRECTION = {
    "efficiencies": {"households": ONE, "services": ONE},
    "space_shares": {"households": 0.8, "services": 0.8},
    "ddr": 1.0,
    "cooling": {},
}


def recalibrate(nea, heat_demand, region_to_nuts2, base_year):
    """Recalibration with useful heat equal to the final energy."""
    useful = module.useful_heat(nea, base_year, **NO_CORRECTION)
    return module.recalibrate_heat_demand(
        useful, heat_demand, region_to_nuts2, base_year
    )


allocate = module.allocate_heat_demand
redistribute = module.redistribute_central_heat
main = module.main


def test_recalibrate_heat_demand_matches_nea_by_nuts2():
    heat_demand = pd.DataFrame(
        {
            "region": ["AT111", "AT112", "AT111", "AT112"],
            "year": [2025, 2025, 2030, 2030],
            "value": [100.0, 300.0, 120.0, 280.0],
        }
    )
    nea = pd.DataFrame(
        {
            "NUTS-2 Code": ["AT11", "AT11"],
            "year": [2025, 2025],
            "Bereich": ["Private Haushalte"] * 2,
            "Nutzenergiekategorie": ["Raumklima und Warmwasser"] * 2,
            "Energieträger": ["Fernwärme", "Erdgas"],
            "value_TWh": [0.1, 0.3],
        }
    )

    result = recalibrate(
        nea,
        heat_demand,
        pd.Series({"AT111": "AT11", "AT112": "AT11"}),
        2025,
    )

    expected = pd.DataFrame(
        {
            "year": [2025] * 4 + [2030] * 4,
            "NUTS-2 Code": ["AT11"] * 8,
            "region": ["AT111", "AT111", "AT112", "AT112"] * 2,
            "sector": ["households"] * 8,
            "heating": ["central", "decentral"] * 4,
            "value": [
                25000.0,
                75000.0,
                75000.0,
                225000.0,
                30000.0,
                90000.0,
                70000.0,
                210000.0,
            ],
        }
    )

    pd.testing.assert_frame_equal(result.reset_index(drop=True), expected)


def test_allocate_heat_demand_to_carriers():
    demand = pd.DataFrame(
        {
            "year": [2025] * 4,
            "region": ["AT111"] * 4,
            "sector": ["households", "households", "services", "services"],
            "heating": ["central", "decentral"] * 2,
            "value": [10.0, 20.0, 30.0, 40.0],
        }
    )
    urban_fraction = pd.DataFrame(
        {
            "year": [2025, 2025],
            "region": ["AT111", "AT111"],
            "sector": ["households", "services"],
            "urban_fraction": [0.6, 0.6],
        }
    )

    result = allocate(demand, urban_fraction, False)

    expected = pd.DataFrame(
        {
            "year": [2025] * 5,
            "region": ["AT111"] * 5,
            "carrier": [
                "residential rural heat",
                "residential urban decentral heat",
                "services rural heat",
                "services urban decentral heat",
                "urban central heat",
            ],
            "value": [8.0, 12.0, 16.0, 24.0, 40.0],
        }
    )

    pd.testing.assert_frame_equal(result.reset_index(drop=True), expected)


def test_redistribute_central_heat_by_urban_weighted_demand():
    demand = pd.DataFrame(
        {
            "year": [2025] * 8,
            "NUTS-2 Code": ["AT11"] * 4 + ["AT12"] * 4,
            "region": [
                "AT111",
                "AT111",
                "AT112",
                "AT112",
                "AT121",
                "AT121",
                "AT122",
                "AT122",
            ],
            "sector": ["households"] * 8,
            "heating": ["central", "decentral"] * 4,
            "value": [10.0, 90.0, 20.0, 80.0, 5.0, 95.0, 25.0, 175.0],
        }
    )

    result, urban_fraction = redistribute(
        demand,
        pd.DataFrame(
            {2025: [0.5, 0.0, 0.0, 0.0]},
            index=["AT111", "AT112", "AT121", "AT122"],
        ),
        pd.Series(
            {
                "AT111": "AT11",
                "AT112": "AT11",
                "AT121": "AT12",
                "AT122": "AT12",
            }
        ),
    )

    central = result[result["heating"].eq("central")].set_index("region")["value"]
    pd.testing.assert_series_equal(
        central,
        pd.Series(
            {"AT111": 30.0, "AT112": 0.0, "AT121": 10.0, "AT122": 20.0},
            name="value",
        ).rename_axis("region"),
    )
    expected_urban_fraction = pd.DataFrame(
        {
            "sector": ["households"] * 4,
            "year": [2025] * 4,
            "region": ["AT111", "AT112", "AT121", "AT122"],
            "urban_fraction": [0.5, 0.0, 0.1, 0.1],
        }
    )
    pd.testing.assert_frame_equal(
        urban_fraction.reset_index(drop=True), expected_urban_fraction
    )
    assert result.groupby(["region", "sector"]).value.sum().to_dict() == {
        ("AT111", "households"): 100.0,
        ("AT112", "households"): 100.0,
        ("AT121", "households"): 100.0,
        ("AT122", "households"): 200.0,
    }


def test_recalibrate_heat_demand_fails_without_nea_year():
    heat_demand = pd.DataFrame({"region": ["AT111"], "year": [2030], "value": [1.0]})
    nea = pd.DataFrame(
        {
            "NUTS-2 Code": ["AT11"],
            "year": [2025],
            "Bereich": ["Private Haushalte"],
            "Nutzenergiekategorie": ["Raumklima und Warmwasser"],
            "Energieträger": ["Erdgas"],
            "value_TWh": [0.1],
        }
    )

    with pytest.raises(ValueError, match="heat demand for 2030"):
        recalibrate(nea, heat_demand, pd.Series({"AT111": "AT11"}), 2030)


# F-HT-01: two NUTS3 regions of one Bundesland with their own raster path, NEA
# households and services with district heat, and urban fractions that change
# per horizon, run through the whole recalibration chain.
PATH_YEARS = [2025, 2030, 2040]
PATH_RASTER = pd.DataFrame(
    {
        "region": ["AT111"] * 3 + ["AT112"] * 3,
        "year": PATH_YEARS * 2,
        "value": [100.0, 90.0, 70.0, 300.0, 285.0, 255.0],
    }
)


@pytest.fixture(scope="module")
def path_loads() -> pd.Series:
    """Recalibrated Austrian heat Loads per year and region, summed over carriers."""
    region_to_nuts2 = pd.Series({"AT111": "AT11", "AT112": "AT11"})
    nea = pd.DataFrame(
        {
            "NUTS-2 Code": ["AT11"] * 4,
            "year": [2025] * 4,
            "Bereich": ["Private Haushalte"] * 2
            + ["Offentliche und Private Dienstleistungen"] * 2,
            "Nutzenergiekategorie": ["Raumklima und Warmwasser"] * 4,
            "Energieträger": ["Fernwärme", "Erdgas"] * 2,
            "value_TWh": [0.1, 0.5, 0.05, 0.2],
        }
    )
    urban_fraction = pd.DataFrame(
        {2025: [0.6, 0.2], 2030: [0.65, 0.25], 2040: [0.7, 0.3]},
        index=pd.Index(["AT111", "AT112"], name="region"),
    )
    demand = recalibrate(nea, PATH_RASTER, region_to_nuts2, 2025)
    demand, fractions = redistribute(demand, urban_fraction, region_to_nuts2)
    demand = allocate(demand, fractions, cluster_heat_buses=True)
    return demand.groupby(["year", "region"])["value"].sum()


def test_regional_split_follows_the_rasters_in_every_horizon(
    path_loads: pd.Series,
) -> None:
    """F-HT-01-REQ-01 AC2: the share of a region in its Bundesland is the raster share."""
    raster = PATH_RASTER.set_index(["year", "region"])["value"]
    for year in PATH_YEARS:
        share = path_loads.loc[year] / path_loads.loc[year].sum()
        expected = raster.loc[year] / raster.loc[year].sum()
        pd.testing.assert_series_equal(share, expected, rtol=1e-9)


def test_load_is_base_year_load_times_heat_map_ratio(path_loads: pd.Series) -> None:
    """F-HT-01-REQ-02 AC1: Load(h) = Load(2025) x raster(h) / raster(2025)."""
    raster = PATH_RASTER.set_index(["year", "region"])["value"]
    for year in PATH_YEARS[1:]:
        expected = path_loads.loc[2025] * raster.loc[year] / raster.loc[2025]
        pd.testing.assert_series_equal(path_loads.loc[year], expected, rtol=1e-9)


# --------------------------------------------------------------------------
# Useful heat of the base year
# --------------------------------------------------------------------------

EFFICIENCIES = {
    "households": {"gas": 0.75, "oil": 0.65, "biomass": 0.8},
    "services": {"gas": 0.7, "oil": 0.6, "biomass": 0.5},
}
SPACE = {"households": 0.8, "services": 0.6}
HOUSEHOLDS, SERVICES = "Private Haushalte", "Offentliche und Private Dienstleistungen"
HEAT = "Raumklima und Warmwasser"
PROCESS = ("Prozesswärme <200 °C", "Prozesswärme >200 °C")


def nea_table(rows, year=2025):
    """NEA rows given as (Bundesland, sector, category, carrier, TWh)."""
    columns = ["NUTS-2 Code", "Bereich", "Nutzenergiekategorie", "Energieträger"]
    return pd.DataFrame(rows, columns=[*columns, "value_TWh"]).assign(year=year)


def useful_by_heating(rows, ddr=1.0, cooling=None):
    table = module.useful_heat(
        nea_table(rows), 2025, EFFICIENCIES, SPACE, ddr, cooling or {}
    )
    return table.set_index(["NUTS-2 Code", "sector", "heating"])["value_TWh"]


@pytest.mark.parametrize(
    ("carrier", "factor"),
    [
        ("Elektrische Energie", 1.0),
        ("Umgebungswärme etc.", 1.0),
        ("Erdgas", 0.75),
        ("Gasöl für Heizzwecke", 0.65),
        ("Flüssiggas", 0.65),
        ("Koks", 0.65),
        ("Scheitholz", 0.8),
        ("Biogene Brenn- und Treibstoffe", 0.8),
    ],
)
def test_final_energy_becomes_useful_heat_per_carrier(carrier, factor):
    """F-HT-02-REQ-06 AC1: factor per carrier, coal as oil."""
    useful = useful_by_heating([("AT11", HOUSEHOLDS, HEAT, carrier, 2.0)])
    assert useful["AT11", "households", "decentral"] == pytest.approx(2.0 * factor)


def test_district_heat_is_central_and_counts_one_to_one():
    useful = useful_by_heating([("AT11", SERVICES, HEAT, "Fernwärme", 2.0)])
    assert useful.to_dict() == {("AT11", "services", "central"): 2.0}


def test_degree_days_correct_space_heating_only():
    """F-HT-02-REQ-06 AC1: hot water, 20 % of household heat here, stays."""
    rows = [("AT11", HOUSEHOLDS, HEAT, "Fernwärme", 10.0)]
    useful = useful_by_heating(rows, ddr=1.1)
    assert useful.iloc[0] == pytest.approx(10.0 * (0.8 * 1.1 + 0.2))


def test_cooling_is_deducted_from_electricity_only():
    rows = [
        ("AT11", SERVICES, HEAT, "Elektrische Energie", 1.0),
        ("AT12", SERVICES, HEAT, "Elektrische Energie", 3.0),
        ("AT12", SERVICES, HEAT, "Fernwärme", 5.0),
    ]
    useful = useful_by_heating(rows, cooling={"services": 0.4})
    assert useful["AT11", "services", "decentral"] == pytest.approx(0.9)
    assert useful["AT12", "services", "decentral"] == pytest.approx(2.7)
    assert useful["AT12", "services", "central"] == pytest.approx(5.0)


def test_cooling_above_the_electricity_fails():
    rows = [("AT11", SERVICES, HEAT, "Elektrische Energie", 0.1)]
    with pytest.raises(ValueError, match="Cooling of services"):
        useful_by_heating(rows, cooling={"services": 0.4})


def test_process_heat_does_not_enter_the_heat_demand():
    """F-HT-02-REQ-02 AC1, F-HT-02-REQ-07 AC1."""
    heat = [("AT11", SERVICES, HEAT, "Erdgas", 1.0)]
    process = [
        ("AT11", SERVICES, category, carrier, 7.0)
        for category in PROCESS
        for carrier in ("Erdgas", "Elektrische Energie")
    ]
    pd.testing.assert_series_equal(
        useful_by_heating(heat + process), useful_by_heating(heat)
    )


@pytest.mark.parametrize(
    "row",
    [
        ("AT11", SERVICES, "Prozesswärme<200 °C", "Erdgas", 1.0),
        ("AT11", SERVICES, HEAT, "Neuer Energieträger", 1.0),
    ],
    ids=["category", "carrier"],
)
def test_unknown_label_fails(row):
    with pytest.raises(ValueError, match="Unknown NEA"):
        useful_by_heating([row])


def test_labels_match_the_dataset():
    """Every label of the pinned NEA file is known; skipped without the download."""
    files = sorted(Path("data/nea-at").glob("*/*/nea_at.csv"))
    if not files:
        pytest.skip("no NEA file in data/nea-at")
    nea = pd.read_csv(files[-1])
    rows = module._nea_rows(nea, 2025)
    assert set(rows["Nutzenergiekategorie"]) == {HEAT, *PROCESS}


def test_space_heating_shares_use_the_upstream_totals():
    totals = pd.DataFrame(
        {
            "total residential space": [6.0, 2.0, 100.0],
            "total residential water": [1.0, 1.0, 100.0],
            "total services space": [3.0, 0.0, 100.0],
            "total services water": [1.0, 0.0, 100.0],
        },
        index=["AT111", "AT112", "DE1"],
    )
    efficiencies = pd.Series(
        {
            "total residential space efficiency": 0.5,
            "total residential water efficiency": 1.0,
            "total services space efficiency": 1.0,
            "total services water efficiency": 1.0,
        }
    )
    shares = module.space_heating_shares(totals, efficiencies)
    assert shares == pytest.approx({"households": 4 / 6, "services": 0.75})


# --------------------------------------------------------------------------
# Agriculture heat
# --------------------------------------------------------------------------


def test_agriculture_heat_is_useful_heat_with_process_heat():
    """F-HT-02-REQ-09 AC1: process heat counts and does not follow the weather."""
    farm = "Landwirtschaft"
    nea = nea_table(
        [
            ("AT11", farm, HEAT, "Scheitholz", 1.0),
            ("AT11", farm, PROCESS[1], "Scheitholz", 0.4),
            ("AT11", farm, "Verkehr", "Diesel", 9.0),
        ]
    )
    result = module.agriculture_heat(
        nea,
        2025,
        EFFICIENCIES["services"],
        space_share=0.6,
        ddr=1.1,
        key=pd.Series({"AT111": 1.0, "AT112": 3.0}),
        region_to_nuts2=pd.Series({"AT111": "AT11", "AT112": "AT11"}),
        path=pd.Series({2025: 1.0, 2030: 0.5}),
    )
    total = (1.0 * (0.6 * 1.1 + 0.4) + 0.4) * 0.5 * 1e6
    values = result.set_index(["year", "region"])["value"]
    assert values[2025, "AT111"] == pytest.approx(total / 4)
    assert values[2025, "AT112"] == pytest.approx(total * 3 / 4)
    assert values.loc[2030].sum() == pytest.approx(total / 2)
    assert set(result["carrier"]) == {"agriculture heat"}


def test_agriculture_path_follows_uba_relative_to_the_base_year():
    """F-HT-02-REQ-09 AC3: 2025 interpolated between 13 PJ (2023) and 11 PJ (2030)."""
    base = 13 - 2 * 2 / 7
    path = module.agriculture_path("WAM", 2025, [2025, 2030, 2035, 2050])
    assert path.to_dict() == pytest.approx(
        {2025: 1.0, 2030: 11 / base, 2035: 11.5 / base, 2050: 13 / base}
    )


def test_agriculture_path_rejects_unknown_scenario_and_year():
    with pytest.raises(ValueError, match="agriculture_scenario"):
        module.agriculture_path("ABC", 2025, [2030])
    with pytest.raises(ValueError, match="2055"):
        module.agriculture_path("WAM", 2025, [2055])


# --------------------------------------------------------------------------
# The whole script
# --------------------------------------------------------------------------


@pytest.fixture
def run_main(tmp_path):
    """Run the script for one Bundesland; returns the written demand table."""

    def run(clustering="AT35DE5", horizons=(2025, 2030), snapshots="2013", **settings):
        at35 = clustering.startswith("AT35")
        regions = ["AT111", "AT112"] if at35 else ["AT11"]
        features = [
            {
                "type": "Feature",
                "properties": {"country": "AT", "level3": level3, "level2": "AT11"},
                "geometry": {"type": "Point", "coordinates": [16.0, 48.0]},
            }
            for level3 in ("AT111", "AT112")
        ]
        shapes = tmp_path / "shapes.geojson"
        shapes.write_text(
            json.dumps({"type": "FeatureCollection", "features": features})
        )
        nea = nea_table(
            [
                ("AT11", HOUSEHOLDS, HEAT, "Fernwärme", 0.4),
                ("AT11", HOUSEHOLDS, HEAT, "Erdgas", 1.0),
                ("AT11", HOUSEHOLDS, HEAT, "Elektrische Energie", 0.5),
                ("AT11", SERVICES, HEAT, "Fernwärme", 0.6),
                ("AT11", SERVICES, HEAT, "Elektrische Energie", 0.8),
                ("AT11", SERVICES, PROCESS[0], "Erdgas", 5.0),
                ("AT11", "Landwirtschaft", HEAT, "Scheitholz", 0.2),
            ]
        )
        nea.to_csv(tmp_path / "nea.csv", index=False)
        years = sorted({2025, *horizons})
        pd.DataFrame(
            [(r, y, 100.0 - (y - 2025)) for r in regions for y in years],
            columns=["region", "year", "value"],
        ).to_csv(tmp_path / "heat.csv", index=False)
        for year in horizons:
            pd.DataFrame({"urban fraction": 0.5}, index=regions).to_csv(
                tmp_path / f"urban_{year}.csv"
            )
        uses = ("space", "water")
        totals = {
            f"total {s} {u}": 1.0 for s in ("residential", "services") for u in uses
        }
        table = pd.DataFrame(
            {**totals, "total agriculture heat": 1.0}, index=[*regions, "DE1"]
        )
        table.to_csv(tmp_path / "energy.csv")
        # the weather year has three times the space heating of the energy totals
        table[["total residential space", "total services space"]].mul(3).to_csv(
            tmp_path / "heat_totals.csv"
        )
        efficiencies = {
            f"{b} {s} {u} efficiency": 0.8 if b != "total" else 1.0
            for b in ("total", "gas", "oil", "biomass")
            for s in ("residential", "services")
            for u in uses
        }
        pd.DataFrame(
            efficiencies,
            index=pd.MultiIndex.from_tuples([("AT", 2023)], names=["country", "year"]),
        ).to_csv(tmp_path / "efficiencies.csv")
        output = tmp_path / "out.csv"
        main(
            SimpleNamespace(
                input=SimpleNamespace(
                    nuts3_shapes=shapes,
                    nea_at=tmp_path / "nea.csv",
                    heat_demand=tmp_path / "heat.csv",
                    heating_efficiencies=tmp_path / "efficiencies.csv",
                    energy_totals=tmp_path / "energy.csv",
                    heat_totals=tmp_path / "heat_totals.csv",
                    urban_fraction=[tmp_path / f"urban_{y}.csv" for y in horizons],
                ),
                output=SimpleNamespace(
                    heat_demand=output, urban_fraction_at=tmp_path / "fraction.csv"
                ),
                params=SimpleNamespace(
                    modify_nuts3_shapes=clustering,
                    planning_horizons=list(horizons),
                    cluster_heat_buses=True,
                    heat_demand={
                        "base_year": 2025,
                        "degree_days": {2013: 110.0, 2025: 100.0},
                        "agriculture_scenario": "WAM",
                        **settings,
                    },
                    energy_totals_year=2023,
                    snapshots={
                        "start": f"{snapshots}-01-01",
                        "end": f"{snapshots}-12-31 23:00",
                    },
                    drop_leap_day=True,
                ),
            )
        )
        return pd.read_csv(output)

    return run


# space share 0.75 and degree-day ratio 1.1
WEATHER = 0.75 * 1.1 + 0.25


@pytest.mark.parametrize("clustering", ["AT10DE5", "AT35DE5"])
def test_main_meets_the_nea_per_heat_system(run_main, clustering):
    """F-HT-02-REQ-06 AC1 and F-HT-02-REQ-04 AC3 for both clusterings."""
    result = run_main(clustering)
    base = result[result["year"].eq(2025)].groupby("carrier")["value"].sum() / 1e6
    decentral = 1.0 * 0.8 + 0.5 + 0.8 - sum(module.COOLING_TWH.values())
    assert base["urban central heat"] == pytest.approx(1.0 * WEATHER)
    assert base["urban decentral heat"] + base["rural heat"] == pytest.approx(
        decentral * WEATHER
    )
    assert base["agriculture heat"] == pytest.approx(0.2 * 0.8 * WEATHER)


@pytest.mark.parametrize(
    "horizons", [(2025, 2030, 2035, 2040, 2045, 2050), (2045,), (2030, 2050)]
)
def test_main_runs_for_any_horizon_list(run_main, horizons):
    """F-HT-02-REQ-04 AC1: the level always comes from the configured base year."""
    result = run_main(horizons=horizons)
    assert sorted(result["year"].unique()) == list(horizons)
    assert result["value"].notna().all()
    reference = run_main(horizons=(2025,))
    level = reference[reference["carrier"].ne("agriculture heat")]["value"].sum()
    buildings = result[result["carrier"].ne("agriculture heat")]
    for year, value in buildings.groupby("year")["value"].sum().items():
        assert value == pytest.approx(level * (100 - (year - 2025)) / 100)


def test_main_fails_without_degree_days_of_the_weather_year(run_main):
    """F-HT-02-REQ-06 AC4."""
    with pytest.raises(ValueError, match="2019"):
        run_main(snapshots="2019")


def test_same_weather_year_needs_no_correction(run_main):
    """F-HT-02-REQ-06 AC4: the ratio is 1."""
    result = run_main(horizons=(2025,), snapshots="2025")
    central = result[result["carrier"].eq("urban central heat")]["value"].sum()
    assert central / 1e6 == pytest.approx(1.0)
