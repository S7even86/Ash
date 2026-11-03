# Crafting Task 8: Qualitätsstufen als eigene Gegenstände (Entscheidung 05.10.: „deutlicher Unterschied“).
# Für jedes Rezept aus ash_quality.csv: Gegenstand <Ergebnis>_Gut / _Meister in DT_Items (Kopie des einfachen; Haltbarkeit ×1,5 / ×2,
# Wirkung ×1,2 / ×1,4 für Schaden, Holz-/Erzschaden, Rüstung, Isolation, Hitzeschutz; Name „… (gut)“ / „… (meisterhaft)“) und Rezept
# <Rezept>_Gut / _Meister in DT_Blueprints (Kopie; Zutaten ×1,5 / ×2 aufgerundet). Der einfache Gegenstand bleibt unverändert.
# Erfahrung der Rezepte 0 (Berufs-Erfahrung steht in ash_recipe_info.csv). Übrige Zeilen bleiben unverändert (Helfer aus apply_slice.py).
# Aufruf im laufenden Editor (kein Play): <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/apply_quality.py [Rezept,…]"
# Überschreibt Modell/Symbol/Hand-Zeile der Stufen mit denen der Grundzeile -> danach apply_meshes.py und apply_icons.py laufen lassen.
#   mit Rezepten (Paket 7c, 10.10.): nur diese – sonst setzt der Lauf Symbole/Hand-Zeilen aller übrigen Stufen-Gegenstände zurück
import csv
import sys
import math
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
BP_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints.DT_Blueprints'"
EFFECT = ("EasyRPG.Attributes.Base.Damage", "EasyRPG.Attributes.Base.WoodcuttingDamage", "EasyRPG.Attributes.Base.MiningDamage",
          "EasyRPG.Attributes.Base.Armor", "Ash.Attributes.Insulation", "Ash.Attributes.HeatResist")
SCHADEN_CSV = os.path.join(HERE, "ash_schaden.csv")
exec(open(os.path.join(HERE, "schaden_csv.py"), encoding="utf-8").read())   # Kapitel 8: Haltbarkeit/Wirkung je Stufe aus ash_schaden.csv
LEVELS = (("_Gut", schaden("_Gut", "HaltbarkeitFaktor"), schaden("_Gut", "WirkungFaktor"), 1.5, "gut"),
          ("_Meister", schaden("_Meister", "HaltbarkeitFaktor"), schaden("_Meister", "WirkungFaktor"), 2.0, "meisterhaft"))   # Zutaten-Faktor bleibt hier


def shown(nsloc):
    parts = (nsloc or "").split('"')
    return parts[-2] if len(parts) >= 3 else ""


def scale_attrs(cell, factor):
    # Werte hinter „Value=“ der Wirkungs-Kennzeichen vervielfachen (ohne regulären Ausdruck, siehe apply_plans.py)
    out, rest = "", cell
    while 'TagName="' in rest:
        head, tail = rest.split('TagName="', 1)
        tag = tail.split('"')[0]
        before, after = tail.split("Value=", 1)
        num = after.split(")")[0].split(",")[0]
        new = f"{round(float(num) * factor, 2):.6f}" if tag in EFFECT else num
        out += head + 'TagName="' + before + "Value=" + new
        rest = after[len(num):]
    return out + rest


def scale_amounts(cell, factor):
    out, rest = "", cell
    while "Amount=" in rest:
        head, tail = rest.split("Amount=", 1)
        num = tail.split(",")[0].split(")")[0]
        out += head + "Amount=" + str(math.ceil(int(float(num)) * factor))
        rest = tail[len(num):]
    return out + rest


items = Table("DT_Items")
recipes = Table("DT_Blueprints")
made = []
ONLY = set(sys.argv[1].split(",")) if len(sys.argv) > 1 and sys.argv[1] else set()
for q in csv.DictReader(open(os.path.join(HERE, "ash_quality.csv"), encoding="utf-8")):
    if ONLY and q["recipe"] not in ONLY:
        continue
    base = recipes.before[q["recipe"]]
    item = base["ResultItems"].split('RowName="')[1].split('"')[0]
    irow = items.before[item]
    for suf, dur, eff, cost, word in LEVELS:
        nid = item + suf
        row = dict(irow)
        row["ItemHandle"] = handle(ITEMS_REF, nid)
        row["Name"] = text(f"{nid}.Name", f"{shown(irow['Name'])} ({word})")
        row["Description"] = text(f"{nid}.Desc", f"{shown(irow['Description'])} Qualität: {word}.")
        if float(irow["MaxDurability"] or 0) > 0:
            row["MaxDurability"] = str(round(float(irow["MaxDurability"]) * dur))
        row["EquipmentAttributes"] = scale_attrs(irow["EquipmentAttributes"], eff)
        items.upsert(nid, row)
        rid = q["recipe"] + suf
        rrow = dict(base)
        rrow["ID"] = rid
        rrow["Name"] = text(f"{rid}.Name", f"{shown(base['Name'])} ({word})")
        rrow["ResultItems"] = base["ResultItems"].replace(f'RowName="{item}"', f'RowName="{nid}"')
        rrow["RequiredItems"] = scale_amounts(base["RequiredItems"], cost)
        rrow["Experience"] = "0.000000"
        recipes.upsert(rid, rrow)
        made.append(rid)
items.commit()
recipes.commit()
print(f"ASH-QUALITY {len(made)} Rezepte und Gegenstände angelegt (z. B. {made[:2]})")
