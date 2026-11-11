"""Original-Positionen aller StaticMeshActors der Brushify-Demokarte (05.10.): Grundlage, um im Tal nur unveränderte Demo-Teile
anzufassen (gleicher Name + gleiche Lage = Original, alles andere hat S7even gesetzt oder bewegt).
Headless im Lager. Schreibt Ash/Saved/Valley/lager_demo_actors.json {Label: [x, y, z] in cm}.
Aufruf: UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript -script="G:/Game/Tools/lager_demo_actors.py" -unattended -nullrhi"""
import json
import unreal

unreal.EditorLoadingAndSavingUtils.load_map("/Game/Vendor/Brushify/Maps/Fantasy/Fantasy")
out = {}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.StaticMeshActor):
        l = a.get_actor_location()
        out[a.get_actor_label()] = [l.x, l.y, l.z]
json.dump(out, open("G:/Game/Ash/Saved/Valley/lager_demo_actors.json", "w"))
unreal.log_warning(f"ASH-DEMO {len(out)} StaticMeshActors")
