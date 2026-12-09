import argparse
from geodata_pipeline.convert import convert
import sys
from geodata_pipeline.check import check

def build_parser():
    parser = argparse.ArgumentParser(
        prog="geodata", description="Convert and check geodata."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    convert = sub.add_parser("convert", help="Convert and reproject a file")
    convert.add_argument("input")
    convert.add_argument("output")
    convert.add_argument("--crs", default="EPSG:32632")

    check = sub.add_parser("check", help="Run quality checks on a file")
    check.add_argument("input")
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

if __name__ == "__main__":
    main()