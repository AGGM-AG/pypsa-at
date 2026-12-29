"""District-heat potential per region (F-HT-03)."""

import geopandas as gpd
import pandas as pd
import pytest
from build_district_heat_potential_at import potential_per_region, regions_with_network
from shapely.geometry import box

CRS = "EPSG:3035"


@pytest.fixture
def regions():
    x, y = 4_600_000, 2_700_000
    boxes = [box(x + i * 1000, y, x + (i + 1) * 1000, y + 1000) for i in range(3)]
    return gpd.GeoDataFrame(geometry=boxes, index=["AT111", "AT112", "AT113"], crs=CRS)


def areas(regions, shift):
    """One area of 100 x 100 m around the border of the first two regions."""
    x, y = regions.geometry.iloc[0].bounds[2:]
    square = box(x - 100 + shift, y - 500, x + shift, y - 400)
    # the Heat Map server sends numbers as text
    return gpd.GeoDataFrame(
        {"dh_potGW": ["9.0"], "demandGW": ["10.0"]}, geometry=[square], crs=CRS
    )


def test_area_across_a_border_is_split_by_surface(regions):
    """F-HT-03-REQ-01: the regional key is the potential inside the region."""
    result = potential_per_region(areas(regions, 25), regions)
    assert result["dh_potGW"].to_list() == pytest.approx([6.75, 2.25, 0.0])
    assert result["demandGW"].to_list() == pytest.approx([7.5, 2.5, 0.0])


def test_potential_outside_all_regions_fails(regions):
    """F-HT-03-REQ-01: no potential gets lost between areas and regions."""
    with pytest.raises(ValueError, match="in no model region"):
        potential_per_region(areas(regions, 2050), regions)


def test_regions_with_a_network(regions):
    """F-HT-03-REQ-01 AC2: the network list decides."""
    points = regions.geometry.iloc[[0, 0, 2]].centroid.to_crs(4326)
    networks = pd.DataFrame({"Coord_LG": points.x.values, "Coord_BG": points.y.values})
    assert sorted(regions_with_network(networks, regions)) == ["AT111", "AT113"]
