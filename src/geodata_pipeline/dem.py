import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.crs import CRS

from geodata_pipeline.obstacles import height_m

# to handle NaN and declared NoData Values. Check must work on other files as the tiles have none declared.
def check_dem(path, expected_crs="EPSG:4326", min_ok=-100.0, max_ok=3000.0):
    with rasterio.open(path) as src:
        wanted = CRS.from_user_input(expected_crs).to_epsg() #Uses EPSG codes
        wrong_crs = src.crs is None or src.crs.to_epsg() != wanted 
        data = src.read(1)
        nodata = src.nodata
        pixel_size = src.res

    invalid = np.isnan(data)
    if nodata is not None and not np.isnan(nodata):
        invalid |= data == nodata

    valid = data[~invalid]

    results = {
        "wrong or missing CRS": int(wrong_crs),
        "NaN or NoData cells": int(invalid.sum()),
        "implausible elevations": int(((valid < min_ok) | (valid > max_ok)).sum()),
    }
    info = {
        "min": float(valid.min()) if valid.size else None,
        "max": float(valid.max()) if valid.size else None,
        "pixel_size": pixel_size,
    }

    return results, info

# To decide which points are inside the raster bounds and sets the others to NaN. 
def sample_elevation(gdf, dem_path):
    with rasterio.open(dem_path) as src:
        if gdf.crs is None or gdf.crs.to_epsg() !=  src.crs.to_epsg():
            raise ValueError("Points and DEM must use the same CRS.")

        x = gdf.geometry.x.to_numpy() #Longitude
        y = gdf.geometry.y.to_numpy() #Latitude
        left, bottom, right, top = src.bounds
        inside = (x >= left) & (x <= right) & (y >= bottom) & (y <= top)

        values = np.full(len(gdf), np.nan)
        if inside.any():
            coords = list(zip(x[inside], y[inside]))
            sampled = np.array([v[0] for v in src.sample(coords)], dtype="float64")
            values[inside] = sampled

        nodata = src.nodata

    if nodata is not None and not np.isnan(nodata):
        values[values == nodata] = np.nan
    return pd.Series(values, index=gdf.index)

def elevate(points_path, dem_path, output_path):
    gdf = gpd.read_file(points_path)
    gdf["ground_elev_m"] = sample_elevation(gdf, dem_path)
    gdf["height_m"] = [height_m(t) for t in gdf["other_tags"]]
    gdf["top_elev_est_m"] = gdf["ground_elev_m"] + gdf["height_m"]
    gdf.to_file(output_path, driver="GPKG")
    return {
        "points": len(gdf),
        "outside DEM": int(gdf["ground_elev_m"].isna().sum()),
        "with ground elevation": int(gdf["ground_elev_m"].notna().sum()),
        "with top elevation (estimate)": int(gdf["top_elev_est_m"].notna().sum()),
    }


