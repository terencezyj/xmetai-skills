# xmetai-datakit Capability Map

Use this as routing guidance, then inspect the installed/local function signature and tests before relying on optional arguments.

| Task | Public API |
| --- | --- |
| NetCDF | `datakit.io.read_netcdf`, `write_netcdf`, `merge_netcdf` |
| GRIB | `read_grib`, `read_grib_editions`, `write_grib` |
| Zarr | `read_zarr`, `write_zarr`, `append_zarr`, `merge_zarr`, `update_zarr_coordinate` |
| NumPy | `read_numpy`, `write_numpy` |
| Time | `make_sequence_indices`, `cumulative_to_increment`, `filter_complete_hours`, `resample_time`, `aggregate_forecast_steps` |
| Space | `crop`, `interpolate_grid`, `resize` |
| Layout | `assemble_channels`, `rechunk` |
| Coordinates/variables | `normalize_coordinates`, `standardize_dimensions`, `standardize_variable_names`, `level_to_channel`, `channel_to_level` |
| Units/normalization | `apply_affine`, `invert_affine`, `rescale_units`, `log1p_variables`, `normalize_xarray`, `denormalize_xarray` |
| Statistics | `compute_mean_std`, `compute_difference_statistics`, `compute_quantiles`, `area_mean`, climatology functions |
| Validation | `validate_weather_array`, `describe_data`, `analyze_range`, `count_invalid`, `check_complete_year` |
| Dataset products | Public functions exported by `datakit.pipelines.dataset` |

## Dependencies

- Base: NumPy, pandas, xarray, Zarr 2.x.
- NetCDF engines: install the `io` extra.
- GRIB: install the `grib` extra and system ecCodes as required.
- Dask/distributed: install the `parallel` extra.
- Spatial interpolation: install the `processing` extra (SciPy).

## Known limits

- Local paths only; no HTTP/object-store acquisition.
- No built-in CLI or scheduler.
- `read_netcdf` and `read_grib` load data eagerly; `read_zarr` opens lazily.
- Built-in spatial interpolation is not a conservative regridder.
- Append compatibility checks do not replace overlap, duplicate, cadence, dtype, encoding, or domain validation.
- There is no generic repair engine or universal outlier policy.

When a request exceeds these limits, keep datakit responsible for reusable data algorithms and place provider integration, orchestration, or product policy in the caller unless the user explicitly changes that architecture.
