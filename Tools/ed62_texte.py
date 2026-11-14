"""ed62: neue Texte fuer Apply in ash_st_texte.csv (Quelle EN, de) und Zuordnung alt -> neu fuer die Einstellungszeilen.
Aufruf: python -I Tools/ed62_texte.py   (idempotent; schreibt H:/ASH/Saved/qa/einstellungen/texte_map.json)"""
import csv, io, json
CSV = "G:/Game/Tools/ash_tables/ash_st_texte.csv"
CDO = "H:/ASH/Saved/qa/einstellungen/cdo.json"
ALT, NEU = "Takes effect immediately.", "Takes effect after Apply."
rows = list(csv.DictReader(open(CSV, encoding="utf-8", newline="")))
by_src = {}
for r in rows:
    by_src.setdefault(r["SourceString"], r)
keys = {r["Key"] for r in rows}
d = json.load(open(CDO, encoding="utf-8"))
zuordnung = {}
neu_zeilen = [("settings.apply", "Apply", "Übernehmen")]
for t in sorted({t for t in d["DText"] if ALT in t}):
    de = by_src[t]["de"]
    assert de.endswith("Wirkt sofort."), de
    n = t.replace(ALT, NEU)
    zuordnung[t] = n
    neu_zeilen.append(("src:" + n, n, de.replace("Wirkt sofort.", "Wirkt nach Apply.")))
for basis in ("Compass at the top edge with camp, players and objectives.", "Shows values like 86 / 100 next to health and stamina."):
    n = basis + " " + NEU
    zuordnung[basis] = n
    neu_zeilen.append(("src:" + n, n, by_src[basis]["de"] + " Wirkt nach Apply."))
neu = [z for z in neu_zeilen if z[0] not in keys]
if neu:
    with open(CSV, "a", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        for z in neu:
            w.writerow(z)
json.dump(zuordnung, open("H:/ASH/Saved/qa/einstellungen/texte_map.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("neue Zeilen:", len(neu), "Zuordnung:", len(zuordnung))
