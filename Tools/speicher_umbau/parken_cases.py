import unreal, os
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
FOLDER = r"H:\ASH\Saved\SaveGames"

def sav(gm):
    return gm.call_method("BPI_ServerSaveSystem_GetServerSave")

def show(tag, gm):
    s = sav(gm)
    uid = s.get_editor_property("AshUidZuChar")
    ids = s.get_editor_property("AshGeparktIds")
    pl = s.get_editor_property("Players Save")
    print("PROBE", tag, "uid", {str(k): str(v) for k, v in uid.items()}, "ids", [str(x) for x in ids], "players", [str(k) for k in pl.keys()])
    print("PROBE", tag, "files", sorted([f for f in os.listdir(FOLDER) if "PARK" in f]))

def takt(dt):
    st["t"] += dt
    w = None
    ws = unreal.EditorLevelLibrary.get_pie_worlds(False)
    if not ws:
        return
    w = ws[0]
    gm = unreal.GameplayStatics.get_game_mode(w)
    c = gm.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_AshCharakterServer.BPC_AshCharakterServer_C"))
    if st["i"] == 0 and st["t"] > 1.0:
        show("init", gm); st["i"] = 1
    elif st["i"] == 1:
        r = c.call_method("Einparken", ("demo", "ChA"))
        print("PROBE C1 demo->ChA", r[0], "AusWelt items", sum(1 for it in r[1].get_editor_property("Inventory") if str(it.get_editor_property("ID")) not in ("None","")))
        show("C1", gm); st["i"] = 2
    elif st["i"] == 2:
        r = c.call_method("Einparken", ("demo", "ChB"))
        print("PROBE C2 demo->ChB", r[0], "AusWelt items", sum(1 for it in r[1].get_editor_property("Inventory") if str(it.get_editor_property("ID")) not in ("None","")))
        show("C2", gm); st["i"] = 3
    elif st["i"] == 3:
        r = c.call_method("Einparken", ("76561190000000001", "ChA"))
        print("PROBE C3 steam->ChA", r[0], "AusWelt items", sum(1 for it in r[1].get_editor_property("Inventory") if str(it.get_editor_property("ID")) not in ("None","")))
        show("C3", gm); st["i"] = 4
    elif st["i"] == 4 and st["t"] > 1.0:
        les.editor_request_end_play(); st["i"] = 5
    elif st["i"] == 5 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
h = unreal.register_slate_post_tick_callback(takt)
print("PROBE cases registered")
