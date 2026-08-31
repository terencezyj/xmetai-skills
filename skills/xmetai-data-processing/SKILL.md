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

- Run `scripts/inspect_dataset.py PATH` for a read-only schema, coordinate, chunk, encoding, and bounded time-integrity report. Use `--format` only when suffix inference is insufficient.
- Run `scripts/check_time_axis.py PATH` for duplicate, ordering, cadence, and gap checks without loading data variables.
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
