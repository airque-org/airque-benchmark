# Data files, v0.1.0

Three tables, each as CSV (UTF-8, with a header row) and Parquet (Zstandard). CSV and Parquet hold the same values. All dates are UTC days.

<!-- table: files -->
| File | Rows | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| `airport_daily_quality.csv` | 600 | 224,235 | `9562f4b0ef615ece91afab143a42f5eca83509a0f42463f9eac84c43c24c9bb3` |
| `airport_daily_quality.parquet` | 600 | 67,496 | `ebbfe80a9d60de0a62d418c9794c5f35eedfde3c7320546f1b8677fd6589841e` |
| `airports.csv` | 20 | 2,627 | `5c7f9d410d82fb39d099f3d88c9bff51e5ebdadd10095e4d1f294cc1547cce74` |
| `airports.parquet` | 20 | 4,645 | `880bb1a02b2370d94810948d736fc2913ea0bf7790ffd0013d980c4568434abd` |
| `quality_thresholds.csv` | 13 | 2,514 | `1c3709119f653e6e67032ae016eaf057dc5168769bd90467dc2ce59ad6cd594d` |
| `quality_thresholds.parquet` | 13 | 4,310 | `7f4ee35b41b20a79932a18dc812fcf56b11ff7830db8204c7ff64a8400043e66` |
<!-- end -->

`SHA256SUMS` holds the same checksums. `release_manifest.json` lists the version, the days covered, the license and the size and checksum of each file, for use in programs. To compare them yourself on Linux or in Git Bash:

```bash
cd data/v0.1.0
sha256sum -c SHA256SUMS
```

On macOS use `shasum -a 256 -c SHA256SUMS`. The [quickstart](../../examples/quickstart/README.md) checks the CSV files for you on any system.

All fields are explained in the [data dictionary](../../docs/DATA_DICTIONARY.md). License: [ODbL 1.0](../../LICENSE). Source: [attribution](../../ATTRIBUTION.md).
