"""First result from AirQue Benchmark v0.1.0. Python 3.10 or newer, no packages needed.

    python quickstart.py                      # files in data/v0.1.0 of this repository
    python quickstart.py --data DIR           # files in another folder
    python quickstart.py --data DIR --download    # fetch the files into DIR first

It checks the files against SHA256SUMS, shows on how many days each airport is usable for one
use, and then computes the grades of one airport again from the thresholds.
"""

import argparse
import csv
import hashlib
import sys
import urllib.request
from pathlib import Path

BASE_URL = "https://raw.githubusercontent.com/airque-org/airque-benchmark/v0.1.0/data/v0.1.0"
FILES = ["airport_daily_quality.csv", "airports.csv", "quality_thresholds.csv"]
USES = ["airborne_traffic", "approach_holding", "ground_surface"]
GRADES = ["usable", "caution", "not_recommended"]  # from best to worst


def download(folder, base_url):
    folder.mkdir(parents=True, exist_ok=True)
    for name in ["SHA256SUMS", *FILES]:
        with urllib.request.urlopen(f"{base_url}/{name}", timeout=60) as response:
            (folder / name).write_bytes(response.read())


def check_files(folder):
    """Stop unless every CSV file is there and has the SHA-256 listed in SHA256SUMS."""
    missing = [name for name in ["SHA256SUMS", *FILES] if not (folder / name).is_file()]
    if missing:
        sys.exit(f"Not found in {folder}: {', '.join(missing)}. Use --data DIR or --download.")
    lines = (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    expected = {name.lstrip("*"): digest for digest, name in (line.split() for line in lines if line)}
    for name in FILES:
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != expected.get(name):
            sys.exit(f"SHA-256 of {name} does not match SHA256SUMS. Download the file again.")


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def level(value, rule):
    """Grade of one check: compare a value with the usable and the caution threshold."""
    value = {"true": 1.0, "false": 0.0}.get(value) if value in ("true", "false") else float(value)

    def passes(threshold):
        return {">=": value >= threshold, "<=": value <= threshold,
                "<": value < threshold, "==": value == threshold}[rule["operator"]]

    if passes(float(rule["usable_threshold"])):
        return "usable"
    # A check without a caution threshold can lower a grade to caution, but not further.
    if rule["caution_threshold"] == "" or passes(float(rule["caution_threshold"])):
        return "caution"
    return "not_recommended"


def grade(row, use, thresholds):
    """The weakest check decides. Approach & holding also takes over the airborne grade."""
    checks = [level(row[t["metric_name"]], t) for t in thresholds if t["fitness_scenario"] == use]
    if use == "approach_holding":
        checks.append(grade(row, "airborne_traffic", thresholds))
    return max(checks, key=GRADES.index)


def main():
    default = Path(__file__).resolve().parents[2] / "data" / "v0.1.0"
    parser = argparse.ArgumentParser(description="First result from AirQue Benchmark v0.1.0")
    parser.add_argument("--data", type=Path, default=default, help="folder with the CSV files")
    parser.add_argument("--download", action="store_true", help="fetch the files into --data first")
    parser.add_argument("--base-url", default=BASE_URL, help="where --download gets the files")
    parser.add_argument("--airport", default="EDDF", help="ICAO code, default EDDF")
    parser.add_argument("--use", choices=USES, default="ground_surface")
    args = parser.parse_args()

    if args.download:
        download(args.data, args.base_url)
    check_files(args.data)
    print("Checksums match.")

    quality = read(args.data / "airport_daily_quality.csv")
    thresholds = read(args.data / "quality_thresholds.csv")
    airports = read(args.data / "airports.csv")
    days = sorted({row["date_utc"] for row in quality})
    print(f"{len(quality)} rows: {len(airports)} airports, {days[0]} to {days[-1]}.\n")

    column = f"fitness_{args.use}"
    print(f"Days per grade for {args.use}, by code. This is not a ranking.")
    print(f"{'airport':<10}{'usable':>8}{'caution':>9}{'not_recommended':>17}")
    for airport in airports:
        grades = [row[column] for row in quality if row["icao"] == airport["icao"]]
        counts = [grades.count(g) for g in GRADES]
        print(f"{airport['icao']} {airport['iata']:<5}{counts[0]:>8}{counts[1]:>9}{counts[2]:>17}")

    rows = [row for row in quality if row["icao"] == args.airport.upper()]
    if not rows:
        sys.exit(f"{args.airport} is not one of the airports above.")
    same = sum(grade(row, args.use, thresholds) == row[column] for row in rows)
    print(f"\n{rows[0]['icao']}: computed again from the thresholds, {same} of {len(rows)} grades match.")
    weak = [row["date_utc"] for row in rows if row[column] == "not_recommended"]
    print(f"Days not recommended for {args.use}: {', '.join(weak) or 'none'}")


if __name__ == "__main__":
    main()
