"""Command-line interface."""
import argparse
import json
import sys
from .core import InputError, process_csv

def build_parser():
    p = argparse.ArgumentParser(description="Validate and package invoice CSV records.")
    p.add_argument("--input", required=True, help="Source CSV path")
    p.add_argument("--output", default="output/accepted-invoices.csv", help="Accepted CSV output")
    p.add_argument("--rejected", default="output/rejected-invoices.csv", help="Rejected CSV output")
    p.add_argument("--summary", default="output/run-summary.json", help="JSON summary output")
    p.add_argument("--log", default="output/tool.log", help="Processing log output")
    return p

def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        summary = process_csv(args.input, args.output, args.rejected, args.summary, args.log)
    except (InputError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(summary, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
