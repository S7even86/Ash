# Aufgabe 1 Testkarte V2: prüft, dass jeder Teil der alten Karte genau eine Regel in umzug.json trifft.
# Aufruf: python Tools/testkarte_v2/pruefen.py   (ohne Editor; Ausgabe: Zahl je Raum, Fehler mit Exit 1)
import json, re, sys, collections, pathlib
hier = pathlib.Path(__file__).parent
bestand = json.loads((hier / "bestand_2026-10-28.json").read_text(encoding="utf-8"))
umzug = json.loads((hier / "umzug.json").read_text(encoding="utf-8"))
regeln = [(re.compile(m), r) for m, r, _ in umzug["regeln"]]
erlaubt = set(umzug["raeume"]) | {"weg", "neu", "klaeren"}
assert all(r in erlaubt for _, r in regeln), "unbekannter Raum in den Regeln"

zahl, genutzt, offen = collections.Counter(), set(), []
for ordner, teile in bestand["ordner"].items():
    for zeile in teile:
        pfad = f"{ordner}/{zeile.split(' | ')[0]}"
        treffer = next((i for i, (m, _) in enumerate(regeln) if m.search(pfad)), None)
        if treffer is None:
            offen.append(pfad)
            continue
        genutzt.add(treffer)
        zahl[regeln[treffer][1]] += 1

for raum, n in sorted(zahl.items()):
    print(f"{n:4} {umzug['raeume'].get(raum, raum)}")
ungenutzt = [umzug["regeln"][i][0] for i in range(len(regeln)) if i not in genutzt]
for p in offen: print("OHNE REGEL:", p)
for m in ungenutzt: print("REGEL OHNE TREFFER:", m)
print("Summe", sum(zahl.values()), "von", sum(map(len, bestand["ordner"].values())))
sys.exit(1 if offen or ungenutzt else 0)
