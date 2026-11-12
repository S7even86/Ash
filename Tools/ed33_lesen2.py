import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
out = open("H:/ASH/Saved/qa/hm/ed33_lesen2.txt", "w", encoding="utf-8")
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    f = str(a.get_folder_path()); l = a.get_actor_label()
    if f.startswith("AshTests/4_Kleidung") or f.startswith("AshTests/0_TestKit") or "Kleid" in l or "Cloth" in l:
        loc = a.get_actor_location()
        out.write("%s | %s | %s | (%d,%d,%d)\n" % (l, a.get_class().get_name(), f, loc.x, loc.y, loc.z))
out.close()
