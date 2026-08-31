# Processing and Statistics

## Temporal operations

Use `make_sequence_indices`, `cumulative_to_increment`, `filter_complete_hours`, `resample_time`, and `aggregate_forecast_steps` from `datakit.processing` where their contracts fit.

Before resampling, establish whether each variable is instantaneous, average, maximum/minimum, or accumulated. Aggregation is variable-specific; do not apply one reduction to all fields. Confirm timestamp label/closed conventions and whether the timestamp represents interval start, end, or validity time.

## Spatial operations

Use `crop` for spatial subsets, `interpolate_grid` for an explicit target grid, and `resize` for a regular target resolution. Normalize coordinate names and orientation first when required.

Interpolation is not conservative regridding. Choose the method based on variable semantics: continuous state fields may tolerate linear interpolation; masks and categorical fields generally need nearest-neighbor; accumulated/extensive quantities may require a conservative external regridder. Validate domain bounds, longitude wrapping, poles, missing-value behavior, and grid orientation.

## Layout, rechunking, and compression

Use `assemble_channels` to form channel-oriented arrays and `rechunk` for in-memory xarray/Dask chunk requests. A durable Zarr rechunk still requires writing a new or explicitly authorized target.

Choose chunks from access patterns and memory limits, not only source chunks. Estimate bytes per chunk as the product of chunk lengths and dtype size, including a multiplier for simultaneous arrays during transformations. Avoid tiny chunks and avoid chunks too large for worker memory. Verify actual chunks after reopening the output.

Compression belongs to the write encoding/options. Test a representative subset when tuning compressor, level, shuffle, dtype, or quantization; record the lossy/lossless decision and error tolerance.

## Statistics

Use `compute_mean_std`, `compute_difference_statistics`, `compute_quantiles`, and `area_mean` for descriptive products. Use `climate_mean`, `climate_std`, `climate_slot_mean`, `month_day_quantiles`, and `seasonal_mean` for climatology products.

Use `datakit.pipelines.dataset` builders when persistent statistics products are desired: `build_normalization_statistics`, `build_difference_statistics`, `build_slot_climatology`, `build_month_day_quantiles`, and `build_grouped_zarr_quantiles`.

State reduction dimensions, weights, leap-day policy, missing-value policy, sample period, and dtype. Compute global products lazily where possible, but inspect the Dask graph/chunks before triggering a full reduction. Validate statistics with counts and a small independent calculation, not only shape checks.
