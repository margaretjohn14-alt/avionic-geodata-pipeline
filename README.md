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
| 4 | Obstacle layer with terrain elevation | To do |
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

Run these commands from the project folder. They download an OpenStreetMap extract for the Karlsruhe region and cut the roads around Karlsruhe and Pforzheim into a shapefile.

```bash
mkdir -p data
cd data
wget https://download.geofabrik.de/europe/germany/baden-wuerttemberg/karlsruhe-regbez-latest.osm.pbf
ogr2ogr -f "ESRI Shapefile" roads.shp karlsruhe-regbez-latest.osm.pbf lines \
  -where "highway IS NOT NULL" -spat 8.2 48.7 8.95 49.15
cd ..
```

- `lines` is the layer in the OSM file that holds roads and other line features.
- `-where "highway IS NOT NULL"` keeps only roads and paths.
- `-spat 8.2 48.7 8.95 49.15` cuts a box (west, south, east, north) around Karlsruhe and Pforzheim.
- The `data/` folder is not tracked by Git.

### Convert and check

```bash
geodata convert data/roads.shp data/roads.gpkg      # default CRS: EPSG:32632
geodata check data/roads.gpkg
```

Example output on the Karlsruhe extract:

```
Checked 223527 features: data/roads.gpkg
OK   wrong or missing CRS: 0
OK   missing geometries: 0
OK   empty geometries: 0
OK   invalid geometries: 0
OK   duplicate geometries: 0
OK   zero-length lines: 0
```

`geodata check` exits with code 1 if any check fails, so it can be used in CI.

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
| Terrain | Copernicus DEM (30 m) or SRTM | Planned |
| Airspaces | OpenAIP | Optional |

**Reproducibility:** the Geofabrik `-latest` file changes daily. Record your download date: `2026-12-08`.

**Attribution and licences**
- OpenStreetMap data: © OpenStreetMap contributors, licensed under the ODbL.
- Terrain and airspace data have their own licences. Check them before reusing results.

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

- On the Karlsruhe region extract (223,527 road segments) all checks pass. A first version flagged 20 duplicates, which were indoor ways stacked on different levels. The rule now compares geometry, `highway` and `other_tags`.

## Limitations

- Uses open data only. No certified aviation databases.
- Not for navigation or flight use.
- Results depend on the quality and completeness of OpenStreetMap tags,
  for example obstacle heights.
- Test data was converted through a shapefile, which truncates long text fields, so other_tags may be cut for some features.

## Licence

Code: MIT Licence, see [LICENSE](LICENSE). Data sources keep their own licences (see above).