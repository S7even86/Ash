# AshLager: einzelne Download-Modelle (Sketchfab o. ä.) aus G:/AshLager/Import/<Datum>/<Name>/ nach /Game/Sketchfab/<Name>
# importieren (glb/fbx über Interchange, automatisch, gespeichert). Bilder, die der Import nicht selbst als Textur anlegt,
# kommen nach /Game/Sketchfab/<Name>/Textures. Ergebnis je Modell (Mesh-Art, Dreiecke, Maße, Materialien ohne Textur)
# nach G:/AshLager/AshLager/Saved/lager_import_<Datum>.json.
# Aufruf (Lager geschlossen): UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript
#   -script="G:/Game/Tools/lager_import_files.py 2026-10-07" -unattended -nullrhi
import json
import os
import sys
import unreal

ARGS = [a for a in sys.argv[1:] if not a.endswith(".py")]
DATE = ARGS[0] if ARGS else "2026-10-07"
ONLY = ARGS[1].split(",") if len(ARGS) > 1 else None   # nur diese Ordner
SRC = f"G:/AshLager/Import/{DATE}"
OUT = f"G:/AshLager/AshLager/Saved/lager_import_{DATE}.json"
MESH_EXT = (".glb", ".gltf", ".fbx", ".obj")
IMG_EXT = (".png", ".jpg", ".jpeg", ".tga")
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def run(files, dest):
    tasks = []
    for f in files:
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", f)
        t.set_editor_property("destination_path", dest)
        t.set_editor_property("automated", True)
        t.set_editor_property("save", True)
        t.set_editor_property("replace_existing", True)
        tasks.append(t)
    tools.import_asset_tasks(tasks)
    return [p for t in tasks for p in t.get_editor_property("imported_object_paths")]


report = {}
for name in sorted(os.listdir(SRC)):
    folder = os.path.join(SRC, name)
    if not os.path.isdir(folder) or (ONLY and name not in ONLY):
        continue
    dest = f"/Game/Sketchfab/{name}"
    files = sorted(os.listdir(folder))
    meshes = [os.path.join(folder, f) for f in files if f.lower().endswith(MESH_EXT)]
    imported = run(meshes, dest)
    have_tex = any(unreal.load_asset(p).get_class().get_name() == "Texture2D" for p in eal.list_assets(dest, True, False))
    if not have_tex:   # Bilder lagen nur daneben: als Texturen nachholen (Material-Verknüpfung dann von Hand)
        imgs = [os.path.join(folder, f) for f in files if f.lower().endswith(IMG_EXT)]
        imported += run(imgs, dest + "/Textures")
    info = {"assets": 0, "meshes": [], "materials_without_texture": []}
    for p in eal.list_assets(dest, True, False):
        a = unreal.load_asset(p)
        info["assets"] += 1
        cls = a.get_class().get_name()
        if cls in ("StaticMesh", "SkeletalMesh"):
            m = {"path": p.split(".")[0], "type": cls}
            if cls == "StaticMesh":
                b = a.get_bounding_box()
                m["size_cm"] = [round(getattr(b.max, c) - getattr(b.min, c), 1) for c in "xyz"]
                m["tris"] = sum(a.get_num_triangles(0) for _ in [0]) if hasattr(a, "get_num_triangles") else None
                m["nanite"] = a.get_editor_property("nanite_settings").enabled
            else:
                b = a.get_bounds()
                m["size_cm"] = [round(2 * getattr(b.box_extent, c), 1) for c in "xyz"]
                m["skeleton"] = a.get_editor_property("skeleton").get_name() if a.get_editor_property("skeleton") else None
            info["meshes"].append(m)
        elif cls in ("MaterialInstanceConstant", "Material"):
            try:
                tex = [v for v in (a.get_editor_property("texture_parameter_values") if cls == "MaterialInstanceConstant" else []) if v.parameter_value]
            except Exception:
                tex = []
            if cls == "MaterialInstanceConstant" and not tex:
                info["materials_without_texture"].append(p.split(".")[0])
    report[name] = info
    unreal.log_warning(f"ASH-LAGERIMPORT {name}: {info['assets']} Assets, Meshes {[(m['type'], m.get('size_cm')) for m in info['meshes']]}")
OUT = OUT.replace('.json', '_' + '_'.join(ONLY) + '.json') if ONLY else OUT
json.dump(report, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
unreal.log_warning(f"ASH-LAGERIMPORT fertig: {len(report)} Modelle -> {OUT}")
