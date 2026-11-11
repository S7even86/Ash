import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
def w0():
    return [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)][0]
def versuche(o, names):
    for n in names:
        try:
            o.call_method(n); print("PROBE gefunden+ausgefuehrt", n); return
        except Exception as e:
            print("PROBE nein", n, str(e)[:80])
def schritt(dt):
    st["t"] += dt
    if st["i"] == 0 and st["t"] > 20.0:
        w = w0()
        pawn = unreal.GameplayStatics.get_player_pawn(w, 0); pc = unreal.GameplayStatics.get_player_controller(w, 0)
        a = pawn.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_PlayerComponent.BPC_PlayerComponent_C"))
        b = pc.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_PlayerInventoryComponent.BPC_PlayerInventoryComponent_C"))
        versuche(a, ["LoadPlayer", "Load Player", "Load_Player"])
        versuche(b, ["SERVERLoadData", "SERVER Load Data", "SERVER_LoadData"])
        les.editor_request_end_play(); st["i"] = 1
    elif st["i"] == 1 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
def takt(dt):
    try: schritt(dt)
    except Exception as e:
        print("PROBE FEHLER", e); unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor(): les.editor_request_end_play()
h = unreal.register_slate_post_tick_callback(takt)
les.load_level("/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet")
