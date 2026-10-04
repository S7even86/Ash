# Paket 6 im Tal (L_AshValley): Spielmodus BP_AshGameMode (mit Wettermanager) und der Himmels-Treiber für die
# MGE-Tageszeit (BP_AshSkyDriver_MGE, immer geladen). Mehrfach ausführbar. Lädt das Tal, falls eine andere Karte offen
# ist – bricht ab, wenn dort ungespeicherte Änderungen liegen. Die PlayerStarts bleiben unberührt.
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
GAMEMODE = "/Game/Ash/Core/BP_AshGameMode"
DRIVER = "/Game/Ash/Systems/Weather/BP_AshSkyDriver_MGE"
LABEL = "Ash_SkyDriver"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-VALLEY: Play-Sitzung läuft – erst beenden")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"ASH-VALLEY: ungespeicherte Karten-Änderungen ({dirty}) – erst speichern oder verwerfen")
    les.load_level(MAP)
world = ues.get_editor_world()
ws = world.get_world_settings()
gm = unreal.load_asset(GAMEMODE).generated_class()
changed = []
if ws.get_editor_property("default_game_mode") != gm:
    ws.set_editor_property("default_game_mode", gm)
    changed.append("Spielmodus")
cls = unreal.load_asset(DRIVER).generated_class()
drivers = [a for a in eas.get_all_level_actors() if unreal.MathLibrary.class_is_child_of(a.get_class(), cls)]
if not drivers:
    tods = [a for a in eas.get_all_level_actors() if a.get_class().get_name() == "BP_TimeOfDay_C"]
    where = tods[0].get_actor_location() if tods else unreal.Vector(0.0, 0.0, 500.0)
    d = eas.spawn_actor_from_class(cls, where)
    d.set_actor_label(LABEL)
    d.set_editor_property("is_spatially_loaded", False)   # World Partition: immer geladen, egal wo die Spieler sind
    changed.append(f"{LABEL} gesetzt (MGE-Tageszeit in der Karte: {len(tods)})")
if changed:
    print("ASH-VALLEY gespeichert:", les.save_current_level(), changed)
print("ASH-VALLEY Spielmodus:", ws.get_editor_property("default_game_mode").get_name(),
      "| Himmels-Treiber:", [a.get_actor_label() for a in eas.get_all_level_actors() if unreal.MathLibrary.class_is_child_of(a.get_class(), cls)])
