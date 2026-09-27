"""Zählt Actor-Deskriptoren (geladen + entladen) einer World-Partition-Karte über get_actor_descs()."""
import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
def count(path):
    if ues.get_editor_world().get_name() != path.split("/")[-1]:
        les.load_level(path)
    world = ues.get_editor_world()
    descs = unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
    by_class = {}
    for d in descs:
        k = str(d.get_editor_property("native_class")) if hasattr(d, "get_editor_property") else "?"
        by_class[k] = by_class.get(k, 0) + 1
    print("ASH-WPCOUNT", world.get_name(), "descs=", len(descs))
    for k, v in sorted(by_class.items(), key=lambda kv: -kv[1])[:6]:
        print("ASH-WPCOUNT  ", k.split(".")[-1].strip("'>"), v)
count("/Game/Ash/Maps/L_AshValley")
count("/Game/Maps/MedievalVillage_P_WP")
count("/Game/Ash/Maps/L_AshValley")
