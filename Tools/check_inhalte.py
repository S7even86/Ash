"""Crafting Task 10 (Plan docs/superpowers/plans/2026-10-05-crafting-stufe1.md): prüft die Tabellen-Inhalte der Stufe 1 im Editor
(kein Play). Liest live (export_data_table_to_csv_string) und vergleicht mit dem eingefrorenen Export Tools/ash_tables/DT_*.json
(Stand vor Task 10) und den Entscheidungen von S7even (06.10.).
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/check_inhalte.py <teil>" | grep -a "ASH-INHALTE"
Teile:
  stoff     – Stoff und Leinen sind ein Material: kein angebotenes Rezept braucht mehr Component_Cloth (nur das Quest-Rezept
              Quest_StarfishNecklace bleibt), Leinen von Hand und an der Werkbank (3 Faser, 2 s), Workbench_Cloth in keiner Liste,
              Beute (Holzkiste, verschlossene Truhe, Test-Kiste Werkzeug) gibt Leinen, Qualitätsrezepte mitgezogen
  knochen   – Knochenhammer und Knochen-Stangenwaffe (und ihre Qualitätsstufen) brauchen Ash_Bone statt Quest_Bones
  stroh     – Stroh (Ash_Straw, 2 Faser an der Werkbank, brennt); Dach, halbes Dach, Übungspuppe, Komposter, Hühner- und
              Schweinestall brauchen Stroh statt Palmblättern, gleiche Mengen
  behaelter – Trinkschlauch 3 / Tonkrug 5 / Glasflasche 8 Schlucke, Rezepte (neu = leer), Listen, Berufsangabe, Test-Kiste
  alle      – alles oben
Ende: Zeile ASH-INHALTE PASSED / FAILED (ue_remote.py liefert auch bei FAILED Exit 0 – Urteil per grep lesen)."""
import csv
import io
import json
import math
import os
import sys
import unreal

TAG = "ASH-INHALTE"
PART = sys.argv[1] if len(sys.argv) > 1 else "alle"
ROOT = "G:/Game"
P = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
LIB = unreal.DataTableFunctionLibrary
errs = []


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


def table(name):
    return {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(unreal.load_asset(P + name))))}


def entries(cell, amount_key="Amount="):
    """[(Gegenstand, Menge)] aus einer exportierten Liste ((ItemHandle=(…RowName="X"),Amount=3,…),…) – ohne regulären Ausdruck"""
    out = []
    for part in cell.split('RowName="')[1:]:
        name = part.split('"')[0]
        amount = part.split(amount_key)[1].split(",")[0].split(")")[0] if amount_key in part else ""
        out.append((name, int(float(amount)) if amount else None))
    return out


def charges_of(cell):
    return int(cell.split("Charges=")[1].split(",")[0]) if "Charges=" in cell else None


def shown(nsloc):
    parts = (nsloc or "").split('"')
    return parts[-2] if len(parts) >= 3 else (nsloc or "")


items, bps, lists, loot = table("DT_Items"), table("DT_Blueprints"), table("DT_CraftingLists"), table("DT_LootLists")
export = {r["Name"]: [(x["ItemHandle"]["RowName"], x["Amount"]) for x in r["RequiredItems"]]
          for r in json.load(open(os.path.join(ROOT, "Tools/ash_tables/frozen/DT_Blueprints_vor_Task3.json"), encoding="utf-8"))}
export_loot = {r["Name"]: r["LootItems"] for r in json.load(open(os.path.join(ROOT, "Tools/ash_tables/frozen/DT_LootLists_vor_Task3.json"), encoding="utf-8"))}
info = list(csv.DictReader(open(os.path.join(ROOT, "Tools/ash_tables/ash_recipe_info.csv"), encoding="utf-8")))
offered = [r["Row"] for r in info if r["Unlock"] in ("Start", "Beruf", "Fund")]


def req(row):
    if row not in bps:
        err(f"Rezept {row} fehlt in DT_Blueprints")
        return []
    return entries(bps[row]["RequiredItems"])


def in_list(lst, recipe):
    return f'RowName="{recipe}"' in lists.get(lst, {}).get("Blueprints", "")


def expect_req(row, want):
    have = req(row)
    if have != want:
        err(f"{row}: Zutaten {have}, erwartet {want}")


BONE_ROWS = ("Weapon_Bone_Hammer", "Weapon_Bone_Polearm")
PALM_ROWS = ("Modular_Roof", "Modular_Half_Roof", "Workbench_Dummy", "Workbench_CompostBin", "Building_Farming_ChickenCoop", "Building_Farming_PigCoop")


def planned(row, item):
    """Zutat nach allen Tauschen von Task 10 (Tools/ash_tables/ash_swaps.csv) – eine Zeile kann mehrere haben"""
    base = row.replace("_Gut", "").replace("_Meister", "")
    if item == "Component_Cloth" and base != "Quest_StarfishNecklace":
        return "Ash_Linen"
    if item == "Quest_Bones" and base in BONE_ROWS:
        return "Ash_Bone"
    if item == "Component_PalmLeaf" and base in PALM_ROWS:
        return "Ash_Straw"
    return item


def swapped(src, dst, rows):
    """Für jede Grundzeile aus dem Export mit src: live dst in gleicher Menge an gleicher Stelle, src weg, Rest wie geplant"""
    n = 0
    for row in rows:
        want = [(planned(row, i), a) for i, a in export[row]]
        have = req(row)
        if have and have != want:
            err(f"{row}: Zutaten {have}, erwartet {want}")
        n += 1
    return n


def check_stoff():
    cloth_live = sorted(k for k, r in bps.items() if 'RowName="Component_Cloth"' in r["RequiredItems"])
    print(f"{TAG} stoff: Rezepte mit Component_Cloth als Zutat: {len(cloth_live)} {cloth_live[:6]}")
    if cloth_live != ["Quest_StarfishNecklace"]:
        err(f"noch {len(cloth_live)} Rezepte mit Component_Cloth (erlaubt nur Quest_StarfishNecklace): {cloth_live[:10]}")
    base = [k for k, v in export.items() if any(i == "Component_Cloth" for i, _ in v) and k != "Quest_StarfishNecklace"]
    print(f"{TAG} stoff: {swapped('Component_Cloth', 'Ash_Linen', base)} Grundrezepte aus dem Export geprüft (Stoff -> Leinen, gleiche Menge)")
    if 'RowName="Component_Cloth"' not in bps.get("Workbench_Cloth", {}).get("ResultItems", ""):
        err("Workbench_Cloth stellt nicht mehr Component_Cloth her (falscher Tausch in ResultItems?)")
    on = [l for l in lists if in_list(l, "Workbench_Cloth")]
    if on:
        err(f"Workbench_Cloth steht noch in den Listen {on}")
    expect_req("Ash_Recipe_Linen", [("Component_Fiber", 3)])
    if bps.get("Ash_Recipe_Linen", {}).get("RequiredTime", "").split(".")[0] != "2":
        err(f"Ash_Recipe_Linen: Zeit {bps.get('Ash_Recipe_Linen', {}).get('RequiredTime')}, erwartet 2")
    for l in ("Character", "Workbench"):
        if not in_list(l, "Ash_Recipe_Linen"):
            err(f"Ash_Recipe_Linen fehlt in der Liste {l}")
    for row in ("Container_Crate_1", "Container_LockedChest", "Debug_CommonItems"):
        cell = loot.get(row, {}).get("LootItems", "")
        was = [x for x in export_loot.get(row, []) if x["ItemHandle"]["RowName"] == "Component_Cloth"]
        now = [(n, a) for n, a in entries(cell, "MinAmount=")]
        mx = [(n, a) for n, a in entries(cell, "MaxAmount=")]
        if any(n == "Component_Cloth" for n, _ in now):
            err(f"Beute {row} gibt noch Component_Cloth")
        lin_min = [a for n, a in now if n == "Ash_Linen"]
        lin_max = [a for n, a in mx if n == "Ash_Linen"]
        want = [(x["MinAmount"], x["MaxAmount"]) for x in was]
        print(f"{TAG} stoff: Beute {row}: Leinen {list(zip(lin_min, lin_max))}, vorher Stoff {want}")
        if list(zip(lin_min, lin_max)) != want or not want:
            err(f"Beute {row}: Leinen {list(zip(lin_min, lin_max))}, erwartet {want}")
    for row, n in (("Character_StoneHatchet", 1), ("Character_StoneHatchet_Gut", 2), ("Weapon_Bow_Gut", 18), ("Equipment_MetalJacket_Meister", 50)):
        have = dict(req(row)).get("Ash_Linen")
        if have != n:
            err(f"{row}: Leinen {have}, erwartet {n}")
    missing = sorted({(r, i) for r in offered if r in bps for i, _ in req(r) if i not in items})
    if missing:
        err(f"angebotene Rezepte mit Zutaten, die es nicht gibt: {missing[:8]}")


def check_knochen():
    for row, wood, bone, linen in (("Weapon_Bone_Hammer", 6, 4, 1), ("Weapon_Bone_Polearm", 7, 5, 0)):
        for suf, f in (("", 1.0), ("_Gut", 1.5), ("_Meister", 2.0)):
            want = [("Component_Wood", math.ceil(wood * f)), ("Ash_Bone", math.ceil(bone * f))]
            if linen:
                want.append(("Ash_Linen", math.ceil(linen * f)))
            expect_req(row + suf, want)
    print(f"{TAG} knochen: 6 Rezepte geprüft")
    for row in ("Weapon_Crossbow_002", "Building_Decoration_ShovelStand", "Quest_BoneDust"):   # Raus/Quest: bleiben bei Quest_Bones
        if "Quest_Bones" not in dict(req(row)):
            err(f"{row} sollte unverändert Quest_Bones brauchen (Raus/Quest)")


def check_stroh():
    s = items.get("Ash_Straw")
    if not s:
        err("Gegenstand Ash_Straw fehlt")
    else:
        if s["MaxStack"] != "100" or "EasyRPG.Items.Fuel.Foliage" not in s["ItemTags"] or shown(s["Name"]) != "Stroh":
            err(f"Ash_Straw: MaxStack {s['MaxStack']}, Name {shown(s['Name'])}, brennt {'Fuel.Foliage' in s['ItemTags']} – erwartet 100, Stroh, brennt")
    expect_req("Ash_Recipe_Straw", [("Component_Fiber", 2)])
    r = bps.get("Ash_Recipe_Straw", {})
    if r and (entries(r["ResultItems"]) != [("Ash_Straw", 1)] or r["RequiredTime"].split(".")[0] != "2" or float(r["Experience"] or 0) != 0):
        err(f"Ash_Recipe_Straw: Ergebnis {entries(r['ResultItems'])}, Zeit {r['RequiredTime']}, Erfahrung {r['Experience']}")
    if not in_list("Workbench", "Ash_Recipe_Straw"):
        err("Ash_Recipe_Straw fehlt in der Liste Workbench")
    rows = ["Modular_Roof", "Modular_Half_Roof", "Workbench_Dummy", "Workbench_CompostBin", "Building_Farming_ChickenCoop", "Building_Farming_PigCoop"]
    for row in rows:   # Übungspuppe und Schweinestall haben auch Stoff -> Leinen
        want = [(planned(row, i), a) for i, a in export[row]]
        expect_req(row, want)
    expect_req("PressBarrel_HerbalBase", export["PressBarrel_HerbalBase"])   # Raus: bleibt bei Palmblättern
    palm = sorted(r for r in offered if r in bps and "Component_PalmLeaf" in dict(req(r)))
    palm += sorted(k for k in bps if k.startswith("Modular_") and "Component_PalmLeaf" in dict(req(k)))
    if palm:
        err(f"angebotene Rezepte/Baukosten mit Palmblättern: {palm}")
    b = table("DT_BuildingObjects")
    for obj, recipe in (("Building_Modular_Roof", "Modular_Roof"), ("Building_Modular_TopRoof", "Modular_Half_Roof")):
        if f'RowName="{recipe}"' not in b.get(obj, {}).get("BuildingBlueprint", ""):
            err(f"{obj} baut nicht mehr mit {recipe}")
    print(f"{TAG} stroh: {len(rows)} Rezepte und Baukosten geprüft")


def check_behaelter():
    jar = items.get("Usable_WaterJar", {})
    for row, stack, charges, mesh in (("Ash_Waterskin", "1", "3", "medieval_water_bag"), ("Ash_ClayJug", "1", "5", "S_WaterJug"), ("Usable_WaterJar", "1", "8", "")):
        it = items.get(row)
        if not it:
            err(f"Gegenstand {row} fehlt")
            continue
        tags = it["ItemTags"]
        print(f"{TAG} behaelter: {row}: Stapel {it['MaxStack']}, Schlucke {it['MaxCharges']}, Verfall {it['CanDecay']}, Name {shown(it['Name'])}")
        if it["MaxStack"] != stack or it["MaxCharges"] != charges or it["CanDecay"] != "False":
            err(f"{row}: Stapel {it['MaxStack']}, Schlucke {it['MaxCharges']}, Verfall {it['CanDecay']} – erwartet {stack}, {charges}, False")
        # Rechargeable: ESRPG zieht beim Benutzen einen Schluck ab und lässt den leeren Behälter liegen (statt ihn zu löschen)
        for t in ("EasyRPG.Items.Consumable", "EasyRPG.Items.Stance.Drink", "EasyRPG.Items.Usable", "EasyRPG.Items.Consumable.Rechargeable"):
            if f'"{t}"' not in tags:
                err(f"{row}: Kennzeichen {t} fehlt")
        if it["UseAbilityClass"] != jar.get("UseAbilityClass"):
            err(f"{row}: andere Fähigkeit als die Glasflasche ({it['UseAbilityClass']})")
        if mesh and mesh not in it["StaticMeshes"]:
            err(f"{row}: Modell am Boden {it['StaticMeshes'][:120]}, erwartet {mesh}")
    if shown(jar.get("Name")) != "Glasflasche":
        err(f"Usable_WaterJar heißt {shown(jar.get('Name'))}, erwartet Glasflasche")
    if "Ash_ClayJug_Raw" not in items:
        err("Gegenstand Ash_ClayJug_Raw fehlt")
    for row, want, result, charges, time, lst in (
            ("Ash_Recipe_Waterskin", [("Ash_Leather", 2), ("Ash_Sinew", 1)], "Ash_Waterskin", 0, "10", ["Workbench"]),
            ("Ash_Recipe_ClayJugRaw", [("Component_Clay", 4)], "Ash_ClayJug_Raw", -1, "5", ["Character"]),
            ("Ash_Recipe_ClayJug", [("Ash_ClayJug_Raw", 1)], "Ash_ClayJug", 0, "20", ["Campfire", "Furnace"])):
        expect_req(row, want)
        r = bps.get(row)
        if r:
            res = entries(r["ResultItems"])
            if res != [(result, 1)] or charges_of(r["ResultItems"]) != charges or r["RequiredTime"].split(".")[0] != time or float(r["Experience"] or 0) != 0:
                err(f"{row}: Ergebnis {res} Schlucke {charges_of(r['ResultItems'])} Zeit {r['RequiredTime']} Erfahrung {r['Experience']} – "
                    f"erwartet {result} 1, Schlucke {charges}, Zeit {time}, Erfahrung 0")
        for l in lst:
            if not in_list(l, row):
                err(f"{row} fehlt in der Liste {l}")
    cdo = unreal.get_default_object(unreal.load_asset("/Game/Ash/Systems/Crafting/AC_AshProfessions").generated_class())
    names = [str(x) for x in cdo.get_editor_property("RecipeNames")]
    if "Ash_Recipe_Waterskin" not in names:
        err("AC_AshProfessions kennt Ash_Recipe_Waterskin nicht (setup_crafting.py)")
    else:
        i = names.index("Ash_Recipe_Waterskin")
        got = (str(cdo.get_editor_property("RecipeProfession")[i]), cdo.get_editor_property("RecipeLevel")[i],
               cdo.get_editor_property("RecipeXP")[i], str(cdo.get_editor_property("RecipeUnlock")[i]))
        if got != ("Leder", 1, 5.0, "Start"):
            err(f"Ash_Recipe_Waterskin im Beruf: {got}, erwartet (Leder, 1, 5.0, Start)")
    w = [n for n, _ in entries(loot.get("Ash_Debug_Wasser", {}).get("LootItems", ""), "MinAmount=")]
    for row in ("Ash_Waterskin", "Ash_ClayJug", "Ash_ClayJug_Raw", "Usable_WaterJar", "Component_Jar"):
        if row not in w:
            err(f"Test-Kiste Ash_Debug_Wasser: {row} fehlt ({w})")


PARTS = {"stoff": [check_stoff], "knochen": [check_knochen], "stroh": [check_stroh], "behaelter": [check_behaelter],
         "alle": [check_stoff, check_knochen, check_stroh, check_behaelter]}
for fn in PARTS[PART]:
    try:
        fn()
    except Exception as e:
        err(f"Ausnahme in {fn.__name__}: {e}")
print(f"{TAG} {'PASSED' if not errs else 'FAILED'} Teil {PART} ({len(errs)} Fehler)")
