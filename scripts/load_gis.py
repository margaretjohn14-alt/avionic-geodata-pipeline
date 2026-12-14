import os

import geopandas as gpd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

url = URL.create(
    "postgresql+psycopg2",
    username="postgres",
    password=os.environ["PGPASSWORD"],
    host="localhost",
    port=5432,
    database="postgres",
)
engine = create_engine(url)

for path, table in [
    ("data/obstacles_elevation.gpkg", "obstacles"),
    ("data/power_lines.gpkg", "power_lines"),
]:
    gdf = gpd.read_file(path)
    gdf.to_postgis(table, engine, if_exists="replace", index=False)
    print(f"{table}: {len(gdf)} rows")
