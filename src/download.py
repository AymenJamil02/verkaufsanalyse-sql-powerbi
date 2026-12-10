"""Lädt den Datensatz "Online Retail II" aus dem UCI Machine Learning Repository herunter.

Quelle: https://archive.ics.uci.edu/dataset/502/online+retail+ii (Lizenz: CC BY 4.0)
Die Rohdaten werden nicht ins Repository eingecheckt (siehe .gitignore).
"""
from pathlib import Path
import urllib.request
import zipfile

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
EXCEL = RAW / "online_retail_II.xlsx"


def herunterladen() -> Path:
    """Lädt die ZIP-Datei herunter und entpackt die Excel-Datei. Gibt den Pfad zurück."""
    if EXCEL.exists():
        print(f"Datei schon vorhanden: {EXCEL}")
        return EXCEL
    RAW.mkdir(parents=True, exist_ok=True)
    zip_pfad = RAW / "online_retail_II.zip"
    print(f"Lade {URL} …")
    urllib.request.urlretrieve(URL, zip_pfad)
    with zipfile.ZipFile(zip_pfad) as z:
        xlsx = [n for n in z.namelist() if n.lower().endswith(".xlsx")][0]
        with z.open(xlsx) as quelle, open(EXCEL, "wb") as ziel:
            ziel.write(quelle.read())
    zip_pfad.unlink()
    print(f"Gespeichert: {EXCEL}")
    return EXCEL


if __name__ == "__main__":
    herunterladen()
