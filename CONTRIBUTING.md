# Contributing

Thank you for contributing to AirQue Airport Data Quality Benchmark. All public documentation, issues, pull requests, and commit messages in this repository must be written in English and must not contain anything that identifies a single aircraft.

## Workflow and Branch Naming

Work starts from an issue describing the goal and acceptance criteria. Open a pull request against `main` referencing the issue (`Closes #<number>`) instead of pushing directly to `main`.

Use short, descriptive branch names prefixed by change type:

- `docs/<topic>` for documentation updates
- `fix/<topic>` for bug fixes in scripts or examples
- `chore/<topic>` for CI, templates, or maintenance tasks
- `data/<version>` for a new benchmark data version

## Local Checks

Both checks run in GitHub Actions CI on Python 3.10 and Python 3.12. Install `pyarrow` so Parquet files are validated against the CSV files and the data dictionary, then run:

```bash
pip install pyarrow
python scripts/check_docs.py --release
python examples/quickstart/quickstart.py
```

`check_docs.py --release` verifies SHA-256 checksums, schema definitions, Parquet and CSV parity, computed grades, documented numbers, relative links, and open placeholders.

## Versioning

Published data snapshots are immutable: files under `data/v0.1.0/` and released rating thresholds are never modified in place. Any change to the data, thresholds, or metric definitions requires a new version folder (for example `data/v0.2.0/`), updated checksums, and a corresponding entry in [CHANGELOG.md](CHANGELOG.md). See [docs/METHODOLOGY.md](docs/METHODOLOGY.md) for the current definitions.

## Licensing and Attribution

Data files are licensed under ODbL 1.0, code under MIT, and text and figures under CC BY 4.0. Any change that touches data, derived tables, or figures must preserve the ODbL 1.0 attribution to `adsb.lol` contributors and OurAirports as described in [ATTRIBUTION.md](ATTRIBUTION.md).
