# Prüfung „Hausteile als Gegenstände“ (Tools/build_items_plan.py) ohne Play, gegen den Live-Stand der Tabellen:
# je Teil Gegenstand (Tag Building, Handle Building -> BO-Zeile, Stapel, Gewicht), BO-Zeile (Setzen kostenlos, Pickup -> Gegenstand),
# Rezept (Kosten = altes Bau-Rezept, Ergebnis), Rezept in den Listen Character und Workbench; Bauplan in keiner Liste mehr.
# Aufruf: Tools/run_check.sh Tools/check_build_items.py ASH-BUILDITEMSCHECK   (Editor offen, kein Play)
import csv
import io
import re
import unreal

TAG = "ASH-BUILDITEMSCHECK"
exec(open("G:/Game/Tools/build_items_plan.py", encoding="utf-8").read())
LIB = unreal.DataTableFunctionLibrary
P = "/Game/EasySurvivalRPG/Blueprints/DataTables/"


def table(n):
    return {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(unreal.load_asset(P + n))))}


def rows(s):
    return re.findall(r'RowName="([A-Za-z0-9_]*)"', s)


def cost(s):
    return sorted(re.findall(r'RowName="([A-Za-z0-9_]+)"\),Amount=(\d+)', s))


it, bo, bp, cl = table("DT_Items"), table("DT_BuildingObjects"), table("DT_Blueprints"), table("DT_CraftingLists")
errs = []
lists = {k: set(rows(cl[k]["Blueprints"])) for k in ("Character", "Workbench")}
for part, (bo_row, old_bp, name, _d, c, _t) in PARTS.items():
    i, r, rec = item_row(part), bo_row, recipe_row(part)
    if i not in it:
        errs.append(f"{i} fehlt in DT_Items"); continue
    if "EasyRPG.Items.Building" not in it[i]["ItemTags"] or rows(it[i]["Handles"]) != [r]:
        errs.append(f"{i}: Tag/Handle Building falsch ({rows(it[i]['Handles'])})")
    if int(it[i]["MaxStack"]) != MAX_STACK or abs(float(it[i]["Weight"]) - weight(wood_cost(c))) > 0.01:
        errs.append(f"{i}: Stapel {it[i]['MaxStack']} / Gewicht {it[i]['Weight']}")
    if rows(bo[r]["BuildingBlueprint"]) != [""]:
        errs.append(f"{r}: Setzen kostet noch {rows(bo[r]['BuildingBlueprint'])}")
    if '"Pickup"' not in bo[r]["Handles"] or rows(bo[r]["Handles"]) != [i]:
        errs.append(f"{r}: Pickup {bo[r]['Handles'][:80]}")
    if rec not in bp or rows(bp[rec]["ResultItems"]) != [i]:
        errs.append(f"{rec}: fehlt oder falsches Ergebnis"); continue
    wwant = sorted((n, x) for n, x in (k.split(":") for k in wood_cost(c).split(";")))
    if cost(bp[rec]["RequiredItems"]) != wwant:
        errs.append(f"{rec}: Kosten {cost(bp[rec]['RequiredItems'])} statt {wwant}")
    for k, s in lists.items():
        if rec not in s:
            errs.append(f"{rec} fehlt in Liste {k}")
for part, (sname, _d) in STONE.items():
    wood_row, old_bp = PARTS[part][0], PARTS[part][1]
    r = rows(bo[wood_row]["UpgradeObject"])[0]
    up_bp = rows(bo[wood_row]["UpgradeBlueprint"])[0]
    i, rec = item_row(stone_part(part)), recipe_row(stone_part(part))
    if i not in it or rows(it[i]["Handles"]) != [r]:
        errs.append(f"{i}: fehlt oder setzt nicht {r}"); continue
    if rows(bo[r]["BuildingBlueprint"]) != [""] or rows(bo[r]["Handles"]) != [i]:
        errs.append(f"{r}: Setzen kostet noch oder Pickup falsch")
    want = sorted((n, x) for n, x in (c.split(":") for c in stone_cost(PARTS[part][4]).split(";")))
    up_want = sorted((n, x) for n, x in (c.split(":") for c in upgrade_cost(PARTS[part][4]).split(";")))
    if cost(bp[up_bp]["RequiredItems"]) != up_want:
        errs.append(f"{up_bp}: Aufwertung {cost(bp[up_bp]['RequiredItems'])} statt {up_want}")
    if rec not in bp or cost(bp[rec]["RequiredItems"]) != want:
        errs.append(f"{rec}: Kosten {cost(bp[rec]['RequiredItems']) if rec in bp else '-'} statt {want}")
    if rec not in lists["Workbench"] and rec in lists["Character"]:
        errs.append(f"{rec}: falsche Liste")
for r in PICKUP_ONLY:
    if '"Pickup"' not in bo[r]["Handles"] or rows(bo[r]["Handles"]) != [r]:
        errs.append(f"{r}: Pickup fehlt")
for k, s in lists.items():
    if "Character_BuildingPlan" in s:
        errs.append(f"Bauplan noch in Liste {k}")
for e in errs:
    print(f"{TAG} FEHLER {e}")
print(f"{TAG} {len(PARTS)} Holz- und {len(STONE)} Steinteile, {len(PICKUP_ONLY)} Rückgaben geprüft")
print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
