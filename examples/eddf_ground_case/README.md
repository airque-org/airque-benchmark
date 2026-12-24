# Frankfurt: 9 days in a row not recommended for ground surface

From 2026-11-13 to 2026-11-21, Frankfurt (EDDF) is **not recommended for ground surface** on 9 days in a row. This example finds those days in the public table and shows what changed.

**Suspected ground reception outage, cause not confirmed.**

![Two bar charts for Frankfurt, one bar per day. Filled light blue bars are days graded caution, open bars with a grey outline are days not recommended. The share of reports from the ground falls below 5% from 2026-11-13 to 2026-11-21. The number of reports from the air stays in its usual range.](eddf_ground_case.png)

Filled light blue bars are days graded caution. Open bars are days not recommended. The colors are those of [airque.org](https://airque.org).

Figure: CC BY 4.0. It contains information from this data set, derived from adsb.lol data, © adsb.lol contributors, ODbL 1.0. See [attribution](../../ATTRIBUTION.md).

## Run it

You need Python 3.12 or newer for the figure. Run this in the top folder of the repository:

```bash
python -m pip install -r examples/eddf_ground_case/requirements.txt
python examples/eddf_ground_case/eddf_ground_case.py
```

The script writes the figure over the file in this folder. On Linux, git may then show the file as changed, although the picture is the same.

With `--no-figure` it needs no packages and works with Python 3.10. With `--data DIR` it reads the files from another folder. Expected output:

<!-- output: examples/eddf_ground_case/eddf_ground_case.py --no-figure -->
```text
EDDF, ground surface: 9 days in a row not recommended, 2026-11-13 to 2026-11-21.
Ground reports have to be at least 5% of all reports for caution.

median of the days                   these 9  other 21
ground reports, % of all reports         2.2       7.7
ground reports                         3,657    13,754
aircraft on the ground, 5 km             274       382
reports from the air                 160,980   160,060
aircraft seen, 30 km                     430       432

Airborne traffic at EDDF is usable on 9 of these 9 days.
Ground surface at EDDB is usable on 9 of the same 9 days.
Ground surface at EDDM is usable on 9 of the same 9 days.
Ground surface at EDDP is usable on 9 of the same 9 days.

Reading: suspected ground reception outage, cause not confirmed.
```
<!-- end -->

## How to read it

- **Only the ground changes.** The share of ground reports drops below the threshold of 5%. The number of reports from the air and of aircraft seen stays about the same.
- **The other German airports do not change.** Berlin, Munich and Leipzig/Halle are usable for ground surface on all of these days. This speaks against a problem with the whole source. Five airports are graded not recommended on every one of the 30 days. Apart from them, only Copenhagen is also graded not recommended on one of these days, 2026-11-13. We do not know whether the two are connected.
- **It is not a total loss.** Aircraft are still seen on the ground, but with far fewer reports.
- **It recovers step by step.** The share rises towards the end and passes 5% on 2026-11-22.

Frankfurt is not usable for ground surface on the other days either. They are graded caution, because the ground ratio stays below 20%.

## What this does not show

The pattern fits a problem with ground reception. It does not prove one, and it says nothing about the airport itself. With one source we cannot tell which receiver was affected, or whether something else was the reason. The number of 9 days also depends on the threshold, see the [quality report](../../docs/QUALITY_REPORT.md#how-much-depends-on-the-thresholds).
