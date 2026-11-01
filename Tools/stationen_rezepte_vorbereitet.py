# Kapitel 16 (Vorbereitung ohne Editor, 01.11.): Rezepte für Mühlstein, Pressfass und Bienenwachs nach dem Vorschlag docs/tests/2026-10-31-stationen-entscheidungen.md, dazu Reste des Forschungstischs entfernen (Abnahme 29.10.: bleibt draußen).
# Kessel und AlchemicalCauldron_*: gehören seit 02.11. dem Chat „Alchemiestation bauen“ (STAND, Einteilung des Koordinators), hier nicht einbauen.
# S7even hat noch NICHT entschieden: Solange nichts mit --einbauen läuft, wirkt diese Datei nicht. Bei Änderungswünschen nur die Listen unten anpassen.
# Trägt in die Quellen ein: ash_recipes_slice.csv, ash_recipe_extra.csv, ash_loot_slice.csv und die Regeln in build_recipe_info.py (Handeinträge in ash_recipe_info.csv streicht der Generator).
# Danach: python Tools/build_recipe_info.py, python Tools/check_recipe_info.py, im Editor apply_recipes.py (Zeilen wie ausgegeben), apply_crafting_lists.py, setup_build_refund.py nach Eintrag in build_refund.json, apply_loot.py Ash_V2_Stationen Ash_Debug_Bauteile.
# Aufruf: python Tools/stationen_rezepte_vorbereitet.py [--einbauen] [Wurzel]   ohne --einbauen: prüft nur, schreibt nichts. Wurzel: Standard G:/Game.
import csv
import json
import sys

WURZEL = next((a for a in sys.argv[1:] if not a.startswith("--")), "G:/Game")
T = f"{WURZEL}/Tools/ash_tables/"
REZEPTE = [  # row, station, result, amount, required, time, xp, result_charges; dazu Gruppe, Liste, Regel für build_recipe_info.py
    ("Workbench_Millstone", "Workbench", "Building_MillStone", 1, "Component_Stone:30;Component_Wood:20;Component_Fiber:10", 25, "g23", "Workbench", (2, "Holz", "Beruf", 2)),
    ("Workbench_PressBarrel", "Workbench", "Building_PressBarrel", 1, "Component_Plank:15;Component_IronIngot:4;Ash_PlantString:2", 18, "g23", "Workbench", (3, "Holz", "Beruf", 3)),
    ("PressBarrel_HerbalBase", "PressBarrel", "Component_HerbalBase", 1, "Ash_Herb_Yarrow:2;Component_Fiber:4", 6, "g23", "PressBarrel", (1, "", "Start", 0)),
    ("Ash_Recipe_WaxBandage", "Mortar", "Ash_Bandage", 2, "Ash_Beeswax:1;Ash_Linen:1", 4, "g22", "Mortar", (1, "", "Start", 0)),
]
BEUTE = ("Ash_V2_Stationen", "Building_MillStone:1:1-1;Building_PressBarrel:1:1-1;Component_Stone:1:30-30;Component_Wood:1:20-20;Component_Fiber:1:20-20;"
         "Component_Plank:1:15-15;Component_IronIngot:1:4-4;Ash_PlantString:1:2-2;Ash_Herb_Yarrow:1:4-4;Ash_Beeswax:1:2-2;Ash_Linen:1:2-2")
FORSCHUNG_RAUS = ("ResearchTable_Scrollofknowledge", "ResearchTable_Bookofknowledge")
FORSCHUNG_KISTE = "Building_ResearchTable:1:1-1;"
FORSCHUNG_ALT, FORSCHUNG_NEU = "Schriftrolle/Buch bleiben in ihrer Liste", "Schriftrolle/Buch ebenso, Abnahme 29.10."
GENERATOR = f"{WURZEL}/Tools/build_recipe_info.py"
ANKER = '    "Ash_Recipe_ChestMedium": (2, "Holz", "Beruf", 2),'


def zeilen(name):
    return {r[list(r)[0]] for r in csv.DictReader(open(T + name, encoding="utf-8"))}


fehler = []
items = {r["Name"] for r in json.load(open(T + "DT_Items.json", encoding="utf-8"))} | zeilen("ash_items_slice.csv")
for row, _st, erg, _n, zutaten, *_ in REZEPTE:
    for z in [erg] + [p.split(":")[0] for p in zutaten.split(";")]:
        if z not in items:
            fehler.append(f"{row}: {z} gibt es nicht")
for p in BEUTE[1].split(";"):
    if p.split(":")[0] not in items:
        fehler.append(f"Beute: {p} gibt es nicht")
schon = zeilen("ash_recipes_slice.csv") & {r[0] for r in REZEPTE}
if schon:
    fehler.append(f"schon eingetragen: {sorted(schon)}")
quelle = open(GENERATOR, encoding="utf-8", newline="").read()
if ANKER not in quelle:
    fehler.append("Ankerzeile fehlt in build_recipe_info.py")
if FORSCHUNG_ALT not in quelle:
    fehler.append("Forschungstisch-Kommentar fehlt in build_recipe_info.py")
beute = open(T + "ash_loot_slice.csv", encoding="utf-8", newline="").read()
if beute.count(FORSCHUNG_KISTE) != 1:
    fehler.append("Forschungstisch nicht genau einmal in ash_loot_slice.csv")
print("\n".join(fehler) or f"Prüfung gut: {len(REZEPTE)} Rezepte, alle Zutaten vorhanden")
if fehler:
    sys.exit(1)
if "--einbauen" in sys.argv:
    def anhaengen(name, neu):
        with open(T + name, "a", encoding="utf-8", newline="") as f:
            f.writelines(z + "\r\n" for z in neu)

    anhaengen("ash_recipes_slice.csv", [f"{r},{st},{e},{n},{z},{t},0," for r, st, e, n, z, t, *_ in REZEPTE])
    anhaengen("ash_recipe_extra.csv", [f"{r[0]},{r[6]},{r[7]}" for r in REZEPTE])
    open(T + "ash_loot_slice.csv", "w", encoding="utf-8", newline="").write(beute.replace(FORSCHUNG_KISTE, "", 1))
    anhaengen("ash_loot_slice.csv", [",".join(BEUTE)])
    regeln = "".join(f'    "{r[0]}": {json.dumps(list(r[8]), ensure_ascii=False).replace("[", "(").replace("]", ")")},   # Kapitel 16: Entscheidung S7even\n' for r in REZEPTE)
    regeln += "".join(f'    "{r}": (1, "", "Raus", 0),   # Forschungstisch bleibt draußen\n' for r in FORSCHUNG_RAUS)
    open(GENERATOR, "w", encoding="utf-8", newline="").write(quelle.replace(ANKER, regeln + ANKER, 1).replace(FORSCHUNG_ALT, FORSCHUNG_NEU, 1))
    print("Eingetragen. Für apply_recipes.py:", ",".join(r[0] for r in REZEPTE))
