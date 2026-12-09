from datetime import date
import sqlite3
import unittest

from fulfillment import DEMO_CUTOFF, demo_orders, prepare_database, summarize


class FulfillmentSummaryTests(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        self.addCleanup(self.connection.close)
        prepare_database(self.connection)

    def test_snapshot_classifies_orders_using_the_reporting_cutoff(self):
        deliveries = [
            ("2025-03-12", "2025-03-12", 5),
            ("2025-03-11", "2025-03-12", 5),
            ("2025-03-11", "2025-03-11", 4),
            ("2025-03-11", "2025-03-12", 4),
            ("2025-03-11", "2025-03-13", 5),
            ("2025-03-12", None, None),
            ("2025-03-13", "2025-03-12", 5),
        ]
        self.connection.executemany(
            """
            INSERT INTO orders VALUES (?, 'North', 'Pine Parcel', '2025-03-10', ?, 5, ?, ?)
            """,
            [(index, *delivery) for index, delivery in enumerate(deliveries, 1)],
        )
        self.assertEqual(
            summarize(self.connection, date(2025, 3, 12))[0],
            ("Network", "All orders", 6, 1, 16.7, 1, 1, 1, 2),
        )
        self.assertEqual(summarize(self.connection, date(2025, 3, 10)), [])

    def test_demo_totals_reconcile_across_both_breakdowns(self):
        self.connection.executemany(
            "INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?)", demo_orders()
        )
        network, *segments = summarize(self.connection, DEMO_CUTOFF)
        self.assertEqual(network[:5], ("Network", "All orders", 1434, 1150, 80.2))
        for row in [network, *segments]:
            self.assertEqual(row[2], row[3] + sum(row[5:]))
        for segment in ("Warehouse", "Carrier"):
            for column in (2, 3, 5, 6, 7, 8):
                self.assertEqual(
                    network[column], sum(row[column] for row in segments if row[0] == segment)
                )


if __name__ == "__main__":
    unittest.main()
