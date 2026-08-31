# Acquisition and Updates

## Boundary and ownership

`xmetai-datakit` does not download remote data. Keep provider credentials, API clients, retry policy, rate limiting, and scheduling in an official provider tool or the calling application. The handoff into datakit is a local, stable file set.

For a new provider workflow, separate:

1. discovery of available cycles/files;
2. a deterministic manifest;
3. download into a staging directory;
4. checksum/size and format validation;
5. conversion and quality control;
6. promotion into the published dataset.

Do not expose secrets in commands, logs, manifests, or reports. Do not retry authentication, authorization, or invalid-request failures indefinitely. Bound retries for transient failures and report the remaining manifest entries.

## Manifest contract

Record at least provider/product, requested variables/levels, spatial extent, nominal cadence, cycle or valid time, source identifier, local path, byte size, checksum when available, retrieval time, and status. If upstream data can be revised, also record a revision identifier such as ETag, Last-Modified, version, or provider checksum.

Use the manifest to make refreshes idempotent:

- unchanged and already validated: skip;
- absent locally: download to staging;
- changed upstream: create a replacement candidate and compare before promotion;
- partial/corrupt: quarantine and retry according to the bounded policy;
- missing upstream: report explicitly; do not silently manufacture coverage.

## Incremental dataset updates

Before appending, compare incoming and existing time coordinates. Classify incoming timestamps as new, overlapping-identical, overlapping-different, or duplicate-within-batch. An append is safe only after the overlap policy is explicit.

For local Zarr updates, use `datakit.io.append_zarr(..., append_dim="time")` only after checking monotonicity, duplicates, expected cadence, fixed coordinates, variable set, non-time shapes, dtype, and encodings. For corrected historical periods, prefer building a replacement store or partition instead of appending.

After the update, reopen the destination and confirm the expected first/last time, count, cadence, uniqueness, and boundary values across the old/new join.
