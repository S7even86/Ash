import unreal, json
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "phase": 0}
def takt(dt):
    st["t"] += dt
    if st["phase"] == 0 and st["t"] > 15.0:
        for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
            gm = unreal.GameplayStatics.get_game_mode(w)
            print("PROBE world", w.get_name(), "gm", gm.get_class().get_name() if gm else None)
            for pc in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerController):
                print("PROBE pc", pc.get_class().get_name())
        st["phase"] = 1
    if st["phase"] == 1 and st["t"] > 20.0:
        les.editor_request_end_play()
        st["phase"] = 2
    if st["phase"] == 2 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h)
        print("PROBE done")
h = unreal.register_slate_post_tick_callback(takt)
les.editor_request_begin_play()
print("PROBE started")
