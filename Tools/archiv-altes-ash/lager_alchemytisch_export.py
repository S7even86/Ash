# Alchemiestation (02.11., S7even „Zeig ihn mir“): den gedeckten Demo-Tisch ohne Editor-Fenster anschaubar machen. Exportiert jedes
# Modell-Bauteil des Tischs (Tools/lager_alchemytisch.py, Tisch 1, ohne Schädel) einmal als FBX nach Tools/blender/out/alchemy_parts/
# und schreibt die Instanzen (Modell, Lage, Materialnamen) nach Ash/Saved/lager_alchemytisch_parts.json. Danach rendert
# Tools/blender/render_alchemytable.py die Vorschau. Ändert nichts im Lager.
# Aufruf: UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript
#         -script="G:/Game/Tools/lager_alchemytisch_export.py" -unattended -nullrhi
import json
import os

import unreal

TAG = "ASH-ALCHEMIE"
KARTE = "/Game/Vendor/MedievalAlchemist/Levels/Old_Alchemist_Composition_001"
TISCH = "BP_ALchemist_Table_001_C"
OUT = "G:/Game/Tools/blender/out/alchemy_parts"
os.makedirs(OUT, exist_ok=True)

unreal.EditorLoadingAndSavingUtils.load_map(KARTE)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
alle = [a for a in eas.get_all_level_actors() if a.get_class().get_name() != "WorldSettings"]
t = next(a for a in alle if a.get_class().get_name() == TISCH)
o, e = t.get_actor_bounds(False)
lo, hi = o - e, o + e
fuss = unreal.Vector(t.get_actor_location().x, t.get_actor_location().y, lo.z)
teile = [t]
for a in alle:
    if a is t or not a.get_components_by_class(unreal.StaticMeshComponent) or "skull" in a.get_actor_label().lower():
        continue
    ao, ae = a.get_actor_bounds(False)
    alo, ahi = ao - ae, ao + ae
    m = (alo + ahi) * 0.5
    if lo.x - 10 <= m.x <= hi.x + 10 and lo.y - 10 <= m.y <= hi.y + 10 and lo.z + 20 <= alo.z <= hi.z + 160:
        teile.append(a)

instanzen, exportiert = [], set()
for q in teile:
    for c in q.get_components_by_class(unreal.StaticMeshComponent):
        sm = c.static_mesh
        if sm is None or not c.is_visible() or c.hidden_in_game:
            continue
        name = sm.get_name()
        if name not in exportiert:
            task = unreal.AssetExportTask()
            task.set_editor_property("object", sm)
            task.set_editor_property("filename", f"{OUT}/{name}.fbx")
            task.set_editor_property("automated", True)
            task.set_editor_property("replace_identical", True)
            task.set_editor_property("prompt", False)
            opt = unreal.FbxExportOption()
            opt.set_editor_property("collision", False)
            opt.set_editor_property("level_of_detail", False)
            task.set_editor_property("options", opt)
            if not unreal.Exporter.run_asset_export_task(task):
                unreal.log_warning(f"{TAG} Export fehlgeschlagen: {name}")
            exportiert.add(name)
        tr = c.get_world_transform()
        loc, rot, sc = tr.translation - fuss, tr.rotation.rotator(), tr.scale3d
        instanzen.append({"mesh": name, "actor": q.get_actor_label(), "loc": [loc.x, loc.y, loc.z], "rot": [rot.roll, rot.pitch, rot.yaw],
                          "scale": [sc.x, sc.y, sc.z], "mats": [m.get_name() if m else "" for m in c.get_materials()]})
json.dump(instanzen, open("G:/Game/Ash/Saved/lager_alchemytisch_parts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
unreal.log_warning(f"{TAG} {len(instanzen)} Instanzen, {len(exportiert)} Modelle exportiert nach {OUT}")
