# Asset-Leiter Stufe 1, Block A (docs/analysis/2026-10-06-asset-leiter-stufe1.md §16): tauscht die Modelle von Gegenständen.
# Quelle: Tools/ash_tables/ash_meshes.csv (row, drop, usable, src_usable, rot, offset, scale, stance, note)
#   drop   = Modell am Boden -> DT_Items.StaticMeshes Eintrag "Drop"
#   usable = Modell in der Hand -> DT_Items.StaticMeshes Eintrag "Usable" UND eine eigene Zeile Ash_U_<row> in DT_UsableItems
#            (Kopie der ESRPG-Zeile src_usable: Klasse, Haltung, Socket; neues StaticMesh, kein SkeletalMesh, RelativeTransform
#            aus rot (Roll Pitch Yaw in Grad), offset (cm) und scale), dazu in DT_Items.Handles der Eintrag "Usable" -> Ash_U_<row>.
#            ESRPG-Zeilen in DT_UsableItems bleiben unverändert (Rückweg = Handle entfernen).
#   cls    = (optional) Ash-Kindklasse für die Hand (z. B. BP_AshBow): sie trägt das Modell als eigenes Bauteil (rot/offset/scale
#            seit 10.10. Tools/setup_item_bps.py), die Hand-Zeile behält SkeletalMesh der Vorlage, StaticMesh leer, Transform neutral.
#   leeres usable = nur Drop.
# Aufruf im laufenden Editor (kein Play): ue_remote.py "G:/Game/Tools/ash_tables/apply_meshes.py [--dry] [--check]"
#   --nur-drop: nur den Eintrag "Drop" setzen (Hand-Modell steht im Gegenstands-BP)
#   --dry: zeigt je Zeile, was sich ändern würde, spielt nichts ein.
#   --check: prüft nur, dass die Live-Tabellen dem CSV entsprechen (Modelle existieren, Drop/Usable/Handle gesetzt, Ash_U_-Zeilen da)
#            und meldet ASH-MESHCHECK PASSED/FAILED.
# Vorher Sicherung backup/DT_Items_Meshes_<Zeit>.csv und backup/DT_UsableItems_Meshes_<Zeit>.csv (alte Zeilen). Table.commit
# prüft, dass alle unberührten Zeilen gleich bleiben (sonst neu laden, nichts speichern).
import os
import re
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH apply_meshes: Play läuft")
dry, check = "--dry" in sys.argv, "--check" in sys.argv
nur_drop = "--nur-drop" in sys.argv   # nur das Bodenmodell (16.10. Stiel-Modelle): Usable, Handles und Hand-Zeilen bleiben, wie sie live sind
if "--noguard" in sys.argv:   # RED-Probe: Schutz in item_row aus, die Slice-Prüfung muss dann rot werden
    MESH_ROWS = set()
USABLE_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_UsableItems.DT_UsableItems'"


def mesh_ref(path):
    return "/Script/Engine.StaticMesh'" + path + "." + path.split("/")[-1] + "'"


def class_ref(path):
    return "/Script/Engine.BlueprintGeneratedClass'" + path + "." + path.split("/")[-1] + "_C'"


def _append(value, entries):
    """wie append_to_list, aber auch für die leere Liste "()" (Handles ohne Eintrag)"""
    return "(" + ",".join(entries) + ")" if value in ("", "()") else append_to_list(value, entries)


def set_mesh(cell, key, path):
    """Eintrag <key> der StaticMeshes-Liste setzen; andere Einträge bleiben"""
    entry = f'("{key}", "{mesh_ref(path)}")'
    pat = re.compile(r'\("' + key + r'", (?:"[^"]*"|None)\)')   # None = Verweis auf ein gelöschtes Modell (11.10.)
    return pat.sub(lambda m: entry, cell, count=1) if pat.search(cell) else _append(cell, [entry])


def set_handle(cell, key, table_ref, row):
    entry = f'("{key}", (DataTable="{table_ref}",RowName="{row}"))'
    pat = re.compile(r'\("' + key + r'", \(DataTable="[^"]*",RowName="[^"]*"\)\)')
    return pat.sub(lambda m: entry, cell, count=1) if pat.search(cell) else _append(cell, [entry])


def transform(rot, offset, scale):
    r, p, y = (float(v) for v in rot.split())
    x, yy, z = (float(v) for v in offset.split())
    s = float(scale or 1)
    q = unreal.Rotator(roll=r, pitch=p, yaw=y).quaternion()
    return (f"(Rotation=(X={q.x:.6f},Y={q.y:.6f},Z={q.z:.6f},W={q.w:.6f}),Translation=(X={x:.6f},Y={yy:.6f},Z={z:.6f}),"
            f"Scale3D=(X={s:.6f},Y={s:.6f},Z={s:.6f}))")


plan = read_source("ash_meshes.csv")
# --nur Zeile1,Zeile2: nur diese Zeilen (21.10. Schwert: fremde Abweichungen anderer Zeilen bleiben unberührt)
_nur = next((a.split("=", 1)[1] if "=" in a else sys.argv[sys.argv.index(a) + 1] for a in sys.argv if a.startswith("--nur") and a != "--nur-drop"), None)
if _nur:
    plan = [r for r in plan if r["row"] in _nur.split(",")]
# Gegenstands-BPs (10.10.): für Gegenstände in Tools/item_bps_plan.py sind usable/rot/offset/scale nur Startwerte von damals –
# Modell und Griff stehen im BP, die Ash_U_-Zeile (Klasse = BP, Modell leer, Versatz neutral) setzt setup_item_bps.py
_ns = {}
exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read(), _ns)
BP_ROWS = {row for p in _ns["HAND"].values() for row in p["rows"]}
items, usables = Table("DT_Items"), Table("DT_UsableItems")
errors = []
for m in plan:
    for p in (m["drop"], m["usable"]):
        if p and not unreal.EditorAssetLibrary.does_asset_exist(p):
            errors.append(f"{m['row']}: Modell fehlt {p}")
    if m["row"] not in items.before:
        errors.append(f"{m['row']}: Zeile fehlt in DT_Items")
    if m["usable"] and m["src_usable"] not in usables.before:
        errors.append(f"{m['row']}: Vorlage {m['src_usable']} fehlt in DT_UsableItems")
if errors:
    raise RuntimeError("ASH apply_meshes: " + "; ".join(errors))

if check:
    for m in plan:
        it = items.before[m["row"]]
        if f'("Drop", "{mesh_ref(m["drop"])}")' not in it["StaticMeshes"]:
            errors.append(f"{m['row']}: Drop zeigt nicht {m['drop'].split('/')[-1]}")
        if m["usable"]:
            u = usables.before.get("Ash_U_" + m["row"])
            if f'("Usable", "{mesh_ref(m["usable"])}")' not in it["StaticMeshes"]:
                errors.append(f"{m['row']}: Usable zeigt nicht {m['usable'].split('/')[-1]}")
            if f'RowName="Ash_U_{m["row"]}"' not in it["Handles"]:
                errors.append(f"{m['row']}: Handle Usable zeigt nicht auf Ash_U_{m['row']}")
            if "Ash_U_" + m["row"] in BP_ROWS:
                pass   # Hand-Zeile gehört dem BP (check_item_bps.py prüft sie)
            elif m.get("cls"):
                if not u or class_ref(m["cls"]) != u["UsableItemClass"] or u["StaticMesh"] != "None" or u["SkeletalMesh"] == "None":
                    errors.append(f"{m['row']}: Zeile Ash_U_{m['row']} fehlt oder zeigt nicht Klasse {m['cls'].split('/')[-1]} mit Skelett der Vorlage")
            elif not u or mesh_ref(m["usable"]) not in u["StaticMesh"] or u["RelativeTransform"] != transform(m["rot"], m["offset"], m["scale"]):
                errors.append(f"{m['row']}: Zeile Ash_U_{m['row']} fehlt oder hat anderes Modell/Transform")
            if u and m.get("stance") and u["EquipmentStance"] != m["stance"]:
                errors.append(f"{m['row']}: Haltung {u['EquipmentStance']} statt {m['stance']}")
        if "/EasySurvivalRPG/" in it["StaticMeshes"]:
            errors.append(f"{m['row']}: noch ein ESRPG-Modell in StaticMeshes")
    # Durchsicht 07.10. (Befund 5): ash_items_slice.csv darf getauschte Zeilen nicht zurücksetzen (item_row-Schutz in apply_slice.py)
    for i in read_source("ash_items_slice.csv"):
        if i["row"] in items.before and any(m["row"] == i["row"] for m in plan):
            rebuilt = item_row(items.before, i)
            for k in ("StaticMeshes", "Handles", "Icon"):
                if rebuilt[k] != items.before[i["row"]][k]:
                    errors.append(f"{i['row']}: apply_slice/apply_items würde {k} zurücksetzen ({rebuilt[k][-60:]})")
    for e in errors:
        print("ASH-MESHCHECK FEHLER " + e)
    print(f"ASH-MESHCHECK {'FAILED' if errors else 'PASSED'} ({len(errors)} Fehler, {len(plan)} Zeilen)")
    raise SystemExit(0)

changed_items, changed_usables = [], []
for m in plan:
    old = items.before[m["row"]]
    row = dict(items.rows[m["row"]])
    row["StaticMeshes"] = set_mesh(row["StaticMeshes"], "Drop", m["drop"])
    if m["usable"] and not nur_drop:
        row["StaticMeshes"] = set_mesh(row["StaticMeshes"], "Usable", m["usable"])
        uname = "Ash_U_" + m["row"]
        row["Handles"] = set_handle(row["Handles"], "Usable", USABLE_REF, uname)
        u = dict(usables.before[m["src_usable"]])
        u.update({"StaticMesh": mesh_ref(m["usable"]), "SkeletalMesh": "None",
                  "RelativeTransform": transform(m["rot"], m["offset"], m["scale"])})
        if m.get("cls"):   # Kindklasse trägt das Modell selbst; ESRPG legt RelativeTransform auch auf das Skelett (Sonde 07.10.)
            u.update({"UsableItemClass": class_ref(m["cls"]), "StaticMesh": "None",
                      "SkeletalMesh": usables.before[m["src_usable"]]["SkeletalMesh"], "RelativeTransform": transform("0 0 0", "0 0 0", 1)})
        if m.get("stance"):   # Haltung (ESRPG EquipmentStance: Tool, Stone, Torch …), sonst wie die Vorlage
            u["EquipmentStance"] = m["stance"]
        if uname in BP_ROWS and uname in usables.before:
            print(f"ASH apply_meshes {m['row']}: Hand-Modell im BP – Ash_U_-Zeile bleibt")
        elif usables.before.get(uname) != {**u, "---": uname}:
            changed_usables.append(uname)
            if not dry:
                usables.upsert(uname, u)
    diff = [k for k in ("StaticMeshes", "Handles") if old[k] != row[k]]
    print(f"ASH apply_meshes {m['row']}: {diff or 'unverändert'}  {m.get('note', '')}")
    for k in diff:
        print(f"ASH     {k}: {old[k][:150]}  ->  {row[k][:150]}")
    if diff:
        changed_items.append(m["row"])
        if not dry:
            items.upsert(m["row"], row)
print(f"ASH apply_meshes: {len(changed_items)} Gegenstände, {len(changed_usables)} Hand-Zeilen zu ändern")
if dry:
    print("ASH apply_meshes --dry: nichts eingespielt")
    raise SystemExit(0)
os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
stamp = time.strftime("%Y%m%d_%H%M%S")
for t, keys in ((items, changed_items), (usables, [k for k in changed_usables if k in usables.before])):
    rows = [t.before[k] for k in keys]
    if rows:
        path = os.path.join(HERE, "backup", f"{t.name}_Meshes_{stamp}.csv")
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=t.header, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print(f"ASH Sicherung {path}")
if changed_usables:
    usables.commit()
if changed_items:
    items.commit()
print("ASH apply_meshes fertig – danach: Tools/archiv-altes-ash/export_tables.py, Handtest Griff/Drehung, Prüfung --check")
