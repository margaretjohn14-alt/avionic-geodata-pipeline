import geopandas as gpd
import numpy as np
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import Point

from geodata_pipeline.dem import check_dem, sample_elevation


def make_dem(path, data=None):
    if data is None:
        data = np.arange(100, 260, 10, dtype="float32").reshape(4, 4)
    transform = from_origin(8.0, 49.0, 0.25, 0.25)
    with rasterio.open(
        path, "w", driver="GTiff", height=4, width=4, count=1,
        dtype="float32", crs="EPSG:4326", transform=transform,
    ) as dst:
        dst.write(data, 1)


def test_sample_elevation(tmp_path):
    dem = tmp_path / "dem.tif"
    make_dem(dem)
    points = gpd.GeoDataFrame(
        geometry=[Point(8.125, 48.875), Point(8.875, 48.125), Point(9.5, 48.5)],
        crs="EPSG:4326",
    )
    values = sample_elevation(points, str(dem))
    assert values.iloc[0] == 100
    assert values.iloc[1] == 250
    assert np.isnan(values.iloc[2])


def test_check_dem_clean(tmp_path):
    dem = tmp_path / "ok.tif"
    make_dem(dem)
    results, info = check_dem(str(dem))
    assert all(v == 0 for v in results.values())
    assert info["min"] == 100 and info["max"] == 250


def test_check_dem_finds_problems(tmp_path):
    dem = tmp_path / "bad.tif"
    data = np.full((4, 4), 100, dtype="float32")
    data[0, 0] = np.nan
    data[1, 1] = 9000
    make_dem(dem, data)
    results, _ = check_dem(str(dem))
    assert results["NaN or NoData cells"] == 1
    assert results["implausible elevations"] == 1

def test_check_dem_low_values_are_plausible(tmp_path):
    dem = tmp_path / "low.tif"
    data = np.full((4, 4), 67, dtype="float32")
    make_dem(dem, data)
    results, _ = check_dem(str(dem))
    assert results["implausible elevations"] == 0