import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin

from geodata_pipeline.raster import reproject_raster


def make_raster(path, crs="EPSG:4326"):
    data = np.arange(16, dtype="float32").reshape(4, 4) * 10 + 100   # values 100..250
    with rasterio.open(
        path, "w", driver="GTiff", height=4, width=4, count=1,
        dtype="float32", crs=crs, transform=from_origin(8.0, 49.0, 0.25, 0.25),
    ) as dst:
        dst.write(data, 1)


def test_reproject_changes_crs(tmp_path):
    src, out = tmp_path / "in.tif", tmp_path / "out.tif"
    make_raster(src)
    reproject_raster(src, out, "EPSG:32632")
    with rasterio.open(out) as r:
        assert r.crs.to_epsg() == 32632
        assert r.count == 1
        assert r.nodata == -9999
        vals = r.read(1)
        valid = vals[vals != -9999]
        assert valid.size > 0
        assert valid.min() >= 100 and valid.max() <= 250


def test_reproject_without_crs_fails(tmp_path):
    src = tmp_path / "in.tif"
    make_raster(src, crs=None)
    with pytest.raises(ValueError):
        reproject_raster(src, tmp_path / "out.tif")