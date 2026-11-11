"""Anschluss 2 Schritt 2: LetzteWelt und Spielzeit in der Charakter-Datei nach dem Rueckweg."""
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
ERG = {"ok": 0, "fehl": 0}
def pruef(name, ist, soll):
    ok = ist == soll
    ERG["ok" if ok else "fehl"] += 1
    print("PROBE", "OK " if ok else "FEHL", name, "ist", ist, "soll", soll)
def w0():
    return [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)][0]
def schritt(dt):
    st["t"] += dt
    if st["i"] == 0 and st["t"] > 25.0:
        gm = unreal.GameplayStatics.get_game_mode(w0())
        pc = unreal.GameplayStatics.get_player_controller(w0(), 0)
        acc = pc.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"))
        ds = unreal.GameplayStatics.load_game_from_slot("DefaultServerSave", 0)
        e = [v for k, v in ds.get_editor_property("Players Save").items()][0]
        acc.call_method("CharakterSchreiben", (e, 5))
        st["t1"] = st["t"]; st["i"] = 1
    elif st["i"] == 1 and st["t"] - st["t1"] > 2.0:
        cid = str(unreal.GameplayStatics.load_game_from_slot("SAVE_LocalData", 0).get_editor_property("AshCurrentCharacter"))
        ch = unreal.GameplayStatics.load_game_from_slot("CHAR_" + cid + "_Host", 0)
        print("PROBE Datei", ch.get_editor_property("LetzteWelt"), ch.get_editor_property("Spielzeit"), ch.get_editor_property("SaveNr"))
        pruef("LetzteWelt gesetzt", str(ch.get_editor_property("LetzteWelt")).startswith("SAVE_"), True)
        pruef("Spielzeit > 20 s", ch.get_editor_property("Spielzeit") > 20.0, True)
        print("PROBE ERGEBNIS", ERG); les.editor_request_end_play(); st["i"] = 2
    elif st["i"] == 2 and not les.is_in_play_in_editor():
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
def takt(dt):
    try: schritt(dt)
    except Exception as e:
        import traceback
        print("PROBE FEHLER", e, traceback.format_exc()); unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor(): les.editor_request_end_play()
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
h = unreal.register_slate_post_tick_callback(takt)
cdo.set_editor_property("AshCharakterDateiAn", True, unreal.PropertyAccessChangeNotifyMode.NEVER)
import sys; sys.path.insert(0, "G:/Game/Tools/speicher_umbau"); import karten_sperre; karten_sperre.lade(les, "/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet")
