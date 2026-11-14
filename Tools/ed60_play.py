# ED60 Play: Create backup (SicherungAnlegen) mit Schalter aus/an, danach Restore. Karte bleibt.
import json, os, hashlib
import unreal
TAG = "ED60-PLAY"; SD = "H:/ASH/Saved/SaveGames"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play laeuft schon")
st = {"t": 0.0, "i": 0, "ts": 0.0}
def welt():
    ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)]
    return ws[-1] if ws else None
def liste(): return sorted(os.listdir(SD))
CDO = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance").generated_class())
SW = open("H:/ASH/Saved/qa/ui60/schalter.txt").read().strip() == "1"
ALT = CDO.get_editor_property("AshCharakterDateiAn")
CDO.set_editor_property("AshCharakterDateiAn", SW)
def schalter(w, v):
    print(f"{TAG} Schalter (CDO) = {CDO.get_editor_property('AshCharakterDateiAn')}")
def anlegen(w):
    gm = unreal.GameplayStatics.get_game_mode(w)
    c = unreal.load_asset("/Game/Ash/Core/Components/BPC_AshCharakterServer").generated_class()
    comp = gm.get_component_by_class(c)
    print(f"{TAG} gm={gm.get_class().get_name()} comp={comp} dateien_vor={liste()}")
    r = comp.call_method("SicherungAnlegen", ("Manual",))
    print(f"{TAG} SicherungAnlegen -> {r}")
    print(f"{TAG} dateien_nach={liste()}")
    st["suffix"] = r if isinstance(r, str) else (r[0] if r else "")
def a0(w): schalter(w, False); anlegen(w)
def a1(w): schalter(w, True); anlegen(w)
def rueck(w):
    ACC = unreal.load_asset("/Game/Ash/Core/Components/AC_AshCharakterClient").generated_class()
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    comp = pc.get_component_by_class(ACC)
    f = f"{SD}/DefaultServerSave.sav"; b = f"{SD}/DefaultServerSave_{st['suffix']}.sav"
    h = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()[:8] if os.path.exists(p) else "fehlt"
    m0 = os.path.getmtime(f)
    print(f"{TAG} vor Restore welt={h(f)} sicherung={h(b)} ac={comp}")
    r = comp.call_method("SicherungZurueckholen", ("DefaultServerSave", st["suffix"]))
    print(f"{TAG} Restore -> {r}; welt={h(f)} sicherung={h(b)} welt_neu_geschrieben={os.path.getmtime(f) > m0}")
SCHRITTE = [(a0, 3.0), (rueck, 2.0)]
def innen(dt):
    st["t"] += dt
    if st.get("fertig"):
        if not les.is_in_play_in_editor(): unreal.unregister_slate_post_tick_callback(h)
        return
    w = welt()
    if w is None:
        if st["t"] > 60: raise RuntimeError("keine Play-Welt")
        return
    if st["i"] >= len(SCHRITTE):
        CDO.set_editor_property("AshCharakterDateiAn", ALT); print(f"{TAG} PASSED"); st["fertig"] = True; les.editor_request_end_play(); return
    fn, wait = SCHRITTE[st["i"]]
    if st["t"] - st["ts"] < max(wait, 3.0 if st["i"] == 0 else wait): return
    st["i"] += 1; st["ts"] = st["t"]; print(f"{TAG} Schritt {fn.__name__}"); fn(w)
def tick(dt):
    try: innen(dt)
    except Exception as e:
        print(f"{TAG} FAILED: {e.__class__.__name__}: {e}"); unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor(): les.editor_request_end_play()
r = unreal.ToolsetRegistry.execute_tool("EditorToolset.EditorAppToolset", "StartPIE", json.dumps({"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 2}}))
print(f"{TAG} StartPIE: {str(r.error) or 'ok'}")
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
