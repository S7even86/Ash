import unreal
for w in unreal.ObjectIterator(unreal.World):
    if w.get_name() == "L_AshWorld":
        unreal.SystemLibrary.execute_console_command(w, "stat soundmixes")
