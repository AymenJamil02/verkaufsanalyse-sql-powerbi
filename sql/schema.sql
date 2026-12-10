-- Normalisiertes Datenmodell (3. Normalform) für den Datensatz "Online Retail II"
-- Eine Zeile im Rohdatensatz = eine Bestellposition. Hier wird sie auf 4 Tabellen aufgeteilt.

DROP TABLE IF EXISTS positionen;
DROP TABLE IF EXISTS bestellungen;
DROP TABLE IF EXISTS produkte;
DROP TABLE IF EXISTS kunden;

CREATE TABLE kunden (
    kunden_id   INTEGER PRIMARY KEY,
    land        TEXT NOT NULL
);

CREATE TABLE produkte (
    artikel_nr   TEXT PRIMARY KEY,
    beschreibung TEXT
);

CREATE TABLE bestellungen (
    rechnung_nr  TEXT PRIMARY KEY,
    kunden_id    INTEGER NOT NULL REFERENCES kunden(kunden_id),
    datum        TEXT NOT NULL            -- ISO-Format: YYYY-MM-DD HH:MM:SS
);

CREATE TABLE positionen (
    position_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    rechnung_nr  TEXT NOT NULL REFERENCES bestellungen(rechnung_nr),
    artikel_nr   TEXT NOT NULL REFERENCES produkte(artikel_nr),
    menge        INTEGER NOT NULL CHECK (menge > 0),
    stueckpreis  REAL NOT NULL CHECK (stueckpreis > 0)
);

CREATE INDEX idx_positionen_rechnung ON positionen(rechnung_nr);
CREATE INDEX idx_positionen_artikel  ON positionen(artikel_nr);
CREATE INDEX idx_bestellungen_kunde  ON bestellungen(kunden_id);
