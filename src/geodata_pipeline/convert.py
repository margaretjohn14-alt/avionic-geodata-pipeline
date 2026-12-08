import geopandas as gpd

def convert(input_path, output_path, crs="EPSG:32632"):
    """Read a vector file, reproject it, and write it as GeoPackage."""
    gdf = gpd.read_file(input_path)

    if gdf.crs is None:
        raise ValueError(f"{input_path} has no CRS. Cannot reproject.")

    gdf = gdf.to_crs(crs)
    gdf.to_file(output_path, driver="GPKG")
    return len(gdf)

