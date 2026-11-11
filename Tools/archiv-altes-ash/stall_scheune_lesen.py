# Tier-Kapitel 31.10.: Liest aus der Windmills-Demokarte im Lager, wie die Scheunen-Bauteile zusammengesetzt sind (nur lesen, nichts speichern). Ausgabe: AshLager/Saved/scheune_teile.json
import json
import math
import unreal
unreal.EditorLoadingAndSavingUtils.load_map("/Game/Vendor/Windmills/Maps/Windmills_Demo")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
aus = []
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for k in a.get_components_by_class(unreal.StaticMeshComponent):
        m = k.get_editor_property("static_mesh")
        t = k.get_world_transform()
        if m and "/Windmills/" in m.get_path_name() and math.hypot(t.translation.x + 2863, t.translation.y + 955) < 1500:
            aus.append({"akteur": a.get_actor_label(), "klasse": a.get_class().get_name(), "netz": m.get_path_name().split(".")[0], "ort": [t.translation.x, t.translation.y, t.translation.z], "dreh": [t.rotation.rotator().roll, t.rotation.rotator().pitch, t.rotation.rotator().yaw], "gr": [t.scale3d.x, t.scale3d.y, t.scale3d.z]})
json.dump(aus, open("G:/AshLager/AshLager/Saved/scheune_teile.json", "w", encoding="utf-8"), indent=0)
print("ASH-SCH", len(aus))
