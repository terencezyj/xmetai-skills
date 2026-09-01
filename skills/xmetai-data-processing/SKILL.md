---
name: xmetai-data-processing
description: Process meteorological and climate datasets with xmetai-datakit, including local data acquisition handoff, NetCDF/GRIB/Zarr conversion, merge/split/resample/regrid/rechunk operations, compression and statistics, quality control, and carefully controlled dataset writes or repairs. Use for XMetAI data preparation and maintenance; do not use for model training or inference.
metadata:
  short-description: XMetAI meteorological data processing
---

# XMetAI Data Processing

## Start Here

1. Locate the active repository and read `AGENTS.md`, `CONTRIBUTING.md`, and the relevant README files.
2. Inspect `git status` before editing code. For data operations, inspect source and destination paths without mutation.
3. Record the data contract: variables, dimensions, coordinates, calendar/time zone, units, dtype, missing-value convention, grid, chunking, compression, and expected time coverage.
4. Classify the request and load only the matching reference below.
5. Prefer public imports from `datakit.io`, `datakit.processing`, `datakit.transforms`, `datakit.statistics`, `datakit.validation`, and `datakit.pipelines.dataset`. Do not import underscore-prefixed pipeline modules.

## Repository Boundary

`xmetai-datakit` supports local filesystem paths and has no downloader, remote object-store client, CLI, scheduler, registry, or workflow engine. Use an official provider client or an application-owned thin adapter for remote acquisition, then hand local files to datakit. Do not add provider-specific downloading to datakit unless the user explicitly requests a repository-level feature change.

Use `datakit.processing` for in-memory xarray operations, `datakit.io` for atomic format-level I/O, and `datakit.pipelines.dataset` for path-level dataset products.

## Safety Rules

- Treat write, append, overwrite, coordinate update, repair, in-place rechunk, merge-to-existing-target, and delete as mutations. Resolve exact paths and inspect destination existence before acting.
- Never infer permission to overwrite or repair in place. Prefer a new destination, validate it, and retain the source until the user accepts the result.
- Before append, verify variables, non-append dimensions, fixed coordinates, dtype/encoding expectations, time ordering, overlap, and duplicates. `append_zarr` checks structural compatibility but does not establish all business invariants.
- Never use `mode="w"` casually on an existing Zarr store. Do not bypass `check_append_compat` without a concrete, documented reason.
- Preserve metadata and encoding deliberately. Format conversion is not proven lossless until coordinates, variables, attributes, units, missing values, dtype, chunking/compression, and representative values are compared.
- Use lazy reads and bounded samples for large datasets. Estimate the compute graph and output size before full statistics, regridding, or rechunking.
- Stage downloads and generated products to temporary or versioned paths. Use atomic promotion when supported by the workflow.

## Reference Routing

- Downloading, refreshes, incremental updates, manifests, and idempotency: [references/acquisition-and-updates.md](references/acquisition-and-updates.md)
- NetCDF/GRIB/Zarr conversion, encodings, merge/split, and writes: [references/formats-and-storage.md](references/formats-and-storage.md)
- Temporal/spatial processing, regridding, rechunking, compression, and statistics: [references/processing-and-statistics.md](references/processing-and-statistics.md)
- Missing data, outliers, time completeness, validation, overwrite, and repair: [references/quality-and-repair.md](references/quality-and-repair.md)
- Public datakit capability map and known limits: [references/datakit-api.md](references/datakit-api.md)

## Reusable Resources

- Run `scripts/validate_dataset.py --input PATH` for the default unified, read-only schema and time report. Add `--check-values` only when a full null/Inf scan is justified.
- Run `scripts/compare_datasets.py --left SOURCE --right OUTPUT` after conversion or repair. It compares bounded samples by default; use `--exact` only when full-value computation is appropriate.
- Run `scripts/convert_dataset.py --input SOURCE --output TARGET` to print a conversion plan. Add `--execute` only after the write is authorized; it reopens and validates the result.
- Run `scripts/plan_dataset_operation.py --operation ...` for a machine-readable dry-run plan that records hazards, acceptance checks, and rollback.
- Run `scripts/run_dataset_pipeline.py` for the supported `merge`, `split-year`, `statistics`, and read-only `quality-check` workflows. Mutating subcommands plan by default and require `--execute`.
- Use `scripts/inspect_dataset.py PATH` when the detailed encoding and chunk report is specifically needed, and `scripts/check_time_axis.py PATH` for a standalone cadence check.
- Run `scripts/write_guard.py --operation ...` before a proposed dataset mutation. It validates intent and path relationships but does not perform the write.
- Use [assets/templates/operation_plan.md](assets/templates/operation_plan.md) before a non-trivial or destructive run.
- Use [assets/templates/quality_report.md](assets/templates/quality_report.md) to report source/output comparisons and unresolved quality issues.

## Execution Pattern

1. Inspect sources and establish the contract and acceptance checks.
2. Produce a dry-run plan with exact sources, destination, expected coverage, write mode, overlap policy, and rollback path.
3. Test the transformation on a small representative subset when the full operation is expensive or mutating.
4. Execute only the authorized scope. Capture input manifests, parameters, library versions, and output paths.
5. Reopen the produced data independently and validate schema, coordinates, coverage, invalid counts, ranges, and representative values.

Never claim conversion, repair, rechunk, or quality validation succeeded unless the output was reopened and the stated checks actually ran.

The scripts are thin workflow adapters, not a second processing library. Add transformations to the public `datakit` API first when reusable computation is missing; keep argument normalization, safety gates, reporting, and post-write validation here.
