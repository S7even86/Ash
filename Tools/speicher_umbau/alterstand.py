"""Anschluss 6 Schritt 2: alter Spielstand (Eintrag unter demo) mit Schalter an. Welt-Datei SAVE_8B0 = Kopie von SAVE_C59 (EXTRA in lauf1.sh).
Erwartet: Welt-Eintrag demo nach dem Eintragen und Rucksack der Figur = Eintrag in der Datei (IDs und Mengen)."""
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
def inh(items):
    return sorted((str(i.get_editor_property("ID")), i.get_editor_property("Amount")) for i in items if str(i.get_editor_property("ID")) not in ("None", ""))
def schritt(dt):
    st["t"] += dt
    if st["i"] == 0 and st["t"] > 25.0:
        quelle = unreal.GameplayStatics.load_game_from_slot("SAVE_C59170234291977E014B118C63B275EB", 0)
        soll = inh([v for k, v in quelle.get_editor_property("Players Save").items() if str(k) == "demo"][0].get_editor_property("Inventory"))
        gm = unreal.GameplayStatics.get_game_mode(w0())
        sv = gm.call_method("BPI_ServerSaveSystem_GetServerSave")
        welt = inh([v for k, v in sv.get_editor_property("Players Save").items() if str(k) == "demo"][0].get_editor_property("Inventory"))
        pc = unreal.GameplayStatics.get_player_controller(w0(), 0)
        inv = pc.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_PlayerInventoryComponent.BPC_PlayerInventoryComponent_C"))
        live = inh(inv.get_editor_property("Inventory"))
        print("PROBE Datei", soll)
        pruef("Welt-Eintrag demo unveraendert (Zahl)", len(welt), len(soll))
        pruef("Welt-Eintrag demo unveraendert (IDs, Mengen)", welt, soll)
        pruef("Rucksack der Figur = Eintrag", live, soll)
        print("PROBE ERGEBNIS", ERG); les.editor_request_end_play(); st["i"] = 1
    elif st["i"] == 1 and not les.is_in_play_in_editor():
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
