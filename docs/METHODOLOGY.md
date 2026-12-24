# Methodology

How open position reports become 600 graded airport-days. Version v0.1.0.

## What is graded

The data is graded for a use. The airport is not. Each airport-day gets three separate grades, and there is no overall score.

| Use | Typical questions |
| --- | --- |
| Airborne traffic | How much traffic is there around the airport? |
| Approach & holding | How long do approaches take? Do aircraft hold? |
| Ground surface | How do aircraft move on the ground? |

Landing, taxi-in and stand times are not evaluated. A usable grade for ground surface does not mean that single aircraft can be followed from the runway to the stand.

## Sources

- **Position reports:** the [daily archive of adsb.lol](https://www.adsb.lol/docs/open-data/historical), ODbL 1.0. It is the only source of flight data here.
- **Airport positions:** [OurAirports](https://ourairports.com/data/), public domain.

The window is fixed: 30 UTC days from 2026-11-11 to 2026-12-10, for 20 airports. Version v0.1.0 is a snapshot and is not updated. Changes get a new version, listed in the [changelog](../CHANGELOG.md).

## Two circles

Each airport has a reference point, given in `airports`. Two circles around it decide which reports count.

| Circle | Purpose |
| --- | --- |
| 30 km | Traffic around the airport. Most measures use it. |
| 5 km | The airport itself. It keeps out the ground traffic of neighbouring airports. |

A report counts when it lies inside the circle and is either marked as on the ground or has a barometric altitude from 0 to below 10,000 ft. Airborne reports with a negative altitude are left out. Distances are great-circle distances.

## Measures

A **gap** is the time between two consecutive reports of the same aircraft within 30 km. A break of more than 30 minutes is not counted as a gap. "All gaps" below therefore means all gaps of up to 30 minutes.

| Measure | Field | Formula |
| --- | --- | --- |
| Aircraft seen | `hit_aircraft_30km` | different aircraft within 30 km |
| Ground ratio | `ground_point_ratio_30km` | ground reports ÷ all reports, within 30 km |
| Ground aircraft | `ground_aircraft_5km` | different aircraft with at least one ground report within 5 km |
| Ground aircraft share | `ground_aircraft_ratio_5km` | ground aircraft within 5 km ÷ aircraft seen within 30 km |
| Update gap (p90) | `dt_gap_p90_s` | 90th percentile of all gaps, in seconds |
| Long gaps | `gap_gt_60s_ratio` | gaps longer than 60 s ÷ all gaps |
| Stale reports | `stale_point_ratio` | reports marked stale ÷ all reports, within 30 km |
| Speed jumps | `speed_jump_gt1000kt_rate` | steps that would need more than 1,000 kt ÷ all gaps |

- **Stale** is a mark set by the source. It means that no position was received in the 20 seconds before the report. The format is described in the [readsb documentation](https://github.com/wiedehopf/readsb/blob/dev/README-json.md).
- **Speed jumps** count a step only if both reports are not marked stale and at least 1 s apart. The divisor is still all gaps, including those that start or end at a stale report.
- The **ground ratio** is a share of reports, not a coverage rate. It does not say how much of the real ground traffic was received.

The table has more measures that no grade uses. They are defined in the [data dictionary](DATA_DICTIONARY.md).

## Thresholds and grades

Each check compares one measure with two thresholds.

<!-- table: thresholds -->
| Use | Check | Usable | At least caution |
| --- | --- | --- | --- |
| Airborne traffic | Aircraft seen, `hit_aircraft_30km` | ≥ 50 | ≥ 10 |
| Airborne traffic | Coverage, `no_observed_coverage` | false | false |
| Airborne traffic | Stale reports, `stale_point_ratio` | < 0.05 | < 0.15 |
| Approach & holding | Update gap (p90), `dt_gap_p90_s` | ≤ 30 | ≤ 60 |
| Approach & holding | Long gaps, `gap_gt_60s_ratio` | < 0.03 | < 0.1 |
| Approach & holding | Speed jumps, `speed_jump_gt1000kt_rate` | < 0.005 | no threshold |
| Ground surface | Ground aircraft, `ground_aircraft_5km` | ≥ 30 | ≥ 10 |
| Ground surface | Ground aircraft share, `ground_aircraft_ratio_5km` | ≥ 0.35 | ≥ 0.15 |
| Ground surface | Ground ratio, `ground_point_ratio_30km` | ≥ 0.2 | ≥ 0.05 |
<!-- end -->

**The weakest check decides the grade of a use.**

- **Usable:** every check for this use passed.
- **Caution:** no check failed, but at least one fell short of usable.
- **Not recommended:** at least one check failed. Look for other data for this use.

Three details:

- Approach & holding also takes over the grade for Airborne traffic as one of its checks.
- Coverage has no caution level. A day without any report is not recommended for airborne traffic.
- Speed jumps have no lower threshold. This check can lower a grade to caution, but not further.

The values are set by judgement. They are not derived from an outside standard, and they were tested only on this window. The [quality report](QUALITY_REPORT.md#how-much-depends-on-the-thresholds) shows how much depends on them.

You can compute all 1,800 grades again from `airport_daily_quality` and `quality_thresholds`. `python scripts/check_docs.py` does it for every row. The code that turns the raw reports into the table is not public.

## Take-off and landing counts

`observed_takeoffs_5km` counts changes from ground to air within 5 km, and `observed_landings_5km` changes from air to ground. A change counts only if the new state is stable:

<!-- table: debounce -->
| Parameter | Operator | Value | Unit |
| --- | --- | ---: | --- |
| `max_transition_gap_s` | `<=` | 1800 | seconds |
| `min_consecutive_points` | `>=` | 2 | count |
| `min_state_duration_s` | `>=` | 20 | seconds |
| `same_direction_cooldown_s` | `<` | 120 | seconds |
<!-- end -->

In words:

- A state lasts as long as the reports of an aircraft stay the same, on the ground or in the air. It also ends when more than 30 minutes lie between two reports in a row. Reports from before and after such a break are never put together.
- The new state needs at least 2 reports in a row over at least 20 s.
- The change counts at the first report in the new state. This report must lie within 5 km of the reference point, and at most 30 minutes after the last report in the old state.
- The same aircraft counts once per direction within 120 s.

No grade uses these two counts. The [limitations](LIMITATIONS.md#take-off-and-landing-counts) explain what they can miss.

## Checks before release

- **Structure:** every field is there with the right type, and is empty only where that is allowed.
- **Keys:** one row per airport and day, with no duplicate and no missing day.
- **Same counts:** aircraft and reports within 30 km gave exactly the same numbers as an earlier calculation. This was an internal check. You cannot repeat it from the public files.
- **Grades:** all grades follow from the thresholds.
- **No aircraft:** no aircraft address, registration, callsign or track in any file.

In addition, a sample of 30 tracks was compared with the rules, plot by plot. The result and its limits are in [Limitations](LIMITATIONS.md#review-of-30-tracks).
