# Warehouse Fulfillment Analytics

A Python and SQL case study for a logistics team tracking whether orders arrive **on time and in full (OTIF)**. It produces an auditable delivery scorecard by warehouse and carrier from 1,500 fictional orders.

[View the sample scorecard](demo-report.md)

## What the March scorecard shows

The network delivered **80.2% OTIF** across 1,434 orders due by March 31, 2025. Of the 284 misses, 163 were delivered late and in full, the largest exception category.

South recorded **63.4% OTIF** and accounted for 136 of the network's 284 misses, about 48%. In this scenario, I would review South's dispatch and carrier handoff timestamps first. The demo tracks promised and delivered dates, so the scorecard can identify where to investigate and leaves the cause open. The generator deliberately makes late and short deliveries more common in South.

## Reproduce the analysis

Requires Python 3.10+ and its standard library.

```bash
python3 fulfillment.py
python3 fulfillment.py --as-of 2025-03-15
python3 -m unittest -v
```

The script generates the same order history on every run, loads it into an in-memory SQLite database, and prints a Markdown report. To recreate the checked-in sample, run `python3 fulfillment.py > demo-report.md`.

## KPI rules

- **Denominator** includes orders with a promised date on or before the reporting cutoff. Orders due on the cutoff count because the snapshot represents the end of that day.
- **Numerator** includes due orders delivered by the promised date with the full ordered quantity.
- **Exceptions** are mutually exclusive. An observed delivery can be late, short, or both. An order without a delivery observed by the cutoff is undelivered, including one that arrives after the cutoff.
- The model allows one delivery per order and uses calendar dates. Split shipments, cancellations, and business-day calendars would require changes to the model.
- Carrier rates are descriptive. A performance comparison for real operations would account for routing and order mix.

The [schema](sql/schema.sql) defines the order grain and constraints. The [SQL query](sql/summary.sql) builds the reporting snapshot, classifies orders, and aggregates the scorecard. [Tests](test_fulfillment.py) cover cutoff boundaries and reconcile the scorecard totals.
