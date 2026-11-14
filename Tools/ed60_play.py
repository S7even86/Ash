# ED60 Play (PIE auf aktueller Karte): Schritte aus Liste SCHRITTE; Ausgabe ED60-PLAY. Bilder per pie_fenster_bild.ps1 nach ui60.
import json, os, hashlib, subprocess, re, math
import unreal
TAG = "ED60-PLAY"; SD = "H:/ASH/Saved/SaveGames"; QA = "H:/ASH/Saved/qa/ui60"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play laeuft schon")
st = {"t": 0.0, "i": 0, "ts": 0.0}
def welt():
    ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)]
    return ws[-1] if ws else None
def schuss(name):
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", "G:/Game/Tools/pie_fenster_bild.ps1", f"{QA}/{name}.png", "NetMode"], stdout=open(f"{QA}/{name}.txt", "w"), stderr=subprocess.STDOUT, creationflags=0x08000000)
    print(f"{TAG} Bild {name}")
def ctx(w):
    pc = unreal.GameplayStatics.get_player_controller(w, 0); pawn = pc.get_controlled_pawn()
    hud = pc.call_method("BPI_GetMainUI"); wih = hud.get_editor_property("W_InventoryHUD"); wi = wih.get_editor_property("W_Inventory")
    INVC = unreal.load_class(None, "/Game/Ash/Core/Components/BPC_PlayerInventoryComponent.BPC_PlayerInventoryComponent_C")
    inv = pc.get_component_by_class(INVC) or pawn.get_component_by_class(INVC)
    return pc, hud, wih, wi, inv
def s_add(w):
    pc, hud, wih, wi, inv = ctx(w)
    inv.call_method("Add Item or Drop", ("Ash_Cloth_Linen_Body", 1, unreal.Vector(0, 0, 0)))
    inv.call_method("Add Item or Drop", ("Ash_Cloth_Wool_Legs", 1, unreal.Vector(0, 0, 0)))
    sa = [c for c in pc.get_components_by_class(unreal.ActorComponent) if "SharedActions" in c.get_class().get_name()][0]
    print(f"{TAG} SharedActions {sa.get_class().get_name()}")
    print(f"{TAG} fn {[m for m in dir(sa) if 'nventory' in m.lower() or 'open' in m.lower()]}")
    pc.call_method("InputKey", ()) if False else None
def taste(t, titel="NetMode"):
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", "G:/Game/Tools/ed60_in.ps1", "-Cmd", "key", "-A", t, "-Title", titel], creationflags=0x08000000)
def s_tab(w): taste("{TAB}")
def s_opt(w):
    pc, hud, wih, wi, inv = ctx(w)
    idx = [i for i, s in enumerate(inv.get_editor_property("Inventory")) if "Ash_Cloth_Linen_Body" in s.export_text()][0]
    wi.call_method("Toggle Item Options Widget", (idx, inv, wi.call_method("Get Slot", (idx,))))
    o = wi.get_editor_property("W_Inventory_ItemOptions")
    kn = o.get_editor_property("VerticalBox_488").get_all_children()
    print(f"{TAG} Menue sichtbar={o.is_visible()} Eintraege={len(kn)} {[k.get_class().get_name() + ':' + str(k.get_editor_property('Action')) for k in kn]}")
def s_bild(w): schuss("p5_rechtsklick")
SCHRITTE = [(s_add, 3.0), (s_tab, 2.0), (s_opt, 4.0), (s_bild, 2.0)]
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
        if st["t"] - st["ts"] < 4: return
        print(f"{TAG} PASSED"); st["fertig"] = True; les.editor_request_end_play(); return
    fn, wait = SCHRITTE[st["i"]]
    if st["t"] - st["ts"] < max(wait, 4.0 if st["i"] == 0 else wait): return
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
