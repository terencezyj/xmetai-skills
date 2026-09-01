#!/usr/bin/env python3
"""Plan or execute a small set of path-level xmetai-datakit workflows."""

from __future__ import annotations

import argparse
from pathlib import Path

from _dataset_cli import emit, open_dataset, require_execution


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="operation", required=True)
    merge = sub.add_parser("merge")
    merge.add_argument("--input", "-i", type=Path, action="append", required=True)
    merge.add_argument("--output", "-o", type=Path, required=True)
    merge.add_argument("--format", choices=("netcdf", "zarr"), required=True)
    merge.add_argument("--concat-dim", default="time")
    split = sub.add_parser("split-year")
    split.add_argument("--input", "-i", type=Path, required=True)
    split.add_argument("--output", "-o", type=Path, required=True)
    split.add_argument("--source-format", choices=("netcdf", "zarr"))
    split.add_argument("--target-format", choices=("netcdf", "zarr"), default="zarr")
    statistics = sub.add_parser("statistics")
    statistics.add_argument("--input", "-i", type=Path, required=True)
    statistics.add_argument("--output", "-o", type=Path, required=True)
    statistics.add_argument("--source-format", choices=("netcdf", "zarr"))
    statistics.add_argument("--kind", choices=("normalization", "difference"), default="normalization")
    quality = sub.add_parser("quality-check")
    quality.add_argument("--input", "-i", type=Path, required=True)
    quality.add_argument("--output", "-o", type=Path, required=True, help="JSON quality report")
    quality.add_argument("--source-format", choices=("netcdf", "grib", "zarr"))
    quality.add_argument("--expected-frequency")
    quality.add_argument("--check-values", action="store_true")
    for command in (merge, split, statistics):
        command.add_argument("--execute", action="store_true")
        command.add_argument("--overwrite", action="store_true")
        command.add_argument("--report", type=Path)
    quality.add_argument("--report", type=Path, help="Alias of --output is not needed; retained for interface symmetry")
    args = parser.parse_args()
    if args.operation == "quality-check":
        if not args.input.exists():
            raise SystemExit(f"Input does not exist: {args.input}")
        from validate_dataset import validate
        result = validate(args.input, args.source_format, "time", args.expected_frequency, args.check_values)
        emit(result, args.output)
        return
    inputs = args.input if isinstance(args.input, list) else [args.input]
    missing = [str(path) for path in inputs if not path.exists()]
    if missing:
        raise SystemExit(f"Inputs do not exist: {missing}")
    require_execution(args.output, execute=args.execute, overwrite=args.overwrite)
    report = {"operation": args.operation, "executed": args.execute,
              "inputs": [str(path.resolve()) for path in inputs], "output": str(args.output.resolve())}
    if args.execute:
        try:
            from datakit.io import merge_netcdf, merge_zarr
            from datakit.pipelines.dataset import save_by_year
        except ImportError as exc:
            raise SystemExit("xmetai-datakit must be installed to execute pipelines") from exc
        if args.operation == "merge":
            function = merge_zarr if args.format == "zarr" else merge_netcdf
            function(inputs, args.output, concat_dim=args.concat_dim)
            produced = [str(args.output.resolve())]
        elif args.operation == "split-year":
            dataset, _ = open_dataset(args.input, args.source_format)
            try:
                produced = save_by_year(dataset, args.output, format=args.target_format, overwrite=args.overwrite)
            finally:
                dataset.close()
        else:
            from datakit.pipelines.dataset import build_difference_statistics, build_normalization_statistics
            dataset, _ = open_dataset(args.input, args.source_format)
            try:
                function = build_difference_statistics if args.kind == "difference" else build_normalization_statistics
                function(dataset, args.output, overwrite=args.overwrite)
                names = ("diff_mean.nc", "diff_std.nc") if args.kind == "difference" else ("mean.nc", "std.nc")
                produced = [str((args.output / name).resolve()) for name in names]
            finally:
                dataset.close()
        report["produced"] = produced
        from validate_dataset import validate
        require_time = args.operation != "statistics"
        reports = [validate(Path(path), None, "time", None, False, require_time) for path in produced]
        report["validation"] = reports
        report["success"] = all(item["valid"] for item in reports)
    emit(report, args.report)


if __name__ == "__main__":
    main()
