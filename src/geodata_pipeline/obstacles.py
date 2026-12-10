import re

import geopandas as gpd

_HEIGHT = re.compile(r'"height"=>"\s*(\d+(?:[.,]\d+)?)')


def obstacle_type(man_made, other_tags):
    tags = other_tags if isinstance(other_tags, str) else ""
    if '"generator:source"=>"wind"' in tags:
        return "wind turbine"
    if '"power"=>"tower"' in tags:
        return "power tower"
    if isinstance(man_made, str) and man_made:
        return man_made
    return "other"


def height_m(other_tags):
    if not isinstance(other_tags, str):
        return None
    match = _HEIGHT.search(other_tags)
    if match is None:
        return None
    return float(match.group(1).replace(",", "."))


def summarize_obstacles(gdf):
    summary = {}
    for man_made, tags in zip(gdf["man_made"], gdf["other_tags"]):
        entry = summary.setdefault(
            obstacle_type(man_made, tags), {"total": 0, "missing_height": 0}
        )
        entry["total"] += 1
        if height_m(tags) is None:
            entry["missing_height"] += 1
    return summary


def obstacle_report(input_path):
    gdf = gpd.read_file(input_path)
    return len(gdf), summarize_obstacles(gdf)