import geopandas as gpd
from shapely.geometry import Point

from geodata_pipeline.obstacles import height_m, obstacle_type, summarize_obstacles


def test_obstacle_type():
    assert obstacle_type(None, '"generator:source"=>"wind"') == "wind turbine"
    assert obstacle_type(None, '"power"=>"tower"') == "power tower"
    assert obstacle_type("mast", None) == "mast"


def test_height_m():
    assert height_m('"height"=>"41"') == 41.0
    assert height_m('"height"=>"24,5"') == 24.5
    assert height_m('"height"=>"45 m"') == 45.0
    assert height_m('"height"=>"tall"') is None
    assert height_m('"operator"=>"x"') is None
    assert height_m(None) is None


def test_summarize_obstacles():
    gdf = gpd.GeoDataFrame(
        {
            "man_made": ["mast", "mast", None, None, "chimney"],
            "other_tags": [
                '"height"=>"41"',
                None,
                '"power"=>"tower"',
                '"generator:source"=>"wind","height"=>"80"',
                '"height"=>"abc"',
            ],
        },
        geometry=[Point(0, 0)] * 5,
        crs="EPSG:4326",
    )
    result = summarize_obstacles(gdf)
    assert result["mast"] == {"total": 2, "missing_height": 1}
    assert result["power tower"] == {"total": 1, "missing_height": 1}
    assert result["wind turbine"] == {"total": 1, "missing_height": 0}
    assert result["chimney"] == {"total": 1, "missing_height": 1}