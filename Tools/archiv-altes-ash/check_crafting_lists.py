"""Crafting Task 3: prüft im Editor (ohne Play), ob DT_CraftingLists genau die Start-Rezepte aus Tools/ash_tables/ash_recipe_info.csv
enthält – nichts Gesperrtes (Beruf, Fund) und nichts Gestrichenes (Raus).
Aufruf: ue_remote.py G:/Game/Tools/check_crafting_lists.py --project Ash   -> ASH-CRAFTLISTS PASSED / FAILED"""
import csv
import io
import unreal

TAG = "ASH-CRAFTLISTS"
LIB = unreal.DataTableFunctionLibrary
dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_CraftingLists")
info = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_recipe_info.csv", encoding="utf-8")))
want = {}
for r in info:
    if r["Unlock"] == "Start":
        for l in r["List"].split("/"):
            want.setdefault(l, set()).add(r["Row"])
errs = 0
names = [str(n) for n in LIB.get_data_table_row_names(dt)]
cells = LIB.get_data_table_column_as_string(dt, "Blueprints")
for name, cell in zip(names, cells):
    have = set(x.split('"')[0] for x in cell.split('RowName="')[1:])
    w = want.get(name, set())
    extra, missing = sorted(have - w), sorted(w - have)
    print(f"{TAG} {name}: {len(have)} Rezepte in der Liste, {len(w)} Start-Rezepte erwartet")
    if extra:
        errs += 1
        print(f"{TAG} FEHLER {name}: {len(extra)} Rezepte stehen noch in der Liste, obwohl gesperrt oder gestrichen (z. B. {extra[:4]})")
    if missing:
        errs += 1
        print(f"{TAG} FEHLER {name}: {len(missing)} Start-Rezepte fehlen (z. B. {missing[:4]})")
for l in sorted(set(want) - set(names)):
    errs += 1
    print(f"{TAG} FEHLER Liste {l} aus der CSV gibt es in DT_CraftingLists nicht")
print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({errs} Fehler)")
