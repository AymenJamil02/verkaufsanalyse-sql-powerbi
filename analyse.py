"""Komplette Pipeline: Download → Bereinigung → SQL-Datenbank → Kennzahlen → Ergebnisse.

Aufruf:  python analyse.py
Ergebnis: data/verkauf.db, results/*.csv (für Power BI), results/ergebnisse.md, results/umsatz_pro_monat.png
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.download import herunterladen
from src.bereinigen import einlesen, bereinigen
from src.laden import laden
from src.kennzahlen import berechnen

BASIS = Path(__file__).resolve().parent
DB = BASIS / "data" / "verkauf.db"
RESULTS = BASIS / "results"


def de(zahl, nachkomma=0):
    """Zahl im deutschen Format, z. B. 1.234.567,89"""
    return f"{zahl:,.{nachkomma}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def bericht(protokoll, zeilen, erg) -> str:
    g = erg["gesamtkennzahlen"].iloc[0]
    land = erg["umsatz_pro_land"]
    monat = erg["umsatz_pro_monat"]
    top = erg["top10_produkte"]
    anteil_uk = 100 * land.iloc[0]["umsatz"] / land["umsatz"].sum()
    bester = monat.loc[monat["umsatz"].idxmax()]
    z = [
        "# Ergebnisse (automatisch erzeugt von analyse.py)",
        "",
        "## Datenbereinigung",
        f"- Rohdaten: {de(protokoll['zeilen_roh'])} Zeilen, nach Bereinigung {de(protokoll['zeilen_bereinigt'])} "
        f"({de(protokoll['anteil_behalten_prozent'], 1)} %)",
        f"- Entfernt: {de(protokoll['ohne_kunden_id'])} ohne Kunden-ID, {de(protokoll['stornierungen'])} Stornierungen, "
        f"{de(protokoll['menge_oder_preis_nicht_positiv'])} mit Menge/Preis ≤ 0, "
        f"{de(protokoll['keine_produkte'])} Gebühren/Porto, {de(protokoll['duplikate'])} Duplikate",
        f"- Datenbank: {de(zeilen['kunden'])} Kunden, {de(zeilen['produkte'])} Produkte, "
        f"{de(zeilen['bestellungen'])} Bestellungen, {de(zeilen['positionen'])} Positionen",
        "",
        "## Kennzahlen",
        "| Kennzahl | Wert |",
        "|---|---|",
        f"| Umsatz gesamt | {de(g['umsatz_gesamt'], 2)} £ |",
        f"| Umsatz je Kunde (Durchschnitt) | {de(g['umsatz_je_kunde'], 2)} £ |",
        f"| Wiederkaufquote (Kunden mit > 1 Bestellung) | {de(g['wiederkaufquote_prozent'], 1)} % |",
        f"| Umsatzanteil der Top-10 % Kunden | {de(g['umsatzanteil_top10_prozent_kunden'], 1)} % |",
        f"| Umsatzanteil {land.iloc[0]['land']} | {de(anteil_uk, 1)} % |",
        f"| Umsatzstärkster Monat | {bester['monat']} ({de(bester['umsatz'], 2)} £) |",
        "",
        "## Top-5-Produkte nach Umsatz",
        "| Artikel | Beschreibung | Umsatz (£) |",
        "|---|---|---|",
    ]
    z += [f"| {r.artikel_nr} | {r.beschreibung} | {de(r.umsatz, 2)} |" for r in top.head(5).itertuples()]
    z += ["", "## Erkenntnisse und Empfehlung",
          "_Hier selbst 3 Erkenntnisse und 1 Empfehlung formulieren, nachdem du das Dashboard angesehen hast._", ""]
    return "\n".join(z)


def diagramm(monat, pfad):
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar(monat["monat"], monat["umsatz"] / 1000, color="#1F3A5F")
    ax.set(title="Umsatz pro Monat", xlabel="Monat", ylabel="Umsatz (Tausend £)")
    ax.tick_params(axis="x", rotation=90)
    fig.tight_layout()
    fig.savefig(pfad, dpi=120)


def main(excel=None):
    excel = excel or herunterladen()
    print("Lese Excel-Datei (dauert 1–2 Minuten) …")
    df, protokoll = bereinigen(einlesen(excel))
    print("Bereinigung:", protokoll)
    zeilen = laden(df, DB)
    print("Datenbank:", zeilen)
    erg = berechnen(DB, RESULTS)
    (RESULTS / "bereinigung.json").write_text(json.dumps(protokoll, indent=2), encoding="utf-8")
    (RESULTS / "ergebnisse.md").write_text(bericht(protokoll, zeilen, erg), encoding="utf-8")
    diagramm(erg["umsatz_pro_monat"], RESULTS / "umsatz_pro_monat.png")
    print(f"Fertig. Ergebnisse in {RESULTS}")


if __name__ == "__main__":
    main()
