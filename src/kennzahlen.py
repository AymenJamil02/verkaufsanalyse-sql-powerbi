"""Führt die Abfragen aus sql/kennzahlen.sql aus und exportiert sie als CSV für Power BI."""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path

import pandas as pd

SQL = Path(__file__).resolve().parents[1] / "sql" / "kennzahlen.sql"


def abfragen_lesen(pfad: Path = SQL) -> dict[str, str]:
    """Zerlegt die SQL-Datei an den Markierungen '-- name: <name>'."""
    teile = re.split(r"^-- name: (\w+)\s*$", pfad.read_text(encoding="utf-8"), flags=re.M)
    return {teile[i]: teile[i + 1].strip() for i in range(1, len(teile), 2)}


def berechnen(db_pfad, ausgabe: Path) -> dict[str, pd.DataFrame]:
    ausgabe.mkdir(parents=True, exist_ok=True)
    ergebnisse = {}
    with sqlite3.connect(db_pfad) as con:
        for name, sql in abfragen_lesen().items():
            df = pd.read_sql_query(sql, con)
            # Semikolon + Dezimalkomma: öffnet sich in deutschem Excel/Power BI ohne Umstellen
            df.to_csv(ausgabe / f"{name}.csv", index=False, sep=";", decimal=",", encoding="utf-8-sig")
            ergebnisse[name] = df
    return ergebnisse
