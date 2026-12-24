"""Check the documentation of AirQue Benchmark v0.1.0 against the data. Python 3.10 or newer.

    python scripts/check_docs.py                # files in data/v0.1.0
    python scripts/check_docs.py --data DIR     # files in another folder
    python scripts/check_docs.py --release      # also fail on open placeholders
    python scripts/check_docs.py --fill         # write values into {{RECALC: ...}} placeholders
    python scripts/check_docs.py --set-release-date 2027-01-31   # example; see set_release_date()

What it does:
1. compares the files with SHA256SUMS;
2. compares fields, types and empty cells with docs/DATA_DICTIONARY.md;
3. grades every row for all three uses from quality_thresholds.csv and compares the result;
4. rebuilds the tables and example outputs in the documents and compares them;
5. looks for every number in the text: it has to come from the data (scripts/doc_claims.json,
   "claims"), or be a listed definition ("constants") or a listed outside figure ("external");
6. checks the relative links;
7. checks that CHANGELOG.md, CITATION.cff and the citation in README.md have the same release date.

No packages are needed. With pyarrow installed it also compares the Parquet files.
"""

import argparse
import csv
import hashlib
import json
import math
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
TABLES = ["airport_daily_quality", "airports", "quality_thresholds"]
USES = {"airborne_traffic": "Airborne traffic", "approach_holding": "Approach & holding",
        "ground_surface": "Ground surface"}
GRADES = ["usable", "caution", "not_recommended"]  # from best to worst
MEASURES = {
    "no_observed_coverage": "Coverage", "hit_aircraft_30km": "Aircraft seen",
    "stale_point_ratio": "Stale reports", "dt_gap_p90_s": "Update gap (p90)",
    "gap_gt_60s_ratio": "Long gaps", "speed_jump_gt1000kt_rate": "Speed jumps",
    "ground_point_ratio_30km": "Ground ratio", "ground_aircraft_ratio_5km": "Ground aircraft share",
    "ground_aircraft_5km": "Ground aircraft"}
# Runway ends outside the 5 km circle (OurAirports, public domain).
FAR_RUNWAY_ENDS = {"EHAM": (52.362701416015625, 4.711929798126221), "LTFM": (41.254063, 28.800018)}
PLACEHOLDER = re.compile(r"\{\{([A-Z]+): ([^{}]+)\}\}")
OPEN_DATE, OPEN_YEAR = "{{DECISION: release date}}", "{{DECISION: release year}}"


# ---- Reading and grading -----------------------------------------------------------------


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def number(text):
    return {"true": 1.0, "false": 0.0, "": None}[text] if text in ("true", "false", "") else float(text)


def compare(value, operator, limit):
    return {">=": value >= limit, "<=": value <= limit, "<": value < limit, "==": value == limit}[operator]


class Grader:
    """Grades from the threshold table. `change` replaces thresholds, `without` drops checks."""

    def __init__(self, thresholds):
        self.rules = {}
        for t in thresholds:
            if t["fitness_scenario"] in USES:
                self.rules.setdefault(t["fitness_scenario"], {})[t["metric_name"]] = (
                    t["operator"], number(t["usable_threshold"]), number(t["caution_threshold"]))
        if set(self.rules) != set(USES):
            raise SystemExit("quality_thresholds.csv does not cover the three uses")

    def check(self, row, use, metric, change=None):
        operator, usable, caution = self.rules[use][metric]
        usable, caution = (change or {}).get(metric, (usable, caution))
        value = number(row[metric])
        if value is None:
            return "pending"
        if compare(value, operator, usable):
            return "usable"
        return "caution" if caution is None or compare(value, operator, caution) else "not_recommended"

    def grade(self, row, use, change=None, without=()):
        levels = [self.check(row, use, m, change) for m in self.rules[use] if m not in without]
        if use == "approach_holding":
            levels.append(self.grade(row, "airborne_traffic", change, without))
        order = ["usable", "caution", "pending", "not_recommended"]
        return max(levels, key=order.index, default="usable")

    def all(self, row, change=None, without=()):
        return tuple(self.grade(row, use, change, without) for use in USES)


# ---- Values used in the documents -------------------------------------------------------


def pct(value, digits=1):
    return f"{100 * value:.{digits}f}%"


def whole(value):
    return f"{math.floor(value + 0.5):,}"  # half goes up, 186.5 becomes 187


def short(value):
    return f"{value:g}"


def distance_km(lat1, lon1, lat2, lon2):
    a, b, c, d = map(math.radians, (lat1, lon1, lat2, lon2))
    h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


def md(head, rows, align=None):
    align = align or ["---"] + ["---:"] * (len(head) - 1)
    return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in [head, align, *rows])


class Values:
    def __init__(self, folder):
        self.folder = folder
        self.data = {name: read(folder / f"{name}.csv") for name in TABLES}
        self.rows = self.data["airport_daily_quality"]
        self.airports = self.data["airports"]
        self.grader = Grader(self.data["quality_thresholds"])
        self.of = {a["icao"]: [r for r in self.rows if r["icao"] == a["icao"]] for a in self.airports}
        self.recalc = {}  # values that change with the new take-off and landing counts
        self.facts = {}
        self.collect()

    def column(self, field, icao=None):
        return [number(r[field]) for r in (self.of[icao] if icao else self.rows)]

    def days(self, use, grade, icao=None):
        rows = self.of[icao] if icao else self.rows
        return sum(r[f"fitness_{use}"] == grade for r in rows)

    def share(self, icao):
        ground = sum(self.column("ground_points_30km", icao))
        return ground / (ground + sum(self.column("air_points_30km", icao)))

    def changed(self, change=None, without=()):
        """Rows in which at least one of the three grades changes."""
        return sum(self.grader.all(r, change, without) != self.grader.all(r) for r in self.rows)

    def frankfurt_days(self, change=None):
        return [r["date_utc"] for r in self.of["EDDF"]
                if self.grader.grade(r, "ground_surface", change) == "not_recommended"]

    def collect(self):
        f, r = self.facts, self.recalc
        dates = sorted({row["date_utc"] for row in self.rows})
        f.update(rows=str(len(self.rows)), airports=str(len(self.airports)), days=str(len(dates)),
                 start=dates[0], end=dates[-1], thresholds=str(len(self.data["quality_thresholds"])),
                 grades=f"{len(self.rows) * len(USES):,}")
        for name in TABLES:
            f[f"fields_{name}"] = str(len(self.data[name][0]))
        for use, key in zip(USES, ("air", "app", "gnd"), strict=True):
            for grade, short_name in zip(GRADES, ("ok", "warn", "bad"), strict=True):
                f[f"{key}_{short_name}"] = str(self.days(use, grade))
                for icao in self.of:
                    f[f"{key}_{short_name}_{icao}"] = str(self.days(use, grade, icao))
        f["same_grades"] = str(sum(x["fitness_airborne_traffic"] == x["fitness_approach_holding"] for x in self.rows))
        for icao in self.of:
            f[f"share_{icao}"] = pct(self.share(icao))
        always = [i for i in self.of if self.days("ground_surface", "not_recommended", i) == len(dates)]
        f["never_ground"] = str(len(always))
        f["always_all"] = str(sum(all(self.days(u, "usable", i) == len(dates) for u in USES) for i in self.of))
        # Frankfurt
        bad = self.frankfurt_days()
        ratio = {x["date_utc"]: number(x["ground_point_ratio_30km"]) for x in self.of["EDDF"]}
        f.update(fra_bad=str(len(bad)), fra_first=bad[0], fra_last=bad[-1],
                 fra_high_in=pct(max(ratio[d] for d in bad)), fra_low_out=pct(min(v for d, v in ratio.items() if d not in bad)),
                 fra_high_in2=pct(max(ratio[d] for d in bad), 2), fra_low_out2=pct(min(v for d, v in ratio.items() if d not in bad), 2))
        f["fra_next"] = min(d for d in ratio if d > bad[-1])
        # Thresholds quoted in the text
        ground = self.grader.rules["ground_surface"]
        f.update(t_stale=f"{self.grader.rules['airborne_traffic']['stale_point_ratio'][1]:.0%}",
                 t_ratio=f"{ground['ground_point_ratio_30km'][1]:.0%}", t_ratio_low=f"{ground['ground_point_ratio_30km'][2]:.0%}",
                 t_share=f"{ground['ground_aircraft_ratio_5km'][1]:.0%}")
        # Munich, Gatwick, Rome, Copenhagen and Istanbul
        stale = {x["date_utc"]: x for x in self.of["EDDM"]}
        top = max(stale.values(), key=lambda x: number(x["stale_point_ratio"]))
        points = number(top["air_points_30km"]) + number(top["ground_points_30km"])
        f.update(muc_stale_min=pct(min(self.column("stale_point_ratio", "EDDM"))),
                 muc_stale_median=pct(median(self.column("stale_point_ratio", "EDDM"))),
                 muc_stale_days=str(sum(v >= 0.05 for v in self.column("stale_point_ratio", "EDDM"))),
                 muc_top_day=top["date_utc"], muc_top_stale=pct(number(top["stale_point_ratio"])),
                 muc_top_ground=pct(number(top["ground_point_ratio_30km"])),
                 muc_top_points=f"{points:,.0f}", muc_top_stale_points=whole(points * number(top["stale_point_ratio"])),
                 duplicate_max=pct(max(self.column("duplicate_ts_ratio"))),
                 duplicate_airport=max(self.rows, key=lambda x: number(x["duplicate_ts_ratio"]))["icao"])
        warn = [x for x in self.of["EGKK"] if x["fitness_ground_surface"] == "caution"]
        warn_share = [number(x["ground_aircraft_ratio_5km"]) for x in warn]
        f.update(lgw_share_median=pct(median(self.column("ground_aircraft_ratio_5km", "EGKK"))),
                 lgw_warn_min=pct(min(warn_share)), lgw_warn_max=pct(max(warn_share)),
                 lgw_local_median=pct(median(self.column("ground_aircraft_ratio_5km_local", "EGKK"))),
                 lgw_local_min=pct(min(self.column("ground_aircraft_ratio_5km_local", "EGKK"))),
                 fco_no_ground_days=str(sum(v == 0 for v in self.column("ground_aircraft_5km", "LIRF"))))
        cph = [x for x in self.of["EKCH"] if x["fitness_ground_surface"] == "not_recommended"]
        f.update(cph_day=cph[0]["date_utc"], cph_aircraft=cph[0]["ground_aircraft_5km"],
                 cph_median=whole(median(self.column("ground_aircraft_5km", "EKCH"))))
        for icao, end in FAR_RUNWAY_ENDS.items():
            ref = next(a for a in self.airports if a["icao"] == icao)
            f[f"runway_{icao}"] = f"{distance_km(number(ref['ref_lat_deg']), number(ref['ref_lon_deg']), *end):.2f} km"
        # Sensitivity
        metrics = [m for rules in self.grader.rules.values() for m in rules]
        effect = {m: self.changed(without=(m,)) for m in metrics}
        f.update({f"without_{m}": str(n) for m, n in effect.items()}, checks=str(len(metrics)),
                 checks_active=str(sum(n > 0 for n in effect.values())), checks_idle=str(sum(n == 0 for n in effect.values())))
        self.effect = effect
        for value in (0.04, 0.10, 0.15):
            f[f"stale_{100 * value:g}"] = str(self.changed({"stale_point_ratio": (value, 0.15)}))
        # Take-offs and landings
        for field, key in (("observed_takeoffs_5km", "takeoffs"), ("observed_landings_5km", "landings")):
            r[f"{key}_total"] = f"{sum(self.column(field)):,.0f}"
            for icao in self.of:
                r[f"{key}_{icao}"] = f"{sum(self.column(field, icao)):,.0f}"
        for icao in self.of:
            up, down = (sum(self.column(c, icao)) for c in ("observed_takeoffs_5km", "observed_landings_5km"))
            r[f"ratio_{icao}"] = f"{up / down:.2f}" if min(up, down) >= 100 else "too few"
        for name in TABLES:
            for ending in ("csv", "parquet"):
                path = self.folder / f"{name}.{ending}"
                r[f"size_{path.name}"] = r[f"sha256_{path.name}"] = "file missing"
                if path.is_file():
                    content = path.read_bytes()
                    r[f"size_{path.name}"] = f"{len(content):,}"
                    r[f"sha256_{path.name}"] = hashlib.sha256(content).hexdigest()

    # ---- Tables. `v` gives a value that depends on the take-off and landing counts ----

    def table(self, name, v):
        return getattr(self, f"table_{name}")(v)

    def name(self, a):
        return f"{a['icao']} {a['iata']}"

    def table_grades(self, v):
        return md(["Use", "Usable", "Caution", "Not recommended"],
                  [[label, *(self.days(use, g) for g in GRADES)] for use, label in USES.items()])

    def table_usable_days(self, v):
        return md(["Airport", *USES.values()],
                  [[self.name(a), *(self.days(u, "usable", a["icao"]) for u in USES)] for a in self.airports])

    def table_airport_grades(self, v):
        def cell(use, icao):
            return " / ".join(str(self.days(use, g, icao)) for g in GRADES)
        return md(["Airport", *USES.values()], [[self.name(a), *(cell(u, a["icao"]) for u in USES)] for a in self.airports])

    def table_airport_measures(self, v):
        def row(i):
            mid = lambda field: median(self.column(field, i))  # noqa: E731
            return [whole(sum(self.column("hit_aircraft_30km", i)) / len(self.of[i])), pct(self.share(i)),
                    pct(mid("ground_aircraft_ratio_5km")), f"{mid('dt_gap_p90_s'):.1f} s",
                    pct(mid("gap_gt_60s_ratio"), 2), pct(mid("stale_point_ratio"))]
        return md(["Airport", "Aircraft seen per day", "Ground ratio", "Ground aircraft share", "Update gap (p90)",
                   "Long gaps", "Stale reports"], [[self.name(a), *row(a["icao"])] for a in self.airports])

    def table_checks(self, v):
        out = []
        for use, label in USES.items():
            for metric in self.grader.rules[use]:
                levels = [self.grader.check(r, use, metric) for r in self.rows]
                out.append([label, MEASURES[metric], *(levels.count(g) for g in GRADES)])
        return md(["Use", "Check", "Usable", "Caution", "Not recommended"], out, ["---", "---", "---:", "---:", "---:"])

    def table_thresholds(self, v):
        out = []
        for use, label in USES.items():
            for metric, (operator, usable, caution) in self.grader.rules[use].items():
                show = (lambda x: "false") if metric == "no_observed_coverage" else short
                sign = {">=": "≥ ", "<=": "≤ ", "<": "< ", "==": ""}[operator]
                out.append([label, f"{MEASURES[metric]}, `{metric}`", sign + show(usable),
                            "no threshold" if caution is None else sign + show(caution)])
        return md(["Use", "Check", "Usable", "At least caution"], out, ["---"] * 4)

    def table_debounce(self, v):
        rows = [t for t in self.data["quality_thresholds"] if t["fitness_scenario"] == "transition_debounce"]
        return md(["Parameter", "Operator", "Value", "Unit"],
                  [[f"`{t['metric_name']}`", f"`{t['operator']}`", short(number(t["usable_threshold"])), t["unit"]] for t in rows],
                  ["---", "---", "---:", "---"])

    def table_without(self, v):
        return md(["Check left out", "Rows with another grade"],
                  [[MEASURES[m], n] for m, n in sorted(self.effect.items(), key=lambda x: -x[1])])

    def table_grid(self, v):
        def usable(ratio, share):
            change = {"ground_point_ratio_30km": (ratio, 0.05), "ground_aircraft_ratio_5km": (share, 0.15)}
            grades = [self.grader.grade(r, "ground_surface", change) for r in self.rows]
            if grades.count("not_recommended") != self.days("ground_surface", "not_recommended"):
                raise SystemExit("grid: the number of days not recommended changes, the text says it does not")
            if self.frankfurt_days(change) != self.frankfurt_days():
                raise SystemExit("grid: the Frankfurt days change, the text says they do not")
            return grades.count("usable")
        shares = (0.25, 0.35, 0.45)
        return md(["Ground ratio, usable from", *(f"Aircraft share from {s:.0%}" for s in shares)],
                  [[f"{g:.0%}", *(usable(g, s) for s in shares)] for g in (0.10, 0.15, 0.20)])

    def table_frankfurt_line(self, v):
        out = []
        for line in (0.03, 0.04, 0.045, 0.05, 0.055, 0.06):
            change = {"ground_point_ratio_30km": (0.20, line)}
            days = self.frankfurt_days(change)
            if days and date.fromisoformat(days[-1]) - date.fromisoformat(days[0]) != timedelta(len(days) - 1):
                raise SystemExit("frankfurt_line: the days are not in a row, the text says they are")
            out.append([pct(line), len(days), self.changed(change)])
        return md(["Lowest ground ratio for caution", "Frankfurt days not recommended", "Rows with another grade, all airports"], out)

    def table_movements(self, v):
        return md(["Airport", "Take-offs", "Landings", "Take-offs per landing"],
                  [[self.name(a), *(v(f"{k}_{a['icao']}") for k in ("takeoffs", "landings", "ratio"))] for a in self.airports])

    def table_files(self, v):
        return md(["File", "Rows", "Bytes", "SHA-256"],
                  [[f"`{n}.{e}`", len(self.data[n]), v(f"size_{n}.{e}"), f"`{v(f'sha256_{n}.{e}')}`"]
                   for n in TABLES for e in ("csv", "parquet")], ["---", "---:", "---:", "---"])


# ---- Checks ------------------------------------------------------------------------------


class Report:
    def __init__(self):
        self.errors = 0

    def result(self, title, problems, done):
        self.errors += len(problems)
        print(f"{'FAIL' if problems else 'ok  '} {title}: {done}")
        for p in problems:
            print(f"       - {p}")


def check_sums(folder):
    path = folder / "SHA256SUMS"
    if not path.is_file():
        return ["the data folder has no SHA256SUMS, the quickstart needs it"], "not compared"
    lines = [line.split() for line in path.read_text(encoding="utf-8").splitlines() if line]
    problems = [f"{n}.{e} is not listed" for n in TABLES for e in ("csv", "parquet")
                if f"{n}.{e}" not in {name.lstrip("*") for _, name in lines}]
    for digest, name in lines:
        file = folder / name.lstrip("*")
        if not file.is_file():
            problems.append(f"{file.name} is missing")
        elif hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            problems.append(f"{file.name} has another checksum")
    return problems, f"{len(lines)} files"


TYPE = {
    "date32": re.compile(r"\d{4}-\d\d-\d\d"), "string": re.compile(r".+", re.S), "bool": re.compile("true|false"),
    "int64": re.compile(r"-?\d+"), "int32": re.compile(r"-?\d+"),
    "float64": re.compile(r"-?\d+(\.\d+)?([eE][+-]?\d+)?")}


def dictionary_fields(text, table):
    """(field, type, nullable) of every row in the section of one table."""
    section = re.search(rf"^## `{table}`.*?$(.*?)(?=^## |\Z)", text, re.S | re.M)
    found = re.findall(r"^\| `(\w+)` \| `(\w+)` \|(?:[^|\n]*\|){2} ([^|\n]*) \|$", section[1] if section else "", re.M)
    return [(name, kind, not empty.startswith("Never")) for name, kind, empty in found]


def check_dictionary(values):
    text = (ROOT / "docs" / "DATA_DICTIONARY.md").read_text(encoding="utf-8")
    problems, count = [], 0
    for table in TABLES:
        rows, fields = values.data[table], dictionary_fields(text, table)
        count += len(fields)
        if [f for f, _, _ in fields] != list(rows[0]):
            problems.append(f"{table}: the fields in the dictionary are not those of the file")
            continue
        for field, kind, nullable in fields:
            cells = [r[field] for r in rows]
            if not nullable and "" in cells:
                problems.append(f"{table}.{field}: empty cells, but the dictionary says never")
            if any(c and not TYPE[kind].fullmatch(c) for c in cells):
                problems.append(f"{table}.{field}: values that are not {kind}")
    return problems, f"{count} fields in {len(TABLES)} tables"


def check_parquet(values):
    try:
        import pyarrow as pa
        import pyarrow.csv as pacsv
        import pyarrow.parquet as pq
    except ImportError:
        return [], "pyarrow is not installed, skipped"
    text = (ROOT / "docs" / "DATA_DICTIONARY.md").read_text(encoding="utf-8")
    names = {"date32": "date32[day]", "float64": "double"}
    problems = []
    for table in TABLES:
        path = values.folder / f"{table}.parquet"
        if not path.is_file():
            problems.append(f"{path.name} is missing")
            continue
        parquet = pq.read_table(path)
        actual = [(f.name, str(f.type), f.nullable) for f in parquet.schema]
        if actual != [(f, names.get(k, k), n) for f, k, n in dictionary_fields(text, table)]:
            problems.append(f"{table}: names, types or nullability differ from the dictionary")
        plain = pa.schema([pa.field(f.name, f.type) for f in parquet.schema])
        options = pacsv.ConvertOptions(column_types=plain)
        if not pacsv.read_csv(values.folder / f"{table}.csv", convert_options=options).equals(parquet.cast(plain)):
            problems.append(f"{table}: CSV and Parquet hold different values")
    return problems, f"{len(TABLES)} Parquet files against dictionary and CSV"


def check_grades(values):
    problems = []
    keys = {(r["date_utc"], r["icao"]) for r in values.rows}
    first, last = (date.fromisoformat(values.facts[k]) for k in ("start", "end"))
    if not len(keys) == len(values.rows) == len(values.airports) * ((last - first).days + 1):
        problems.append("not exactly one row per airport and day")
    for r in values.rows:
        for use, grade in zip(USES, values.grader.all(r), strict=True):
            if r[f"fitness_{use}"] != grade:
                problems.append(f"{r['date_utc']} {r['icao']} {use}: table {r[f'fitness_{use}']}, computed {grade}")
    total = len(values.rows) * len(USES)
    return problems, f"{total - len(problems):,} of {total:,} grades match"


def documents():
    """Markdown files of the repository. Without git, for example in a ZIP copy, all that are there."""
    try:
        listed = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.md"], cwd=ROOT,
                                capture_output=True, text=True, encoding="utf-8", check=True).stdout.split("\n")
        found = {ROOT / name for name in listed if name}
    except (OSError, subprocess.CalledProcessError):
        found = set()
    if ROOT / "README.md" not in found:
        found = {p for p in ROOT.rglob("*.md") if not {".git", ".venv"} & set(p.relative_to(ROOT).parts)}
    return sorted(p for p in found if p.is_file())


BLOCK = re.compile(r"<!-- (table|output): (.+?) -->\n(.*?)\n<!-- end -->", re.S)


def example_output(command, folder):
    script, *options = command.split()
    run = subprocess.run([sys.executable, str(ROOT / script), "--data", str(folder.resolve()), *options],
                         capture_output=True, text=True, encoding="utf-8", check=False)
    return run.stdout.strip() if run.returncode == 0 else f"exit {run.returncode}: {run.stderr.strip()}"


def flat(text):
    return re.sub(r"\s+", " ", text)


def release_passages(day):
    """The two passages that name the release. `day` is None as long as the date is open."""
    return {"CHANGELOG.md": f"Release date: {day or OPEN_DATE}",
            "README.md": f"> Jiahong Que ({day[:4] if day else OPEN_YEAR}). AirQue"}


def release_date():
    found = re.search(r"^date-released: (.+)$", (ROOT / "CITATION.cff").read_text(encoding="utf-8"), re.M)
    return found[1] if found else None


def check_release_date():
    day = release_date()
    problems = [f"{name}: not found: {passage}" for name, passage in release_passages(day).items()
                if (ROOT / name).read_text(encoding="utf-8").count(passage) != 1]
    return problems, day or "open"


def set_release_date(day, values):
    """Write the date into CHANGELOG.md and CITATION.cff and the year into README.md, all or nothing."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
        raise SystemExit("The date must look like 2027-01-31")
    try:
        date.fromisoformat(day)
    except ValueError as error:
        raise SystemExit(f"{day}: {error}") from None
    if day <= values.facts["end"]:
        raise SystemExit(f"{day} is not after the last day of the data, {values.facts['end']}")
    if release_date():
        raise SystemExit(f"The release date is already set: {release_date()}")
    changes = [(name, passage, release_passages(day)[name]) for name, passage in release_passages(None).items()]
    changes.append(("CITATION.cff", "\nversion: v0.1.0\n", f"\nversion: v0.1.0\ndate-released: {day}\n"))
    texts = {name: (ROOT / name).read_text(encoding="utf-8") for name, _, _ in changes}
    for name, old, new in changes:
        if texts[name].count(old) != 1:
            raise SystemExit(f"{name}: expected once: {old.strip()}. Nothing was changed.")
        texts[name] = texts[name].replace(old, new)
    for name, text in texts.items():
        with (ROOT / name).open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
    print(f"Release date {day} written to {', '.join(texts)}.\n")


def check_documents(values, listed):
    problems, tables, claims = [], 0, 0
    release = release_passages(release_date())
    waiting = lambda key: "{{RECALC: " + key + "}}"  # noqa: E731
    both = {**values.facts, **values.recalc}
    open_facts = {**values.facts, **{k: waiting(k) for k in values.recalc}}
    # Longest first, so that "2026-11-13" goes before "13".
    fixed = sorted([*listed["constants"], *listed["external"]], key=len, reverse=True)
    for path in documents():
        name = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        for kind, what, body in BLOCK.findall(text):
            tables += 1
            if kind == "table":
                good = body in (values.table(what, values.recalc.__getitem__), values.table(what, waiting))
            else:
                good = body == f"```text\n{example_output(what, values.folder)}\n```"
            if not good:
                problems.append(f"{name}: {kind} '{what}' is not what the data gives")
        rest = flat(BLOCK.sub(" ", text))
        for claim in listed["claims"].get(name, []):
            claims += 1
            for facts in (both, open_facts):
                wanted = flat(re.sub(r"\[\[([\w.]+)\]\]", lambda m, facts=facts: facts[m[1]], claim))
                if wanted in rest:
                    rest = rest.replace(wanted, " ~ ")
                    break
            else:
                problems.append(f"{name}: not found: {wanted}")
        if name in release:
            rest = rest.replace(release[name], " ~ ")
        rest = PLACEHOLDER.sub(" ", rest)
        rest = re.sub(r"\]\([^)]*\)|https?://\S+|```.*?```|`[^`]*`|<!--.*?-->", " ", rest)
        for text_part in fixed:
            rest = re.sub(rf"(?<![\w.,]){re.escape(text_part)}(?![\w%]|[.,]\d)", " ", rest)
        for m in re.finditer(r"\d[\d.,:-]*%?", rest):
            problems.append(f"{name}: number without a source: '{rest[max(0, m.start() - 30):m.end() + 20].strip()}'")
    return problems, f"{tables} tables and outputs, {claims} passages with values from the data"


def anchors(text):
    heads = re.findall(r"^#+ (.+)$", re.sub(r"```.*?```", "", text, flags=re.S), re.M)
    return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in heads}


def check_links():
    problems, count = [], 0
    for path in documents():
        text = path.read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            if re.match(r"https?:|mailto:", target):
                continue
            count += 1
            file, _, anchor = target.partition("#")
            goal = (path.parent / file) if file else path
            if not goal.exists():
                problems.append(f"{path.relative_to(ROOT).as_posix()}: {target} does not exist")
            elif anchor and anchor not in anchors(goal.read_text(encoding="utf-8")):
                problems.append(f"{path.relative_to(ROOT).as_posix()}: no heading for {target}")
    return problems, f"{count} relative links"


def fill(values):
    count = 0

    def value(m):
        nonlocal count
        if m[1] != "RECALC" or m[2] not in values.recalc:
            return m[0]
        count += 1
        return values.recalc[m[2]]

    for path in documents():
        text = path.read_text(encoding="utf-8")
        with path.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(PLACEHOLDER.sub(value, text))
    print(f"Filled {count} placeholders.\n")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Check the documentation against the data")
    parser.add_argument("--data", type=Path, default=ROOT / "data" / "v0.1.0")
    parser.add_argument("--fill", action="store_true", help="write values into the RECALC placeholders")
    parser.add_argument("--release", action="store_true", help="fail while placeholders are open")
    parser.add_argument("--set-release-date", metavar="YYYY-MM-DD", help="write the date into the three files that name it")
    args = parser.parse_args()
    absent = [f"{n}.csv" for n in TABLES if not (args.data / f"{n}.csv").is_file()]
    if absent:
        raise SystemExit(f"Not found in {args.data}: {', '.join(absent)}")

    values = Values(args.data)
    listed = json.loads((ROOT / "scripts" / "doc_claims.json").read_text(encoding="utf-8"))
    if args.fill:
        fill(values)
    if args.set_release_date:
        set_release_date(args.set_release_date, values)
    report = Report()
    report.result("Checksums", *check_sums(args.data))
    report.result("Data dictionary", *check_dictionary(values))
    report.result("Parquet", *check_parquet(values))
    report.result("Grades", *check_grades(values))
    report.result("Documents", *check_documents(values, listed))
    report.result("Links", *check_links())
    report.result("Release date", *check_release_date())
    open_ones = [f"{p.relative_to(ROOT).as_posix()}: {m[0]}" for p in documents()
                 for m in PLACEHOLDER.finditer(p.read_text(encoding="utf-8"))]
    if args.release:
        report.result("Placeholders", open_ones, f"{len(open_ones)} open")
    else:
        print(f"note Placeholders: {len(open_ones)} open (--release lists them and fails)")
    print("note Listed, not computed from the data: " + "; ".join(listed["external"]))
    print("\nFAILED" if report.errors else "\nPASSED")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
