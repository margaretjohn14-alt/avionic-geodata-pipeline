import geopandas as gpd

def check_gdf(gdf, expected_crs="EPSG:32632"):
    geom = gdf.geometry
    missing = geom.isna()
    geom = geom[~missing]

    # A duplicate needd the same geometry and the same tags
    key = geom.to_wkb(hex=True)
    for col in ("highway", "other_tags"):
        if col in gdf.columns:
            key = key + "|" + gdf.loc[geom.index, col].fillna("").astype(str)


    return {
        "wrong or missing CRS": int(gdf.crs is None or gdf.crs != expected_crs),
        "missing geometries": int(missing.sum()),
        "empty geometries": int(geom.is_empty.sum()),
        "invalid geometries": int((~geom.is_valid).sum()),
        "duplicate geometries": int(key.duplicated().sum()),
        "zero-length lines": int(((geom.length == 0) & ~geom.is_empty).sum()),
    }

def check(input_path, expected_crs="EPSG:32632"):
    gdf = gpd.read_file(input_path)
    return len(gdf), check_gdf(gdf, expected_crs)


