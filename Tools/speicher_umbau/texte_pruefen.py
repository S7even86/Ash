"""Textpruefung (Aufgabe 10 Schritt 5): Play auf L_AshTests, lauf1.sh. Nur Pruefen, keine Aenderung."""
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
ERG = {"ok": 0, "fehl": 0}
ST_ID = "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"
def pruef(name, ist, soll):
    ok = ist == soll
    ERG["ok" if ok else "fehl"] += 1
    print("PROBE", "OK " if ok else "FEHL", name, "ist", ist, "soll", soll)
def w0():
    return [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)][0]
def schritt(dt):
    st["t"] += dt
    if st["i"] == 0 and st["t"] > 20.0:
        pc = unreal.GameplayStatics.get_player_controller(w0(), 0)
        acc = pc.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"))
        acc.call_method("CharakterMelden", ("GIBT_ES_NICHT",))
        sa = pc.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_SharedActions.BPC_SharedActions_C"))
        sa.call_method("Toggle Pause Menu"); st["t1"] = st["t"]; st["i"] = 1
    elif st["i"] == 1 and st["t"] - st["t1"] > 1.0:
        pm = [x for x in unreal.WidgetLibrary.get_all_widgets_of_class(w0(), unreal.load_class(None, "/Game/Ash/UI/Menus/WBP_AshPauseMenu.WBP_AshPauseMenu_C"), False)][-1]
        p10 = pm.get_editor_property("P10")
        pruef("Pause-Eintrag Beschriftung", str(p10.get_editor_property("Label")), "Create backup")
        for k in range(12):
            if pm.get_editor_property("Auswahl") == 7: break
            pm.call_method("Schritt", (1,))
        pm.call_method("Bestaetigen")
        pruef("Zusatztext nach dem Anlegen", str(p10.get_editor_property("Zusatz")), "saved · N1")
        sa = unreal.GameplayStatics.get_player_controller(w0(), 0).get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_SharedActions.BPC_SharedActions_C"))
        sa.call_method("Toggle Pause Menu")
        print("PROBE ERGEBNIS", ERG)
        les.editor_request_end_play(); st["i"] = 2
    elif st["i"] == 2 and not les.is_in_play_in_editor():
        cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
def takt(dt):
    try:
        schritt(dt)
    except Exception as e:
        import traceback
        print("PROBE FEHLER", e, traceback.format_exc())
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor(): les.editor_request_end_play()
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
cdo.set_editor_property("AshCharakterDateiAn", True, unreal.PropertyAccessChangeNotifyMode.NEVER)
h = unreal.register_slate_post_tick_callback(takt)
les.load_level("/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet")
