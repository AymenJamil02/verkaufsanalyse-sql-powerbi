"""Bereinigt die Rohdaten und protokolliert, wie viele Zeilen aus welchem Grund entfernt wurden."""
from __future__ import annotations

import pandas as pd

SPALTEN = {
    "Invoice": "rechnung_nr",
    "StockCode": "artikel_nr",
    "Description": "beschreibung",
    "Quantity": "menge",
    "InvoiceDate": "datum",
    "Price": "stueckpreis",
    "Customer ID": "kunden_id",
    "Country": "land",
}


def einlesen(pfad) -> pd.DataFrame:
    """Liest alle Tabellenblätter (2009–2010 und 2010–2011) und hängt sie aneinander."""
    blaetter = pd.read_excel(pfad, sheet_name=None, dtype={"Invoice": str, "StockCode": str})
    return pd.concat(blaetter.values(), ignore_index=True)


def bereinigen(roh: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Gibt die bereinigten Daten und ein Protokoll der entfernten Zeilen zurück."""
    df = roh.rename(columns=SPALTEN)[list(SPALTEN.values())].copy()
    df["rechnung_nr"] = df["rechnung_nr"].astype(str).str.strip()
    df["artikel_nr"] = df["artikel_nr"].astype(str).str.strip().str.upper()
    protokoll = {"zeilen_roh": len(df)}

    def entferne(maske, grund):
        nonlocal df
        protokoll[grund] = int(maske.sum())
        df = df[~maske]

    entferne(df["kunden_id"].isna(), "ohne_kunden_id")
    entferne(df["rechnung_nr"].str.startswith("C"), "stornierungen")
    entferne((df["menge"] <= 0) | (df["stueckpreis"] <= 0), "menge_oder_preis_nicht_positiv")
    # Keine Produkte: Porto, Versand (C2), Gebühren, Gutscheine, Testbuchungen, manuelle Korrekturen
    keine_produkte = (~df["artikel_nr"].str.contains(r"\d", regex=True)
                      | df["artikel_nr"].str.match(r"^(C2|GIFT_|TEST|ADJUST|DCGS)", na=False))
    entferne(keine_produkte, "keine_produkte")
    vorher = len(df)
    df = df.drop_duplicates()
    protokoll["duplikate"] = vorher - len(df)

    df["kunden_id"] = df["kunden_id"].astype(int)
    df["menge"] = df["menge"].astype(int)
    df["datum"] = pd.to_datetime(df["datum"])
    df["beschreibung"] = df["beschreibung"].astype("string").str.strip()
    protokoll["zeilen_bereinigt"] = len(df)
    protokoll["anteil_behalten_prozent"] = round(100 * len(df) / protokoll["zeilen_roh"], 1)
    return df.reset_index(drop=True), protokoll
