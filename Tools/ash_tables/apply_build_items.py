# Hausteile als Gegenstände (Tools/build_items_plan.py, Entscheidung S7even 07.10.): in DT_BuildingObjects kosten die
# Holz-Hausteile beim Setzen nichts mehr (BuildingBlueprint leer, bezahlt wird beim Herstellen von Ash_Build_<Teil>) und
# geben beim Abreißen den Gegenstand zurück (Handle „Pickup“); ebenso die Steinteile (Ash_Build_Stone_<Teil>);
# Tür, Fenster, Palisaden, Zäune bekommen nur die Rückgabe.
# Vorher: Tools/gen_build_items.py, apply_items.py, apply_recipes.py, apply_crafting_lists.py (Gegenstände/Rezepte).
# Über CSV mit Table aus apply_slice.py; Sicherung backup/DT_BuildingObjects_BuildItems_<Zeit>.csv; Eintrag docs/esrpg-changes.md.
# Aufruf im laufenden Editor (kein Play): ue_remote.py "G:/Game/Tools/ash_tables/apply_build_items.py [--dry]"
import json
import os
import re
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
exec(open("G:/Game/Tools/build_items_plan.py", encoding="utf-8").read())
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH apply_build_items: Play läuft")
dry = "--dry" in sys.argv
ITEMS_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items.DT_Items'"
BP_EMPTY = "(DataTable=\"/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints.DT_Blueprints'\",RowName=\"\")"


def pickup(item):
    return f'(("Pickup", (DataTable="{ITEMS_REF}",RowName="{item}")))'


buildings = Table("DT_BuildingObjects")
items_now = {r["---"] for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(unreal.load_asset(P + "DT_Items"))))}
want = {bo_row: (item_row(part), True) for part, (bo_row, *_r) in PARTS.items()}
want.update({row: (row, False) for row in PICKUP_ONLY})
# übrige setzbare Teile ohne Pickup-Handle (Tools/gen_build_items.py -> build_pickup.json)
want.update({row: (row, False) for row in json.load(open(os.path.join(HERE, "build_pickup.json"), encoding="utf-8"))})
for part in STONE:   # Steinteile: Aufwertungs-Zeile des Holzteils
    up = re.findall(r'RowName="([A-Za-z0-9_]+)"', buildings.before[PARTS[part][0]]["UpgradeObject"])[0]
    want[up] = (item_row(stone_part(part)), True)
missing = [it for it, _f in want.values() if it not in items_now] + [r for r in want if r not in buildings.before]
if missing:
    raise RuntimeError(f"ASH apply_build_items: fehlt {missing} – erst apply_items.py")
changed = []
for row, (item, free) in want.items():
    old = buildings.before[row]
    new = dict(old)
    new["Handles"] = pickup(item)
    if free:
        new["BuildingBlueprint"] = BP_EMPTY
    diff = [k for k in new if new[k] != old.get(k)]
    print(f"ASH apply_build_items {row}: {diff or 'unverändert'}")
    if diff:
        changed.append(row)
        if not dry:
            buildings.upsert(row, new)
print(f"ASH apply_build_items: {len(changed)} Bauzeilen zu ändern")
# Hammer-Aufwertung Holz -> Stein kostet die Differenz zum Holzteil (upgrade_cost), DT_Blueprints Modular_Stone_*
recipes_t = Table("DT_Blueprints")
up_changed = []
for part, v in PARTS.items():
    up_bp = re.findall(r'RowName="([A-Za-z0-9_]+)"', buildings.before[v[0]]["UpgradeBlueprint"])[0]
    old = recipes_t.before[up_bp]
    req = "(" + ",".join(stack(*c.split(":")) for c in upgrade_cost(v[4]).split(";")) + ")"   # v[4] = Holzmenge (Basis)
    if old["RequiredItems"] != req:
        print(f"ASH apply_build_items {up_bp}: Aufwertung -> {upgrade_cost(v[4])}")
        up_changed.append(up_bp)
        if not dry:
            recipes_t.upsert(up_bp, dict(old, RequiredItems=req))
if dry or not (changed or up_changed):
    raise SystemExit(0)
if up_changed:
    recipes_t.commit()
if changed:
    os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
    path = os.path.join(HERE, "backup", f"DT_BuildingObjects_BuildItems_{time.strftime('%Y%m%d_%H%M%S')}.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=buildings.header, lineterminator="\n")
        w.writeheader()
        w.writerows([buildings.before[k] for k in changed])
    print(f"ASH Sicherung {path}")
    buildings.commit()
print("ASH apply_build_items fertig")
