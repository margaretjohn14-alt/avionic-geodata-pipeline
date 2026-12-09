# Avionic Geodata Pipeline

A small command-line tool that converts, checks and prepares open geodata
(vector, raster and terrain) for map and navigation applications.

Inspired by public information on avionic map systems. 

![tests](https://github.com/margaretjohn14-alt/avionic-geodata pipeline/actions/workflows/ci.yml/badge.svg)

## Why this project

Navigation and moving-map software depends on clean, consistent geodata.
This tool automates the steps that come before: converting formats,
reprojecting to one coordinate system, checking data quality, and combining
obstacles with terrain.

## Status

| Step | Topic |
| --- | --- |
| 1 | Project setup and CLI skeleton | 
| 2 | Convert and reproject vector and raster data | 
| 3 | Quality checks and reports | 
| 4 | Obstacle layer with terrain elevation | 
| 5 | Flight corridor check (stretch goal) | 
| 6 | CI pipeline and documentation |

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

The command skeleton is in place. T

```bash
# Convert and reproject a file (default CRS: EPSG:32632, UTM zone 32N)
geodata convert data/roads.shp data/roads.gpkg --crs EPSG:32632

# Run quality checks on a file
geodata check data/roads.gpkg
```

### Planned quality checks

- Vector: missing or wrong CRS, invalid or empty geometries, duplicates,
  missing height values on obstacles
- Raster: nodata gaps, extent and resolution mismatch, voids in terrain data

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
  src/geodata_pipeline/   Python package
    cli.py                Command-line interface
  tests/                  Tests (pytest)
  data/                   Local data, not tracked by Git
  pyproject.toml          Project and build configuration
```

## Development

```bash
conda activate geodata
pytest -q
```
## Findings

- On the Karlsruhe region extract (223,527 road segments) all checks pass. A first version  flagged 20 duplicates, which were indoor ways stacked on different levels. The rule now compares geometry, highway and other_tags.

## Limitations

- Uses open data only. No certified aviation databases.
- Not for navigation or flight use.
- Results depend on the quality and completeness of OpenStreetMap tags,
  for example obstacle heights.

## Licence

Code: MIT Licence, see [LICENSE](LICENSE). Data sources keep their own licences (see above).