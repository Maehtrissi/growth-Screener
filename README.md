# Growth-Screener

Eine Website, die Growth-Aktien aus S&P 500, Nasdaq 100, der Schweiz und Europa nach Kennzahlen filtert.

- **Seite:** `index.html`. Filter, Vorlagen («Growth Standard», «Growth locker» usw.), Score und CSV-Export laufen direkt im Browser.
- **Daten:** `data/stocks.json` wird Montag bis Freitag um 22:17 UTC von der GitHub Action `.github/workflows/update-data.yml` neu von Yahoo Finance geladen. Manuell starten: Tab *Actions* → «Aktiendaten aktualisieren» → *Run workflow*.
- **Tickerlisten:** `scripts/tickers.py`. S&P 500 und Nasdaq 100 kommen von Wikipedia; Schweiz (SMI, SMIM und weitere) und Europa (grosse Werte) sind fest hinterlegt.

Keine Anlageempfehlung. Die Daten von Yahoo Finance sind inoffiziell und ohne Gewähr.


