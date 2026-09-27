"""Richtet L_AshValley ein: ESRPG-GameMode als Override, zwei PlayerStarts am vorhandenen Startpunkt, speichern."""
import unreal
MAP = "/Game/Ash/Maps/L_AshValley"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if ues.get_editor_world().get_name() != "L_AshValley":
    les.load_level(MAP)
world = ues.get_editor_world()
actors = eas.get_all_level_actors()
starts = [a for a in actors if isinstance(a, unreal.PlayerStart)]
print("ASH-VALLEY vorhandene PlayerStarts:", [(a.get_actor_label(), a.get_actor_location()) for a in starts])
ws = [a for a in actors if isinstance(a, unreal.WorldSettings)]
gm = unreal.load_class(None, "/Game/EasySurvivalRPG/Blueprints/Game/GameModes/BP_GameMode_Game.BP_GameMode_Game_C")
if ws:
    ws[0].set_editor_property("default_game_mode", gm)
    print("ASH-VALLEY gamemode override:", ws[0].get_editor_property("default_game_mode"))
else:
    print("ASH-VALLEY WorldSettings nicht in Actor-Liste; GameMode-Override nicht gesetzt")
base = starts[0].get_actor_location() if starts else unreal.Vector(0.0, 0.0, 200.0)
existing = {a.get_actor_label() for a in starts}
for i, dy in enumerate((0.0, 400.0)):
    label = f"PlayerStart_Ash_{i+1}"
    if label in existing:
        continue
    loc = unreal.Vector(base.x, base.y + dy, base.z + 20.0)
    ps = eas.spawn_actor_from_class(unreal.PlayerStart, loc)
    ps.set_actor_label(label)
    print("ASH-VALLEY spawned", label, loc)
print("ASH-VALLEY saved:", les.save_current_level())
