# ed33 Teil 2: Kiste AshT_4_Kleidung_Kiste + Schild im Hof 4_Kleidung von L_AshTests (wiederholbar). Speichert die Karte nur, wenn sonst nichts Fremdes offen ist.
import unreal
TAG = "ASH-ED33-KARTE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play laeuft")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshTests"), world.get_path_name()
schon_offen = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
O = "AshTests/4_Kleidung"
alle = eas.get_all_level_actors()
for a in alle:
    if a.get_actor_label() in ("AshT_4_Kleidung_Kiste", "AshT_4_Kleidung_Kiste_Schild"): eas.destroy_actor(a)
vorlage = next(a for a in alle if a.get_actor_label() == "AshT_4_Kleidung_Schild")
x, y = 2400.0, -1500.0
k = eas.spawn_actor_from_class(unreal.load_asset("/Game/Ash/Dev/TestKit/BP_AshTestKleidung").generated_class(), unreal.Vector(x, y, 0), unreal.Rotator(roll=0, pitch=0, yaw=180))
k.set_actor_label("AshT_4_Kleidung_Kiste"); k.set_folder_path(O)
s = eas.duplicate_actor(vorlage)
s.set_actor_location(unreal.Vector(x, y, 200), False, False)
s.text_render.set_text(unreal.Text("Clothing chest"))
s.text_render.set_editor_property("world_size", s.text_render.get_editor_property("world_size") * 0.5)
s.set_actor_label("AshT_4_Kleidung_Kiste_Schild"); s.set_folder_path(O)
ok = None if schon_offen else les.save_current_level()
print(TAG, "FERTIG gespeichert=%s fremd_offen=%s" % (ok, schon_offen))
