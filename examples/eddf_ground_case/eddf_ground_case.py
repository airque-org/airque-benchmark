"""Frankfurt (EDDF): find the longest run of days not recommended for ground surface.

    python -m pip install -r requirements.txt
    python eddf_ground_case.py                 # files in data/v0.1.0 of this repository
    python eddf_ground_case.py --data DIR      # files in another folder

Reads airport_daily_quality.csv and quality_thresholds.csv, prints the result and draws
eddf_ground_case.png. With --no-figure it needs no packages.
"""

import argparse
import csv
from itertools import groupby
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
AIRPORT = "EDDF"
GERMAN = ["EDDB", "EDDM", "EDDP"]  # the other German airports in the table
BAD = "not_recommended"
INK, MUTED, GRID = "#1d1d1f", "#6e6e73", "#e0e0e0"
# Level colors of airque.org: caution is filled light blue, not recommended is open.
CAUTION = {"facecolor": "#9cc8e7", "edgecolor": "#0274b3", "linewidth": 1.2}
OPEN = {"facecolor": "#ffffff", "edgecolor": "#86868b", "linewidth": 1.2}


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def longest_run(rows):
    """Longest run of consecutive rows (one per day) that are not recommended."""
    runs = [list(g) for bad, g in groupby(rows, lambda r: r["fitness_ground_surface"] == BAD) if bad]
    return max(runs, key=len)


def report(rows, run, quality, limit):
    inside = {r["date_utc"] for r in run}
    outside = [r for r in rows if r["date_utc"] not in inside]

    def middle(part, field, scale=1):
        return scale * median(float(r[field]) for r in part)

    print(f"{AIRPORT}, ground surface: {len(run)} days in a row not recommended, "
          f"{run[0]['date_utc']} to {run[-1]['date_utc']}.")
    print(f"Ground reports have to be at least {limit:.0%} of all reports for caution.\n")
    print(f"{'median of the days':<34}{'these ' + str(len(run)):>10}{'other ' + str(len(outside)):>10}")
    for label, field, scale, digits in [
        ("ground reports, % of all reports", "ground_point_ratio_30km", 100, 1),
        ("ground reports", "ground_points_30km", 1, 0),
        ("aircraft on the ground, 5 km", "ground_aircraft_5km", 1, 0),
        ("reports from the air", "air_points_30km", 1, 0),
        ("aircraft seen, 30 km", "hit_aircraft_30km", 1, 0),
    ]:
        a, b = middle(run, field, scale), middle(outside, field, scale)
        print(f"{label:<34}{a:>10,.{digits}f}{b:>10,.{digits}f}")
    air = sum(r["fitness_airborne_traffic"] == "usable" for r in run)
    print(f"\nAirborne traffic at {AIRPORT} is usable on {air} of these {len(run)} days.")
    for icao in GERMAN:
        same_days = [r for r in quality if r["icao"] == icao and r["date_utc"] in inside]
        ok = sum(r["fitness_ground_surface"] == "usable" for r in same_days)
        print(f"Ground surface at {icao} is usable on {ok} of the same {len(same_days)} days.")
    print("\nReading: suspected ground reception outage, cause not confirmed.")


def draw(rows, run, limit, out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
                         "xtick.color": MUTED, "ytick.color": MUTED, "font.family": "DejaVu Sans"})
    days = [r["date_utc"][5:] for r in rows]
    styles = [OPEN if r["fitness_ground_surface"] == BAD else CAUTION for r in rows]
    look = {key: [s[key] for s in styles] for key in CAUTION}
    first = next(i for i, r in enumerate(rows) if r is run[0])
    fig, (top, low) = plt.subplots(2, 1, figsize=(9, 6), sharex=True, height_ratios=[3, 2])

    top.bar(days, [100 * float(r["ground_point_ratio_30km"]) for r in rows], width=0.72, **look)
    top.axhline(100 * limit, color=INK, linewidth=1, linestyle=(0, (4, 3)))
    top.text(len(days) - 0.4, 100 * limit, f" {limit:.0%}: lowest\n share for\n caution", va="center", fontsize=9)
    top.set_title("Reports from the ground, % of all reports within 30 km", loc="left", fontsize=10)
    top.text(first + (len(run) - 1) / 2, 100 * limit + 0.5, f"{len(run)} days not recommended",
             ha="center", fontsize=10, fontweight="bold")
    low.bar(days, [float(r["air_points_30km"]) / 1000 for r in rows], width=0.72, **look)
    low.set_title("Reports from the air within 30 km, thousands", loc="left", fontsize=10)

    for ax in (top, low):
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
        ax.set_xlim(-0.6, len(days) - 0.4)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(MUTED)
    low.set_xticks(range(0, len(days), 3))
    fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, **CAUTION), plt.Rectangle((0, 0), 1, 1, **OPEN)],
               labels=["Ground surface: caution", "Ground surface: not recommended"], loc="upper left",
               bbox_to_anchor=(0.055, 0.945), ncols=2, frameon=False, fontsize=9)
    fig.suptitle("Frankfurt: ground reports drop, reports from the air do not", x=0.063, y=0.985,
                 ha="left", fontsize=13, fontweight="bold")
    fig.text(0.063, 0.012, f"Suspected ground reception outage, cause not confirmed. {rows[0]['date_utc']} to "
             f"{rows[-1]['date_utc']}, UTC days.\nData: AirQue Benchmark v0.1.0, derived from adsb.lol, "
             "© adsb.lol contributors, ODbL 1.0.", fontsize=8, color=MUTED)
    fig.subplots_adjust(left=0.07, right=0.88, top=0.85, bottom=0.13, hspace=0.22)
    fig.savefig(out, dpi=150, metadata={"Software": None})


def main():
    parser = argparse.ArgumentParser(description="Frankfurt ground surface case")
    parser.add_argument("--data", type=Path, default=HERE.parents[1] / "data" / "v0.1.0")
    parser.add_argument("--out", type=Path, default=HERE / "eddf_ground_case.png")
    parser.add_argument("--no-figure", action="store_true")
    args = parser.parse_args()

    quality = read(args.data / "airport_daily_quality.csv")
    rows = sorted((r for r in quality if r["icao"] == AIRPORT), key=lambda r: r["date_utc"])
    limit = next(float(t["caution_threshold"]) for t in read(args.data / "quality_thresholds.csv")
                 if (t["fitness_scenario"], t["metric_name"]) == ("ground_surface", "ground_point_ratio_30km"))
    run = longest_run(rows)
    report(rows, run, quality, limit)
    if not args.no_figure:
        draw(rows, run, limit, args.out)
        print(f"Figure: {args.out.name}")


if __name__ == "__main__":
    main()
