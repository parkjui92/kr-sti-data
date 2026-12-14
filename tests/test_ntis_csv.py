import csv
import tempfile
from pathlib import Path
import unittest
from ntis_csv import COLUMNS,lookup


class NTIS(unittest.TestCase):
    def find(self,rows,schema=0):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"test.csv"
            with path.open("w",encoding="utf-8-sig",newline="") as f:
                w=csv.writer(f)
                w.writerow([*COLUMNS[schema],"연구책임자명"])
                for key,year in rows:
                    w.writerow([year,"부처","사업",key,"2017M3A7B8065394","비공개값"])
            return lookup(path,2018,"NRF-2017M3A7B8065394")

    def test_both(self):
        for s in (0,1):
            d=self.find([("ID",2018),("ID",2018)],s)
            self.assertEqual(d["status"],"unique")
            self.assertNotIn("비공개값",str(d))
            self.assertNotIn("ID",str(d))

    def test_ambiguous(self):
        d=self.find([("A",2018),("B",2018)])
        self.assertEqual(d["status"],"ambiguous")
        self.assertNotIn("agency",d)

    def test_absence(self):
        self.assertEqual(self.find([("A",2019)])["status"],"not_in_export")
