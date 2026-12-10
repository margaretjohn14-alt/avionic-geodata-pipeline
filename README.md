# Avionic Geodata Pipeline

A small command-line tool that converts, checks and prepares open geodata
(vector, raster and terrain) for map and navigation applications.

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
| 2b | Convert and reproject raster data | To do |
| 3 | Quality checks for vector data | Done |
| 4a | Obstacle summary with missing heights | Done |
| 4b | Terrain elevation for obstacles | Done |
| 5 | Flight corridor check (stretch goal) | To do |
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

# Obstacle points: masts, towers, chimneys, power towers, wind turbines
ogr2ogr -f GPKG obstacle_points.gpkg karlsruhe-regbez-latest.osm.pbf points \
  -where "man_made IN ('mast','tower','chimney') OR other_tags LIKE '%\"power\"=>\"tower\"%' OR other_tags LIKE '%\"generator:source\"=>\"wind\"%'" \
  -spat 8.2 48.7 8.95 49.15 -nln obstacles

# Power lines
ogr2ogr -f GPKG power_lines.gpkg karlsruhe-regbez-latest.osm.pbf lines \
  -where "other_tags LIKE '%\"power\"=>\"line\"%'" \
  -spat 8.2 48.7 8.95 49.15 -nln power_lines

cd ..
```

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
Read 3025 obstacles: data/obstacle_points.gpkg
chimney: 79 total, 78 without height
mast: 564 total, 485 without height
power tower: 2169 total, 2106 without height
tower: 179 total, 158 without height
wind turbine: 34 total, 27 without height
```

### Quality checks

- Implemented (vector): missing or wrong CRS, missing, empty and invalid
geometries, duplicates (same geometry, `highway` and `other_tags`), zero-length lines.

- Planned: missing height values on obstacles; raster nodata gaps, extent and
resolution mismatch, voids in terrain data.

## Data sources

Data is not stored in this repository. Download it into the `data/` folder yourself (it is excluded from Git).

| Data | Source | Status |
| --- | --- | --- |
| Roads (current test data) | OpenStreetMap extract for the Karlsruhe region (`karlsruhe-regbez-latest.osm.pbf`) from [Geofabrik](https://download.geofabrik.de/europe/germany/baden-wuerttemberg/karlsruhe-regbez.html), converted with `ogr2ogr` | In use |
| Obstacles (power lines, masts, wind turbines) | Same OpenStreetMap extract | Planned |
| Terrain | Copernicus DEM GLO-30 (about 30 m), 2 tiles (N48 E008, N49 E008), from the [AWS Open Data registry](https://registry.opendata.aws/copernicus-dem/) | In use |
| Airspaces | OpenAIP | Optional |

**Reproducibility:** the Geofabrik `-latest` file changes daily. Record your download date: `2026-12-08`.

**Attribution and licences**
- Road and obstacle data: © OpenStreetMap contributors, available under the ODbL. See [openstreetmap.org/copyright](https://www.openstreetmap.org/copyright).
- Terrain data: Copernicus DEM GLO-30, free to use under the Copernicus DEM licence. Licence terms are linked on the [dataset page](https://registry.opendata.aws/copernicus-dem/).
- Airspace data is not used yet and has its own licence. Check it before use.

## Project layout

```
avionic-geodata-pipeline/
  src/geodata_pipeline/  
    cli.py                
    check.py
    convert.py
  tests/
    test_check.py
    test_cli.py
    test_convert.py                  
  data/                   
  pyproject.toml          
  .githib/workflows/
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

**Obstacle heights.** In the same extract, 94% of the 3,025 obstacles have no valid `height` tag:

| Type | Total | Without height | Share |
| --- | --- | --- | --- |
| Chimney | 79 | 78 | 99% |
| Mast | 564 | 485 | 86% |
| Tower | 179 | 158 | 88% |
| Power tower | 2,169 | 2,106 | 97% |
| Wind turbine | 34 | 27 | 79% |
| All | 3,025 | 2,854 | 94% |

Only 16 more points contain the word "height" in any form, so the result does not depend on the tag choice. OpenStreetMap heights are not a substitute for an official obstacle database.

## Limitations

- Uses open data only. No certified aviation databases.
- Not for navigation or flight use.
- Results depend on the quality and completeness of OpenStreetMap tags,
  for example obstacle heights.
- Test data was converted through a shapefile, which truncates long text fields, so other_tags may be cut for some features.

## Licence

Code: MIT Licence, see [LICENSE](LICENSE). Data sources keep their own licences (see above).