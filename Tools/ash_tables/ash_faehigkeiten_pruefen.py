"""Prüft ash_attribute.csv und ash_faehigkeiten.csv (Plan Enshrouded-Daten, Aufgaben 2 und 3).

Aufruf: python -I Tools/ash_tables/ash_faehigkeiten_pruefen.py
Bricht mit Fehlercode 1 ab, wenn eine Regel verletzt ist. Warnungen brechen nicht ab.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

HIER = Path(__file__).parent
SLICE_OFFEN = {"Blade", "Weight", "Hunter", "Volley", "Endurance", "Survival", "Companion"}
SLICE_PUNKTE = 17
GRENZE_ALLGEMEIN = 15


def lesen(name):
    with open(HIER / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    fehler, warnungen = [], []

    attr = lesen("ash_attribute.csv")
    namen = [a["Attribut"] for a in attr]
    for n in {n for n in namen if namen.count(n) > 1}:
        fehler.append(f"Attribut doppelt: {n}")
    for a in attr:
        if a["Format"] not in ("Prozent", "Absolut"):
            fehler.append(f"Attribut ohne gültiges Format: {a['Attribut']}")
        lo, hi = a.get("Min") or "", a.get("Max") or ""
        if not lo or not hi:
            fehler.append(f"Attribut ohne Grenze (ohne Grenze heißt '-'): {a['Attribut']}")
        elif lo != "-" and hi != "-" and float(lo) > float(hi):
            fehler.append(f"Attribut Min > Max: {a['Attribut']}")
    attr_format = {a["Attribut"]: a["Format"] for a in attr}

    rows = lesen("ash_faehigkeiten.csv")
    knoten = {}
    raenge = defaultdict(set)
    summe = defaultdict(float)
    for r in rows:
        i = r["Id"]
        raenge[i].add(int(r["Rang"]))
        alt = knoten.setdefault(i, r)
        for k in ("Bereich", "Richtung", "Tier", "Vorgaenger", "Vorgaenger2"):
            if alt[k] != r[k]:
                fehler.append(f"{i}: {k} weicht zwischen Zeilen ab")
        if r["Format"] == "Schalter":
            if r["Attribut"]:
                fehler.append(f"{i}: Schalter-Zeile mit Attribut {r['Attribut']}")
        elif r["Attribut"] not in attr_format:
            fehler.append(f"{i}: Attribut fehlt in ash_attribute.csv: {r['Attribut']}")
        elif attr_format[r["Attribut"]] != r["Format"]:
            fehler.append(f"{i}: Format {r['Format']} passt nicht zu {r['Attribut']}")
        else:
            summe[(i, r["Attribut"])] += float(r["Wert"])
        if not r["Quelle"]:
            fehler.append(f"{i}: Quelle fehlt")

    for i, rs in raenge.items():
        if rs != set(range(1, max(rs) + 1)):
            fehler.append(f"{i}: Ränge lückenhaft {sorted(rs)}")

    for i, k in knoten.items():
        for v in (k["Vorgaenger"], k["Vorgaenger2"]):
            if v and v not in knoten:
                fehler.append(f"{i}: Vorgänger fehlt: {v}")
        if k["Tier"] != "0" and not k["Vorgaenger"]:
            fehler.append(f"{i}: kein Vorgänger")

    # Schleifen: jeder Knoten muss über Vorgaenger zur Wurzel führen
    for i in knoten:
        gesehen, j = set(), i
        while j and j not in gesehen:
            gesehen.add(j)
            j = knoten[j]["Vorgaenger"] if j in knoten else ""
        if j:
            fehler.append(f"{i}: Schleife über {j}")

    for (i, a), s in summe.items():
        if knoten[i]["Bereich"] == "General" and attr_format[a] == "Prozent" and abs(s) > GRENZE_ALLGEMEIN:
            warnungen.append(f"{i}: {a} {s:+g} % über der Allgemein-Grenze {GRENZE_ALLGEMEIN}")

    def im_slice(k):
        if k["Tier"] not in ("1", "2") or k["Bereich"] == "Weaving":
            return False
        teile = k["Richtung"].split("+")
        if k["Bereich"] == "Cross" and any(t in ("Elemental", "Nature", "Warding") for t in teile):
            return False
        return any(t in SLICE_OFFEN for t in teile)

    slice_raenge = sum(len(raenge[i]) for i, k in knoten.items() if im_slice(k))
    weben_t1 = sum(len(raenge[i]) for i, k in knoten.items() if k["Bereich"] == "Weaving" and k["Tier"] == "1")
    gesamt = sum(len(raenge[i]) for i, k in knoten.items() if k["Tier"] != "0")

    print(f"Attribute: {len(attr)}  Knoten: {len(knoten)} (ohne Wurzeln {sum(k['Tier'] != '0' for k in knoten.values())})  Ränge gesamt: {gesamt}")
    print(f"Slice: {slice_raenge} Ränge für {SLICE_PUNKTE} Punkte ({slice_raenge - SLICE_PUNKTE} bleiben offen); Weben Tier I nach dem Erwachen: {weben_t1} Ränge")
    benutzt = {r["Attribut"] for r in rows if r["Attribut"]}
    print("Attribute ohne Knoten (für Berufe, Ausrüstung, Schutz):", ", ".join(n for n in namen if n not in benutzt))
    for w in warnungen:
        print("WARNUNG", w)
    for f in fehler:
        print("FEHLER", f)
    if fehler:
        sys.exit(1)
    print("ok")


if __name__ == "__main__":
    main()
