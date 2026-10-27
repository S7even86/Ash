# Prüfung „Hausteile als Gegenstände“ ohne Play, gegen den Live-Stand der Tabellen (seit 28.10. alle 131 House-Forge-Teile aus
# Tools/hausteile_plan.py): je Teil Gegenstand (Tag Building, Handle Building -> Bauzeile, Stapel, Gewicht), Bauzeile (Setzen kostenlos,
# Pickup -> Gegenstand), Rezept (Kosten, Ergebnis), Liste (Primitiv nur Character, Holz nur Workbench, Stein über Beruf in keiner);
# Aufwertkosten; Bauplan in keiner Liste mehr.
# Aufruf: Tools/run_check.sh Tools/check_build_items.py ASH-BUILDITEMSCHECK   (Editor offen, kein Play)
import csv
import io
import re
import unreal

TAG = "ASH-BUILDITEMSCHECK"
exec(open("G:/Game/Tools/build_items_plan.py", encoding="utf-8").read())
exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())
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
for f, s in teile():
    i, r, rec = gegenstand(f, s), bauzeile(f, s), rezept(f, s)
    if i not in it or r not in bo:
        errs.append(f"{i}/{r} fehlt in DT_Items/DT_BuildingObjects"); continue
    if "EasyRPG.Items.Building" not in it[i]["ItemTags"] or rows(it[i]["Handles"]) != [r]:
        errs.append(f"{i}: Tag/Handle Building falsch ({rows(it[i]['Handles'])})")
    if int(it[i]["MaxStack"]) != MAX_STACK or abs(float(it[i]["Weight"]) - gewicht(f, s)) > 0.05:
        errs.append(f"{i}: Stapel {it[i]['MaxStack']} / Gewicht {it[i]['Weight']} statt {gewicht(f, s)}")
    if rows(bo[r]["BuildingBlueprint"]) != [""]:
        errs.append(f"{r}: Setzen kostet noch {rows(bo[r]['BuildingBlueprint'])}")
    if '"Pickup"' not in bo[r]["Handles"] or rows(bo[r]["Handles"]) != [i]:
        errs.append(f"{r}: Pickup {bo[r]['Handles'][:80]}")
    if rec not in bp or rows(bp[rec]["ResultItems"]) != [i]:
        errs.append(f"{rec}: fehlt oder falsches Ergebnis"); continue
    if cost(bp[rec]["RequiredItems"]) != sorted((k, str(n)) for k, n in kosten(f, s).items()):
        errs.append(f"{rec}: Kosten {cost(bp[rec]['RequiredItems'])} statt {kosten(f, s)}")
    soll = {"Prim": {"Character"}, "Holz": {"Workbench"}, "Stein": set()}[s]
    ist = {k for k, v in lists.items() if rec in v}
    if ist != soll:
        errs.append(f"{rec}: in Listen {sorted(ist)} statt {sorted(soll)}")
    ziel, up = naechste(f, s), aufwertzeile(f, s)
    if ziel:
        if rows(bo[r]["UpgradeObject"]) != [bauzeile(*ziel)] or rows(bo[r]["UpgradeBlueprint"]) != [up]:
            errs.append(f"{r}: Aufwerten {rows(bo[r]['UpgradeObject'])}/{rows(bo[r]['UpgradeBlueprint'])} statt {bauzeile(*ziel)}/{up}")
        elif up not in bp or cost(bp[up]["RequiredItems"]) != sorted((k, str(n)) for k, n in aufwertkosten(f, s).items()):
            errs.append(f"{up}: Aufwertkosten {cost(bp[up]['RequiredItems']) if up in bp else '-'} statt {aufwertkosten(f, s)}")
    elif rows(bo[r]["UpgradeObject"]) not in ([], [""]):
        errs.append(f"{r}: Aufwerten gesetzt, obwohl es keine nächste Stufe gibt")
for r in PICKUP_ONLY:
    if '"Pickup"' not in bo[r]["Handles"] or rows(bo[r]["Handles"]) != [r]:
        errs.append(f"{r}: Pickup fehlt")
for k, s in lists.items():
    if "Character_BuildingPlan" in s:
        errs.append(f"Bauplan noch in Liste {k}")
for e in errs:
    print(f"{TAG} FEHLER {e}")
print(f"{TAG} {len(teile())} House-Forge-Teile, {len(PICKUP_ONLY)} Rückgaben geprüft")
print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler)")
