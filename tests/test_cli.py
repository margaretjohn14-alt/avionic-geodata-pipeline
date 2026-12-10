from geodata_pipeline.cli import build_parser


def test_parser_accepts_convert():
    args = build_parser().parse_args(["convert", "a.shp", "b.gpkg"])
    assert args.command == "convert"
    assert args.crs == "EPSG:32632"

def test_parser_accepts_check():
    args = build_parser().parse_args(["check", "a.gpkg"])
    assert args.command == "check"


def test_parser_accepts_obstacles():
    args = build_parser().parse_args(["obstacles", "a.gpkg"])
    assert args.command == "obstacles"