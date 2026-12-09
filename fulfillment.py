"""Generate fictional order data and report delivery performance as of one date."""

import argparse
from datetime import date, timedelta
from pathlib import Path
import random
import sqlite3

PROJECT = Path(__file__).resolve().parent
DEMO_START = date(2025, 1, 1)
DEMO_CUTOFF = date(2025, 3, 31)


def demo_orders():
    """Yield one order per row, with at most one delivery per order."""
    rng = random.Random(42)
    for order_id in range(1, 1501):
        ordered_on = DEMO_START + timedelta(days=rng.randrange(90))
        warehouse = rng.choices(
            ("North", "Central", "South"), weights=(40, 35, 25)
        )[0]
        carrier = rng.choice(("Cedar Freight", "Pine Parcel"))
        promised_on = ordered_on + timedelta(days=rng.randint(2, 5))
        units = rng.randint(2, 20)

        late_chance = {"North": 0.06, "Central": 0.10, "South": 0.23}[warehouse]
        if carrier == "Cedar Freight":
            late_chance += 0.05
        short_chance = 0.10 if warehouse == "South" else 0.04

        if rng.random() < 0.025:
            delivered_on, delivered_units = None, None
        else:
            offset = rng.randint(1, 6) if rng.random() < late_chance else -rng.randint(0, 1)
            delivered_on = (promised_on + timedelta(days=offset)).isoformat()
            delivered_units = units - 1 if rng.random() < short_chance else units

        yield (
            order_id, warehouse, carrier, ordered_on.isoformat(),
            promised_on.isoformat(), units, delivered_on, delivered_units,
        )


def prepare_database(connection):
    connection.executescript((PROJECT / "sql/schema.sql").read_text(encoding="utf-8"))


def summarize(connection, cutoff):
    query = (PROJECT / "sql/summary.sql").read_text(encoding="utf-8")
    return connection.execute(query, {"as_of": cutoff.isoformat()}).fetchall()


def render_report(rows, cutoff):
    lines = [
        "# Fulfillment performance",
        "",
        f"Synthetic orders through **{cutoff.isoformat()}**, at the end of the reporting date.",
        "",
    ]
    if not rows:
        lines.append("No orders were due by this date.")
        return "\n".join(lines)

    lines.extend([
        "| Segment | Name | Due | OTIF | OTIF % | Late only | Short only | Late and short | Undelivered |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    for segment, name, due, otif, rate, late, short, both, open_orders in rows:
        lines.append(
            f"| {segment} | {name} | {due} | {otif} | {rate:.1f}% | "
            f"{late} | {short} | {both} | {open_orders} |"
        )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--as-of", type=date.fromisoformat, default=DEMO_CUTOFF,
                        help="reporting cutoff in YYYY-MM-DD format (default: %(default)s)")
    args = parser.parse_args()
    with sqlite3.connect(":memory:") as connection:
        prepare_database(connection)
        connection.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?)", demo_orders())
        print(render_report(summarize(connection, args.as_of), args.as_of))


if __name__ == "__main__":
    main()
