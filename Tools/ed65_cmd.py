import unreal
if not hasattr(unreal, "ToolsetRegistry"):
    for w in unreal.ObjectIterator(unreal.World):
        if w.get_name() != "Default__World":
            for c in CMDS:
                unreal.SystemLibrary.execute_console_command(w, c)
            break
