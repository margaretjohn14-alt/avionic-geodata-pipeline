from geodata_pipeline.cli import build_parser


def test_parser_accepts_convert():
    args = build_parser().parse_args(["convert", "a.shp", "b.gpkg"])
    assert args.command == "convert"
    assert args.crs == "EPSG:32632"