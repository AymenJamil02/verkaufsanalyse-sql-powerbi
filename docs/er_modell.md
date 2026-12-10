# ER-Modell

```mermaid
erDiagram
    KUNDEN ||--o{ BESTELLUNGEN : "gibt auf"
    BESTELLUNGEN ||--|{ POSITIONEN : "enthält"
    PRODUKTE ||--o{ POSITIONEN : "wird bestellt in"

    KUNDEN {
        int kunden_id PK
        text land
    }
    BESTELLUNGEN {
        text rechnung_nr PK
        int kunden_id FK
        text datum
    }
    PRODUKTE {
        text artikel_nr PK
        text beschreibung
    }
    POSITIONEN {
        int position_id PK
        text rechnung_nr FK
        text artikel_nr FK
        int menge
        real stueckpreis
    }
```

## Normalisierung (3. Normalform)

Im Rohdatensatz steht jede Bestellposition in einer Zeile, zusammen mit Kunde, Land, Datum und Produktbeschreibung. Dadurch wiederholen sich Land und Datum in jeder Position einer Rechnung und die Beschreibung in jeder Zeile eines Produkts.

- **Land** hängt nur vom Kunden ab → Tabelle `kunden`
- **Datum** und **Kunde** hängen nur von der Rechnung ab → Tabelle `bestellungen`
- **Beschreibung** hängt nur von der Artikelnummer ab → Tabelle `produkte`
- **Menge** und **Stückpreis** hängen von Rechnung und Artikel ab → Tabelle `positionen`

Der Stückpreis bleibt in `positionen`, weil derselbe Artikel zu verschiedenen Zeitpunkten unterschiedlich viel kostet.
