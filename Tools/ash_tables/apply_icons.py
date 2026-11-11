# Asset-Leiter Stufe 1, Symbole: trägt für jede getauschte Zeile (ash_meshes.csv, building_meshes_plan.py) das gerenderte Symbol
# /Game/Ash/UI/Icons/T_AshIcon_<Zeile> in DT_Items.Icon und bei Bauobjekten in DT_BuildingObjects.Icon ein (nur, wenn das
# Symbol existiert). Vorher Tools/archiv-altes-ash/render_icons.py. Table aus apply_slice.py: unberührte Zeilen müssen gleich bleiben.
# Aufruf im laufenden Editor (kein Play): ue_remote.py "G:/Game/Tools/ash_tables/apply_icons.py [--dry]"
import os
import re
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
exec(open("G:/Game/Tools/archiv-altes-ash/building_meshes_plan.py", encoding="utf-8").read())
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH apply_icons: Play läuft")
dry = "--dry" in sys.argv
ICONS = "/Game/Ash/UI/Icons/"
rows_a = [r["row"] for r in read_source("ash_meshes.csv")]
rows_b = list(PLAN.keys())
# --nur Zeile1,Zeile2: nur diese Gegenstände und ihre Rezepte (28.10. Tränke: fremde Abweichungen wie der Schlafsack bleiben unberührt)
_nur = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--nur=")), None)
if _nur:
    rows_a, rows_b = [r for r in rows_a if r in _nur.split(",")], [r for r in rows_b if r in _nur.split(",")]
items, buildings, bps = Table("DT_Items"), Table("DT_BuildingObjects"), Table("DT_Blueprints")
changed = {"DT_Items": [], "DT_BuildingObjects": [], "DT_Blueprints": []}
missing = []
for row in rows_a + rows_b:
    path = ICONS + "T_AshIcon_" + row
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        missing.append(row); continue
    ref = "/Script/Engine.Texture2D'" + path + ".T_AshIcon_" + row + "'"
    for t, keys in ((items, changed["DT_Items"]), (buildings, changed["DT_BuildingObjects"])):
        if t is buildings and row not in rows_b:
            continue
        if row in t.before and t.before[row]["Icon"] != ref:
            keys.append(row)
            if not dry:
                new = dict(t.rows[row]); new["Icon"] = ref
                t.upsert(row, new)
# Durchsicht 07.10. (Befund 4): Rezepte (DT_Blueprints) zeigen eigene Icon/Name – erstes Ergebnis getauscht -> Symbol übernehmen,
# Flaggen-Rezept umbenennen (Name/Beschreibung wie der Gegenstand)
for name, r in bps.before.items():
    res = re.findall(r'RowName="([^"]+)"', r["ResultItems"])
    if not res or res[0] not in rows_a + rows_b or res[0] in missing:
        continue
    new = dict(bps.rows[name])
    new["Icon"] = "/Script/Engine.Texture2D'" + ICONS + "T_AshIcon_" + res[0] + ".T_AshIcon_" + res[0] + "'"
    if res[0] in PLAN and PLAN[res[0]].get("name"):
        new["Name"] = text(f"Recipe_{name}_Name", PLAN[res[0]]["name"])
        new["Description"] = text(f"Recipe_{name}_Desc", PLAN[res[0]]["description"])
    if any(new[k] != r.get(k) for k in ("Icon", "Name", "Description")):
        changed["DT_Blueprints"].append(name)
        if not dry:
            bps.upsert(name, new)
print(f"ASH apply_icons: {len(changed['DT_Items'])} Gegenstände, {len(changed['DT_BuildingObjects'])} Bauobjekte, {len(changed['DT_Blueprints'])} Rezepte zu ändern; ohne Symbol: {missing}")
if dry:
    print(f"ASH apply_icons --dry: {changed}")   # 28.10.: Namen zeigen, damit fremde Zeilen auffallen
    print("ASH apply_icons --dry: nichts eingespielt")
    raise SystemExit(0)
os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
stamp = time.strftime("%Y%m%d_%H%M%S")
for t in (items, buildings, bps):
    keys = changed[t.name]
    if keys:
        path = os.path.join(HERE, "backup", f"{t.name}_Icons_{stamp}.csv")
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=t.header, lineterminator="\n")
            w.writeheader()
            w.writerows([t.before[k] for k in keys])
        print(f"ASH Sicherung {path}")
        t.commit()
print("ASH apply_icons fertig – danach Tools/archiv-altes-ash/export_tables.py und Tools/archiv-altes-ash/check_icons.py")
