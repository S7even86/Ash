# Asset-Leiter Stufe 1, Block B (Tools/archiv-altes-ash/building_meshes_plan.py): schreibt je Bauobjekt Class, StaticMesh und CorrectMeshTransform
# in DT_BuildingObjects; die Flagge (Building_Totem) bekommt Name/Beschreibung „Flagge“ in DT_BuildingObjects und DT_Items.
# Vorher Tools/archiv-altes-ash/setup_building_meshes.py (Kindklassen). Über CSV mit Table aus apply_slice.py: alle unberührten Zeilen müssen
# gleich bleiben (sonst neu laden, nichts speichern). Sicherung backup/<Tabelle>_BuildingMeshes_<Zeit>.csv. Änderung → docs/esrpg-changes.md.
# Aufruf im laufenden Editor (kein Play): ue_remote.py "G:/Game/Tools/ash_tables/apply_building_meshes.py [--dry]"
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
exec(open("G:/Game/Tools/archiv-altes-ash/building_meshes_plan.py", encoding="utf-8").read())
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH apply_building_meshes: Play läuft")
dry = "--dry" in sys.argv
# Gegenstands-BPs (10.10.): Zeilen aus Tools/item_bps_plan.py STATIONS tragen Modell und Lage im BP – hier Modell-Spalte leer und
# CorrectMeshTransform neutral lassen (PLAN-Werte sind dort nur Startwerte von damals)
_ns = {}
exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read(), _ns)
SKIP = set(_ns["STATIONS"])
for row, p in PLAN.items():
    if not unreal.EditorAssetLibrary.does_asset_exist(p["mesh"]):
        raise RuntimeError(f"ASH apply_building_meshes: Modell fehlt {p['mesh']}")
    if p["cls"] and not unreal.EditorAssetLibrary.does_asset_exist(p["cls"]):
        raise RuntimeError(f"ASH apply_building_meshes: Klasse fehlt {p['cls']} – erst Tools/archiv-altes-ash/setup_building_meshes.py")
buildings, items = Table("DT_BuildingObjects"), Table("DT_Items")
changed = {"DT_BuildingObjects": [], "DT_Items": []}
for row, p in PLAN.items():
    old = buildings.before[row]
    new = dict(old)
    if p["cls"]:
        new["Class"] = class_ref(p["cls"])
    if row in SKIP:
        print(f"ASH apply_building_meshes {row}: Modell im BP")
    else:
        new["StaticMesh"] = mesh_ref(p["mesh"])
        new["CorrectMeshTransform"] = transform_text(p["scale"], p["offset"], p["rot"], unreal)
    if p.get("name"):
        new["Name"] = text(f"Build_{row}_Name", p["name"])
        new["Description"] = text(f"Build_{row}_Desc", p["description"])
    diff = [k for k in new if new[k] != old.get(k)]
    print(f"ASH apply_building_meshes {row}: {diff or 'unverändert'}")
    for k in diff:
        print(f"ASH     {k}: {old.get(k, '')[:110]}  ->  {new[k][:110]}")
    if diff:
        changed["DT_BuildingObjects"].append(row)
        if not dry:
            buildings.upsert(row, new)
    if p.get("name") and row in items.before:
        it_old = items.before[row]
        it_new = dict(it_old)
        it_new["Name"] = text(f"Item_{row}_Name", p["name"])
        it_new["Description"] = text(f"Item_{row}_Desc", p["description"])
        idiff = [k for k in it_new if it_new[k] != it_old.get(k)]
        print(f"ASH apply_building_meshes DT_Items.{row}: {idiff or 'unverändert'}")
        if idiff:
            changed["DT_Items"].append(row)
            if not dry:
                items.upsert(row, it_new)
print(f"ASH apply_building_meshes: {len(changed['DT_BuildingObjects'])} Bauzeilen, {len(changed['DT_Items'])} Gegenstandszeilen zu ändern")
if dry:
    print("ASH apply_building_meshes --dry: nichts eingespielt")
    raise SystemExit(0)
os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
stamp = time.strftime("%Y%m%d_%H%M%S")
for t in (buildings, items):
    keys = changed[t.name]
    if keys:
        path = os.path.join(HERE, "backup", f"{t.name}_BuildingMeshes_{stamp}.csv")
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=t.header, lineterminator="\n")
            w.writeheader()
            w.writerows([t.before[k] for k in keys])
        print(f"ASH Sicherung {path}")
        t.commit()
print("ASH apply_building_meshes fertig – danach: Tools/archiv-altes-ash/export_tables.py, Tools/run_check.sh Tools/archiv-altes-ash/check_building_meshes.py")
