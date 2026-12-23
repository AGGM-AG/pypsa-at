# SPDX-FileCopyrightText: Contributors to PyPSA-AT <https://github.com/AGGM-AG/pypsa-at>
#
# SPDX-License-Identifier: MIT
import build_klien_potentials_at as klien
import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import box


@pytest.fixture
def layer():
    return gpd.GeoDataFrame(
        {"GKZ": [10101, 10201], "C_current ,": [1.5, 2.5], "E_current": [3.0, 4.0]},
        geometry=[box(0, 0, 1, 1), box(1, 0, 2, 1)],
        crs="EPSG:4326",
    )


def test_convert_layer_keeps_every_feature_and_value(tmp_path, layer):
    source = tmp_path / "layer.geojson"
    target = tmp_path / "layer.parquet"
    layer.to_file(source, driver="GeoJSON")

    klien.convert_layer(str(source), str(target))
    result = gpd.read_parquet(target)

    assert list(result.columns) == ["GKZ", "C_current", "E_current", "geometry"]
    assert result.crs == layer.crs
    # GeoJSON has no integer width, so only the values are compared
    pd.testing.assert_frame_equal(
        result.drop(columns="geometry"),
        layer.rename(columns={"C_current ,": "C_current"}).drop(columns="geometry"),
        check_dtype=False,
    )
    assert result.geometry.equals(layer.geometry)


def test_convert_layer_rejects_names_that_collide(tmp_path, layer):
    source = tmp_path / "layer.geojson"
    layer.rename(columns={"E_current": "C_current"}).to_file(source, driver="GeoJSON")

    with pytest.raises(ValueError, match="Duplicate column names"):
        klien.convert_layer(str(source), str(tmp_path / "layer.parquet"))
