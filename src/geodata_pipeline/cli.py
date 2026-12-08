import argparse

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
        print(f"convert {args.input} -> {args.output} ({args.crs})")  # TODO
    elif args.command == "check":
        print(f"check {args.input}")

if __name__ == "__main__":
    main()