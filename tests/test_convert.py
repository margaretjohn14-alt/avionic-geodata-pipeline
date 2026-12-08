import geopandas as gpd
import pytest
from shapely.geometry import Point

from geodata_pipeline.convert import convert


def make_points(crs):
    return gpd.GeoDataFrame(
        {"name": ["a", "b"]},
        geometry=[Point(8.40, 49.00), Point(8.70, 48.89)],
        crs=crs,
    )


def test_convert_reprojects(tmp_path):
    src = tmp_path / "in.shp"
    dst = tmp_path / "out.gpkg"
    make_points("EPSG:4326").to_file(src)

    n = convert(str(src), str(dst), "EPSG:32632")

    out = gpd.read_file(dst)
    assert n == 2
    assert len(out) == 2
    assert out.crs.to_epsg() == 32632
    assert out.geometry.x.iloc[0] > 100000  # metres, not degrees


def test_convert_without_crs_raises(tmp_path):
    src = tmp_path / "nocrs.shp"
    dst = tmp_path / "out.gpkg"
    make_points(None).to_file(src)

    with pytest.raises(ValueError):
        convert(str(src), str(dst))