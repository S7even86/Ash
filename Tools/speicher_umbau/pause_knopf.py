"""Pruefung Knopf 'Create backup' im Pausenmenue (Aufgabe 8) - ein Spieler, lauf1.sh"""
import unreal, os
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
SG = "H:/ASH/Saved/SaveGames"
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
ERG = {"ok": 0, "fehl": 0}
def pruef(name, ist, soll):
    ok = ist == soll
    ERG["ok" if ok else "fehl"] += 1
    print("PROBE", "OK " if ok else "FEHL", name, "ist", ist, "soll", soll)
def welt0():
    return [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)][0]
def dateien():
    return sorted(f[:-4] for f in os.listdir(SG) if f.endswith(".sav"))
def tests():
    w = welt0()
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    sa = pc.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_SharedActions.BPC_SharedActions_C"))
    sa.call_method("Toggle Pause Menu")
    st["sa"] = sa
def tests2():
    w = welt0()
    cls = unreal.load_class(None, "/Game/Ash/UI/Menus/WBP_AshPauseMenu.WBP_AshPauseMenu_C")
    ws = unreal.WidgetLibrary.get_all_widgets_of_class(w, cls, False)
    print("PROBE Pausen-Widgets", len(ws))
    pm = ws[0]
    n0 = len([f for f in dateien() if "_N1" in f or "_B0" in f])
    for k in range(12):
        a = pm.get_editor_property("Auswahl")
        if a == 7: break
        pm.call_method("Schritt", (1,))
    pruef("Auswahl auf Create backup", pm.get_editor_property("Auswahl"), 7)
    pm.call_method("Bestaetigen")
    f = dateien()
    print("PROBE Dateien", [x for x in f if "_N" in x])
    pruef("benannte Sicherung N1 (Welt + Charakter)", len([x for x in f if x.endswith("_N1")]), 2)
    st["sa"].call_method("Toggle Pause Menu")
    print("PROBE ERGEBNIS", ERG)
def takt(dt):
    try:
        schritt(dt)
    except Exception as e:
        import traceback
        print("PROBE FEHLER", e, traceback.format_exc())
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor(): les.editor_request_end_play()
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
def schritt(dt):
    st["t"] += dt
    if st["i"] == 0 and st["t"] > 20.0:
        tests(); st["i"] = 1; st["t1"] = st["t"]
    elif st["i"] == 1 and st["t"] - st["t1"] > 3.0:
        tests2(); st["i"] = 2
        les.editor_request_end_play()
    elif st["i"] == 2 and not les.is_in_play_in_editor():
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
h = unreal.register_slate_post_tick_callback(takt)
cdo.set_editor_property("AshCharakterDateiAn", True, unreal.PropertyAccessChangeNotifyMode.NEVER)
les.load_level("/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet")
