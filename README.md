# LaMetric Darlehen Tracker

Dieses Projekt verfolgt den Verlauf eines Darlehens automatisiert und speichert den aktuellen Stand täglich in einer JSON-Datei. Die Datei wird in die LaMetric My Data DIY App eingebunden, damit der Darlehensstand auf dem LaMetric-Display angezeigt wird.

## Darlehensdaten

| Parameter | Wert |
|---|---|
| Kontoeröffnung | 30.11.2026 |
| Darlehensbetrag | 30.000,00 € |
| Rückzahlungsbeginn | 15.01.2027 |
| Laufzeitende | 15.12.2032 |
| Gebundener Sollzins | 6,11 % p. a. (monatliche Zinsperiode) |
| Rate | 498,79 €, monatlich am 15. |
| Zinsbindung | bis 15.12.2032 |

## Funktionsweise

- `tilgungsplan.json` enthält `start_kapital` und den Tilgungsplan: je Stichtag die Restschuld nach der Rate (72 Stichtage, 15.01.2027 bis 15.12.2032).
- `update_loan.py` lädt den Plan und prüft ihn beim Start. Stichtage müssen aufsteigend sein, die Stände fallend und nicht negativ, der letzte Stand muss 0,00 sein. Bei einem Fehler bricht das Skript ab, und `darlehen.json` bleibt unverändert.
- Zwischen zwei Stichtagen wird der Stand linear pro Tag interpoliert und auf Cent abgerundet. An den Stichtagen entspricht er exakt dem Plan.
- Vor dem ersten Stichtag wird das Startkapital angezeigt, ab dem letzten Stichtag 0 €.
- Als heutiges Datum gilt die Zeitzone Europe/Berlin.
- Das Ergebnis wird in `darlehen.json` im LaMetric-Format geschrieben.
- Eine GitHub Action führt das Skript täglich um 00:00 UTC aus, bei Änderungen an `tilgungsplan.json` oder `update_loan.py` sowie manuell. Sie committet nur `darlehen.json`.

## Projektstruktur

```
lametric-darlehen/
├── tilgungsplan.json             # Startkapital und Tilgungsplan (Daten)
├── update_loan.py                # Laden, Prüfen und Berechnung
├── darlehen.json                 # Automatisch erzeugte Ausgabe
├── .github/workflows/update.yml  # Tageslauf per GitHub Actions
└── README.md
```

## Beispielausgabe

```json
{
  "frames": [
    {
      "text": "30000€",
      "icon": "3309",
      "goalData": {
        "start": 30000,
        "current": 30000,
        "end": 0,
        "unit": "€"
      }
    }
  ]
}
```

## Einrichtung

Voraussetzungen: Python 3.9 oder höher, GitHub Actions im Repository aktiviert.

1. Repository mit `tilgungsplan.json`, `update_loan.py`, `.github/workflows/update.yml` und `README.md` anlegen und pushen.
2. In der LaMetric-App eine My Data DIY App anlegen.
3. Als Datenquelle die Raw-URL eintragen:
   `https://raw.githubusercontent.com/DaCasio/lametric-darlehen/main/darlehen.json`
4. Icon und Anzeige in der App konfigurieren.

## Anpassungen

### Tilgungsplan ändern (z. B. Sondertilgung)

Nach einer Sonderzahlung oder neuen Konditionen den neuen Plan der Bank in `tilgungsplan.json` eintragen:

- `start_kapital`: Darlehensbetrag vor der ersten Rate.
- `plan`: Restschuld je Stichtag im Format `"JJJJ-MM-TT": "Betrag"`, Beträge als Text mit Punkt als Dezimaltrenner.

Nach dem Commit startet der Workflow automatisch und aktualisiert `darlehen.json`.

### Zeitplan des Workflows

```yaml
schedule:
  - cron: '0 0 * * *'  # täglich 00:00 UTC
```

## Lizenz

MIT-Lizenz, Details in der Datei `LICENSE`.
