#!/usr/bin/env python3
"""Read-only structural inspection of a local NetCDF, GRIB, or Zarr dataset."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def scalar(value: Any) -> Any:
    if hasattr(value, "item"):
        try:
            value = value.item()
        except Exception:
            pass
    return value if isinstance(value, (str, int, float, bool)) or value is None else str(value)


def open_dataset(path: Path, format_name: str | None):
    try:
        import xarray as xr
    except ImportError as exc:
        raise SystemExit("xarray is required") from exc
    kind = (format_name or ("zarr" if path.is_dir() or path.suffix == ".zarr" else path.suffix.lstrip("."))).lower()
    if kind in {"nc", "nc4", "netcdf"}:
        return xr.open_dataset(path, chunks=None), "netcdf"
    if kind in {"grib", "grb", "grib2", "grb2"}:
        return xr.open_dataset(path, engine="cfgrib", chunks=None), "grib"
    if kind == "zarr":
        return xr.open_zarr(path, chunks=None), "zarr"
    raise SystemExit(f"Unsupported format: {kind}")


def array_info(array: Any) -> dict[str, Any]:
    chunks = getattr(getattr(array, "data", None), "chunks", None)
    return {
        "dims": list(array.dims),
        "shape": list(array.shape),
        "dtype": str(array.dtype),
        "chunks": [list(part) for part in chunks] if chunks else None,
        "attrs": {key: scalar(value) for key, value in array.attrs.items()},
        "encoding": {
            key: scalar(value)
            for key, value in array.encoding.items()
            if key in {"chunks", "chunksizes", "compressor", "dtype", "_FillValue", "scale_factor", "add_offset", "calendar", "units"}
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--format", choices=("netcdf", "grib", "zarr"))
    args = parser.parse_args()
    if not args.path.exists():
        raise SystemExit(f"Path does not exist: {args.path}")
    dataset, kind = open_dataset(args.path, args.format)
    try:
        report = {
            "path": str(args.path.resolve()),
            "format": kind,
            "dimensions": dict(dataset.sizes),
            "attributes": {key: scalar(value) for key, value in dataset.attrs.items()},
            "coordinates": {name: array_info(value) for name, value in dataset.coords.items()},
            "variables": {name: array_info(value) for name, value in dataset.data_vars.items()},
        }
        for name in ("time", "lat", "lon", "level", "channel"):
            if name in dataset.coords and dataset[name].size:
                values = dataset[name].values
                report["coordinates"][name]["first"] = scalar(values[0])
                report["coordinates"][name]["last"] = scalar(values[-1])
        print(json.dumps(report, indent=2, sort_keys=True))
    finally:
        dataset.close()


if __name__ == "__main__":
    main()
