# Kapitel 8: rechnet die Armor-Zeilen der Ash-Kleidung in ash_schaden.csv aus der Staffel neu (ohne Editor, normales Python).
# Armor je Teil = SchutzProzent des Stoffs × ArmorJeProzent × Gewicht des Teils / Summe der Gewichte der vorhandenen Teile,
# ganzzahlig nach größtem Rest (Summe stimmt genau). Geänderte Zahl -> „alt X (Staffel neu gerechnet)“ in bemerkung.
# Nach der Messreihe: kleidung,_Formel,ArmorJeProzent setzen, dieses Skript, dann Gemessen = 1, apply_schaden.py, check_schaden.py.
# Aufruf: python Tools/ash_tables/schaden_staffel.py [--dry]
import csv
import math
import os
import sys

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ash_schaden.csv")
STOFF = {"Linen": "Leinen", "Wool": "Wolle", "Leather": "Leder", "Rogue": "Schurke", "Chain": "Kette", "Paladin": "Platte", "Civil": "Buerger"}
SLOT = {"Body": "Body", "BodyB": "Body", "Legs": "Legs", "Feet": "Feet", "FeetB": "Feet", "Shoes": "Feet", "Hands": "Hands",
        "Head": "Head", "HeadB": "Head", "HeadMask": "Head"}
dry = "--dry" in sys.argv
with open(P, encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
key = {(r["ziel"], r["wert"]): r for r in rows}
je = float(key[("_Formel", "ArmorJeProzent")]["zahl"])
gewicht = {r["ziel"][len("_Teil_"):]: float(r["zahl"]) for r in rows if r["ziel"].startswith("_Teil_") and r["wert"] == "Gewicht"}
z = lambda v: str(int(v)) if v == int(v) else repr(round(v, 4))
geaendert = 0
for en, de in STOFF.items():
    gesamt = round(float(key[(f"_Stoff_{de}", "SchutzProzent")]["zahl"]) * je)
    teile = [r for r in rows if r["ziel"].startswith(f"Ash_Cloth_{en}_") and r["wert"] == "Armor"]
    slots = [s for s in gewicht if any(SLOT[r["ziel"].split("_")[-1]] == s for r in teile)]
    summe = sum(gewicht[s] for s in slots)
    roh = {s: gesamt * gewicht[s] / summe for s in slots}
    ganz = {s: math.floor(v) for s, v in roh.items()}
    for s in sorted(slots, key=lambda s: -(roh[s] - ganz[s]))[:gesamt - sum(ganz.values())]:
        ganz[s] += 1
    for r in teile:
        neu = ganz[SLOT[r["ziel"].split("_")[-1]]]
        if float(r["zahl"]) != neu:
            print(f"{r['ziel']}: {r['zahl']} -> {neu}")
            r["bemerkung"] += f" · alt {r['zahl']} (Staffel neu gerechnet, ArmorJeProzent {z(je)})"
            r["zahl"] = z(neu)
            geaendert += 1
if geaendert and not dry:
    with open(P, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["bereich", "ziel", "wert", "zahl", "bemerkung"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
print(f"{geaendert} Armor-Zeilen {'würden geändert (--dry)' if dry else 'geändert'}")
