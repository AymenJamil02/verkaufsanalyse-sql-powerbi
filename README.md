# Verkaufsanalyse mit SQL und Power BI

Analyse von rund einer Million echter Transaktionen eines britischen Onlinehändlers (2009–2011): Datenbereinigung mit Python, normalisiertes Datenmodell in SQL, Kennzahlen per SQL-Abfragen und ein Dashboard in Power BI.

**Fragen:** Welche Produkte, Länder und Kunden bringen den meisten Umsatz? Wie viele Kunden kaufen wieder? Wie stark hängt der Umsatz von wenigen Kunden ab?

## Ergebnis

Die Kennzahlen stehen in [`results/ergebnisse.md`](results/ergebnisse.md), die Rohdaten für das Dashboard als CSV in `results/`.

![Umsatz pro Monat](results/umsatz_pro_monat.png)

## Daten

- **Datensatz:** [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI Machine Learning Repository, Lizenz CC BY 4.0
- **Umfang:** rund 1 Mio. Zeilen, 8 Spalten, Zeitraum 12/2009 – 12/2011
- Die Rohdaten sind nicht im Repository; `analyse.py` lädt sie automatisch herunter.

## Vorgehen

1. **Bereinigung** (`src/bereinigen.py`): Zeilen ohne Kunden-ID, Stornierungen, Mengen/Preise ≤ 0, Porto und Gebühren sowie Duplikate entfernt; jede Entfernung wird in `results/bereinigung.json` gezählt.
2. **Datenmodell** (`sql/schema.sql`, [ER-Modell](docs/er_modell.md)): Aufteilung in 4 Tabellen in 3. Normalform mit Primär- und Fremdschlüsseln.
3. **Laden** (`src/laden.py`): Überführung in eine SQLite-Datenbank.
4. **Kennzahlen** (`sql/kennzahlen.sql`): 5 Abfragen mit JOIN, GROUP BY, Unterabfragen, CTE und Fensterfunktion (NTILE); Export als CSV.
5. **Dashboard** in Power BI auf Basis der CSV-Dateien.
6. **Tests** (`tests/`, automatisch per GitHub Actions): 5 Unit-Tests mit einem kleinen, von Hand geschriebenen Testdatensatz prüfen Bereinigung, Normalisierung, Fremdschlüssel und Kennzahlen.

## Grenzen

- Ein einzelner Händler, vor allem Großhandelskunden aus Großbritannien: Ergebnisse sind nicht auf andere Händler übertragbar.
- Zeilen ohne Kunden-ID fließen nicht in die Analyse ein (Anzahl in `results/bereinigung.json`).
- Umsatz = Menge × Stückpreis ohne Rabatte, Steuern und Versand.

## Starten

```bash
pip install -r requirements.txt
python analyse.py                         # Download, Bereinigung, Datenbank, Kennzahlen (ca. 2–3 Min.)
python -m unittest discover -s tests -v   # Tests
```

## Projektstruktur

```
analyse.py              Gesamte Pipeline
src/                    download, bereinigen, laden, kennzahlen
sql/schema.sql          Datenmodell
sql/kennzahlen.sql      SQL-Abfragen
tests/                  Unit-Tests
docs/                   ER-Modell, Dashboard
results/                Ergebnisse (CSV für Power BI, Bericht, Diagramm)
```

Entstanden im Rahmen meines Informatikstudiums (Schwerpunkt Data Science) an der FH Dortmund, aufbauend auf den Modulen Datenbanken 1 und BWL.
