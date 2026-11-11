"""Prüfung 'parken' (Aufgabe 3), zweiter Lauf 11.11.: Start des Play + vier Fälle + Zusatzprüfungen.
Voraussetzung: H:/ASH/Saved/SaveGames enthält nur DefaultServerSave.sav, SAVE_8B0AFC...sav (Welt mit 12 Gegenständen
unter 'demo') und SAVE_LocalData.sav, KEINE *_PARK_*-Dateien. Ausgabe: Zeilen 'PROBE ...' in Ash.log.
Aufruf (Engine-Python): ue_remote.py parken_cases2.py"""
import unreal, os, time
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
st = {"t": 0.0, "i": 0, "t0": 0.0, "ok": True}
FOLDER = r"H:\ASH\Saved\SaveGames"
PARK = FOLDER + r"\SAVE_8B0AFC7047F3908033AD7DBB326874BB_PARK_ChA.sav"

def items(struct):
    return sum(1 for it in struct.get_editor_property("Inventory") if str(it.get_editor_property("ID")) not in ("None", ""))

def check(name, cond):
    print("PROBE CHECK", name, "OK" if cond else "FEHLER")
    if not cond:
        st["ok"] = False

def show(tag, gm):
    s = gm.call_method("BPI_ServerSaveSystem_GetServerSave")
    uid = {str(k): str(v) for k, v in s.get_editor_property("AshUidZuChar").items()}
    ids = [str(x) for x in s.get_editor_property("AshGeparktIds")]
    print("PROBE", tag, "uid", uid, "ids", ids, "parkfiles", sorted(f for f in os.listdir(FOLDER) if "PARK" in f))
    return uid, ids

def takt(dt):
    st["t"] += dt
    ws = unreal.EditorLevelLibrary.get_pie_worlds(False)
    if not ws:
        return
    gm = unreal.GameplayStatics.get_game_mode(ws[0])
    c = gm.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_AshCharakterServer.BPC_AshCharakterServer_C"))
    i = st["i"]
    if i == 0 and st["t"] > 12.0:
        uid, ids = show("init", gm)
        check("vor Fall 1 keine Park-Datei", not os.path.exists(PARK))
        st["t0"] = time.time(); st["i"] = 1
    elif i == 1:
        r = c.call_method("Einparken", ("demo", "ChA"))
        n = items(r[1]); print("PROBE C1 demo->ChA", r[0], "AusWelt", n)
        uid, ids = show("C1", gm)
        check("F1 Gefunden", r[0] is True); check("F1 AusWelt 12", n == 12)
        check("F1 Map demo=ChA", uid.get("demo") == "ChA"); check("F1 Ids leer", ids == [])
        check("F1 keine Park-Datei", not os.path.exists(PARK)); st["i"] = 2
    elif i == 2:
        time.sleep(1.1)  # damit die Änderungszeit eindeutig nach dem Start liegt
        r = c.call_method("Einparken", ("demo", "ChB"))
        n = items(r[1]); print("PROBE C2 demo->ChB", r[0], "AusWelt", n)
        uid, ids = show("C2", gm)
        check("F2 Gefunden FALSCH fuer B", r[0] is False); check("F2 AusWelt leer fuer B", n == 0)
        check("F2 Map demo=ChB", uid.get("demo") == "ChB"); check("F2 Ids=[ChA]", ids == ["ChA"])
        ex = os.path.exists(PARK)
        check("F2 Park-Datei da", ex)
        if ex:
            mt = os.path.getmtime(PARK)
            print("PROBE park mtime", mt, "t0", st["t0"], "neu", mt >= st["t0"])
            check("F2 Park-Datei in diesem Lauf geschrieben", mt >= st["t0"])
            pk = unreal.GameplayStatics.load_game_from_slot("SAVE_8B0AFC7047F3908033AD7DBB326874BB_PARK_ChA", 0)
            check("F2 Park-Datei 12 Gegenstaende", pk is not None and items(pk.get_editor_property("PlayerData")) == 12)
        st["i"] = 3
    elif i == 3:
        r = c.call_method("Einparken", ("76561190000000001", "ChA"))
        n = items(r[1]); print("PROBE C3 steam->ChA", r[0], "AusWelt", n)
        uid, ids = show("C3", gm)
        check("F3 Gefunden", r[0] is True); check("F3 AusWelt 12", n == 12)
        check("F3 Ids leer", ids == []); check("F3 Map steam=ChA", uid.get("76561190000000001") == "ChA")
        check("F3 Park-Datei bleibt", os.path.exists(PARK)); st["i"] = 4; st["t4"] = st["t"]
    elif i == 4 and st["t"] > st["t4"] + 1.0:
        print("PROBE ERGEBNIS", "ALLES OK" if st["ok"] else "FEHLER")
        les.editor_request_end_play(); st["i"] = 5
    elif i == 5 and not les.is_in_play_in_editor():
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")

h = unreal.register_slate_post_tick_callback(takt)
import sys; sys.path.insert(0, "G:/Game/Tools/speicher_umbau"); import karten_sperre; karten_sperre.lade(les, "/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet")
