# Quality Control and Repair

## Layered checks

Run checks in this order so cheap structural failures stop expensive scans:

1. file/store readability and expected groups;
2. schema: dimensions, variables, coordinate presence and uniqueness;
3. temporal ordering, duplicates, cadence, gaps, and expected coverage;
4. NaN/Inf and fill/sentinel consistency;
5. physical or product-specific ranges and discontinuities;
6. cross-variable and cross-cycle consistency when the product defines it.

Use `validate_weather_array` for common in-memory schema rules, `count_invalid` for NaN/Inf totals, `analyze_range` for per-level/channel summaries, `describe_data` for a compact description, and `check_complete_year` for exactly one hourly, six-hourly, or daily calendar year. Use `check_zarr_range` for the path-level Zarr range report.

`check_complete_year` is intentionally narrow. For arbitrary date intervals or cadences, construct the expected `pandas.date_range` and compare it with the unique sorted time coordinate. Report missing, unexpected, duplicated, and out-of-order timestamps separately.

## Outliers and missing values

Separate representation errors (sentinel decoded incorrectly), structural missingness (missing timestep/level), invalid numeric values (NaN/Inf), and plausible-but-suspicious physical outliers. Thresholds must be variable-, unit-, level-, region-, and sometimes season-specific.

Do not silently clip, fill, interpolate, or delete anomalies. Preserve a mask or audit record, state the correction rule, and report counts before and after. Missing upstream data should remain missing unless the requested product defines an approved imputation method.

## Repair workflow

1. Preserve the source and make the failure reproducible.
2. Identify the smallest affected coordinates/chunks/files and the authoritative replacement data.
3. Define exact before/after invariants and a rollback path.
4. Prefer rebuilding into a new destination. If an in-place repair is specifically authorized, limit it to resolved paths and slices.
5. Reopen and validate the complete affected boundary, not only the modified cell or chunk.
6. Write an audit record containing source, destination, selection, reason, code/version, time, and validation results.

`update_zarr_coordinate` changes an existing coordinate array only after shape validation; it does not validate semantic correctness, uniqueness, ordering, or consistency with dependent variables. Treat it as an in-place repair requiring those extra checks.

For an overwrite, never use destination existence alone as evidence that the old product is disposable. Confirm the exact destination, stage the replacement where possible, validate it, and retain or back up the old product according to the user's retention policy.
