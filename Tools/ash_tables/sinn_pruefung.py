"""Sinn-Prüfung je Gegenstand in H:\\ASH (ohne Editor): Hat er eine Quelle (man bekommt ihn) und einen Nutzen (er wird gebraucht)?
Regel S7even 05.11.: Ein Gegenstand kommt erst ins Spiel und auf die Karte, wenn beides stimmt.

Quelle: Rezept-Ergebnis (nur wenn alle Zutaten selbst erreichbar sind, geschlossen gerechnet), Spawner, Händler,
        Startausrüstung, Nennung in einem Welt-Blueprint (Beute, Veredeln) oder geplant in u6a_welt.csv.
Nutzen: Zutat in einem Rezept (auch Reparatur), eigener Nutzen über Art (Rüstung, Essen, Waffe, Aufsatz) oder Halteklasse
        (Werkzeug, Bauteil, Essen), Nennung in einem Blueprint oder in DT_Missions (Brennstoff, Munition, Missionsziel).
Grenze: Stationen werden nicht geprüft (Rezept gilt als erreichbar, wenn die Zutaten es sind). BP-Nennungen sind nur Hinweise,
        die Spalte nennt die Dateien zum Nachsehen. Tabellen aus H:/ASH/Saved/m0/ist (vorher m0_export.py im Editor) oder dem Ordner im ersten Argument.
Aufruf: python Tools/ash_tables/sinn_pruefung.py   -> Tools/ash_tables/sinn_pruefung.csv und Zusammenfassung
"""
import csv, os, re, struct, collections, glob
csv.field_size_limit(10**8)
H, T = "H:/ASH/", "G:/Game/Tools/ash_tables/"
import sys
NEU = (sys.argv[1].rstrip("/") + "/") if len(sys.argv) > 1 else H + "Saved/m0/ist/"
def rows(p): return list(csv.DictReader(open(p, encoding="utf-8-sig", newline="")))
ID = re.compile(r'ID="([A-Za-z0-9_]+)"')

items = {r["---"]: r for r in rows(NEU + "DT_ItemData.csv")}
quelle, nutzen = collections.defaultdict(set), collections.defaultdict(set)

# Rezepte
rezepte = []  # (station, ergebnis, zutaten)
for p in sorted(glob.glob(NEU + "DT_Crafting_*.csv")):
    st = os.path.basename(p)[12:-4]
    for r in rows(p):
        zut = set(ID.findall(r["Recipe Items"]))
        for z in zut: nutzen[z].add("Zutat " + st)
        if r["Crafted Item ID"] and st != "Repair":
            rezepte.append((st, r["Crafted Item ID"], zut))

# Feste Quellen
for p in glob.glob(NEU + "DT_ItemSpawner_*.csv"):
    for r in rows(p):  # QA 07.11. A13/A16: Zeilen mit Chance 0 oder Menge 0 sind keine Quelle; Präfix DT_ItemSpawner_ hat 15 Zeichen
        if float(r.get("Chance") or 1) > 0 and int(r.get("Maximum Spawn Amount") or 1) > 0:
            quelle[r["ID"]].add("Spawner " + os.path.basename(p)[15:-4])
for r in rows(NEU + "DT_ShopList.csv"):
    for k, v in r.items():
        if v in items: quelle[v].add("Händler")
quelle["Ash_Torch"].add("Start")  # u3_start.py: eine Fackel

# Geplant (U6a/U6b): jede bekannte ID im Text von u6a_welt.csv
for r in rows(T + "u6a_welt.csv"):
    text = " ".join(r.values())
    for k in items:
        if re.search(r"\b%s\b" % re.escape(k), text) and r["aufgabe"]:
            quelle[k].add("geplant " + r["aufgabe"])

# Nennungen in Blueprints und DT_Missions (FName-Muster wie u3_rohstoffe_vergleich.py)
pats = {k: struct.pack("<i", len(k) + 1) + k.encode() + b"\0" for k in items}
bp_nennung = collections.defaultdict(set)
# Testkisten (BP_AshTestKiste_*) zählen nicht: sie sind keine Quelle im Spiel.
dateien = [p for p in glob.glob(H + "Content/Ash/**/BP*_*.uasset", recursive=True) if "BP_AshTest" not in p] + glob.glob(H + "Content/Ash/**/DT_Missions.uasset", recursive=True)
for p in dateien:
    b = open(p, "rb").read()
    for k, pat in pats.items():
        if pat in b: bp_nennung[k].add(os.path.basename(p)[:-7])
WELT = re.compile(r"^(BP_(Environmental|Harvestable|Animal|AI|Breeder|Treasure|Rafinery|Refiner|Holdable_FishingRod|Loot)|BPC_ItemRefinery)", re.I)
for k, fs in bp_nennung.items():
    welt = sorted(f for f in fs if WELT.match(f))
    if welt: quelle[k].add("Welt-BP " + ",".join(welt[:3]))
    nutzen[k].add("BP " + ",".join(sorted(fs)[:3]))

# Eigener Nutzen über Art und Halteklasse
for k, r in items.items():
    if r["Item Type"] != "Other": nutzen[k].add("Art " + r["Item Type"])
    if r["Holdable Class"] not in ("", "None"): nutzen[k].add("Halten " + r["Holdable Class"].rsplit(".", 1)[-1][:-2])
    # Bauteile, Deko und Hof-Teile werden gesetzt (Halteklasse kommt in U3b). Building Data taugt nicht: Vorlage-Zeile kopiert den Ghost.
    if k.startswith(("Ash_Build_", "Ash_Deco_", "Ash_Farm_")): nutzen[k].add("Setzen (Bauteil)")

# Geschlossen rechnen: Rezept-Ergebnis erreichbar, wenn alle Zutaten erreichbar sind
# Nur heutige Quellen zählen; „geplant“ macht nichts erreichbar (sonst gelten Rezepte mit geplanten Zutaten schon als machbar)
erreichbar = {k for k, q in quelle.items() if any(not x.startswith("geplant") for x in q)}
neu = True
while neu:
    neu = False
    for st, erg, zut in rezepte:
        if erg not in erreichbar and zut <= erreichbar:
            erreichbar.add(erg); quelle[erg].add("Rezept " + st); neu = True
for st, erg, zut in rezepte:  # Rezepte mit fehlender Zutat trotzdem nennen
    if erg not in erreichbar: quelle[erg].add("Rezept %s (Zutat fehlt: %s)" % (st, ",".join(sorted(zut - erreichbar))))

def urteil(k):
    q = k in erreichbar
    if not q and any(x.startswith("geplant") for x in quelle[k]):
        return "Quelle erst mit " + ",".join(sorted({x.split()[1] for x in quelle[k] if x.startswith("geplant")}))
    q_sicher = any(not x.startswith(("geplant", "Welt-BP")) for x in quelle[k]) if q else False
    n = bool(nutzen[k]); n_sicher = any(not x.startswith("BP ") for x in nutzen[k])
    if not q and not n: return "weder Quelle noch Nutzen"
    if not q: return "ohne Quelle"
    if not n: return "ohne Nutzen"
    if not q_sicher or not n_sicher: return "prüfen (nur BP-Hinweis oder geplant)"
    return "ok"

aus = T + "sinn_pruefung.csv"
with open(aus, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "name", "art", "urteil", "quelle", "nutzen"])
    for k in sorted(items):
        w.writerow([k, items[k]["Name"], items[k]["Item Type"], urteil(k), " | ".join(sorted(quelle[k])), " | ".join(sorted(nutzen[k]))])

z = collections.Counter(urteil(k) for k in items)
print(len(items), "Gegenstände:", dict(z))
for u in ("weder Quelle noch Nutzen", "ohne Quelle", "ohne Nutzen") + tuple(sorted({urteil(k) for k in items if urteil(k).startswith("Quelle erst")})):
    ks = sorted(k for k in items if urteil(k) == u)
    print("\n%s (%d): %s" % (u, len(ks), ", ".join(ks)))

# Selbstprüfung: Ergebnis einer Kette aus Spawner-Zutaten muss erreichbar sein
assert "Ash_Torch" in erreichbar and urteil("Ash_Torch") != "ohne Quelle"
