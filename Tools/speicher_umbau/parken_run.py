import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "phase": 0}

def cnt(struct):
    inv = struct.get_editor_property("Inventory")
    return sum(1 for it in inv if str(it.get_editor_property("ID")) not in ("None", ""))

def comp_of(w):
    gm = unreal.GameplayStatics.get_game_mode(w)
    print("PROBE gm", gm.get_class().get_name() if gm else None)
    if gm is None: return None, None
    c = gm.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_AshCharakterServer.BPC_AshCharakterServer_C"))
    return gm, c

def state(c, gm):
    sv = gm.call_method("BPIServerSaveSystemGetServerSave") if False else None
    return None

def takt(dt):
    st["t"] += dt
    if st["phase"] == 0 and st["t"] > 12.0:
        ws = unreal.EditorLevelLibrary.get_pie_worlds(False)
        w = ws[0] if ws else None
        if w is None:
            print("PROBE no pie world"); st["phase"] = 9; return
        gm, c = comp_of(w)
        print("PROBE comp", c is not None)
        st["w"] = w; st["gm"] = gm; st["c"] = c
        st["phase"] = 1
    if st["phase"] == 1 and st["t"] > 14.0:
        c = st["c"]
        if c is None:
            print("PROBE abort: keine Komponente"); st["phase"] = 9; return
        print("PROBE step ready")
        st["phase"] = 2
    if st["phase"] == 9 and st["t"] > 16.0:
        les.editor_request_end_play(); st["phase"] = 10
    if st["phase"] == 10 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
h = unreal.register_slate_post_tick_callback(takt)
import sys; sys.path.insert(0, "G:/Game/Tools/speicher_umbau"); import karten_sperre; karten_sperre.lade(les, "/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE started")
