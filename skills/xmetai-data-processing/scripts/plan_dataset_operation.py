#!/usr/bin/env python3
"""Create a deterministic dry-run plan for a dataset operation; never mutate data."""

from __future__ import annotations

import argparse
from pathlib import Path

from _dataset_cli import emit


OPERATIONS = ("convert", "merge", "split-year", "statistics", "quality-check")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--operation", required=True, choices=OPERATIONS)
    parser.add_argument("--input", "-i", type=Path, action="append", required=True)
    parser.add_argument("--output", "-o", type=Path)
    parser.add_argument("--parameter", action="append", default=[], help="Record KEY=VALUE; may repeat")
    parser.add_argument("--report", type=Path, help="Optional JSON plan path")
    args = parser.parse_args()
    missing = [str(path) for path in args.input if not path.exists()]
    if missing:
        raise SystemExit(f"Inputs do not exist: {missing}")
    if args.operation != "quality-check" and args.output is None:
        raise SystemExit(f"--output is required for {args.operation}")
    parameters = {}
    for item in args.parameter:
        if "=" not in item:
            raise SystemExit(f"Parameter must be KEY=VALUE, got {item!r}")
        key, value = item.split("=", 1)
        parameters[key] = value
    output = args.output.expanduser().resolve() if args.output else None
    hazards = []
    if output and output.exists():
        hazards.append("destination exists; explicit overwrite authorization is required")
    if output and output in [path.expanduser().resolve() for path in args.input]:
        hazards.append("destination equals an input; explicit in-place authorization is required")
    emit({
        "dry_run": True, "operation": args.operation,
        "inputs": [str(path.expanduser().resolve()) for path in args.input],
        "output": str(output) if output else None, "parameters": parameters,
        "hazards": hazards,
        "acceptance_checks": ["reopen output", "validate schema and coordinates", "validate time coverage", "compare representative values"],
        "rollback": "retain inputs and remove or quarantine the new destination if validation fails",
    }, args.report)


if __name__ == "__main__":
    main()

