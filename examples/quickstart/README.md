# Quickstart

A first result in under five minutes, with Python or with DuckDB.

## Python

You need Python 3.10 or newer. There are no packages to install. Run this in the top folder of the repository:

```bash
python examples/quickstart/quickstart.py
```

On macOS and Linux the command may be `python3`. Expected output:

<!-- output: examples/quickstart/quickstart.py -->
```text
Checksums match.
600 rows: 20 airports, 2026-11-11 to 2026-12-10.

Days per grade for ground_surface, by code. This is not a ranking.
airport     usable  caution  not_recommended
EDDB BER        30        0                0
EDDF FRA         0       21                9
EDDM MUC        29        1                0
EDDP LEJ        30        0                0
EGKK LGW        19       11                0
EGLL LHR        30        0                0
EHAM AMS        30        0                0
EIDW DUB        30        0                0
EKCH CPH        29        0                1
ELLX LUX         0        0               30
ESSA ARN         0        0               30
LEBL BCN        30        0                0
LEMD MAD        30        0                0
LFPG CDG         0        0               30
LIMC MXP         0        0               30
LIRF FCO         0        0               30
LOWW VIE        30        0                0
LPPT LIS        30        0                0
LSZH ZRH        30        0                0
LTFM IST         3       27                0

EDDF: computed again from the thresholds, 30 of 30 grades match.
Days not recommended for ground_surface: 2026-11-13, 2026-11-14, 2026-11-15, 2026-11-16, 2026-11-17, 2026-11-18, 2026-11-19, 2026-11-20, 2026-11-21
```
<!-- end -->

The last lines show that you do not have to trust the grades: the script computes them again from `quality_thresholds.csv`.

| Option | What it does |
| --- | --- |
| `--airport EGKK` | shows another airport, by ICAO code |
| `--use airborne_traffic` | shows another use, also `approach_holding` |
| `--data DIR` | reads the files from another folder |
| `--data DIR --download` | fetches the files into that folder first, so the script also works without the repository |

If a checksum does not match, the script stops and says which file is affected.

## DuckDB

You need the [DuckDB command line](https://duckdb.org/install/). Tested with DuckDB 2.0.1. Run this in the top folder of the repository:

```bash
duckdb < examples/quickstart/quickstart.sql
```

[quickstart.sql](quickstart.sql) shows the days per grade for ground surface at each airport, and then the Frankfurt days that are not recommended. It does not check the checksums. In PowerShell, use `duckdb -f examples/quickstart/quickstart.sql`.

## Next

- What do the fields mean? See the [data dictionary](../../docs/DATA_DICTIONARY.md).
- What can go wrong? See the [limitations](../../docs/LIMITATIONS.md).
- A complete case: [Frankfurt, November 2026](../eddf_ground_case/README.md).
