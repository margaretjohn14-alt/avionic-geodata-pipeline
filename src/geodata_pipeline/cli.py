import argparse
from geodata_pipeline.convert import convert
import sys
from geodata_pipeline.check import check
from geodata_pipeline.obstacles import obstacle_report
from geodata_pipeline.dem import check_dem, elevate
from geodata_pipeline.raster import reproject_raster


def build_parser():
    parser = argparse.ArgumentParser(
        prog="geodata", description="Convert and check geodata."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    convert_cmd = sub.add_parser("convert", help="Convert and reproject a file")
    convert_cmd.add_argument("input")
    convert_cmd.add_argument("output")
    convert_cmd.add_argument("--crs", default="EPSG:32632")

    check_cmd = sub.add_parser("check", help="Run quality checks on a file")
    check_cmd.add_argument("input")

    obstacles_cmd = sub.add_parser("obstacles", help="Count obstacles and missing heights")
    obstacles_cmd.add_argument("input")
    
    checkdem_cmd = sub.add_parser("check-dem", help="Run quality checks on a DEM")
    checkdem_cmd.add_argument("input")

    elevate_cmd = sub.add_parser("elevate", help="Add ground and top elevation to obstacle points")
    elevate_cmd.add_argument("points")
    elevate_cmd.add_argument("dem")
    elevate_cmd.add_argument("output")
    
    reproject_cmd = sub.add_parser("reproject-raster", help="Reproject a raster to another CRS")
    reproject_cmd.add_argument("input")
    reproject_cmd.add_argument("output")
    reproject_cmd.add_argument("--crs", default="EPSG:32632")
    reproject_cmd.add_argument(
        "--resampling", default="bilinear", choices=["nearest", "bilinear", "cubic"]
    )
    return parser

def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "convert":
        n = convert(args.input, args.output, args.crs)
        print(f"Converted {n} features to {args.crs}: {args.output}")  
    elif args.command == "check":
        n, results = check(args.input)
        print(f"Checked {n} features: {args.input}")
        failed = False
        for name, count in results.items():
            status = "OK  " if count == 0 else "FAIL"
            print(f"{status} {name}: {count}")
            failed = failed or count > 0
        sys.exit(1 if failed else 0)
    elif args.command == "obstacles":
        n, summary = obstacle_report(args.input)
        print(f"Read {n} obstacles: {args.input}")
        for kind, s in sorted(summary.items()):
            print(f"{kind}: {s['total']} total, {s['missing_height']} without height")
    elif args.command == "check-dem":
        results, info = check_dem(args.input)
        print(f"Checked DEM: {args.input}")
        print(f"min {info['min']}, max {info['max']}, pixel size {info['pixel_size']}")
        failed = False
        for name, count in results.items():
            status = "OK  " if count == 0 else "FAIL"
            print(f"{status} {name}: {count}")
            failed = failed or count > 0
        sys.exit(1 if failed else 0)
    elif args.command == "elevate":
        stats = elevate(args.points, args.dem, args.output)
        for name, value in stats.items():
            print(f"{name}: {value}")
    elif args.command == "reproject-raster":
        width, height = reproject_raster(args.input, args.output, args.crs, args.resampling)
        print(f"Reprojected to {args.crs}: {args.output} ({width} x {height} pixels)")

if __name__ == "__main__":
    main()