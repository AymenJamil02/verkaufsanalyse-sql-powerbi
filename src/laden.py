"""Überführt die bereinigten Daten in das normalisierte SQLite-Datenmodell (sql/schema.sql)."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

SQL = Path(__file__).resolve().parents[1] / "sql"


def _haeufigster(werte: pd.Series):
    werte = werte.dropna()
    return werte.mode().iloc[0] if len(werte) else None


def tabellen_bilden(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Teilt die flache Tabelle in Kunden, Produkte, Bestellungen und Positionen auf."""
    # Ein Kunde kann in seltenen Fällen mehreren Ländern zugeordnet sein: häufigstes Land nehmen
    kunden = df.groupby("kunden_id")["land"].agg(_haeufigster).reset_index()
    # Dieselbe Artikelnummer hat teils leicht unterschiedliche Beschreibungen: häufigste nehmen
    produkte = df.groupby("artikel_nr")["beschreibung"].agg(_haeufigster).reset_index()
    bestellungen = (df.groupby("rechnung_nr")
                      .agg(kunden_id=("kunden_id", "first"), datum=("datum", "min"))
                      .reset_index())
    bestellungen["datum"] = bestellungen["datum"].dt.strftime("%Y-%m-%d %H:%M:%S")
    positionen = df[["rechnung_nr", "artikel_nr", "menge", "stueckpreis"]]
    return {"kunden": kunden, "produkte": produkte, "bestellungen": bestellungen, "positionen": positionen}


def laden(df: pd.DataFrame, db_pfad) -> dict[str, int]:
    """Legt die Datenbank neu an, füllt sie und gibt die Zeilenzahl je Tabelle zurück."""
    tabellen = tabellen_bilden(df)
    with sqlite3.connect(db_pfad) as con:
        con.execute("PRAGMA foreign_keys = ON")
        con.executescript((SQL / "schema.sql").read_text(encoding="utf-8"))
        for name in ["kunden", "produkte", "bestellungen", "positionen"]:
            tabellen[name].to_sql(name, con, if_exists="append", index=False)
        return {name: con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0] for name in tabellen}
