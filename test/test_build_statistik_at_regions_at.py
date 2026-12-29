from types import SimpleNamespace

import build_statistik_at_regions_at as regions
import geopandas as gpd
import pandas as pd
import pytest

IDENTIFIERS = {
    "federal_state_code": [9, 9, 6],
    "federal_state": ["Wien", "Wien", "Steiermark"],
    "nuts3_code": ["AT130", "AT130", "AT221"],
    "nuts3_name": ["Wien", "Wien", "Graz"],
    "district_code": [900.0, 900.0, 601.0],
    "district_name": ["Wien", "Wien", "Graz"],
    "district_code_judicial": [9001, 9001, 6011],
    "district_name_judicial": ["Wien", "Wien", "Graz"],
    "municipality_code": [90001, 90002, 60101],
    "municipality_name": ["Gemeinde A", "Gemeinde B", "Gemeinde C"],
    "status": ["SR", "SR", "SR"],
    "postal_code": [1010, 1020, 8010],
}


@pytest.fixture
def municipality_file(tmp_path):
    """Long register table as written by extract_statistik_at_regions_at."""
    blocks = [
        pd.DataFrame(IDENTIFIERS).assign(indicator=indicator, date=date, value=values)
        for indicator, date, values in [
            ("area_ha", "2025-01-01", [41.5, 32.2, 127.6]),
            ("population", "2021-10-31", [90.0, 190.0, 290.0]),
            ("population", "2025-01-01", [100.0, 200.0, 300.0]),
        ]
    ]
    path = tmp_path / "regions_at.csv"
    pd.concat(blocks).to_csv(path, index=False)
    return path


@pytest.fixture
def expected_municipalities():
    return pd.DataFrame(IDENTIFIERS).assign(population=[100.0, 200.0, 300.0])


@pytest.fixture
def municipalities(municipality_file):
    return regions.read_municipalities(municipality_file)


def test_main_rejects_unsupported_base_year():
    snakemake = SimpleNamespace(
        params=SimpleNamespace(planning_horizons=[2030]),
    )

    with pytest.raises(NotImplementedError, match="2030"):
        regions.main(snakemake)


def test_read_municipalities(
    municipalities,
    expected_municipalities,
):
    pd.testing.assert_frame_equal(
        municipalities.reset_index(drop=True),
        expected_municipalities,
    )


def test_read_municipalities_rejects_missing_date(municipality_file):
    with pytest.raises(ValueError, match="2030-01-01"):
        regions.read_municipalities(municipality_file, date="2030-01-01")


def test_add_nuts2_code(
    tmp_path,
    municipalities,
    expected_municipalities,
):
    shapes_input = gpd.GeoDataFrame(
        {
            "level3": ["AT130", "AT130", "AT221"],
            "level2": ["AT13", "AT13", "AT22"],
        },
        geometry=gpd.points_from_xy(
            [16.37, 16.38, 15.44],
            [48.20, 48.21, 47.07],
        ),
        crs="EPSG:4326",
    )
    shapes_file = tmp_path / "nuts3_shapes.geojson"
    shapes_input.to_file(shapes_file, driver="GeoJSON")

    expected = expected_municipalities.assign(
        nuts2_code=["AT13", "AT13", "AT22"],
    )

    result = regions.add_nuts2_code(
        municipalities.reset_index(drop=True),
        shapes_file,
    )

    pd.testing.assert_frame_equal(result, expected)
