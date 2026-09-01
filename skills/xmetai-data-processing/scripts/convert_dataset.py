#!/usr/bin/env python3
"""Plan or execute a local dataset conversion through xmetai-datakit."""

from __future__ import annotations

import argparse
from pathlib import Path

from _dataset_cli import FORMATS, emit, parse_chunks, require_execution


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", "-i", type=Path, required=True)
    parser.add_argument("--output", "-o", type=Path, required=True)
    parser.add_argument("--source-format", choices=FORMATS)
    parser.add_argument("--target-format", choices=("zarr",), default="zarr")
    parser.add_argument("--variable")
    parser.add_argument("--chunk", action="append", help="DIM=SIZE; may repeat")
    parser.add_argument("--execute", action="store_true", help="Perform the planned write")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if not args.input.exists():
        raise SystemExit(f"Input does not exist: {args.input}")
    source, output = args.input.resolve(), args.output.resolve()
    if source == output:
        raise SystemExit("Input and output must differ")
    chunks = parse_chunks(args.chunk)
    require_execution(output, execute=args.execute, overwrite=args.overwrite)
    report = {
        "operation": "convert", "executed": args.execute,
        "input": str(source), "output": str(output),
        "source_format": args.source_format, "target_format": args.target_format,
        "variable": args.variable, "chunks": chunks,
    }
    if args.execute:
        try:
            from datakit.pipelines.dataset import convert_to_zarr
        except ImportError as exc:
            raise SystemExit("xmetai-datakit must be installed to execute conversion") from exc
        convert_to_zarr(source, output, source_format=args.source_format, variable=args.variable,
                        chunks=chunks, mode="w")
        from validate_dataset import validate
        report["validation"] = validate(output, "zarr", "time", None)
        report["success"] = bool(report["validation"]["valid"])
    emit(report, args.report)


if __name__ == "__main__":
    main()

