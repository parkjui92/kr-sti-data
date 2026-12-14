import csv
from pathlib import Path
import unittest
from budget_record import reconcile


class BudgetTest(unittest.TestCase):
    def setUp(self):
        with (Path(__file__).resolve().parents[1]/"examples/nano-2018.csv").open(encoding="utf-8") as f:
            self.rows = list(csv.DictReader(f))

    def test_conflict(self):
        r = reconcile(self.rows)
        self.assertEqual(r["status"],"conflict")
        self.assertIsNone(r["amount_krw"])

    def test_identity(self):
        for key in ("year","agency","account","program_code"):
            with self.assertRaises(ValueError):
                reconcile([self.rows[0],dict(self.rows[1],**{key:"기타"})])

    def test_convert(self):
        a,b = self.rows
        self.assertIsNone(reconcile([a,a])["amount_krw"])
        self.assertEqual(reconcile([dict(a,amount="100"),dict(b,amount="1")])["amount_krw"],10**8)
