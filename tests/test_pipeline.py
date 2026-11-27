import csv
import sqlite3
import sys
import unittest
from pathlib import Path

import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parents[1]
CLEAN_DIR = PROJECT_DIR / "data" / "clean"
FACT_FILE = CLEAN_DIR / "fact_transaction.csv"
DATABASE_FILE = PROJECT_DIR / "data" / "fraud_analysis.db"
RESULT_FILE = PROJECT_DIR / "reports" / "test_results.csv"

DIMENSIONS = {
    "dim_date": ("date_key", "date_key"),
    "dim_card": ("card_key", "card_key"),
    "dim_merchant": ("merchant_key", "merchant_key"),
    "dim_channel": ("channel_key", "channel_key"),
    "dim_location": ("location_key", "location_key"),
}
FOREIGN_KEYS = {
    "date_key": ("dim_date", "date_key"),
    "card_key": ("dim_card", "card_key"),
    "merchant_key": ("dim_merchant", "merchant_key"),
    "channel_key": ("dim_channel", "channel_key"),
    "location_key": ("dim_location", "location_key"),
}


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fact = pd.read_csv(FACT_FILE)
        cls.dimensions = {
            table: pd.read_csv(CLEAN_DIR / f"{table}.csv")
            for table in DIMENSIONS
        }
        cls.database = sqlite3.connect(DATABASE_FILE)

    @classmethod
    def tearDownClass(cls):
        cls.database.close()

    def test_no_duplicate_keys(self):
        key_columns = [("fact_transaction", self.fact, "transaction_key")]
        key_columns.extend(
            (table, self.dimensions[table], csv_key)
            for table, (csv_key, _) in DIMENSIONS.items()
        )

        for table, frame, key in key_columns:
            self.assertFalse(
                frame[key].duplicated().any(),
                f"{table}.{key} contains duplicate keys",
            )

        self.assertFalse(
            self.fact["transaction_id"].duplicated().any(),
            "fact_transaction.transaction_id contains duplicates",
        )

    def test_no_missing_required_fields(self):
        tables = {
            "fact_transaction": self.fact,
            **self.dimensions,
        }

        for table, frame in tables.items():
            missing = frame.isna().sum()
            missing = missing[missing > 0]
            self.assertTrue(
                missing.empty,
                f"{table} has missing values: {missing.to_dict()}",
            )

            for column in frame.columns:
                if not pd.api.types.is_string_dtype(frame[column]):
                    continue
                blank = frame[column].astype(str).str.strip().eq("")
                self.assertFalse(
                    blank.any(),
                    f"{table}.{column} contains blank required values",
                )

    def test_valid_value_ranges(self):
        amount = pd.to_numeric(self.fact["amount"], errors="coerce")
        labels = pd.to_numeric(self.fact["is_fraud"], errors="coerce")
        timestamps = pd.to_datetime(
            self.fact["transaction_timestamp"], errors="coerce"
        )

        self.assertFalse(amount.isna().any(), "amount contains invalid values")
        self.assertTrue((amount >= 0).all(), "amount must be non-negative")
        self.assertTrue(
            labels.isin([0, 1]).all(),
            "is_fraud must contain only 0 or 1",
        )
        self.assertFalse(
            timestamps.isna().any(),
            "transaction_timestamp contains invalid values",
        )
        self.assertTrue(
            self.dimensions["dim_channel"]["channel_name"].isin(
                ["POS", "Online", "ATM", "Contactless"]
            ).all(),
            "dim_channel contains an unsupported channel",
        )

        dates = self.dimensions["dim_date"]
        self.assertTrue(dates["month"].between(1, 12).all())
        self.assertTrue(dates["day"].between(1, 31).all())
        self.assertFalse(
            pd.to_datetime(dates["date_value"], errors="coerce").isna().any(),
            "dim_date.date_value contains invalid dates",
        )

    def test_python_totals_match_sql_totals(self):
        sql_count, sql_amount, sql_fraud = self.database.execute(
            """
            SELECT COUNT(*), COALESCE(SUM(amount), 0),
                   COALESCE(SUM(is_fraud), 0)
            FROM fact_transaction
            """
        ).fetchone()

        self.assertEqual(
            len(self.fact),
            sql_count,
            "Python and SQL transaction counts differ",
        )
        self.assertAlmostEqual(
            round(float(self.fact["amount"].sum()), 2),
            round(float(sql_amount), 2),
            places=2,
            msg="Python and SQL transaction amount totals differ",
        )
        self.assertEqual(
            int(self.fact["is_fraud"].sum()),
            sql_fraud,
            "Python and SQL fraud transaction totals differ",
        )

    def test_every_fact_row_matches_a_dimension(self):
        for foreign_key, (table, dimension_key) in FOREIGN_KEYS.items():
            dimension_values = set(self.dimensions[table][dimension_key])
            unmatched = self.fact.loc[
                ~self.fact[foreign_key].isin(dimension_values),
                ["transaction_key", foreign_key],
            ]
            self.assertTrue(
                unmatched.empty,
                f"{len(unmatched)} fact rows have no matching "
                f"{table}.{dimension_key}",
            )

        violations = self.database.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
        self.assertEqual(
            violations,
            [],
            f"SQLite foreign-key violations found: {violations[:5]}",
        )


class ReportingTestResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self._record(test, "PASS", "Test passed")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._record(test, "FAIL", str(err[1]))

    def addError(self, test, err):
        super().addError(test, err)
        self._record(test, "FAIL", str(err[1]))

    def _record(self, test, status, message):
        test_name = test.id().rsplit(".", 1)[-1]
        self.records.append(
            {"test_case": test_name, "status": status, "message": message}
        )
        self.stream.writeln(f"{status}: {test_name}")


class ReportingTestRunner(unittest.TextTestRunner):
    resultclass = ReportingTestResult

    def run(self, test):
        result = super().run(test)
        RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)
        with RESULT_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file, fieldnames=["test_case", "status", "message"]
            )
            writer.writeheader()
            writer.writerows(result.records)
        print(f"Test results saved to: {RESULT_FILE}")
        return result


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PipelineTests)
    test_result = ReportingTestRunner(
        stream=sys.stdout, verbosity=0
    ).run(suite)
    sys.exit(not test_result.wasSuccessful())
