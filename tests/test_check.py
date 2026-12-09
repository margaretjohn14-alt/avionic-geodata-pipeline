import geopandas as gpd
from shapely.geometry import LineString

from geodata_pipeline.check import check_gdf

LINE = LineString([(0,0), (10, 0)])

def test_clean_data_has_no_problem():
    gdf = gpd.GeoDataFrame(
        geometry=[LINE, LineString([(0,1), (10, 1)])], crs="EPSG:32632"
    )
    results = check_gdf(gdf)
    assert all(v == 0 for v in results.values()), results

def test_duplicate_and_empty_are_found():
    gdf = gpd.GeoDataFrame(
        geometry=[LINE, LINE, LineString()], crs="EPSG:32632"
    )
    results = check_gdf(gdf)
    assert results["duplicate geometries"] == 1
    assert results["empty geometries"] == 1

def test_wrong_crs_is_found():
    gdf = gpd.GeoDataFrame(
        geometry=[LINE], crs="EPSG:4326"
    )

    assert check_gdf(gdf)["wrong or missing CRS"] == 1

def test_same_geometry_different_tags_is_not_duplicate():
    gdf = gpd.GeoDataFrame(
        {
            "highway": ["steps", "steps"],
            "other_tags": ['"level"=>"0"', '"level"=>"1"'],
        },
        geometry=[LINE, LINE],
        crs = "EPSG:32632",
    )
    assert check_gdf(gdf)["duplicate geometries"] == 0

def test_same_geometry_same_tags_is_duplicate():
    gdf = gpd.GeoDataFrame(
        {
            "highway": ["steps", "steps"],       
            "other_tags": ['"level"=>"0"', '"level"=>"0"'],
        },
        geometry=[LINE, LINE],
        crs = "EPSG:32632",
    )

    assert check_gdf(gdf)["duplicate geometries"] == 1






