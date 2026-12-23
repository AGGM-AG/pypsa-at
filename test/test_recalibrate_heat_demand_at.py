import json
from types import SimpleNamespace

import pandas as pd
import pytest
import recalibrate_heat_demand_at as module

recalibrate = module.recalibrate_heat_demand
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


def test_main_writes_recalibrated_heat_demand(tmp_path):
    shapes_path = tmp_path / "nuts3_shapes.geojson"
    nea_path = tmp_path / "nea.csv"
    heat_demand_path = tmp_path / "heat_demand.csv"
    urban_fraction_path = tmp_path / "urban_fraction.csv"
    output_heat_demand_path = tmp_path / "recalibrated_heat_demand.csv"
    output_urban_fraction_path = tmp_path / "urban_fraction_at.csv"

    shapes_path.write_text(
        json.dumps(
            {
                "type": "FeatureCollection",
                "features": [
                    {
                        "type": "Feature",
                        "properties": {
                            "country": "AT",
                            "level3": "AT111",
                        },
                        "geometry": {
                            "type": "Point",
                            "coordinates": [16.0, 48.0],
                        },
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    pd.DataFrame(
        {
            "NUTS-2 Code": ["AT11"] * 4,
            "year": [2025] * 4,
            "Bereich": [
                "Private Haushalte",
                "Private Haushalte",
                "Offentliche und Private Dienstleistungen",
                "Offentliche und Private Dienstleistungen",
            ],
            "Nutzenergiekategorie": ["Raumklima und Warmwasser"] * 4,
            "Energieträger": [
                "Fernwärme",
                "Erdgas",
                "Fernwärme",
                "Erdgas",
            ],
            "value_TWh": [0.04, 0.12, 0.06, 0.18],
        }
    ).to_csv(nea_path, index=False)

    pd.DataFrame(
        {
            "region": ["AT111"],
            "year": [2025],
            "value": [400.0],
        }
    ).to_csv(heat_demand_path, index=False)

    pd.DataFrame(
        {"urban fraction": [0.5]},
        index=pd.Index(["AT111"], name="region"),
    ).to_csv(urban_fraction_path)

    snakemake = SimpleNamespace(
        input=SimpleNamespace(
            nuts3_shapes=shapes_path,
            nea_at=nea_path,
            heat_demand=heat_demand_path,
            urban_fraction=[urban_fraction_path],
        ),
        output=SimpleNamespace(
            heat_demand=output_heat_demand_path,
            urban_fraction_at=output_urban_fraction_path,
        ),
        params=SimpleNamespace(
            modify_nuts3_shapes="AT35DE5",
            planning_horizons=[2025],
            cluster_heat_buses=False,
        ),
    )

    main(snakemake)

    result = pd.read_csv(output_heat_demand_path)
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
            "value": [
                60_000.0,
                60_000.0,
                90_000.0,
                90_000.0,
                100_000.0,
            ],
        }
    )
    pd.testing.assert_frame_equal(result, expected)

    result_urban_fraction = pd.read_csv(
        output_urban_fraction_path,
        index_col=0,
    )
    expected_urban_fraction = pd.DataFrame(
        {"2025": [0.5]},
        index=pd.Index(["AT111"], name="region"),
    )
    pd.testing.assert_frame_equal(
        result_urban_fraction,
        expected_urban_fraction,
    )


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
