# Limitations

What this data set cannot tell you, and where its figures need care. Version v0.1.0.

## One source, one window

- The grades describe **adsb.lol data at these 20 airports from 2026-11-11 to 2026-12-10**. They do not describe all ADS-B data there, and they do not describe other periods.
- One source can show that something is unusual. It cannot confirm the cause. For Frankfurt, 2026-11-13 to 2026-11-21, we write: suspected ground reception outage, cause not confirmed.
- Nothing here was compared with official movement figures or with a second receiver network.
- The thresholds are set by judgement and were tested on the same 30 days that they grade.

## The two circles are not the airport

- **30 km can include neighbouring airports.** At Rome Fiumicino, 10.4% of the reports within 30 km come from the ground, but on 27 of 30 days no aircraft is seen on the ground within 5 km. The ground reports probably come from a neighbouring airport. We have not confirmed which one.
- **5 km can be too small.** One runway end lies outside the circle at two airports: at Amsterdam (EHAM) the north end of runway 18R/36L, 6.98 km from the reference point, and at Istanbul (LTFM) the east end of runway 09/27, 6.13 km away. Movements there can be missed in all figures for 5 km. We cannot say how many.

## Munich: no usable day for airborne traffic

Munich (EDDM) has 0 usable days for airborne traffic, 28 with caution and 2 not recommended. The reason is one check: the share of stale reports. Usable needs less than 5%. Munich has between 5.6% and 16.4%, with a median of 11.6%.

This check counts all reports within 30 km, from the air **and** from the ground. A high share on the ground therefore lowers a grade that is about the air.

We studied one day in detail, 2026-12-08, the day with the highest share: 38,546 of 235,482 reports were marked stale. The figures below come from the raw reports. They cannot be computed from the public tables.

- 98.8% of the stale reports came from the ground. Of the reports from the air, only 0.39% were stale.
- 72.6% of the stale reports came from 148 transmitters that never left the ground and sent only messages of a type used by equipment other than aircraft transponders. They are **probably ground vehicles**. We did not check them one by one.
- Without all transmitters that never left the ground, the share would be 7.4%, still above the threshold. We do not know the reason for the rest.

So the grade does not show that reports from the air are poor at Munich. These transmitters also count as aircraft in `hit_aircraft_30km` and `ground_aircraft_5km`, which are therefore probably too high at Munich. Other days were not studied in this way. Similar transmitters were also found at Frankfurt on the same day, in much smaller numbers. Other airports were not checked.

## London Gatwick: caution on 11 days

The ground aircraft share divides aircraft on the ground within 5 km by **all** aircraft within 30 km. Around Gatwick (EGKK) many of those only pass by, so the share is low: its median is 36.3%, and usable needs 35%. On the 11 days with caution it is between 30.9% and 34.9%.

This says little about reception on the ground. Of the aircraft seen within 5 km, a median of 98.2% were also seen on the ground (`ground_aircraft_ratio_5km_local`). If you only study Gatwick itself, look at that field too.

## Take-off and landing counts

These limits apply to `observed_takeoffs_5km` and `observed_landings_5km`.

A state is confirmed only by reports without a break of more than 30 minutes between them. A change between ground and air that falls into such a break is not counted, so the counts can be too low.

We tightened this rule before the release: a break of more than 30 minutes now splits a state in two. This can also remove real take-offs and landings. We have not checked the counts against official records of take-offs and landings.

- **No grade uses these two counts.** The grades use only the measures listed in `quality_thresholds`.
- They are observed changes between ground and air, not official movements. Where ground reports are rare, most movements are missed.

## Measures that need care

- **The ground ratio is not a coverage rate.** It is a share of the reports received. It also depends on how often a transmitter sends and how long an aircraft stays on the ground.
- **Coverage only means that something was received.** All airports have it on all 30 days. It does not mean that everything was seen.
- **Duplicates stay in.** Reports of one aircraft with the same time are counted, not removed. Their share is small in most rows, but reaches 10.0% on one day at Munich. No grade uses it.
- **Two uses, one result.** Airborne traffic and Approach & holding have the same grade in all 600 rows. This window does not show whether the extra checks for approaches work.
- **Usable is not a promise.** It means that all checks passed. It does not mean that the data is complete or fits your question.

## Review of 30 tracks

A sample of 30 tracks from five airports was compared with the rules, plot by plot. The question was whether the counted take-offs and landings and an internal completeness class fit each plot.

- They fit for 17 tracks, and with reservations for 12 more. Examples are a runway end outside the circle, or a climb without any report from the ground.
- **One track stayed in doubt** (Madrid). A landing was counted although the ground signal lasted only about 8 s before a break of several hours. The rule asks for at least 20 s, but it joined ground reports from before and after the break. We then corrected the rule and calculated all counts again. In a test with made-up reports of the same pattern, the old rule counts the landing and the corrected rule does not. The review of the track itself was not repeated.
- The review used plots, not official records. A sample like this can find problems. It cannot measure an error rate.

The tracks are not published, because they would show single aircraft.
