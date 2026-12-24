# Quality report

Results for v0.1.0: 20 airports, 2026-11-11 to 2026-12-10, 600 airport-days. Every figure on this page can be computed from the public tables, and `python scripts/check_docs.py` does that.

## Summary

Airport-days per grade, out of 600:

<!-- table: grades -->
| Use | Usable | Caution | Not recommended |
| --- | ---: | ---: | ---: |
| Airborne traffic | 568 | 30 | 2 |
| Approach & holding | 568 | 30 | 2 |
| Ground surface | 380 | 60 | 160 |
<!-- end -->

- Airborne traffic and Approach & holding have the same grade in all 600 rows. In this window the extra checks for approaches make no difference.
- 9 airports are usable for all three uses on all 30 days.
- 5 airports are graded not recommended for ground surface on every day: Luxembourg, Stockholm-Arlanda, Paris Charles de Gaulle, Milan Malpensa and Rome Fiumicino.

## Grades by airport

Days usable / caution / not recommended. The airports stand by code. This is not a ranking.

<!-- table: airport_grades -->
| Airport | Airborne traffic | Approach & holding | Ground surface |
| --- | ---: | ---: | ---: |
| EDDB BER | 30 / 0 / 0 | 30 / 0 / 0 | 30 / 0 / 0 |
| EDDF FRA | 30 / 0 / 0 | 30 / 0 / 0 | 0 / 21 / 9 |
| EDDM MUC | 0 / 28 / 2 | 0 / 28 / 2 | 29 / 1 / 0 |
| EDDP LEJ | 30 / 0 / 0 | 30 / 0 / 0 | 30 / 0 / 0 |
| EGKK LGW | 30 / 0 / 0 | 30 / 0 / 0 | 19 / 11 / 0 |
| EGLL LHR | 30 / 0 / 0 | 30 / 0 / 0 | 30 / 0 / 0 |
| EHAM AMS | 30 / 0 / 0 | 30 / 0 / 0 | 30 / 0 / 0 |
| EIDW DUB | 30 / 0 / 0 | 30 / 0 / 0 | 30 / 0 / 0 |
| EKCH CPH | 30 / 0 / 0 | 30 / 0 / 0 | 29 / 0 / 1 |
| ELLX LUX | 30 / 0 / 0 | 30 / 0 / 0 | 0 / 0 / 30 |
| ESSA ARN | 30 / 0 / 0 | 30 / 0 / 0 | 0 / 0 / 30 |
| LEBL BCN | 30 / 0 / 0 | 30 / 0 / 0 | 30 / 0 / 0 |
| LEMD MAD | 30 / 0 / 0 | 30 / 0 / 0 | 30 / 0 / 0 |
| LFPG CDG | 30 / 0 / 0 | 30 / 0 / 0 | 0 / 0 / 30 |
| LIMC MXP | 30 / 0 / 0 | 30 / 0 / 0 | 0 / 0 / 30 |
| LIRF FCO | 30 / 0 / 0 | 30 / 0 / 0 | 0 / 0 / 30 |
| LOWW VIE | 29 / 1 / 0 | 29 / 1 / 0 | 30 / 0 / 0 |
| LPPT LIS | 30 / 0 / 0 | 30 / 0 / 0 | 30 / 0 / 0 |
| LSZH ZRH | 30 / 0 / 0 | 30 / 0 / 0 | 30 / 0 / 0 |
| LTFM IST | 29 / 1 / 0 | 29 / 1 / 0 | 3 / 27 / 0 |
<!-- end -->

What stands out:

- **Frankfurt (EDDF):** 9 days in a row not recommended for ground surface, 2026-11-13 to 2026-11-21. Suspected ground reception outage, cause not confirmed. See the [example](../examples/eddf_ground_case/README.md).
- **Munich (EDDM):** 0 of 30 days usable for airborne traffic. The share of stale reports is at least 5.6% on every day, and usable needs less than 5%.
- **London Gatwick (EGKK):** 11 days with caution for ground surface. Aircraft that only pass by lower the ground aircraft share.
- **Copenhagen (EKCH):** one day not recommended for ground surface, 2026-11-13. Only 6 aircraft were seen on the ground within 5 km, against a median of 246. The cause is not known.
- **Istanbul (LTFM):** 27 days with caution for ground surface, all because of the ground ratio.

[Limitations](LIMITATIONS.md) explains Munich and Gatwick in more detail.

## Measures by airport

Aircraft seen is the average per day. The ground ratio covers all reports of the window together. The other columns are the median of the 30 days.

<!-- table: airport_measures -->
| Airport | Aircraft seen per day | Ground ratio | Ground aircraft share | Update gap (p90) | Long gaps | Stale reports |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| EDDB BER | 307 | 44.4% | 90.4% | 7.1 s | 0.97% | 2.1% |
| EDDF FRA | 435 | 6.4% | 86.3% | 6.2 s | 1.03% | 2.5% |
| EDDM MUC | 377 | 43.9% | 93.5% | 19.0 s | 2.23% | 11.6% |
| EDDP LEJ | 141 | 31.1% | 91.4% | 7.6 s | 0.73% | 2.7% |
| EGKK LGW | 680 | 45.4% | 36.3% | 8.7 s | 0.81% | 2.6% |
| EGLL LHR | 758 | 45.8% | 70.0% | 11.6 s | 1.02% | 3.5% |
| EHAM AMS | 566 | 67.1% | 96.5% | 7.4 s | 1.03% | 2.8% |
| EIDW DUB | 260 | 57.8% | 91.9% | 8.1 s | 0.78% | 1.6% |
| EKCH CPH | 272 | 39.3% | 91.0% | 11.7 s | 1.01% | 3.3% |
| ELLX LUX | 87 | 0.1% | 4.7% | 6.1 s | 0.08% | 0.7% |
| ESSA ARN | 187 | 0.0% | 0.0% | 6.3 s | 0.04% | 0.5% |
| LEBL BCN | 365 | 31.4% | 91.7% | 8.1 s | 0.86% | 3.0% |
| LEMD MAD | 532 | 36.8% | 89.5% | 6.5 s | 1.05% | 2.8% |
| LFPG CDG | 759 | 1.9% | 42.1% | 5.8 s | 0.61% | 1.4% |
| LIMC MXP | 303 | 0.0% | 0.0% | 6.1 s | 0.20% | 0.9% |
| LIRF FCO | 400 | 10.4% | 0.0% | 5.9 s | 0.28% | 0.8% |
| LOWW VIE | 238 | 41.8% | 93.0% | 6.2 s | 0.42% | 1.5% |
| LPPT LIS | 265 | 49.8% | 90.4% | 10.8 s | 0.93% | 3.1% |
| LSZH ZRH | 365 | 44.8% | 91.2% | 7.3 s | 1.57% | 3.1% |
| LTFM IST | 478 | 15.4% | 55.7% | 18.0 s | 0.77% | 3.2% |
<!-- end -->

## Which checks decide

Airport-days per level, for each check on its own:

<!-- table: checks -->
| Use | Check | Usable | Caution | Not recommended |
| --- | --- | ---: | ---: | ---: |
| Airborne traffic | Aircraft seen | 600 | 0 | 0 |
| Airborne traffic | Coverage | 600 | 0 | 0 |
| Airborne traffic | Stale reports | 568 | 30 | 2 |
| Approach & holding | Update gap (p90) | 600 | 0 | 0 |
| Approach & holding | Long gaps | 598 | 2 | 0 |
| Approach & holding | Speed jumps | 600 | 0 | 0 |
| Ground surface | Ground aircraft | 479 | 9 | 112 |
| Ground surface | Ground aircraft share | 466 | 14 | 120 |
| Ground surface | Ground ratio | 392 | 78 | 130 |
<!-- end -->

## Checks across airports

- **Complete:** each of the 20 airports has a row for each of the 30 days. No measure is empty in any row.
- **Same source:** no row uses the backup source of adsb.lol.
- **30 km against 5 km:** at Rome Fiumicino, 10.4% of the reports within 30 km come from the ground, but on 27 of 30 days no aircraft is seen on the ground within 5 km. The ground reports probably come from a neighbouring airport.
- **Take-offs against landings:** over a month, an airport should have about as many take-offs as landings. Where the two counts differ a lot, at least one of them misses movements.

### Take-offs and landings

Counted within 5 km over the window: 149,820 take-offs and 153,189 landings. "Too few" means fewer than 100 take-offs or landings.

<!-- table: movements -->
| Airport | Take-offs | Landings | Take-offs per landing |
| --- | ---: | ---: | ---: |
| EDDB BER | 6,838 | 6,827 | 1.00 |
| EDDF FRA | 8,247 | 11,542 | 0.71 |
| EDDM MUC | 10,830 | 10,715 | 1.01 |
| EDDP LEJ | 2,666 | 2,683 | 0.99 |
| EGKK LGW | 7,829 | 7,774 | 1.01 |
| EGLL LHR | 18,278 | 18,092 | 1.01 |
| EHAM AMS | 18,195 | 11,046 | 1.65 |
| EIDW DUB | 9,005 | 8,996 | 1.00 |
| EKCH CPH | 6,701 | 8,089 | 0.83 |
| ELLX LUX | 1 | 5 | too few |
| ESSA ARN | 0 | 0 | too few |
| LEBL BCN | 11,839 | 11,670 | 1.01 |
| LEMD MAD | 17,896 | 18,046 | 0.99 |
| LFPG CDG | 1,648 | 5,039 | 0.33 |
| LIMC MXP | 8 | 12 | too few |
| LIRF FCO | 8 | 8 | too few |
| LOWW VIE | 8,490 | 8,468 | 1.00 |
| LPPT LIS | 8,493 | 8,460 | 1.00 |
| LSZH ZRH | 9,580 | 9,473 | 1.01 |
| LTFM IST | 3,268 | 6,244 | 0.52 |
<!-- end -->

These are observed changes between ground and air, not official movements. At Amsterdam and Istanbul one runway end lies outside the circle of 5 km. The counts can be too low, see the [limitations](LIMITATIONS.md#take-off-and-landing-counts).

## How much depends on the thresholds

**Leaving out one check.** The table shows how many rows get another grade in at least one use. 3 of the 9 checks change something. The other 6 change nothing in this window and stay as a safeguard.

<!-- table: without -->
| Check left out | Rows with another grade |
| --- | ---: |
| Ground ratio | 89 |
| Stale reports | 32 |
| Ground aircraft share | 12 |
| Aircraft seen | 0 |
| Coverage | 0 |
| Update gap (p90) | 0 |
| Long gaps | 0 |
| Speed jumps | 0 |
| Ground aircraft | 0 |
<!-- end -->

**Other thresholds for ground surface.** The table shows the airport-days graded usable, out of 600. The v0.1.0 thresholds are 20% and 35%. The 160 airport-days that are not recommended, and the 9 Frankfurt days among them, stay the same in all nine cases, because only the thresholds for usable were changed.

<!-- table: grid -->
| Ground ratio, usable from | Aircraft share from 25% | Aircraft share from 35% | Aircraft share from 45% |
| --- | ---: | ---: | ---: |
| 10% | 420 | 409 | 387 |
| 15% | 400 | 389 | 371 |
| 20% | 391 | 380 | 362 |
<!-- end -->

**The Frankfurt case.** It depends on the lower threshold for the ground ratio, which is 5%. The highest of the 9 days has 4.81% and the lowest other day has 5.61%. A threshold between these two values gives the same 9 days. For the other values in the table the length changes, but the days stay in a row:

<!-- table: frankfurt_line -->
| Lowest ground ratio for caution | Frankfurt days not recommended | Rows with another grade, all airports |
| --- | ---: | ---: |
| 3.0% | 7 | 3 |
| 4.0% | 7 | 2 |
| 4.5% | 8 | 1 |
| 5.0% | 9 | 0 |
| 5.5% | 9 | 0 |
| 6.0% | 10 | 1 |
<!-- end -->

**Stale reports.** Usable needs less than 5%. With 4%, 13 rows would lose a grade. With 10%, 3 rows would gain one, and with 15%, 30 rows.

All of this was tested on the same 30 days. Other seasons and other sources may need other thresholds.
