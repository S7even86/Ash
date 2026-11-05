"""U3a-Fix p3: zwei aufhebbare Steine (BP_Harvestable_Environment_Stones) an Platz 2 auf L_AshWorld, in die Lücke zu Platz 3.
Wiederholbar (eigene Actors werden vorher entfernt). Speichert die Karte. L_AshWorld muss im Editor offen sein.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_steine.py" --timeout 120"""
import sys, unreal
TAG = "ASH-U3STEINE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if "--tests" in sys.argv:   # neue Testkarte (05.11. Umzug), sonst L_AshWorld
    assert world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshTests"), world.get_path_name()
elif not world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshWorld"):
    schmutzig = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    if schmutzig: raise SystemExit(f"{TAG}: offene Karte hat Ungespeichertes {[p.get_name() for p in schmutzig]}, bitte L_AshWorld von Hand öffnen")
    assert les.load_level("/Game/Ash/World/Maps/L_AshWorld")
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
alle = eas.get_all_level_actors()
for a in alle:
    if a.get_actor_label().startswith("AshT_2_Stein"): eas.destroy_actor(a)
s2 = next(a for a in alle if a.get_actor_label() == "AshT_2_Rohstoffe_Schild").get_actor_location()
cls = unreal.load_asset("/Game/Ash/Buildings/Blueprints/Harvestable/BP_Harvestable_Environment_Stones").generated_class()
def boden(x, y):   # nur Landschaft, wie u3_testkarte.py
    for h in unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, s2.z + 3000), unreal.Vector(x, y, s2.z - 6000),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True):
        t = h.to_tuple()
        if isinstance(t[9], unreal.Actor) and "Landscape" in t[9].get_class().get_name(): return t[4].z
    return s2.z - 320
for i, dy in enumerate((-300, -500)):   # Schild steht 320 über dem Boden; Gegenstände reichen bis x+315, Platz 3 beginnt bei x+585
    x, y = s2.x + 450, s2.y + dy
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, boden(x, y)))
    a.set_actor_label(f"AshT_2_Stein_{i + 1}"); a.set_folder_path("AshTests/2_Rohstoffe")
les.save_current_level()
print(TAG, "FERTIG 2 Steine an Platz 2")
