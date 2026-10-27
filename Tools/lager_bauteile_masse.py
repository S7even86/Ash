# Kapitel Bauen (Plan 2026-10-27-bauteile-house-forge, Aufgabe 1 Schritt 1; am 28.10. in der Planung gelaufen):
# Maße aller House-Forge-Bauteile und Lage jedes Teils in den 13 Fertighäusern. Nur lesen: Wegwerf-Karte im Speicher, nichts gespeichert.
# Aufruf (Lager zu): UnrealEditor-Cmd.exe AshLager.uproject -run=pythonscript -script="G:/Game/Tools/lager_bauteile_masse.py" -unattended -nullrhi
import json
import unreal

V = "/Game/Vendor/HouseForge_01/"
eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
aus = {"meshes": {}, "haeuser": {}}

for ordner in ("Primitive", "Wood", "Stone"):
    for pfad in eal.list_assets(V + "Meshes/" + ordner, False, False):
        m = unreal.load_asset(pfad)
        if isinstance(m, unreal.StaticMesh):
            b = m.get_bounding_box()
            aus["meshes"][m.get_name()] = {"ordner": ordner, "min": [round(b.min.x, 1), round(b.min.y, 1), round(b.min.z, 1)],
                                           "max": [round(b.max.x, 1), round(b.max.y, 1), round(b.max.z, 1)]}

# In die Welt setzen, die der Commandlet ohnehin offen hat, und nie speichern (new_level legt sofort eine .umap an, 28.10.)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world:
    raise RuntimeError("ASH-MASSE keine Editor-Welt")


def t2l(t):
    l, r, s = t.translation, t.rotation.rotator(), t.scale3d
    return [[round(l.x, 1), round(l.y, 1), round(l.z, 1)], [round(r.roll, 1), round(r.pitch, 1), round(r.yaw, 1)], [round(s.x, 3), round(s.y, 3), round(s.z, 3)]]


for pfad in eal.list_assets(V + "Prefabs", False, False):
    bp = unreal.load_asset(pfad)
    if not isinstance(bp, unreal.Blueprint):
        continue
    a = eas.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 0), unreal.Rotator(roll=0, pitch=0, yaw=0))
    teile = []
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if not c.static_mesh:
            continue
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                teile.append([c.static_mesh.get_name()] + t2l(c.get_instance_transform(i, True)))
        else:
            teile.append([c.static_mesh.get_name()] + t2l(c.get_world_transform()))
    aus["haeuser"][bp.get_name()] = teile

json.dump(aus, open("G:/AshLager/AshLager/Saved/bauteile_masse.json", "w", encoding="utf-8"), indent=1)
unreal.log_warning(f"ASH-MASSE {len(aus['meshes'])} Modelle, {len(aus['haeuser'])} Häuser, {sum(len(v) for v in aus['haeuser'].values())} Teile")
