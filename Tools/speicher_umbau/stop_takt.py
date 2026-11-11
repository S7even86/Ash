import unreal, gc
n = 0
for f in gc.get_objects():
    if callable(f) and getattr(f, "__name__", "") == "takt" and hasattr(f, "__globals__") and "h" in f.__globals__:
        try:
            unreal.unregister_slate_post_tick_callback(f.__globals__["h"]); n += 1
        except Exception as e:
            print("PROBE takt?", e)
print("PROBE takt entfernt", n)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor(): les.editor_request_end_play()
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
print("PROBE stop")
