import rasterio
from rasterio.warp import Resampling, calculate_default_transform, reproject

NODATA_DEFAULT = -9999


def reproject_raster(input_path, output_path, crs="EPSG:32632", resampling="bilinear"):
    """Reproject a raster to another CRS and write a GeoTIFF. Returns (width, height)."""
    with rasterio.open(input_path) as src:
        if src.crs is None:
            raise ValueError("input raster has no CRS")

        nodata = src.nodata if src.nodata is not None else NODATA_DEFAULT
        transform, width, height = calculate_default_transform(
            src.crs, crs, src.width, src.height, *src.bounds
        )
        profile = {
            "driver": "GTiff",
            "dtype": src.dtypes[0],
            "count": src.count,
            "crs": crs,
            "transform": transform,
            "width": width,
            "height": height,
            "nodata": nodata,
            "compress": "deflate",
        }
        with rasterio.open(output_path, "w", **profile) as dst:
            for i in range(1, src.count + 1):
                reproject(
                    source=rasterio.band(src, i),
                    destination=rasterio.band(dst, i),
                    src_transform=src.transform,
                    src_crs=src.crs,
                    src_nodata=src.nodata,
                    dst_transform=transform,
                    dst_crs=crs,
                    dst_nodata=nodata,
                    resampling=Resampling[resampling],
                )
    return width, height