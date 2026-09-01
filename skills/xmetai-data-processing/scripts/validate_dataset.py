#!/usr/bin/env python3
"""Validate a local dataset and emit one bounded, machine-readable report."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from _dataset_cli import FORMATS, emit, jsonable, open_dataset


def validate(path: Path, format_name: str | None, time_name: str, frequency: str | None,
             check_values: bool = False, require_time: bool = True) -> dict[str, Any]:
    from check_time_axis import analyze

    dataset, kind = open_dataset(path, format_name)
    try:
        report: dict[str, Any] = {
            "path": str(path.resolve()),
            "format": kind,
            "valid": True,
            "dimensions": dict(dataset.sizes),
            "coordinates": sorted(dataset.coords),
            "variables": {},
            "issues": [],
        }
        for name, array in dataset.data_vars.items():
            info: dict[str, Any] = {
                "dims": list(array.dims), "shape": list(array.shape),
                "dtype": str(array.dtype),
            }
            if check_values:
                import numpy as np
                null_count = int(array.isnull().sum().compute().item())
                info["null_count"] = null_count
                if array.dtype.kind in "fc":
                    inf_count = int(np.isinf(array).sum().compute().item())
                    info["infinite_count"] = inf_count
                    if inf_count:
                        report["issues"].append(f"{name}: {inf_count} infinite values")
                if null_count:
                    report["issues"].append(f"{name}: {null_count} null values")
            report["variables"][name] = info
        if time_name in dataset.coords:
            report["time"] = analyze(dataset[time_name].values, frequency)
            if not report["time"]["monotonic_increasing"]:
                report["issues"].append(f"{time_name}: not monotonically increasing")
            if not report["time"]["unique"]:
                report["issues"].append(f"{time_name}: duplicate timestamps")
            if report["time"].get("missing_count", 0):
                report["issues"].append(f"{time_name}: missing expected timestamps")
        elif require_time:
            report["issues"].append(f"time coordinate {time_name!r} not found")
        report["valid"] = not report["issues"]
        return jsonable(report)
    finally:
        dataset.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", "-i", type=Path, required=True)
    parser.add_argument("--format", choices=FORMATS)
    parser.add_argument("--time", default="time")
    parser.add_argument("--expected-frequency")
    parser.add_argument("--check-values", action="store_true", help="Compute full null/Inf counts")
    parser.add_argument("--allow-no-time", action="store_true", help="Do not require a time coordinate")
    parser.add_argument("--output", "-o", type=Path, help="Optional JSON report path")
    args = parser.parse_args()
    if not args.input.exists():
        raise SystemExit(f"Input does not exist: {args.input}")
    emit(validate(args.input, args.format, args.time, args.expected_frequency,
                  args.check_values, not args.allow_no_time), args.output)


if __name__ == "__main__":
    main()
