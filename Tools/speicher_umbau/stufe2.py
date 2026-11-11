"""Stufe 2 im Play (Aufgabe 5/6 Nachtrag): CDO-Vorgabe AshReiseStufe = 2 nur im Speicher, am Ende zurueck auf 1 (nie speichern)."""
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
sdcls = unreal.load_class(None, "/Game/Ash/Core/Save/SAV_ServerData.SAV_ServerData_C")
sd = unreal.get_default_object(sdcls)
ERG = {"ok": 0, "fehl": 0}
def pruef(name, ist, soll):
    ok = ist == soll
    ERG["ok" if ok else "fehl"] += 1
    print("PROBE", "OK " if ok else "FEHL", name, "ist", ist, "soll", soll)
def w0():
    return [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)][0]
def zurueck():
    sd.set_editor_property("AshReiseStufe", 1, unreal.PropertyAccessChangeNotifyMode.NEVER)
    cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
    print("PROBE Vorgabe zurueck", sd.get_editor_property("AshReiseStufe"), cdo.get_editor_property("AshCharakterDateiAn"))
def schritt(dt):
    st["t"] += dt
    if st["i"] == 0 and st["t"] > 22.0:
        w = w0(); gm = unreal.GameplayStatics.get_game_mode(w)
        srv = gm.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_AshCharakterServer.BPC_AshCharakterServer_C"))
        sv = gm.call_method("BPI_ServerSaveSystem_GetServerSave")
        pruef("Welt hat Stufe 2", sv.get_editor_property("AshReiseStufe"), 2)
        pruef("keine Zuordnung Kennung -> Charakter", len(srv.get_editor_property("UidZuChar")), 0)
        opt = unreal.GameplayStatics.load_game_from_slot("SAVE_LocalData", 0)
        cid = str(opt.get_editor_property("AshCurrentCharacter"))
        ch = unreal.GameplayStatics.load_game_from_slot("CHAR_" + cid + "_Host", 0)
        pruef("Charakter-Datei SaveNr 0 (kein Rueckweg)", ch.get_editor_property("SaveNr"), 0)
        # fremder Charakter: Eintragen nimmt ihn nicht an (keine Zuordnung, nichts geparkt)
        ds = unreal.GameplayStatics.load_game_from_slot("DefaultServerSave", 0)
        fremd = [v for k, v in ds.get_editor_property("Players Save").items()][0]
        ok = srv.call_method("Eintragen", ("FREMDERCHAR", 5, "Alpha-FREMD", fremd))
        pruef("fremder Charakter: keine Zuordnung", len(srv.get_editor_property("UidZuChar")), 0)
        pruef("fremder Charakter: kein Welt-Eintrag fuer Fremd-Kennung", len([k for k in sv.get_editor_property("Players Save").keys() if str(k) == "Alpha-FREMD"]), 0)
        print("PROBE ERGEBNIS", ERG)
        les.editor_request_end_play(); st["i"] = 1
    elif st["i"] == 1 and not les.is_in_play_in_editor():
        zurueck(); unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
def takt(dt):
    try: schritt(dt)
    except Exception as e:
        import traceback
        print("PROBE FEHLER", e, traceback.format_exc())
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor(): les.editor_request_end_play()
        zurueck()
h = unreal.register_slate_post_tick_callback(takt)
sd.set_editor_property("AshReiseStufe", 2, unreal.PropertyAccessChangeNotifyMode.NEVER)
cdo.set_editor_property("AshCharakterDateiAn", True, unreal.PropertyAccessChangeNotifyMode.NEVER)
les.load_level("/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet")
