# Data dictionary

Three tables, version v0.1.0. The types are those of the Parquet files. In the CSV files an empty cell means that there is no value.

In v0.1.0 only `caution_threshold` has empty cells. The other fields that may be empty have a value in every row.

Words used below:

- **Counted report:** a position report inside the circle that is marked as on the ground, or has a barometric altitude from 0 to below 10,000 ft.
- **Gap:** the time between two consecutive counted reports of the same aircraft within 30 km. Breaks of more than 30 minutes are not counted as gaps.
- **Step:** the change between the two reports of a gap.

The [methodology](METHODOLOGY.md) explains how the fields are used for the grades.

## `airport_daily_quality`

One row per airport and UTC day. 33 fields. Key: (`date_utc`, `icao`).

### Key and origin

| Field | Type | Unit | Meaning | Empty means |
| --- | --- | --- | --- | --- |
| `date_utc` | `date32` | UTC day | The day the row describes. | Never empty |
| `icao` | `string` | – | Airport, four-letter ICAO code. Refers to `airports.icao`. | Never empty |
| `iata` | `string` | – | The same airport, three-letter IATA code. | Never empty |
| `source_run_id` | `string` | – | Identifier of the processing run that read the raw reports of this day. All airports of a day share it. | Never empty |
| `staging_fallback_used` | `bool` | – | `true` when a backup source of adsb.lol was used for this day. `false` in all rows of v0.1.0. | Never empty |
| `early_history` | `bool` | – | `true` for days before 2024-07-01. `false` in all rows of v0.1.0. | Never empty |

### Within 30 km

| Field | Type | Unit | Meaning | Empty means |
| --- | --- | --- | --- | --- |
| `no_observed_coverage` | `bool` | – | `true` when no report was counted within 30 km on this day. `false` in all rows of v0.1.0. | Never empty |
| `hit_aircraft_30km` | `int64` | aircraft | Different aircraft with at least one counted report within 30 km. | Never empty |
| `air_points_30km` | `int64` | reports | Reports from the air within 30 km. | Never empty |
| `ground_points_30km` | `int64` | reports | Reports from the ground within 30 km. | Never empty |
| `ground_point_ratio_30km` | `float64` | share, 0 to 1 | `ground_points_30km` ÷ (`ground_points_30km` + `air_points_30km`). | No report within 30 km |

### Within 5 km

| Field | Type | Unit | Meaning | Empty means |
| --- | --- | --- | --- | --- |
| `hit_aircraft_5km` | `int64` | aircraft | Different aircraft with at least one counted report within 5 km. | Never empty |
| `ground_aircraft_5km` | `int64` | aircraft | Different aircraft with at least one report from the ground within 5 km. | Never empty |
| `ground_aircraft_ratio_5km` | `float64` | share, 0 to 1 | `ground_aircraft_5km` ÷ `hit_aircraft_30km`. Note the two different circles. | No aircraft within 30 km |
| `ground_aircraft_ratio_5km_local` | `float64` | share, 0 to 1 | `ground_aircraft_5km` ÷ `hit_aircraft_5km`. | No aircraft within 5 km |
| `observed_takeoffs_5km` | `int64` | changes | Observed changes from ground to air within 5 km. Can be too low, see [limitations](LIMITATIONS.md#take-off-and-landing-counts). Not used by any grade. | Never empty |
| `observed_landings_5km` | `int64` | changes | Observed changes from air to ground within 5 km. Same caution. | Never empty |

### Time between reports

| Field | Type | Unit | Meaning | Empty means |
| --- | --- | --- | --- | --- |
| `dt_gap_p50_s` | `float64` | seconds | Median of all gaps. | No gap to measure |
| `dt_gap_p90_s` | `float64` | seconds | 90th percentile of all gaps: nine out of ten gaps are no longer than this. | No gap to measure |
| `dt_gap_p99_s` | `float64` | seconds | 99th percentile of all gaps. | No gap to measure |
| `gap_gt_60s_ratio` | `float64` | share, 0 to 1 | Gaps longer than 60 s ÷ all gaps. | No gap to measure |

### Plausibility

| Field | Type | Unit | Meaning | Empty means |
| --- | --- | --- | --- | --- |
| `stale_point_ratio` | `float64` | share, 0 to 1 | Reports marked stale ÷ all reports within 30 km. Stale means that no position was received in the 20 seconds before the report. | No report within 30 km |
| `duplicate_ts_ratio` | `float64` | share, 0 to 1 | Reports with the same aircraft and time as an earlier one ÷ all reports within 30 km. | No report within 30 km |
| `speed_jump_gt1000kt_rate` | `float64` | share, 0 to 1 | Steps of at least 1 s between two reports not marked stale that would need more than 1,000 kt ÷ all gaps. | No gap to measure |
| `alt_jump_gt5000ft_10s_rate` | `float64` | share, 0 to 1 | Steps of at most 10 s with a change in barometric altitude of more than 5,000 ft ÷ all gaps. | No gap to measure |
| `coord_oob_count` | `int64` | reports | Reports with a latitude beyond ±90° or a longitude beyond ±180°, over the whole day of every aircraft counted within 30 km. 0 in all rows of v0.1.0. | Never empty |
| `callsign_present_aircraft_ratio` | `float64` | share, 0 to 1 | Aircraft with a callsign in at least one report within 30 km ÷ `hit_aircraft_30km`. No callsign is published. | No aircraft within 30 km |

### Grades and license

| Field | Type | Unit | Meaning | Empty means |
| --- | --- | --- | --- | --- |
| `fitness_airborne_traffic` | `string` | – | Grade for Airborne traffic: `usable`, `caution` or `not_recommended`. | Never empty |
| `fitness_approach_holding` | `string` | – | Grade for Approach & holding, same values. | Never empty |
| `fitness_ground_surface` | `string` | – | Grade for Ground surface, same values. | Never empty |
| `threshold_version` | `string` | – | Version of the thresholds. Refers to `quality_thresholds.threshold_version`. Always `v0.1.0`. | Never empty |
| `data_source` | `string` | – | Source of the reports. Always `adsblol-v1`. | Never empty |
| `license` | `string` | – | License of the row. Always `ODbL-1.0`. | Never empty |

## `airports`

One row per airport. 11 fields. Key: `icao`.

| Field | Type | Unit | Meaning | Empty means |
| --- | --- | --- | --- | --- |
| `icao` | `string` | – | Airport, four-letter ICAO code. | Never empty |
| `iata` | `string` | – | Three-letter IATA code. | Never empty |
| `airport_name` | `string` | – | Name of the airport. | Never empty |
| `country_iso2` | `string` | – | Country, two-letter ISO 3166-1 code. | Never empty |
| `region_group` | `string` | – | Region used to group the airports: `DACH_DE` (Germany), `North_EU`, `West_Central_EU` or `South_EU`. The names are labels, not EU membership. | Never empty |
| `ref_lat_deg` | `float64` | degrees, WGS84 | Latitude of the reference point, the centre of both circles. | Never empty |
| `ref_lon_deg` | `float64` | degrees, WGS84 | Longitude of the reference point. | Never empty |
| `elevation_ft` | `int32` | feet | Elevation of the airport. No empty cell in v0.1.0. | Elevation not known |
| `hub_role` | `string` | – | `passenger_hub` or `cargo_hub`. | Never empty |
| `in_deep_audit_set` | `bool` | – | `true` for the five airports from which the [30 reviewed tracks](LIMITATIONS.md#review-of-30-tracks) were taken. | Never empty |
| `source_id` | `string` | – | Source of the airport data. Always `ourairports-v1`. | Never empty |

## `quality_thresholds`

One row per threshold or counting rule. 8 fields. Key: (`threshold_version`, `fitness_scenario`, `metric_name`).

| Field | Type | Unit | Meaning | Empty means |
| --- | --- | --- | --- | --- |
| `threshold_version` | `string` | – | Version of the thresholds. Always `v0.1.0`. | Never empty |
| `fitness_scenario` | `string` | – | The use the row belongs to: `airborne_traffic`, `approach_holding` or `ground_surface`. The rows with `transition_debounce` are not thresholds of a grade. They hold the rules for counting take-offs and landings. | Never empty |
| `metric_name` | `string` | – | The field of `airport_daily_quality` that is compared. For `transition_debounce`, the name of the rule. | Never empty |
| `operator` | `string` | – | How the value is compared with the threshold: `>=`, `<=`, `<` or `==`. | Never empty |
| `usable_threshold` | `float64` | see `unit` | Threshold for usable. For `transition_debounce`, the value of the rule. For `no_observed_coverage`, 0 means `false`. | No threshold for usable. Does not occur in v0.1.0 |
| `caution_threshold` | `float64` | see `unit` | Threshold for at least caution. | No lower threshold: this check never leads to not recommended. Always empty for `transition_debounce` |
| `unit` | `string` | – | Unit of the thresholds: `aircraft`, `ratio`, `seconds`, `count` or `boolean`. | Never empty |
| `rationale` | `string` | – | Note on the value. | Never empty |
