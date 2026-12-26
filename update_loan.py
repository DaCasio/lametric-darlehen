from bisect import bisect_right
from datetime import date, datetime
from decimal import Decimal, ROUND_DOWN
from pathlib import Path
from zoneinfo import ZoneInfo
import json

BASIS = Path(__file__).parent
PLAN_DATEI = BASIS / "tilgungsplan.json"
AUSGABE_DATEI = BASIS / "darlehen.json"
ZEITZONE = ZoneInfo("Europe/Berlin")


def pruefe_plan(start_kapital: Decimal, plan: dict) -> None:
    if not plan:
        raise ValueError("Tilgungsplan ist leer")

    stand = start_kapital
    stichtage = sorted(plan)
    for tag in stichtage:
        wert = plan[tag]
        if wert < 0:
            raise ValueError(f"Negativer Stand am {tag}: {wert}")
        if wert >= stand:
            raise ValueError(f"Stand am {tag} ({wert}) ist nicht kleiner als der Vorwert ({stand})")
        stand = wert

    if plan[stichtage[-1]] != 0:
        raise ValueError(f"Letzter Stichtag {stichtage[-1]} endet nicht bei 0,00 (Stand: {plan[stichtage[-1]]})")


def lade_plan(pfad: Path = PLAN_DATEI):
    daten = json.loads(pfad.read_text(encoding="utf-8"))
    start_kapital = Decimal(daten["start_kapital"])
    plan = {date.fromisoformat(tag): Decimal(wert) for tag, wert in daten["plan"].items()}
    pruefe_plan(start_kapital, plan)
    return start_kapital, plan


def darlehens_entwicklung(target_date: date, start_kapital: Decimal, plan: dict) -> Decimal:
    stichtage = sorted(plan)

    if target_date < stichtage[0]:
        return start_kapital

    if target_date >= stichtage[-1]:
        return Decimal("0.00")

    i = bisect_right(stichtage, target_date)
    vorheriger_stichtag = stichtage[i - 1]
    naechster_stichtag = stichtage[i]

    if target_date == vorheriger_stichtag:
        return plan[vorheriger_stichtag]

    tage_zwischen = (naechster_stichtag - vorheriger_stichtag).days
    tage_seit_letztem = (target_date - vorheriger_stichtag).days

    differenz = plan[vorheriger_stichtag] - plan[naechster_stichtag]
    taegliche_reduktion = differenz / tage_zwischen
    aktueller_stand = plan[vorheriger_stichtag] - (taegliche_reduktion * tage_seit_letztem)

    return aktueller_stand.quantize(Decimal("1.00"), rounding=ROUND_DOWN)


def generiere_json(heute: date, start_kapital: Decimal, plan: dict) -> dict:
    wert = int(darlehens_entwicklung(heute, start_kapital, plan))
    return {
        "frames": [
            {
                "text": f"{wert}€",
                "icon": "3309",
                "goalData": {
                    "start": int(start_kapital),
                    "current": wert,
                    "end": 0,
                    "unit": "€",
                },
            }
        ]
    }


if __name__ == "__main__":
    start_kapital, plan = lade_plan()
    heute = datetime.now(ZEITZONE).date()

    with open(AUSGABE_DATEI, "w", encoding="utf-8") as f:
        json.dump(generiere_json(heute, start_kapital, plan), f, indent=2, ensure_ascii=False)
