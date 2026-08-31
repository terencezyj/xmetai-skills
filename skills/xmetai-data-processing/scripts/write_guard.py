#!/usr/bin/env python3
"""Validate explicit dataset mutation intent; this script performs no mutation."""

from __future__ import annotations

import argparse
from pathlib import Path


OPERATIONS = {"write", "append", "overwrite", "merge", "rechunk", "repair", "coordinate-update"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--operation", required=True, choices=sorted(OPERATIONS))
    parser.add_argument("--input", type=Path, action="append", default=[])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--allow-write", action="store_true")
    parser.add_argument("--allow-in-place", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    parser.add_argument("--ack", help="Must equal I-understand-this-mutates-data")
    args = parser.parse_args()

    inputs = [path.expanduser().resolve() for path in args.input]
    output = args.output.expanduser().resolve()
    if not args.allow_write or args.ack != "I-understand-this-mutates-data":
        raise SystemExit("Refusing mutation without --allow-write and the exact --ack value")
    if output in inputs and not args.allow_in_place:
        raise SystemExit("Refusing in-place mutation without --allow-in-place")
    if output.exists() and args.operation != "append" and not args.allow_overwrite:
        raise SystemExit(f"Destination exists: {output}; pass --allow-overwrite only when authorized")
    if args.operation == "append" and not output.exists():
        raise SystemExit(f"Append destination does not exist: {output}")
    print(f"Guard passed for {args.operation}: {output}. No data was changed.")


if __name__ == "__main__":
    main()
