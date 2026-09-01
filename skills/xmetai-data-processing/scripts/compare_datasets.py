#!/usr/bin/env python3
"""Compare two local datasets after conversion or repair."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from _dataset_cli import FORMATS, emit, jsonable, open_dataset


def _bounded_sample(array):
    selection = {dim: slice(0, min(2, size)) for dim, size in array.sizes.items()}
    return array.isel(selection).load()


def compare(left_path: Path, right_path: Path, left_format: str | None,
            right_format: str | None, exact: bool = False) -> dict[str, Any]:
    left, left_kind = open_dataset(left_path, left_format)
    right, right_kind = open_dataset(right_path, right_format)
    try:
        issues: list[str] = []
        if dict(left.sizes) != dict(right.sizes):
            issues.append("dimension sizes differ")
        if set(left.data_vars) != set(right.data_vars):
            issues.append("data variables differ")
        if set(left.coords) != set(right.coords):
            issues.append("coordinates differ")
        variables: dict[str, Any] = {}
        for name in sorted(set(left.data_vars) & set(right.data_vars)):
            a, b = left[name], right[name]
            entry = {
                "dims_equal": a.dims == b.dims,
                "dtype_equal": a.dtype == b.dtype,
                "attrs_equal": a.attrs == b.attrs,
                "values_equal": bool(a.equals(b)) if exact else bool(_bounded_sample(a).equals(_bounded_sample(b))),
            }
            if not all(entry.values()):
                issues.append(f"variable {name!r} differs")
            variables[name] = entry
        coordinates: dict[str, bool] = {}
        for name in sorted(set(left.coords) & set(right.coords)):
            coordinates[name] = bool(left[name].equals(right[name]))
            if not coordinates[name]:
                issues.append(f"coordinate {name!r} differs")
        return jsonable({
            "left": {"path": str(left_path.resolve()), "format": left_kind},
            "right": {"path": str(right_path.resolve()), "format": right_kind},
            "equivalent": not issues, "comparison_scope": "exact" if exact else "bounded sample",
            "issues": issues,
            "variables": variables, "coordinates": coordinates,
        })
    finally:
        left.close()
        right.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--left", type=Path, required=True)
    parser.add_argument("--right", type=Path, required=True)
    parser.add_argument("--left-format", choices=FORMATS)
    parser.add_argument("--right-format", choices=FORMATS)
    parser.add_argument("--exact", action="store_true", help="Compare all values; may be expensive")
    parser.add_argument("--output", "-o", type=Path)
    args = parser.parse_args()
    for path in (args.left, args.right):
        if not path.exists():
            raise SystemExit(f"Input does not exist: {path}")
    emit(compare(args.left, args.right, args.left_format, args.right_format, args.exact), args.output)


if __name__ == "__main__":
    main()
