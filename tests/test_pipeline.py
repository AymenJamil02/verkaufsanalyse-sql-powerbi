"""Tests mit einem kleinen, von Hand geschriebenen Testdatensatz (keine echten Daten)."""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.bereinigen import bereinigen  # noqa: E402
from src.laden import laden  # noqa: E402
from src.kennzahlen import berechnen, abfragen_lesen  # noqa: E402


def testdaten() -> pd.DataFrame:
    zeilen = [
        # Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer ID, Country
        ("1001", "85123A", "WHITE HEART", 2, "2010-01-05 10:00", 2.50, 1, "United Kingdom"),
        ("1001", "22423", "CAKE STAND", 1, "2010-01-05 10:00", 12.00, 1, "United Kingdom"),
        ("1002", "85123A", "WHITE HEART", 4, "2010-02-07 11:00", 2.50, 1, "United Kingdom"),
        ("1003", "22423", "CAKE STAND", 3, "2010-02-08 12:00", 12.00, 2, "Germany"),
        ("1003", "22423", "CAKE STAND", 3, "2010-02-08 12:00", 12.00, 2, "Germany"),   # Duplikat
        ("C1004", "22423", "CAKE STAND", -1, "2010-02-09 12:00", 12.00, 2, "Germany"),  # Storno
        ("1005", "POST", "POSTAGE", 1, "2010-02-10 09:00", 18.00, 3, "France"),        # Porto
        ("1006", "85123A", "WHITE HEART", 5, "2010-02-11 09:00", 2.50, None, "France"),  # ohne Kunde
        ("1007", "21212", "CASES", 0, "2010-02-12 09:00", 0.55, 3, "France"),          # Menge 0
    ]
    return pd.DataFrame(zeilen, columns=["Invoice", "StockCode", "Description", "Quantity",
                                         "InvoiceDate", "Price", "Customer ID", "Country"])


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.df, self.protokoll = bereinigen(testdaten())
        self.zeilen = laden(self.df, self.tmp / "test.db")
        self.erg = berechnen(self.tmp / "test.db", self.tmp / "results")

    def test_bereinigung(self):
        p = self.protokoll
        self.assertEqual(p["zeilen_roh"], 9)
        self.assertEqual(p["ohne_kunden_id"], 1)
        self.assertEqual(p["stornierungen"], 1)
        self.assertEqual(p["menge_oder_preis_nicht_positiv"], 1)
        self.assertEqual(p["keine_produkte"], 1)
        self.assertEqual(p["duplikate"], 1)
        self.assertEqual(p["zeilen_bereinigt"], 4)

    def test_normalisierung(self):
        self.assertEqual(self.zeilen, {"kunden": 2, "produkte": 2, "bestellungen": 3, "positionen": 4})

    def test_fremdschluessel_gueltig(self):
        with sqlite3.connect(self.tmp / "test.db") as con:
            self.assertEqual(con.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_kennzahlen(self):
        g = self.erg["gesamtkennzahlen"].iloc[0]
        # Umsatz: 2*2,5 + 12 + 4*2,5 + 3*12 = 63
        self.assertAlmostEqual(g["umsatz_gesamt"], 63.0)
        self.assertEqual(g["kunden"], 2)
        self.assertAlmostEqual(g["wiederkaufquote_prozent"], 50.0)  # nur Kunde 1 kauft zweimal
        monate = self.erg["umsatz_pro_monat"].set_index("monat")["umsatz"].to_dict()
        self.assertEqual(monate, {"2010-01": 17.0, "2010-02": 46.0})
        top = self.erg["top10_produkte"]
        self.assertEqual(top.iloc[0]["artikel_nr"], "22423")

    def test_alle_abfragen_exportiert(self):
        for name in abfragen_lesen():
            self.assertTrue((self.tmp / "results" / f"{name}.csv").exists())


if __name__ == "__main__":
    unittest.main()
