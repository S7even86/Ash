# Schaltet "Generate Overlap Events" für alle Landschaftsteile von L_AshValley ein.
# Grund: ESRPG-Bauen (BP_Building_BaseObject.CheckSupport) erkennt den Boden unter einem Fundament nur über
# Überlappungen mit der Landschaft; die Quixel-Landschaft hat das aus, die ESRPG-Demokarten an.
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ELS = unreal.EditorLoadingAndSavingUtils
if ues.get_game_world():
    raise RuntimeError("Ash: erst das Spiel (PIE) beenden")
# Archiv-Tal (05.10.): Weltname ist L_AshValley_Alt, nicht L_AshValley; nie selbst laden (load_level verwirft
# ungespeicherte Änderungen der offenen Karte ohne Nachfrage)
if not ues.get_editor_world().get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshValley_Alt."):
    raise RuntimeError(f"falsche Karte offen: {ues.get_editor_world().get_path_name()} – erst /Game/Ash/Dev/Maps/L_AshValley_Alt öffnen")
world = ues.get_editor_world()

wpl = unreal.WorldPartitionBlueprintLibrary
guids = [d.get_editor_property("guid") for d in wpl.get_actor_descs() if "Landscape" in str(d.get_editor_property("native_class"))]
print("ASH-LANDFIX landscape descs:", len(guids))
wpl.load_actors(guids)

changed = 0
proxies = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.LandscapeProxy)
for p in proxies:
    if not p.get_editor_property("generate_overlap_events"):
        p.set_editor_property("generate_overlap_events", True)
        changed += 1
    # ESRPG BP_BuildingSystemLibrary.ActorIsLandscape erkennt nur die Klasse "Landscape" oder das Tag "IsLandscape";
    # World-Partition-Landschaften bestehen aus LandscapeStreamingProxy-Actors → Tag setzen (Bauen: CheckSupport).
    tags = list(p.get_editor_property("tags"))
    if "IsLandscape" not in [str(t) for t in tags]:
        p.set_editor_property("tags", tags + [unreal.Name("IsLandscape")])
        changed += 1
print("ASH-LANDFIX proxies:", len(proxies), "changes:", changed,
      "overlap all on:", all(p.get_editor_property("generate_overlap_events") for p in proxies),
      "tag all set:", all("IsLandscape" in [str(t) for t in p.get_editor_property("tags")] for p in proxies))

dirty = [p for p in list(ELS.get_dirty_content_packages()) + list(ELS.get_dirty_map_packages())
         if p.get_name().startswith(("/Game/Ash/Dev/Maps/L_AshValley_Alt", "/Game/__ExternalActors__/Ash/Dev/Maps/L_AshValley_Alt"))]
print("ASH-LANDFIX saving", len(dirty), ELS.save_packages(dirty, True) if dirty else "-")
