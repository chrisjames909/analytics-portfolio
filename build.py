"""Generate fictional datasets, run the SQLite analyses, and export dashboard data."""
import argparse
import calendar
import csv
import io
import json
import random
import sqlite3
from datetime import date as iso_date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MONTHS = [f"2025-{month:02d}" for month in range(1, 13)]
REGIONS = ["Central", "North", "South", "West"]
CATEGORIES = ["Accessories", "Home Office", "Storage", "Technology"]
CHANNELS = ["Direct", "Marketplace", "Wholesale"]
PLANS = ["Basic", "Plus", "Premium"]


def date(rng, month):
    year, number = map(int, month.split("-"))
    return f"{month}-{rng.randint(1, calendar.monthrange(year, number)[1]):02d}"


def deliveries():
    rng = random.Random(219)
    rows = []
    for month in MONTHS:
        for region in REGIONS:
            for _ in range(rng.randint(90, 150)):
                late_risk = {"Central": .09, "North": .07, "South": .21, "West": .12}[region]
                if region == "South" and month >= "2025-08":
                    late_risk += .07
                if rng.random() < .035:
                    outcome = "Cancelled"
                elif rng.random() < late_risk:
                    outcome = "Late"
                else:
                    outcome = "On time"
                transit_days = {"Cancelled": None, "Late": rng.randint(5, 9), "On time": rng.randint(2, 4)}
                rows.append((len(rows) + 1, date(rng, month), region, outcome, transit_days[outcome]))
    return rows


def revenue():
    rng = random.Random(320)
    targets = []
    sales = []
    for month in MONTHS:
        for category in CATEGORIES:
            base_price = {"Accessories": 3000, "Home Office": 9000, "Storage": 5000, "Technology": 17500}[category]
            for channel in CHANNELS:
                units_plan = {"Direct": 84, "Marketplace": 67, "Wholesale": 94}[channel]
                target = round(units_plan * base_price * .96)
                targets.append((month, category, channel, target))
                traffic = .52 if category == "Technology" and channel == "Marketplace" else 1
                for _ in range(rng.randint(18, 24)):
                    quantity = max(1, round(rng.randint(1, 8) * units_plan / 100 * traffic))
                    gross = quantity * base_price
                    discount = round(gross * rng.choice((0, .05, .1, .15)))
                    refund = (gross - discount) if rng.random() < .045 else 0
                    sales.append((len(sales) + 1, date(rng, month), category, channel, gross, discount, refund))
    return {"sales": sales, "targets": targets}


def subscriptions():
    rng = random.Random(821)
    rows = []
    for month in MONTHS:
        for plan in PLANS:
            for _ in range(rng.randint(68, 110)):
                tenure = rng.randint(1, 30)
                tickets = rng.choices([0, 1, 2, 3, 4], weights=[55, 22, 11, 8, 4])[0]
                usage = rng.randint(0, 27)
                risk = .035 + .15 * (tenure <= 3) + .17 * (tickets >= 2) + .11 * (usage <= 5)
                rows.append((len(rows) + 1, date(rng, month), plan, tenure, tickets, usage,
                             {"Basic": 2900, "Plus": 5900, "Premium": 9900}[plan], int(rng.random() < risk)))
    return rows


def normalize_date(value):
    if "/" in value:
        return datetime.strptime(value, "%m/%d/%Y").date().isoformat()
    return iso_date.fromisoformat(value).isoformat()


def dirty_sample(table, rows):
    """Produce reproducible export defects to exercise intake validation."""
    specification = {
        "deliveries": (1, (2, 3), 3, "UNKNOWN"),
        "sales": (1, (2, 3), 5, -100),
        "subscriptions": (1, (2,), 7, 2),
    }
    date_index, labels, reject_index, invalid = specification[table]
    exported = []
    for position, row in enumerate(rows):
        values = list(row)
        if position % 53 == 0:
            values[date_index] = datetime.strptime(values[date_index], "%Y-%m-%d").strftime("%m/%d/%Y")
        if position % 83 == 0:
            for label in labels:
                values[label] = f"  {values[label].lower()}  "
        exported.append(tuple(values))
        if position % 227 == 0:
            exported.append(tuple(values))
        if position % 461 == 0:
            invalid_row = list(values)
            invalid_row[0] = len(rows) + position + 1
            invalid_row[reject_index] = invalid
            exported.append(tuple(invalid_row))
    return exported


def clean(connection, table, raw_rows):
    audit = dict(raw_rows=len(raw_rows), kept=0, standardized_rows=0, duplicate_rows=0, rejected_rows=0)
    accepted = []
    rejected = []
    canonical = {}
    for row in raw_rows:
        key = row[0]
        if key in canonical:
            if canonical[key] != row:
                raise ValueError(f"Conflicting rows for {table} key {key}")
            audit["duplicate_rows"] += 1
            continue
        canonical[key] = row
        values = list(row)
        try:
            values[1] = normalize_date(values[1])
            label_indexes = (2,) if table == "subscriptions" else (2, 3)
            for index in label_indexes:
                values[index] = values[index].strip().capitalize() if table == "deliveries" else values[index].strip().title()
            connection.execute(f"INSERT INTO {table} VALUES ({', '.join('?' for _ in values)})", values)
        except (ValueError, sqlite3.IntegrityError) as error:
            audit["rejected_rows"] += 1
            rejected.append((*row, str(error)))
            continue
        cleaned = tuple(values)
        accepted.append(cleaned)
        audit["standardized_rows"] += int(cleaned != row)
    audit["kept"] = len(accepted)
    assert audit["raw_rows"] == audit["kept"] + audit["duplicate_rows"] + audit["rejected_rows"]
    return accepted, rejected, audit


def csv_text(headers, rows):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(headers)
    writer.writerows(rows)
    return buffer.getvalue()


def export(project, tables):
    folder = ROOT / project
    cleaned_tables = {}
    quality = {}
    with sqlite3.connect(":memory:") as connection:
        connection.row_factory = sqlite3.Row
        connection.executescript((folder / "schema.sql").read_text(encoding="utf-8"))
        for table, rows in tables.items():
            headers = [row[1] for row in connection.execute(f"PRAGMA table_info({table})")]
            if not headers:
                raise ValueError(f"Missing table {table}")
            if table == "targets":
                connection.executemany("INSERT INTO targets VALUES (?, ?, ?, ?)", rows)
                cleaned_tables[table] = rows
            else:
                raw_rows = dirty_sample(table, rows)
                cleaned_tables[table], rejected, quality[table] = clean(connection, table, raw_rows)
                assert cleaned_tables[table] == rows
                write(folder / f"{table}_raw.csv", csv_text(headers, raw_rows))
                write(folder / f"{table}_rejected.csv", csv_text([*headers, "reason"], rejected))
            write(folder / f"{table}.csv", csv_text(headers, cleaned_tables[table]))
        query = (folder / "analysis.sql").read_text(encoding="utf-8")
        aggregates = [dict(row) for row in connection.execute(query)]
        reconcile(project, cleaned_tables, aggregates)
        write(folder / "quality.json", json.dumps(quality, indent=2) + "\n")
        write(folder / "data.js", "window.REPORT_DATA = " + json.dumps(aggregates, indent=2) + ";\n")
        return aggregates


def reconcile(project, tables, aggregates):
    if project == "delivery-operations":
        assert len(aggregates) == len(MONTHS) * len(REGIONS)
        raw = tables["deliveries"]
        assert sum(row["orders"] for row in aggregates) == len(raw)
        for field, status in (("on_time", "On time"), ("late", "Late"), ("cancelled", "Cancelled")):
            assert sum(row[field] for row in aggregates) == sum(row[3] == status for row in raw)
        assert sum(row["transit_days"] for row in aggregates) == sum(row[4] or 0 for row in raw)
    elif project == "revenue-reporting":
        assert len(aggregates) == len(MONTHS) * len(CATEGORIES) * len(CHANNELS)
        assert sum(row["net"] for row in aggregates) == sum(
            gross - discount - refund for _, _, _, _, gross, discount, refund in tables["sales"]
        )
        assert sum(row["target"] for row in aggregates) == sum(row[3] for row in tables["targets"])
        assert sum(row["orders"] for row in aggregates) == len(tables["sales"])
    else:
        raw = tables["subscriptions"]
        assert sum(row["customers"] for row in aggregates) == len(raw)
        assert sum(row["churned"] for row in aggregates) == sum(row[7] for row in raw)
        assert sum(row["churn_mrr"] for row in aggregates) == sum(row[6] for row in raw if row[7])


def write(path, content):
    if CHECK_ONLY:
        if not path.is_file() or path.read_text(encoding="utf-8") != content:
            raise AssertionError(f"Generated output is missing or stale: {path.relative_to(ROOT)}")
    else:
        path.write_text(content, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate outputs without rewriting files")
    CHECK_ONLY = parser.parse_args().check
    export("delivery-operations", {"deliveries": deliveries()})
    export("revenue-reporting", revenue())
    export("customer-retention", {"subscriptions": subscriptions()})
    print("Delivery, revenue, and retention reports reconciled to the source records.")
