"""Pruefung 'pause' (Aufgabe 9): Editor-Play auf L_AshTests, lauf1.sh. Schalter AshCharakterDateiAn bleibt aus (Pause ist unabhaengig)."""
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
ERG = {"ok": 0, "fehl": 0}
def pruef(name, ist, soll):
    ok = ist == soll
    ERG["ok" if ok else "fehl"] += 1
    print("PROBE", "OK " if ok else "FEHL", name, "ist", ist, "soll", soll)
def w0():
    return [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)][0]
def zeit():
    return unreal.GameplayStatics.get_time_seconds(w0())
def pausiert():
    return unreal.GameplayStatics.is_game_paused(w0())
def menue():
    cls = unreal.load_class(None, "/Game/Ash/UI/Mission/W_PauseMenu.W_PauseMenu_C")
    return len([x for x in unreal.WidgetLibrary.get_all_widgets_of_class(w0(), cls, False) if x.is_in_viewport()])
def toggle():
    pc = unreal.GameplayStatics.get_player_controller(w0(), 0)
    sa = pc.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_SharedActions.BPC_SharedActions_C"))
    sa.call_method("Toggle Pause Menu")
def schritt(dt):
    st["t"] += dt
    i = st["i"]
    if i == 0 and st["t"] > 20.0:
        st["z0"] = zeit(); st["t1"] = st["t"]; st["i"] = 1
    elif i == 1 and st["t"] - st["t1"] > 2.0:
        pruef("ohne Menue laeuft die Zeit", zeit() > st["z0"] + 1.0, True)
        pruef("Spieler allein: Controller", len(unreal.GameplayStatics.get_all_actors_of_class(w0(), unreal.PlayerController)), 1)
        toggle(); st["t1"] = st["t"]; st["i"] = 2
    elif i == 2 and st["t"] - st["t1"] > 1.0:
        pruef("allein, Menue auf: Spiel pausiert", pausiert(), True)
        pruef("allein, Menue auf: Menue da", menue(), 1)
        pm = [x for x in unreal.WidgetLibrary.get_all_widgets_of_class(w0(), unreal.load_class(None, "/Game/Ash/UI/Menus/WBP_AshPauseMenu.WBP_AshPauseMenu_C"), False)][-1]
        for k in range(15):
            if pm.get_editor_property("Auswahl") == 8: break
            pm.call_method("Schritt", (1,))
        pruef("Auswahl 8 erreichbar", pm.get_editor_property("Auswahl"), 8)
        pm.call_method("Bestaetigen")
        pruef("Auswahl 8 = Hilfe-Fenster offen", pm.get_editor_property("Fenster").has_any_children(), True)
        for k in range(5):
            if pm.get_editor_property("Auswahl") == 10: break
            pm.call_method("Schritt", (1,))
        pruef("Auswahl 10 erreichbar", pm.get_editor_property("Auswahl"), 10)
        pm.call_method("Bestaetigen")
        pruef("Auswahl 10 = Spiel beenden fragen (Modus 2)", pm.get_editor_property("RueckModus"), 2)
        st["z1"] = zeit(); st["t1"] = st["t"]; st["i"] = 3
    elif i == 3 and st["t"] - st["t1"] > 2.0:
        pruef("allein, Menue auf: Spielzeit steht", zeit(), st["z1"])
        unreal.GameplayStatics.create_player(w0(), 1, True)
        st["t1"] = st["t"]; st["i"] = 4
    elif i == 4 and st["t"] - st["t1"] > 1.0:
        pruef("zweiter Spieler: Controller", len(unreal.GameplayStatics.get_all_actors_of_class(w0(), unreal.PlayerController)), 2)
        pruef("zweiter Spieler tritt bei: Spiel laeuft wieder", pausiert(), False)
        pruef("zweiter Spieler tritt bei: Menue noch offen", menue(), 1)
        st["z2"] = zeit(); st["t1"] = st["t"]; st["i"] = 5
    elif i == 5 and st["t"] - st["t1"] > 2.0:
        pruef("zweiter Spieler: Spielzeit laeuft", zeit() > st["z2"] + 1.0, True)
        toggle(); st["t1"] = st["t"]; st["i"] = 6
    elif i == 6 and st["t"] - st["t1"] > 1.0:
        pruef("Menue zu", menue(), 0)
        toggle(); st["t1"] = st["t"]; st["i"] = 7
    elif i == 7 and st["t"] - st["t1"] > 1.0:
        pruef("zwei Spieler, Menue auf: nicht pausiert", pausiert(), False)
        st["z3"] = zeit(); st["t1"] = st["t"]; st["i"] = 8
    elif i == 8 and st["t"] - st["t1"] > 2.0:
        pruef("zwei Spieler, Menue auf: Zeit laeuft", zeit() > st["z3"] + 1.0, True)
        toggle()
        print("PROBE ERGEBNIS", ERG)
        les.editor_request_end_play(); st["i"] = 9
    elif i == 9 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
def takt(dt):
    try:
        schritt(dt)
    except Exception as e:
        import traceback
        print("PROBE FEHLER", e, traceback.format_exc())
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor(): les.editor_request_end_play()
h = unreal.register_slate_post_tick_callback(takt)
les.load_level("/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet")
