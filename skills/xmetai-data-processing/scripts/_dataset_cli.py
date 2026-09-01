"""Shared, non-public helpers for the data-processing command-line tools."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


FORMATS = ("netcdf", "grib", "zarr")


def infer_format(path: Path, explicit: str | None = None) -> str:
    if explicit:
        return explicit
    if path.is_dir() or path.suffix.lower() == ".zarr":
        return "zarr"
    if path.suffix.lower() in {".nc", ".nc4", ".netcdf"}:
        return "netcdf"
    if path.suffix.lower() in {".grib", ".grb", ".grib2", ".grb2"}:
        return "grib"
    raise ValueError(f"Cannot infer dataset format from {path}; pass --format")


def open_dataset(path: Path, format_name: str | None = None):
    try:
        import xarray as xr
    except ImportError as exc:
        raise SystemExit("xarray is required") from exc
    kind = infer_format(path, format_name)
    if kind == "netcdf":
        return xr.open_dataset(path, chunks=None), kind
    if kind == "grib":
        return xr.open_dataset(path, engine="cfgrib", chunks=None), kind
    return xr.open_zarr(path, chunks=None), kind


def jsonable(value: Any) -> Any:
    if hasattr(value, "item"):
        try:
            value = value.item()
        except Exception:
            pass
    if isinstance(value, dict):
        return {str(key): jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(item) for item in value]
    return value if isinstance(value, (str, int, float, bool)) or value is None else str(value)


def emit(report: dict[str, Any], output: Path | None = None) -> None:
    text = json.dumps(jsonable(report), indent=2, sort_keys=True) + "\n"
    if output is None:
        print(text, end="")
    else:
        output.expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8")


def parse_chunks(values: list[str] | None) -> dict[str, int] | None:
    if not values:
        return None
    chunks: dict[str, int] = {}
    for value in values:
        if "=" not in value:
            raise ValueError(f"Chunk must be DIM=SIZE, got {value!r}")
        name, raw_size = value.split("=", 1)
        size = int(raw_size)
        if not name or size < 1:
            raise ValueError(f"Invalid chunk {value!r}")
        chunks[name] = size
    return chunks


def require_execution(output: Path, *, execute: bool, overwrite: bool) -> None:
    if not execute:
        return
    if output.exists() and not overwrite:
        raise SystemExit(f"Destination exists: {output}; pass --overwrite only when authorized")

