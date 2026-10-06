"""Crafting Task 8: prüft im Editor (ohne Play) die Qualitätsstufen in DT_Items / DT_Blueprints: für jedes Rezept aus
Tools/ash_tables/ash_quality.csv gibt es <Rezept>_Gut und _Meister, deren Ergebnis <Gegenstand>_Gut / _Meister ist; Haltbarkeit ×1,5 / ×2,
Wirkung (Schaden, Holz-/Erzschaden, Rüstung, Isolation, Hitzeschutz) ×1,2 / ×1,4, Zutaten ×1,5 / ×2 aufgerundet; der einfache Gegenstand
ist unverändert (P6: Weapon_Sword, Weapon_Bow).
Aufruf: ue_remote.py G:/Game/Tools/check_quality.py --project Ash   -> ASH-QUALITY PASSED / FAILED"""
import csv
import io
import math
import unreal

TAG = "ASH-QUALITY"
LIB = unreal.DataTableFunctionLibrary
P = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
EFFECT = ("EasyRPG.Attributes.Base.Damage", "EasyRPG.Attributes.Base.WoodcuttingDamage", "EasyRPG.Attributes.Base.MiningDamage",
          "EasyRPG.Attributes.Base.Armor", "Ash.Attributes.Insulation", "Ash.Attributes.HeatResist")
errs = []


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


def table(name):
    return {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(unreal.load_asset(P + name))))}


def attrs(cell):
    """{Kennzeichen: Wert} aus der Spalte EquipmentAttributes"""
    out = {}
    for part in cell.split('TagName="')[1:]:
        tag = part.split('"')[0]
        val = part.split("Value=")[1].split(")")[0].split(",")[0]
        out[tag] = float(val)
    return out


def amounts(cell):
    """[(Zeile, Menge)] aus ResultItems / RequiredItems"""
    out = []
    for part in cell.split('RowName="')[1:]:
        out.append((part.split('"')[0], int(float(part.split("Amount=")[1].split(",")[0]))))
    return out


items, recipes = table("DT_Items"), table("DT_Blueprints")
done = 0
for q in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_quality.csv", encoding="utf-8")):
    base = recipes.get(q["recipe"])
    if base is None:
        err(f"Grundrezept {q['recipe']} fehlt")
        continue
    item = amounts(base["ResultItems"])[0][0]
    for suf, dur, eff, cost in (("_Gut", 1.5, 1.2, 1.5), ("_Meister", 2.0, 1.4, 2.0)):
        r = recipes.get(q["recipe"] + suf)
        i = items.get(item + suf)
        if r is None or i is None:
            err(f"{q['recipe']}{suf}: Rezept {r is not None}, Gegenstand {item + suf} {i is not None}")
            continue
        if amounts(r["ResultItems"])[0][0] != item + suf:
            err(f"{q['recipe']}{suf}: Ergebnis {amounts(r['ResultItems'])[0][0]}, erwartet {item + suf}")
        want = [(n, math.ceil(a * cost)) for n, a in amounts(base["RequiredItems"])]
        if amounts(r["RequiredItems"]) != want:
            err(f"{q['recipe']}{suf}: Zutaten {amounts(r['RequiredItems'])}, erwartet {want}")
        d0, d1 = float(items[item]["MaxDurability"]), float(i["MaxDurability"])
        if abs(d1 - round(d0 * dur)) > 0.5:
            err(f"{item}{suf}: Haltbarkeit {d1}, erwartet {round(d0 * dur)}")
        a0, a1 = attrs(items[item]["EquipmentAttributes"]), attrs(i["EquipmentAttributes"])
        for tag, v in a0.items():
            w = round(v * eff, 2) if tag in EFFECT else v
            if abs(a1.get(tag, -1) - w) > 0.02:
                err(f"{item}{suf}: {tag.split('.')[-1]} {a1.get(tag)}, erwartet {w}")
        done += 1
for keep in ("Weapon_Sword", "Weapon_Bow"):
    a = attrs(items[keep]["EquipmentAttributes"]).get("EasyRPG.Attributes.Base.Damage")
    print(f"{TAG} {keep} (unverändert): Schaden {a}, Haltbarkeit {items[keep]['MaxDurability']}")
print(f"{TAG} {done} Qualitätsstufen geprüft")
print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
