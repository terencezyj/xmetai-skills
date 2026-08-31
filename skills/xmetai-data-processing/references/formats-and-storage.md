# Formats and Storage

## Choose the layer

- Single-format local reads/writes: `datakit.io`.
- General source-to-Zarr conversion and dataset products: `datakit.pipelines.dataset`.
- In-memory transformations between read and write: xarray plus `datakit.processing` and `datakit.transforms`.

Use explicit readers: `read_netcdf`, `read_grib`, `read_grib_editions`, `read_zarr`, and `read_numpy`. There is no generic `open_data` dispatcher.

## Conversion

Use `convert_to_zarr(source, destination, source_format=..., variable=..., read_options=..., chunks=..., write_options=...)` for supported local sources. Use `extract_zarr_to_netcdf` for the repository's Zarr extraction workflow. For a custom path, open explicitly, normalize coordinates/variables if required, transform, and call the explicit writer.

Before conversion, decide:

- canonical dimension and coordinate names;
- longitude convention and latitude ordering;
- calendar and time encoding;
- variable units and accumulated-versus-instantaneous semantics;
- dtype and missing/fill representation;
- chunk layout and compressor/encoding per variable.

GRIB may expose heterogeneous messages that cannot form one xarray Dataset. Use `backend_kwargs={"filter_by_keys": ...}` or `read_grib_editions` deliberately and inspect each resulting field. GRIB writing depends on cfgrib/ecCodes support and should be round-trip tested.

## Merge and split

`merge_netcdf` and `merge_zarr` concatenate along one dimension with `join="exact"` and sort that coordinate. Exact join protects non-concatenated indexes but does not detect duplicated concat coordinates; check duplicates and overlaps separately.

Use `save_by_year` for year partitioning. For other splits, define interval boundaries and naming before selecting with xarray and writing each partition. Check that partitions are disjoint and that their ordered union equals the source coverage.

## Encoding, chunks, and compression

Chunks describe computational/storage layout; compression is passed as format-specific encoding/write options. Preserve intentional scale/offset, fill values, dtype, compressor, and coordinate encodings rather than assuming xarray defaults match the source.

After writing, reopen without relying on the in-memory source object. Compare dimensions, coordinates, data variables, attributes, encoding-relevant properties, and bounded values. For a conversion expected to preserve values, compare representative slices with an explicitly chosen tolerance and `equal_nan=True`.
