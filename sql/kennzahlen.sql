-- Kennzahlen für die Verkaufsanalyse.
-- Jede Abfrage beginnt mit "-- name: <dateiname>"; src/kennzahlen.py führt sie aus
-- und speichert das Ergebnis als results/<dateiname>.csv (Datenquelle für Power BI).

-- name: umsatz_pro_monat
-- Umsatz, Bestellungen und aktive Kunden je Monat
SELECT strftime('%Y-%m', b.datum)                 AS monat,
       ROUND(SUM(p.menge * p.stueckpreis), 2)     AS umsatz,
       COUNT(DISTINCT b.rechnung_nr)              AS bestellungen,
       COUNT(DISTINCT b.kunden_id)                AS aktive_kunden
FROM positionen p
JOIN bestellungen b ON b.rechnung_nr = p.rechnung_nr
GROUP BY monat
ORDER BY monat;

-- name: umsatz_pro_land
-- Umsatz und Kundenzahl je Land, absteigend nach Umsatz
SELECT k.land,
       ROUND(SUM(p.menge * p.stueckpreis), 2)     AS umsatz,
       COUNT(DISTINCT k.kunden_id)                AS kunden,
       COUNT(DISTINCT b.rechnung_nr)              AS bestellungen
FROM positionen p
JOIN bestellungen b ON b.rechnung_nr = p.rechnung_nr
JOIN kunden k       ON k.kunden_id   = b.kunden_id
GROUP BY k.land
ORDER BY umsatz DESC;

-- name: top10_produkte
-- Die 10 umsatzstärksten Produkte
SELECT pr.artikel_nr,
       pr.beschreibung,
       SUM(p.menge)                               AS verkaufte_menge,
       ROUND(SUM(p.menge * p.stueckpreis), 2)     AS umsatz
FROM positionen p
JOIN produkte pr ON pr.artikel_nr = p.artikel_nr
GROUP BY pr.artikel_nr, pr.beschreibung
ORDER BY umsatz DESC
LIMIT 10;

-- name: kunden_kennzahlen
-- Je Kunde: Anzahl Bestellungen, Umsatz, erster und letzter Kauf
SELECT b.kunden_id,
       k.land,
       COUNT(DISTINCT b.rechnung_nr)              AS bestellungen,
       ROUND(SUM(p.menge * p.stueckpreis), 2)     AS umsatz,
       MIN(b.datum)                               AS erster_kauf,
       MAX(b.datum)                               AS letzter_kauf
FROM bestellungen b
JOIN positionen p ON p.rechnung_nr = b.rechnung_nr
JOIN kunden k     ON k.kunden_id   = b.kunden_id
GROUP BY b.kunden_id, k.land
ORDER BY umsatz DESC;

-- name: gesamtkennzahlen
-- Gesamtüberblick inklusive Wiederkaufquote (Anteil Kunden mit mehr als einer Bestellung)
-- und Umsatzanteil der Top-10 % Kunden (Unterabfragen + Fensterfunktion)
WITH je_kunde AS (
    SELECT b.kunden_id,
           COUNT(DISTINCT b.rechnung_nr)          AS bestellungen,
           SUM(p.menge * p.stueckpreis)           AS umsatz
    FROM bestellungen b
    JOIN positionen p ON p.rechnung_nr = b.rechnung_nr
    GROUP BY b.kunden_id
),
rangiert AS (
    SELECT umsatz,
           NTILE(10) OVER (ORDER BY umsatz DESC)  AS dezil
    FROM je_kunde
)
SELECT (SELECT COUNT(*) FROM je_kunde)                                        AS kunden,
       (SELECT COUNT(*) FROM bestellungen)                                    AS bestellungen,
       (SELECT COUNT(*) FROM produkte)                                        AS produkte,
       (SELECT ROUND(SUM(umsatz), 2) FROM je_kunde)                           AS umsatz_gesamt,
       (SELECT ROUND(SUM(umsatz) / COUNT(*), 2) FROM je_kunde)                AS umsatz_je_kunde,
       (SELECT ROUND(100.0 * SUM(bestellungen > 1) / COUNT(*), 1) FROM je_kunde)
                                                                              AS wiederkaufquote_prozent,
       (SELECT ROUND(100.0 * SUM(CASE WHEN dezil = 1 THEN umsatz END) / SUM(umsatz), 1) FROM rangiert)
                                                                              AS umsatzanteil_top10_prozent_kunden;
