# ed33: L_AshTests lesen (nichts aendern): Kisten, Schilder, Inhalt
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor(): raise RuntimeError("Play laeuft")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
out = open("H:/ASH/Saved/qa/hm/ed33_lesen.txt", "w", encoding="utf-8")
out.write("WORLD %s\n" % w.get_path_name())
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    l = a.get_actor_label()
    if not l.startswith("AshT_"): continue
    c = a.get_class().get_name()
    if "Kiste" in c or "Truhe" in l or "Kiste" in l or "Schild" in l or "Chest" in c:
        loc = a.get_actor_location()
        txt = ""
        try: txt = str(a.text_render.get_editor_property("text"))
        except Exception: pass
        out.write("%s | %s | %s | (%d,%d,%d) | %s\n" % (l, c, a.get_folder_path(), loc.x, loc.y, loc.z, txt))
out.close()
print("ED33 fertig")
