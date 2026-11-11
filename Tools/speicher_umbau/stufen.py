"""Pruefung 'stufen' (Aufgabe 6): ein Spieler (Host) im Editor-Play auf L_AshTests, vorher beitritt_setup.sh verschieden.
Ruft Zusammenfuehren/Bereinigen direkt an der Server-Komponente der laufenden Welt auf und spielt die Tabelle aus dem Plan durch.
Danach ein echter Eintragen-Aufruf mit vollem Rucksack (Ausruestung) gegen einen Welt-Eintrag mit Ash_Wood: Beutel muss erscheinen."""
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0}
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
srvcls = unreal.load_class(None, "/Game/Ash/Core/Components/BPC_AshCharakterServer.BPC_AshCharakterServer_C")
stashcls = unreal.load_class(None, "/Game/Ash/World/Actors/BP_StorageStash.BP_StorageStash_C")
ERG = {"ok": 0, "fehl": 0}
def inhalt(ps):
    return sorted((str(it.get_editor_property("ID")), it.get_editor_property("Amount")) for it in ps.get_editor_property("Inventory") if str(it.get_editor_property("ID")) not in ("None", ""))
def pruef(name, ist, soll):
    ok = ist == soll
    ERG["ok" if ok else "fehl"] += 1
    print("PROBE", "OK " if ok else "FEHL", name, "ist", ist, "soll", soll)
def welt_gm():
    for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
        gm = unreal.GameplayStatics.get_game_mode(w)
        if gm and gm.get_class().get_name() == "SurvivalGamemode_C":
            return w, gm
    return None, None
def baue(basis, slots, vorlage, n=24):
    inv = []
    for i in range(n):
        it = vorlage.copy()
        iid, amt = slots.get(i, ("None", 0))
        it.set_editor_property("ID", iid); it.set_editor_property("Amount", amt)
        inv.append(it)
    ps = basis.copy(); ps.set_editor_property("Inventory", inv)
    return ps
def tests(w, gm):
    srv = gm.get_component_by_class(srvcls)
    s = gm.call_method("BPI_ServerSaveSystem_GetServerSave")
    basis = [v for k, v in s.get_editor_property("Players Save").items() if str(k) == "demo"][0]
    vorlage = [it for it in basis.get_editor_property("Inventory")][0]
    leer = baue(basis, {}, vorlage)
    datei = baue(basis, {0: ("Ash_Sword", 1), 1: ("Ash_Hatchet_Stone", 1), 2: ("Ash_Wood", 20)}, vorlage)
    datei_bogen = baue(basis, {0: ("Ash_Sword", 1), 1: ("Ash_Hatchet_Stone", 1), 3: ("Ash_Bow", 1)}, vorlage)
    welt = baue(basis, {2: ("Ash_Wood", 20)}, vorlage)
    voll = baue(basis, {i: ("Ash_Sword", 1) for i in range(24)}, vorlage)
    Z = lambda a, b, hat, nd, nw, stf: srv.call_method("Zusammenfuehren", (a, b, hat, nd, nw, stf))
    pruef("neue Welt Stufe 0", inhalt(Z(datei, leer, False, 3, 0, 0)), [("Ash_Hatchet_Stone", 1), ("Ash_Sword", 1), ("Ash_Wood", 20)])
    pruef("neue Welt Stufe 1", inhalt(Z(datei, leer, False, 3, 0, 1)), [("Ash_Hatchet_Stone", 1), ("Ash_Sword", 1)])
    pruef("Rueckkehr Stufe 1 mit Bogen", inhalt(Z(datei_bogen, welt, True, 9, 4, 1)), [("Ash_Bow", 1), ("Ash_Hatchet_Stone", 1), ("Ash_Sword", 1), ("Ash_Wood", 20)])
    pruef("Rueckkehr Stufe 1 Holz am alten Platz", str(Z(datei_bogen, welt, True, 9, 4, 1).get_editor_property("Inventory")[2].get_editor_property("ID")), "Ash_Wood")
    r = Z(voll, welt, True, 9, 4, 1)
    pruef("voller Rucksack: Rucksack", inhalt(r), [("Ash_Sword", 1)] * 24)
    pruef("voller Rucksack: Ueberzaehliges", [(str(i.get_editor_property("ID")), i.get_editor_property("Amount")) for i in srv.get_editor_property("UeberInv")], [("Ash_Wood", 20)])
    pruef("gleiche Nummer: Welt unveraendert", inhalt(Z(datei_bogen, welt, True, 4, 4, 1)), [("Ash_Wood", 20)])
    pruef("Stufe 0 verschieden: Datei", inhalt(Z(datei, welt, True, 9, 4, 0)), [("Ash_Hatchet_Stone", 1), ("Ash_Sword", 1), ("Ash_Wood", 20)])
    feld = None
    for f in ("RespawnBuilding", "Respawn Building", "respawn_building"):
        try:
            print("PROBE feld", f, type(welt.get_editor_property(f)).__name__, welt.get_editor_property(f)); feld = f; break
        except Exception:
            pass
    if feld:
        rp = welt.copy(); rp.set_editor_property(feld, "BETT_TEST")
        pruef("weltgebunden aus der Welt (Bett)", str(Z(datei_bogen, rp, True, 9, 4, 1).get_editor_property(feld)), "BETT_TEST")
        pruef("neue Welt: Bett leer", str(Z(baue(rp, {}, vorlage), leer, False, 9, 0, 1).get_editor_property(feld)), str(leer.get_editor_property(feld)))
    else:
        print("PROBE feld RespawnBuilding nicht gefunden", [p for p in dir(welt) if not p.startswith("_")])
    schlecht = baue(basis, {0: ("Ash_GibtEsNicht", 3), 1: ("Ash_Wood", 9999)}, vorlage)
    pruef("Bereinigen", inhalt(srv.call_method("Bereinigen", (schlecht,))), [("Ash_Wood", 100)])
    # echter Eintragen-Aufruf: Welt-Eintrag demo mit Holz, Datei voll mit Ausruestung, andere Nummer
    gm.call_method("BPI_ServerSaveSystem_SetPlayerSave", ("demo", welt))
    st["stash0"] = len(unreal.GameplayStatics.get_all_actors_of_class(w, stashcls))
    ok = srv.call_method("Eintragen", ("TESTH", 99, "demo", voll))
    print("PROBE Eintragen", ok)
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
    if st["i"] == 0 and st["t"] > 20.0:
        w, gm = welt_gm()
        tests(w, gm)
        st["i"] = 1; st["t1"] = st["t"]
    elif st["i"] == 1 and st["t"] - st["t1"] > 8.0:
        w, gm = welt_gm()
        n = len(unreal.GameplayStatics.get_all_actors_of_class(w, stashcls))
        pruef("Beutel erschienen", n - st["stash0"], 1)
        s = gm.call_method("BPI_ServerSaveSystem_GetServerSave")
        pruef("Eintrag nach Eintragen", [inhalt(v) for k, v in s.get_editor_property("Players Save").items() if str(k) == "demo"][0], [("Ash_Sword", 1)] * 24)
        print("PROBE ERGEBNIS", ERG)
        les.editor_request_end_play(); st["i"] = 2
    elif st["i"] == 2 and not les.is_in_play_in_editor():
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
h = unreal.register_slate_post_tick_callback(takt)
cdo.set_editor_property("AshCharakterDateiAn", True, unreal.PropertyAccessChangeNotifyMode.NEVER)
les.load_level("/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet")
