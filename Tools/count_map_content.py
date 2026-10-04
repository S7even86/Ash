"""Zählt eine Karte headless: Actors je Klasse, Foliage-Instanzen, World Partition ja/nein (04.10., Brushify-Tal-Umwandlung).
Aufruf: UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script="G:/Game/Tools/count_map_content.py <Karte> <json-Ausgabe>" -unattended -nullrhi"""
import collections
import json
import sys
import unreal

path, out = sys.argv[1], sys.argv[2]
unreal.EditorLoadingAndSavingUtils.load_map(path)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
wpl = unreal.WorldPartitionBlueprintLibrary
descs = wpl.get_actor_descs()
if descs:
    wpl.load_actors([d.get_editor_property("guid") for d in descs])
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
c = collections.Counter(a.get_class().get_name() for a in acts)
fol = sum(comp.get_instance_count() for ifa in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor)
          for comp in ifa.get_components_by_class(unreal.InstancedStaticMeshComponent))
res = {"karte": path, "wp": bool(descs), "actors": dict(c), "foliage": fol}
json.dump(res, open(out, "w"), indent=1)
unreal.log_warning(f"ASH-COUNT {path}: WP {bool(descs)}, Actors {sum(c.values())}, Foliage {fol}")
