# AirQue Airport Data Quality Benchmark

**Is open ADS-B data good enough for your analysis?** It depends on the airport, the day and the use. This data set grades adsb.lol data at 20 European airports for each UTC day from 2026-11-11 to 2026-12-10, separately for three uses:

- **Airborne traffic:** aircraft in the air around the airport.
- **Approach & holding:** aircraft on their way to land, including those that circle while they wait.
- **Ground surface:** aircraft on the ground at the airport.

ADS-B is the position signal that aircraft send out. The data covers reports from the ground and from the air below 10,000 ft, within 30 km of each airport.

Version v0.1.0 · 600 airport-days (one airport-day is one airport on one UTC day) · fixed snapshot · CSV and Parquet · data under ODbL 1.0, code under MIT, text and figures under CC BY 4.0

The grades describe the data. They do not grade airports, airlines or air traffic control.

## Who it is for

- **Analysts and researchers** who want to know which airports and days to use, or to leave out, before they download raw ADS-B data.
- **Data engineers** who want a small, documented reference for airport-level quality checks.

It holds daily totals per airport. It has no aircraft, no flights and no tracks.

## The three tables

| Table | Rows | One row is | Use it to |
| --- | ---: | --- | --- |
| `airport_daily_quality` | 600 | one airport on one UTC day | read the measures and the three grades |
| `airports` | 20 | one airport | look up names, positions and regions |
| `quality_thresholds` | 13 | one threshold or counting rule | see why a day has its grade, or apply your own limits |

All fields are explained in the [data dictionary](docs/DATA_DICTIONARY.md).

## Five-minute quickstart

You need Python 3.10 or newer and Git. No Python packages are needed. On macOS and Linux the command may be `python3` instead of `python`.

```bash
git clone https://github.com/airque-org/airque-benchmark.git
cd airque-benchmark
python examples/quickstart/quickstart.py
```

Without Git, open the [repository page](https://github.com/airque-org/airque-benchmark), choose **Code** and then **Download ZIP**. Unpack the file, open a terminal in the unpacked folder and run the last command.

This checks the files against their SHA-256 checksums, shows on how many days each airport is usable for ground analysis, and computes the grades for Frankfurt again from the thresholds. The [quickstart page](examples/quickstart/README.md) shows the expected output, other options and the same result in DuckDB.

## Results at a glance

Days graded **usable**, out of 30. The airports stand by code. This is not a ranking.

<!-- table: usable_days -->
| Airport | Airborne traffic | Approach & holding | Ground surface |
| --- | ---: | ---: | ---: |
| EDDB BER | 30 | 30 | 30 |
| EDDF FRA | 30 | 30 | 0 |
| EDDM MUC | 0 | 0 | 29 |
| EDDP LEJ | 30 | 30 | 30 |
| EGKK LGW | 30 | 30 | 19 |
| EGLL LHR | 30 | 30 | 30 |
| EHAM AMS | 30 | 30 | 30 |
| EIDW DUB | 30 | 30 | 30 |
| EKCH CPH | 30 | 30 | 29 |
| ELLX LUX | 30 | 30 | 0 |
| ESSA ARN | 30 | 30 | 0 |
| LEBL BCN | 30 | 30 | 30 |
| LEMD MAD | 30 | 30 | 30 |
| LFPG CDG | 30 | 30 | 0 |
| LIMC MXP | 30 | 30 | 0 |
| LIRF FCO | 30 | 30 | 0 |
| LOWW VIE | 29 | 29 | 30 |
| LPPT LIS | 30 | 30 | 30 |
| LSZH ZRH | 30 | 30 | 30 |
| LTFM IST | 29 | 29 | 3 |
<!-- end -->

**0 usable days for ground surface can mean two things.** Frankfurt has 21 days with caution and 9 not recommended. Luxembourg, Stockholm-Arlanda, Paris Charles de Gaulle, Milan Malpensa and Rome Fiumicino are graded not recommended for ground surface on all 30 days, because ground reports are too small a share of this data, or too few of the aircraft are seen on the ground there. This says nothing about the airports themselves.

- **Good in the air does not mean good on the ground.** 568 of 600 airport-days are usable for airborne traffic, but only 380 for ground surface.
- **The same airport can change.** Frankfurt is not recommended for ground surface on 9 days in a row, 2026-11-13 to 2026-11-21: suspected ground reception outage, cause not confirmed. You can [reproduce this case](examples/eddf_ground_case/README.md).
- **Two uses, one result.** Airborne traffic and Approach & holding have the same grade in all 600 rows.

The [quality report](docs/QUALITY_REPORT.md) has the full results. The [methodology](docs/METHODOLOGY.md) explains how the grades are made.

## Limits you should know

- The grades describe adsb.lol data at these airports on these days, not all ADS-B data there.
- One source can show that something is unusual. It cannot confirm the cause.
- Reports are counted in two circles around each airport, 30 km and 5 km. The larger one can include neighbouring airports. The smaller one misses one runway end at Amsterdam and one at Istanbul.
- Munich has no usable day for airborne traffic or for approach and holding, because its share of stale reports (no position received in the 20 seconds before) is high. On the one day studied in detail, almost all of them came from the ground.
- Take-off and landing counts can be too low, because a change during a break of more than 30 minutes is not counted. They were not checked against official records. No grade uses them.

Please read [all known limits](docs/LIMITATIONS.md) before you rely on a grade.

## License and attribution

| What | Files | License |
| --- | --- | --- |
| Data | the three tables in `data/`, `release_manifest.json` and `SHA256SUMS` | [ODbL 1.0](LICENSE) |
| Code | everything in `scripts/`, the Python and SQL files and `requirements.txt` in `examples/`, `CITATION.cff` and the issue templates | [MIT](LICENSE-CODE) |
| Text and figures | all Markdown files and the images | [CC BY 4.0](LICENSE-DOCS) |

The data is derived from adsb.lol data, © adsb.lol contributors, ODbL 1.0. Airport positions come from OurAirports, public domain. Keep the attribution, and share a database you adapt from this one under the same license. Figures and tables that show the data need the ODbL notice too, whatever license they have themselves. [ATTRIBUTION.md](ATTRIBUTION.md) has text to copy.

## How to cite

> Jiahong Que ({{DECISION: release year}}). AirQue Airport Data Quality Benchmark v0.1.0 (2026-11-11 to 2026-12-10, 600 rows). Derived from adsb.lol data, © adsb.lol contributors, ODbL 1.0. Airport reference: OurAirports, public domain. https://github.com/airque-org/airque-benchmark

There is no DOI yet. [CITATION.cff](CITATION.cff) holds the same details for reference managers.

## Contact

Found an error, or have a question about the method? Please open an [issue](https://github.com/airque-org/airque-benchmark/issues) or write to [contact@airque.org](mailto:contact@airque.org). Please do not post anything that identifies a single aircraft. The project website is [airque.org](https://airque.org).
