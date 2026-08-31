#!/usr/bin/env python3
"""Read a local dataset's time coordinate and report ordering, duplicates, and gaps."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def open_dataset(path: Path, format_name: str | None):
    try:
        import xarray as xr
    except ImportError as exc:
        raise SystemExit("xarray is required") from exc

    kind = (format_name or ("zarr" if path.is_dir() or path.suffix == ".zarr" else path.suffix.lstrip("."))).lower()
    if kind in {"nc", "nc4", "netcdf"}:
        return xr.open_dataset(path, chunks=None)
    if kind in {"grib", "grb", "grib2", "grb2"}:
        return xr.open_dataset(path, engine="cfgrib", chunks=None)
    if kind == "zarr":
        return xr.open_zarr(path, chunks=None)
    raise SystemExit(f"Unsupported format: {kind}")


def analyze(values: Any, expected_frequency: str | None) -> dict[str, Any]:
    try:
        import pandas as pd
    except ImportError as exc:
        raise SystemExit("pandas is required") from exc

    times = pd.DatetimeIndex(pd.to_datetime(values))
    duplicates = times[times.duplicated(keep=False)].unique()
    deltas = times.to_series().diff().dropna()
    report: dict[str, Any] = {
        "count": len(times),
        "first": str(times[0]) if len(times) else None,
        "last": str(times[-1]) if len(times) else None,
        "monotonic_increasing": bool(times.is_monotonic_increasing),
        "unique": bool(times.is_unique),
        "duplicate_count": len(duplicates),
        "duplicate_examples": [str(value) for value in duplicates[:10]],
    }
    if not deltas.empty:
        report["most_common_delta"] = str(deltas.mode().iloc[0])
        report["minimum_delta"] = str(deltas.min())
        report["maximum_delta"] = str(deltas.max())
    if expected_frequency and len(times):
        expected = pd.date_range(times.min(), times.max(), freq=expected_frequency)
        actual = pd.DatetimeIndex(times.unique()).sort_values()
        missing = expected.difference(actual)
        unexpected = actual.difference(expected)
        report.update(
            expected_frequency=expected_frequency,
            expected_count=len(expected),
            missing_count=len(missing),
            missing_examples=[str(value) for value in missing[:10]],
            unexpected_count=len(unexpected),
            unexpected_examples=[str(value) for value in unexpected[:10]],
        )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--format", choices=("netcdf", "grib", "zarr"))
    parser.add_argument("--time", default="time", help="Time coordinate name")
    parser.add_argument("--expected-frequency", help="Pandas frequency such as 1h, 6h, or 1D")
    args = parser.parse_args()
    if not args.path.exists():
        raise SystemExit(f"Path does not exist: {args.path}")
    dataset = open_dataset(args.path, args.format)
    try:
        if args.time not in dataset.coords:
            raise SystemExit(f"Coordinate {args.time!r} not found")
        print(json.dumps(analyze(dataset[args.time].values, args.expected_frequency), indent=2))
    finally:
        dataset.close()


if __name__ == "__main__":
    main()
