"""Pruefung 'sicherung' (Aufgabe 8): ein Spieler (Host) im Editor-Play auf L_AshTests (lauf1.sh).
12 Sicherungen im Ring -> genau B0..B9; benannte Sicherung bleibt; Zurueckholen stellt Welt und Charakter wieder her."""
import unreal, os, hashlib
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
SG = "H:/ASH/Saved/SaveGames"
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
srvcls = unreal.load_class(None, "/Game/Ash/Core/Components/BPC_AshCharakterServer.BPC_AshCharakterServer_C")
acls = unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C")
ERG = {"ok": 0, "fehl": 0}
def pruef(name, ist, soll):
    ok = ist == soll
    ERG["ok" if ok else "fehl"] += 1
    print("PROBE", "OK " if ok else "FEHL", name, "ist", ist, "soll", soll)
def md5(slot):
    p = SG + "/" + slot + ".sav"
    return hashlib.md5(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None
def dateien():
    return sorted(f[:-4] for f in os.listdir(SG) if f.endswith(".sav"))
def inhalt(ps):
    return sorted((str(it.get_editor_property("ID")), it.get_editor_property("Amount")) for it in ps.get_editor_property("Inventory") if str(it.get_editor_property("ID")) not in ("None", ""))
def welt_gm():
    for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
        gm = unreal.GameplayStatics.get_game_mode(w)
        if gm and gm.get_class().get_name() == "SurvivalGamemode_C":
            return w, gm
    return None, None
def tests():
    w, gm = welt_gm()
    srv = gm.get_component_by_class(srvcls)
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    acc = pc.get_component_by_class(acls)
    opt = unreal.GameplayStatics.load_game_from_slot("SAVE_LocalData", 0)
    cid = str(opt.get_editor_property("AshCurrentCharacter"))
    CH = "CHAR_" + cid + "_Host"
    sv = gm.call_method("BPI_ServerSaveSystem_GetServerSave")
    hat = [v for k, v in sv.get_editor_property("Players Save").items() if str(k) == "demo"]
    print("PROBE demo-Eintrag", len(hat), "Charakter", cid)
    ds = unreal.GameplayStatics.load_game_from_slot("DefaultServerSave", 0)
    mit = [v for k, v in ds.get_editor_property("Players Save").items() if str(k) == "demo"][0]
    ERWARTET = inhalt(mit)
    print("PROBE Vorlage", ERWARTET)
    gm.call_method("BPI_ServerSaveSystem_SetPlayerSave", ("demo", mit))
    sv = gm.call_method("BPI_ServerSaveSystem_GetServerSave")
    hat = [v for k, v in sv.get_editor_property("Players Save").items() if str(k) == "demo"]
    pruef("Vorbereitung: Schwert im Welt-Eintrag", inhalt(hat[0]), ERWARTET)
    suff = []
    for i in range(12):
        s = srv.call_method("SicherungAnlegen", ("",))
        suff.append(str(s))
        if i == 3:  # Stand zu Sicherung B3 merken
            st["inv3"] = inhalt(hat[0]) if hat else None
            st["char3"] = md5(CH)
            st["fig3"] = [int(x) for x in unreal.GameplayStatics.load_game_from_slot(CH, 0).get_editor_property("AshFigurCode")]
    pruef("Ring-Namen", suff, ["B%d" % (i % 10) for i in range(12)])
    f = dateien()
    welt = [x[:-3] for x in f if x.endswith("_B0") and not x.startswith("CHAR_") and "_PARK_" not in x]
    print("PROBE Welt", welt)
    welt = welt[0]; st["welt"] = welt
    pruef("Welt-Sicherungen B0..B9", [x for x in f if x.startswith(welt + "_B")], [welt + "_B%d" % i for i in range(10)])
    pruef("Charakter-Sicherungen B0..B9", [x for x in f if x.startswith(CH + "_B")], [CH + "_B%d" % i for i in range(10)])
    n = srv.call_method("SicherungAnlegen", ("Manual",))
    pruef("benannte Sicherung", str(n), "N1")
    for i in range(12):
        srv.call_method("SicherungAnlegen", ("",))
    f = dateien()
    pruef("benannte Sicherung bleibt", welt + "_N1" in f and CH + "_N1" in f, True)
    pruef("weiter genau zehn Ring-Plaetze", len([x for x in f if x.startswith(welt + "_B")]), 10)
    d = unreal.GameplayStatics.load_game_from_slot(welt + "_B3", 0)
    st["verz"] = len(sv.get_editor_property("AshSicherungen"))
    print("PROBE Verzeichnis", st["verz"], dict(sv.get_editor_property("AshSicherungen")))
    # Welt und Charakter veraendern, dann zurueckholen
    leer = hat[0].copy(); inv = list(leer.get_editor_property("Inventory"))
    for it in inv:
        it.set_editor_property("ID", "None"); it.set_editor_property("Amount", 0)
    leer.set_editor_property("Inventory", inv)
    gm.call_method("BPI_ServerSaveSystem_SetPlayerSave", ("demo", leer))
    acc.call_method("TestCustSchreiben", (5,)); acc.call_method("AussehenSichern")
    pruef("Charakter geaendert", [int(x) for x in unreal.GameplayStatics.load_game_from_slot(CH, 0).get_editor_property("AshFigurCode")], [5])
    vor = unreal.GameplayStatics.load_game_from_slot(welt, 0)
    st["verz"] = len(vor.get_editor_property("AshSicherungen")) if vor else len(d.get_editor_property("AshSicherungen"))
    print("PROBE Verz vor", st["verz"])
    ok = acc.call_method("SicherungZurueckholen", (welt, "B3"))
    print("PROBE Zurueckholen", ok)
    pruef("Charakter-Datei byte-gleich mit Platz B3", md5(CH), md5(CH + "_B3"))
    pruef("Charakter-Datei wie beim Sichern", md5(CH), st["char3"])
    wf = unreal.GameplayStatics.load_game_from_slot(welt, 0)
    b3 = unreal.GameplayStatics.load_game_from_slot(welt + "_B3", 0)
    pruef("Welt: Schwert wieder da", inhalt([v for k, v in wf.get_editor_property("Players Save").items() if str(k) == "demo"][0]), ERWARTET)
    pruef("Welt: Spieler-Eintrag wie Platz B3", inhalt([v for k, v in wf.get_editor_property("Players Save").items() if str(k) == "demo"][0]), inhalt([v for k, v in b3.get_editor_property("Players Save").items() if str(k) == "demo"][0]))
    if st["inv3"] is not None:
        pruef("Welt: Spieler-Eintrag wie beim Sichern", inhalt([v for k, v in wf.get_editor_property("Players Save").items() if str(k) == "demo"][0]), st["inv3"])
    print("PROBE Verz B3", len(b3.get_editor_property("AshSicherungen")), "Welt", len(wf.get_editor_property("AshSicherungen")), "Datei vorhanden", os.path.exists(SG + "/" + welt + ".sav"))
    pruef("Verzeichnis bleibt (aktueller Stand)", len(wf.get_editor_property("AshSicherungen")), st["verz"])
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
        tests(); st["i"] = 1
        les.editor_request_end_play()
    elif st["i"] == 1 and not les.is_in_play_in_editor():
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
h = unreal.register_slate_post_tick_callback(takt)
cdo.set_editor_property("AshCharakterDateiAn", True, unreal.PropertyAccessChangeNotifyMode.NEVER)
les.load_level("/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet")
