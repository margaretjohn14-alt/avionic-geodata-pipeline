# Avionic Geodata Pipeline

A small command-line tool that converts and checks open vector data, checks terrain data, and combines obstacles with terrain elevation, as a basis for map and navigation applications.

Inspired by public information on avionic map systems. 

![tests](https://github.com/margaretjohn14-alt/avionic-geodata-pipeline/actions/workflows/ci.yml/badge.svg)

## Why this project

Navigation and moving-map software depends on clean, consistent geodata.
This tool automates the steps that come before: converting formats,
reprojecting to one coordinate system, checking data quality, and combining
obstacles with terrain.

## Status

| Step | Topic | Status |
| --- | --- | --- |
| 1 | Project setup and CLI | Done |
| 2 | Convert and reproject vector data | Done |
| 2b | Convert and reproject raster data | Done |
| 3 | Quality checks for vector data | Done |
| 4a | Obstacle summary with missing heights | Done |
| 4b | Terrain elevation for obstacles | Done |
| 5 | Corridor query (straight line, PostGIS) | Done |
| 6 | CI pipeline and documentation | CI done |

## Install

Requires conda (Miniforge) because GDAL is easiest to install from conda-forge.

```bash
conda create -n geodata python=3.12 gdal rasterio geopandas pyogrio pytest -c conda-forge
conda activate geodata
git clone https://github.com/margaretjohn14-alt/avionic-geodata-pipeline.git
cd avionic-geodata-pipeline
pip install -e .
```

Check the installation:

```bash
geodata --help
```

## Usage

### Prepare the test data

Run these commands from the project folder. Download `karlsruhe-regbez-latest.osm.pbf` from the Geofabrik page linked below into `data/`. The box covers Karlsruhe and Pforzheim (west, south, east, north).

```bash
mkdir -p data
cd data

# Roads
ogr2ogr -f "ESRI Shapefile" roads.shp karlsruhe-regbez-latest.osm.pbf lines \
  -where "highway IS NOT NULL" -spat 8.2 48.7 8.95 49.15

# Obstacle points: masts, towers, chimneys, power towers, wind turbines (known false positives excluded)
ogr2ogr -f GPKG obstacle_points.gpkg karlsruhe-regbez-latest.osm.pbf points \
  -where "(man_made IN ('mast','tower','chimney') OR other_tags LIKE '%\"power\"=>\"tower\"%' OR other_tags LIKE '%\"generator:source\"=>\"wind\"%') AND (other_tags IS NULL OR (other_tags NOT LIKE '%\"tower:type\"=>\"clothesline\"%' AND other_tags NOT LIKE '%\"tower:type\"=>\"diving\"%' AND other_tags NOT LIKE '%\"tower:type\"=>\"artwork\"%' AND other_tags NOT LIKE '%\"tower:type\"=>\"staircase\"%'))" \
  -spat 8.2 48.7 8.95 49.15 -nln obstacles
  
# Power lines
ogr2ogr -f GPKG power_lines.gpkg karlsruhe-regbez-latest.osm.pbf lines \
  -where "other_tags LIKE '%\"power\"=>\"line\"%'" \
  -spat 8.2 48.7 8.95 49.15 -nln power_lines

cd ..
```
### Reproject a raster

```bash
geodata reproject-raster data/dem/dem.vrt data/dem_utm32.tif
```

The default CRS is EPSG:32632 and the default resampling is `bilinear`, which suits continuous data such as elevation. Use `--resampling nearest` for classes such as land cover.

```bash
geodata reproject-raster landcover.tif landcover_utm32.tif --resampling nearest
```

Reprojection resamples the values (the minimum elevation of the example DEM moves from 67.4 m to 70.3 m). Elevation sampling for obstacles therefore uses the original DEM.

Download the terrain tiles (Copernicus DEM, two tiles) and combine them into one virtual raster:

```bash
mkdir -p data/dem
cd data/dem
wget https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N48_00_E008_00_DEM/Copernicus_DSM_COG_10_N48_00_E008_00_DEM.tif
wget https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N49_00_E008_00_DEM/Copernicus_DSM_COG_10_N49_00_E008_00_DEM.tif
gdalbuildvrt dem.vrt *.tif
cd ../..
```

Each layer is extracted in its own command, because a spatial filter on the points layer can also affect other layers in one call.

### Convert, check and summarise obstacles

```bash
geodata convert data/roads.shp data/roads.gpkg      # default CRS: EPSG:32632
geodata check data/roads.gpkg
geodata obstacles data/obstacle_points.gpkg
```

Example output of `geodata obstacles`:

```
Read 2952 obstacles: data/obstacle_points.gpkg

chimney: 79 total, 78 without height
mast: 500 total, 421 without height
power tower: 2169 total, 2106 without height
tower: 170 total, 150 without height
wind turbine: 34 total, 27 without height
```

### Quality checks

- Implemented (terrain): CRS, NaN and implausible elevation values (`geodata check-dem`).

- Planned: raster nodata gaps, extent and resolution mismatch.

## Data sources

Data is not stored in this repository. Download it into the `data/` folder yourself (it is excluded from Git).

| Data | Source | Status |
| --- | --- | --- |
| Roads (current test data) | OpenStreetMap extract for the Karlsruhe region (`karlsruhe-regbez-latest.osm.pbf`) from [Geofabrik](https://download.geofabrik.de/europe/germany/baden-wuerttemberg/karlsruhe-regbez.html), converted with `ogr2ogr` | In use |
| Obstacles (power lines, masts, wind turbines) | Same OpenStreetMap extract | In use |
| Terrain | Copernicus DEM GLO-30 (about 30 m), 2 tiles (N48 E008, N49 E008), from the [AWS Open Data registry](https://registry.opendata.aws/copernicus-dem/) | In use |
| Airspaces | OpenAIP | Optional |

**Reproducibility:** the Geofabrik `-latest` file changes daily. Record your download date: `2026-12-08`.

**Attribution and licences**
- Road and obstacle data: © OpenStreetMap contributors, available under the ODbL. See [openstreetmap.org/copyright](https://www.openstreetmap.org/copyright).
- Terrain data: produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30. Licence: [Licence for the use of the Copernicus WorldDEM-30](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf).
- Airspace data is not used yet and has its own licence. Check it before use.

## Project layout

```
avionic-geodata-pipeline/
  scripts/
    load_gis.py
  sql/
    queries.sql
  src/geodata_pipeline/  
    cli.py                
    check.py
    convert.py
    dem.py
    obstacles.py
  tests/
    test_check.py
    test_cli.py
    test_convert.py
    test_dem.py
    test_obstacles.py                  
  data/                   
  pyproject.toml          
  .githib/workflows/.
  README.md
```

## Development

```bash
conda activate geodata
pip install -e ".[dev]"
pytest -q
```

## Findings

**Quality checks (roads).** On the Karlsruhe region extract (223,527 road segments) all checks pass. A first version flagged 20 duplicates, which were indoor ways stacked on different levels. The rule now compares geometry, `highway` and `other_tags`.

**Obstacle heights.** 
Before counting, 73 known false positives were removed during extraction (40 clothesline poles, 24 artworks, 8 diving towers, 1 staircase). About 200 lighting masts stay in the data because their height is unknown, so some small structures are still included.
In the same extract, 94% of the 2,952 obstacles have no valid `height` tag:

| Type | Total | Without height | Share |
| --- | --- | --- | --- |
| Chimney | 79 | 78 | 99% |
| Mast | 500 | 421 | 84% |
| Tower | 170 | 150 | 88% |
| Power tower | 2,169 | 2,106 | 97% |
| Wind turbine | 34 | 27 | 79% |
| All | 2,952 | 2,782 | 94% |

Only 170 of the 2,952 obstacles have a height, so most of the layer cannot be ranked by height.

## PostGIS 

Loads the obstacle and power line layers into PostGIS and runs example queries.

    read -s -p "Choose a throwaway DB password: " DBPASS; export DBPASS; echo
    docker run --name geodb -e POSTGRES_PASSWORD="$DBPASS" -p 127.0.0.1:5432:5432 -d postgis/postgis
    export PGPASSWORD="$DBPASS"
    pip install -e ".[postgis]"
    python scripts/load_postgis.py
    docker exec -i geodb psql -U postgres < sql/queries.sql

The queries in `sql/queries.sql`:
1. Obstacle count per type and how many have no height. 
2. Obstacles within 2 km of Karlsruhe centre, nearest first.
3. The 10 highest estimated obstacle tops (height above sea level).
4. Obstacles within 1 km of the straight line Karlsruhe to Pforzheim.

Notes:
- Distances use `geography` casts, so they are in metres.
- The corridor is a straight line between the two city centres, not a flight route.
- Query 3 ranks by height above sea level, so hilltop structures come first. Only
  obstacles with a known height can appear (about 6% of the layer).

## Limitations

- Most obstacles have no height. Only 170 of 2,952 (5.8%) have a valid `height` tag, so height results cover only these.
- The obstacle layer is not fully clean. Known false positives are removed (clothesline, artwork, diving, staircase), but about 200 lighting masts stay because their height is unknown.
- The DEM is a surface model. It includes buildings and trees, so `top_elev_est_m` is only an estimate.
- The corridor is a straight line between two city centres, not a flight route.
- Test data was converted through a shapefile, which truncates long text fields, so other_tags may be cut for some features.

## Licence

Code: MIT Licence, see [LICENSE](LICENSE). Data sources keep their own licences (see above).