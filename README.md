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

- `update_loan.py` enthält den Tilgungsplan als Tabelle (`TILGUNGSPLAN`). Jeder Eintrag ist die Restschuld nach der Rate am jeweiligen Stichtag (72 Stichtage, 15.01.2027 bis 15.12.2032).
- Zwischen zwei Stichtagen wird der Stand linear pro Tag interpoliert und auf Cent abgerundet.
- Vor dem 15.01.2027 wird der Startbetrag (30.000 €) angezeigt, ab dem 15.12.2032 sind es 0 €.
- Das Ergebnis wird in `darlehen.json` im LaMetric-Format geschrieben.
- Eine GitHub Action führt das Skript täglich um 00:00 UTC aus und committet Änderungen an `darlehen.json`. Sie ist auch manuell auslösbar.
- Beim Start prüft das Skript drei Stichtagswerte per `assert`: 15.01.2027 (29.654,04 €), 15.02.2027 (29.306,31 €) und 15.12.2032 (0,00 €).

## Projektstruktur

```
lametric-darlehen/
├── update_loan.py              # Tilgungsplan und Berechnung
├── darlehen.json               # Automatisch erzeugte Ausgabe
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

1. Repository mit `update_loan.py`, `.github/workflows/update.yml` und `README.md` anlegen und pushen.
2. In der LaMetric-App eine My Data DIY App anlegen.
3. Als Datenquelle die Raw-URL eintragen:
   `https://raw.githubusercontent.com/DaCasio/lametric-darlehen/main/darlehen.json`
4. Icon und Anzeige in der App konfigurieren.

## Anpassungen

### Tilgungsplan aktualisieren

Bei neuen Konditionen in `update_loan.py` anpassen:

- `START_KAPITAL`: Darlehensbetrag vor der ersten Rate.
- `TILGUNGSPLAN`: Restschuld je Stichtag laut Tilgungsplan der Bank.
- `assert`-Werte im `__main__`-Block: auf neue Stichtagswerte setzen.

### Zeitplan des Workflows

```yaml
schedule:
  - cron: '0 0 * * *'  # täglich 00:00 UTC
```

## Lizenz

MIT-Lizenz, Details in der Datei `LICENSE`.
