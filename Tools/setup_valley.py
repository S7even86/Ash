"""Richtet L_AshValley ein (Plan v2, Task 1 Schritt 7): Ash-GameMode (BP_AshGameMode) als Override in den World Settings,
zwei PlayerStarts am Dorfplatz. START = None lässt die PlayerStarts unverändert."""
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
GAMEMODE = "/Game/Ash/Core/BP_AshGameMode.BP_AshGameMode_C"  # Kind von ESRPG BP_GameMode_Game mit BP_AshGameState (Paket 6)
START = (300.0, 2250.0)  # (x, y) südlich vom Brunnen (SM_MainWell_0 bei ~460/2850); Spieler 2 steht 400 cm daneben (+X)

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
# Archiv-Tal (05.10.): Weltname ist L_AshValley_Alt, nicht L_AshValley; nie selbst laden (load_level verwirft
# ungespeicherte Änderungen der offenen Karte ohne Nachfrage)
if not ues.get_editor_world().get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshValley_Alt."):
    raise RuntimeError(f"falsche Karte offen: {ues.get_editor_world().get_path_name()} – erst /Game/Ash/Dev/Maps/L_AshValley_Alt öffnen")
world = ues.get_editor_world()

ws = world.get_world_settings()
print("ASH-VALLEY gamemode before:", ws.get_editor_property("default_game_mode"))
ws.set_editor_property("default_game_mode", unreal.load_class(None, GAMEMODE))
print("ASH-VALLEY gamemode=", ws.get_editor_property("default_game_mode"))

if START is not None:
    # World Partition: auch ungeladene PlayerStarts laden, damit keiner übrig bleibt
    wpl = unreal.WorldPartitionBlueprintLibrary
    guids = [d.get_editor_property("guid") for d in wpl.get_actor_descs()
             if "PlayerStart" in str(d.get_editor_property("native_class"))]
    print("ASH-VALLEY PlayerStart descs:", len(guids), "load:", wpl.load_actors(guids) if guids else "-")
    for a in eas.get_all_level_actors():
        if isinstance(a, unreal.PlayerStart):  # auch den PlayerStart der Quixel-Demo (weit außerhalb)
            print("ASH-VALLEY remove", a.get_actor_label(), a.get_actor_location())
            eas.destroy_actor(a)
    for i, dx in enumerate((0.0, 400.0)):
        x, y = START[0] + dx, START[1]
        hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 3000.0), unreal.Vector(x, y, -3000.0),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                     unreal.DrawDebugTrace.NONE, True)
        ground = hit.to_tuple()[4].z if hit else 0.0  # HitResult: [4] = Location
        ps = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(x, y, ground + 100.0))
        ps.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0), False)  # Blick nach +Y zum Brunnen
        print("ASH-VALLEY trace", i + 1, hit.to_tuple()[:6] if hit else None)
        ps.set_actor_label(f"PlayerStart_Ash_{i + 1}")
        print("ASH-VALLEY spawned", ps.get_actor_label(), ps.get_actor_location())

print("ASH-VALLEY saved:", les.save_current_level(), "startup=", MAP)
