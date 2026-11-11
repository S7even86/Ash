"""Pruefung 'rueckweg' (Aufgabe 5): zwei Spieler im Editor-Play, vorher beitritt_setup.sh verschieden.
Modus aus rueckweg_mode.txt:
  1 = Lauf A: nach dem Beitritt Nummern/Dateien lesen, Welt-Kopie ziehen (Stand Nr 1), Gast-Eintrag durch Host-Eintrag
      ersetzen, ServerSaveDataImmediate, danach Dateien erneut lesen (Gast-Datei: Host-Zahl, Nr 2).
  2 = Lauf B (Absturz-Fall): vorher Welt-Kopie aus Lauf A zurueckgelegt (Nr 1), Gast-Datei hat Nr 2.
      Erwartet: Log 'SaveNr differs', Gast-Eintrag aus der Datei."""
import unreal, shutil, os
SG = "H:/ASH/Saved/SaveGames"
MODE = open("G:/Game/Tools/speicher_umbau/rueckweg_mode.txt").read().strip()
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
sscls = unreal.load_class(None, "/Game/Ash/Core/Components/BPC_ServerSaveSystem.BPC_ServerSaveSystem_C")
def items(ps_):
    return sum(1 for it in ps_.get_editor_property("Inventory") if str(it.get_editor_property("ID")) not in ("None", ""))
def dateien(tag):
    for slot in ("CHAR_TESTH_Host", "CHAR_TESTH_Gast"):
        c = unreal.GameplayStatics.load_game_from_slot(slot, 0)
        print("PROBE", tag, slot, "id", c.get_editor_property("CharacterId"), "nr", c.get_editor_property("SaveNr"), "items", items(c.get_editor_property("PlayerData")))
def gm_sv():
    for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
        gm = unreal.GameplayStatics.get_game_mode(w)
        if gm and gm.get_class().get_name() == "SurvivalGamemode_C":
            return gm, gm.call_method("BPI_ServerSaveSystem_GetServerSave")
    return None, None
def welt(tag, s):
    print("PROBE", tag, "nr", {str(k): v for k, v in s.get_editor_property("AshCharSaveNr").items()})
    print("PROBE", tag, "uid", {str(k): str(v) for k, v in s.get_editor_property("AshUidZuChar").items()})
    print("PROBE", tag, "players", {str(k): items(v) for k, v in s.get_editor_property("Players Save").items()})
def takt(dt):
    try:
        schritt(dt)
    except Exception as e:
        print("PROBE FEHLER", e)
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor(): les.editor_request_end_play()
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
def schritt(dt):
    st["t"] += dt
    if st["i"] == 0 and st["t"] > 30.0:
        gm, s = gm_sv()
        print("PROBE modus", MODE, "pcs", len(unreal.GameplayStatics.get_all_actors_of_class(gm.get_world(), unreal.PlayerController)) if gm else None)
        welt("A", s); dateien("A")
        if MODE == "1":
            for f in ("DefaultServerSave.sav", "SAVE_8B0AFC7047F3908033AD7DBB326874BB.sav"):
                shutil.copy2(os.path.join(SG, f), os.path.join(SG, f + ".nr1"))
            m = s.get_editor_property("Players Save")
            keys = {str(k): k for k in m.keys()}
            gast = [k for k in keys if k != "demo"][0]
            if open("G:/Game/Tools/speicher_umbau/rueckweg_ziel.txt").read().strip() == "host":
                gm.call_method("BPI_ServerSaveSystem_SetPlayerSave", (keys["demo"], m[keys[gast]]))
                print("PROBE host ersetzt durch Gast-Eintrag", items(m[keys[gast]]))
            else:
                gm.call_method("BPI_ServerSaveSystem_SetPlayerSave", (keys[gast], m[keys["demo"]]))
                print("PROBE gast", gast, "ersetzt durch Host-Eintrag", items(m[keys["demo"]]))
        st["i"] = 1; st["t1"] = st["t"]
    elif st["i"] == 1 and st["t"] - st["t1"] > 6.0:
        gm, s = gm_sv()
        welt("B", s); dateien("B")
        les.editor_request_end_play(); st["i"] = 2
    elif st["i"] == 2 and not les.is_in_play_in_editor():
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
h = unreal.register_slate_post_tick_callback(takt)
dateien("vorher")
cdo.set_editor_property("AshCharakterDateiAn", True, unreal.PropertyAccessChangeNotifyMode.NEVER)
les.load_level("/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet")
