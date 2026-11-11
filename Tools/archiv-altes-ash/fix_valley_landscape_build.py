"""Bauen im Brushify-Tal möglich machen (06.10., S7even: "ja setz den bau-fix"; Befund check_valley_esrpg_setup.py A).
ESRPG erkennt Bauuntergrund nur an Actors mit Tag `IsLandscape` (BP_BuildingSystemLibrary.ActorIsLandscape) und mit
eingeschalteten Überlappungs-Ereignissen (Stützprüfung CheckSupport der Bauteile). World Partition: Landschaft = `Landscape` +
4 `LandscapeStreamingProxy` -> alle laden, an jedem setzen. Speichert nur die Pakete, die dieser Lauf geändert hat.
Vorbild fürs Archiv-Tal: Tools/fix_landscape_overlap.py.
Aufruf: ue_remote.py "G:/Game/Tools/fix_valley_landscape_build.py" --project Ash   (L_AshValley offen, kein Play;
danach check_valley_esrpg_setup.py und Tools/check_valley_build.py im Testspiel)"""
import sys
import unreal

TAG = "ASH-BAUFIX"
# 07.10. (S7even: „Bauteile kann ich nicht setzen“ auf der Testkarte): Karte wählbar, z. B. --map /Game/Ash/Dev/Maps/L_AshTests
MAP = sys.argv[sys.argv.index("--map") + 1] if "--map" in sys.argv else "/Game/Ash/World/Maps/L_AshValley"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
world = ues.get_editor_world()
if not world.get_path_name().startswith(MAP + "."):
    raise RuntimeError(f"{TAG}: falsche Karte {world.get_path_name()}")
ELS = unreal.EditorLoadingAndSavingUtils
before = set(p.get_name() for p in ELS.get_dirty_map_packages())
wpl = unreal.WorldPartitionBlueprintLibrary
descs = wpl.get_actor_descs() or []   # Karten ohne World Partition (L_AshTests) liefern None
wpl.load_actors([d.get_editor_property("guid") for d in descs if "Landscape" in str(d.get_editor_property("native_class"))])
proxies = list(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.LandscapeProxy))
changed = []
for p in proxies:
    tags = list(p.get_editor_property("tags"))
    need_tag = "IsLandscape" not in [str(t) for t in tags]
    need_ov = not p.get_editor_property("generate_overlap_events")
    if need_tag or need_ov:
        p.modify()
        if need_ov:
            p.set_editor_property("generate_overlap_events", True)
        if need_tag:
            p.set_editor_property("tags", tags + [unreal.Name("IsLandscape")])
        changed.append(p.get_actor_label())
ok = all(p.get_editor_property("generate_overlap_events") and "IsLandscape" in [str(t) for t in p.get_editor_property("tags")]
         for p in proxies)
mine = [p for p in ELS.get_dirty_map_packages() if p.get_name() not in before]
saved = ELS.save_packages(mine, True) if mine else True
print(f"{TAG} Landschafts-Teile {len(proxies)}, geändert {changed}, alle ok {ok}; gespeichert {saved}: {len(mine)} eigene Pakete, "
      f"offen gelassen {len(before)}")
