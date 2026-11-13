# Play-Prüfung für die Hauptmenü-Seiten: lädt L_AshLobby, startet Play (1 Fenster), führt die Schritte aus der Plan-Datei aus und beendet Play.
# Plan-Datei: H:/ASH/Saved/qa/hm/plan.json  = {"bps": ["/Game/Ash/UI/Menus/WBP_AshWorlds", …], "schritte": [ … ]}
# Schritte (Wartezeit ist in Sekunden Spielzeit):
#   {"op": "wait", "s": 2}                                      warten
#   {"op": "main", "fn": "WorldsAuf", "args": [..]}              Funktion am Hauptmenü (W_LobbyMenu.AshMain) rufen
#   {"op": "seite", "cls": "/Game/Ash/UI/Menus/WBP_AshWorlds", "fn": "Schritt", "args": [1]}     Funktion an der obersten Seite dieser Klasse rufen
#   {"op": "size", "v": "1920x1080"}                            Play-Fenster umstellen (danach ~3 s warten)
#   {"op": "shot", "name": "worlds_1920"}                        Bild nach H:/ASH/Saved/qa/hm/<name>.png
#   {"op": "text", "cls": "...", "felder": ["DName", "DZeile"]}  Texte der benannten Widgets ausgeben
#   {"op": "var", "cls": "...", "name": "Auswahl"}               Eigenschaft ausgeben
#   {"op": "rect", "cls": "...", "felder": ["ListeRahmen", "DetailRahmen"]}   Bildschirmlage der Widgets (ScreenRect) ausgeben
#   {"op": "anzahl", "cls": "..."}                               Zahl der Widgets dieser Klasse ausgeben
#   {"op": "klassen", "cls": "<Hauptmenü-Schnittstelle>"}        Klassen der Widgets im Sekundärmenü des Lobby-Menüs ausgeben
#   {"op": "vis", "cls": "...", "name": "Rueckfrage"}        Sichtbarkeit eines Widgets der Seite ausgeben
#   {"op": "dateien", "slots": ["CHAR_T1_Host"]}                 Prüfsumme (md5) oder „fehlt“ je Spielstand-Datei ausgeben
#   {"op": "optionen", "felder": ["AshLetzteWelt"]}                 Felder von SAVE_LocalData ausgeben
#   {"op": "ende"}                                               Play beenden (wird sonst am Planende angehängt)
# Plan-Schlüssel "vorher": Dateien vor dem Start anlegen ({"art": "kopie", "von": "<Ordner>", "dateien": ["x.sav"]} kopiert aus einem früheren Lauf): {"art": "char", "slot": "CHAR_T1_Host", "id": "T1", "name": "Testa"} (Charakter-Datei) und
#   (Optionen: im Spiel über die Test-Funktion HmTestOptionen der Seite Characters)
# Aufruf: Tools/hm_play.sh (sichert die Spielstände, legt ash_pie.lock an, ruft dies über ue_remote auf, räumt auf).
import json
import os
import subprocess
import time
import unreal

TAG = "ED49-PLAY"
QA = "H:/ASH/Saved/qa/hm"
PLAN = json.load(open(f"{QA}/plan.json", encoding="utf-8"))
MAP = PLAN.get("map", "/Game/Ash/World/Maps/L_AshLobby")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
os.makedirs(QA, exist_ok=True)


def vorbereiten():
    import hashlib
    ac = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"))
    ps = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Save/SAV_AshCharacter.SAV_AshCharacter_C")).get_editor_property("PlayerData")
    if PLAN.get("ruestung"):   # Plan-Schlüssel "ruestung": {"ChestArmor": "Ash_Cloth_Linen_Body", ...} legt Ausrüstung in die Testdaten der Charakter-Dateien (nur Testdateien)
        import re
        a = ps.get_editor_property("armor")
        for k, wert in PLAN["ruestung"].items():   # Struct-Felder heißen "Chest Armor" (import_text wirkte nicht, Feld blieb leer)
            a.set_editor_property(re.sub(r"(?<=[a-z])(?=[A-Z])", " ", k), wert)
        ps.set_editor_property("armor", a)
        print(f"{TAG} vorher ruestung {a.export_text()[:300]}")
    if PLAN.get("metahuman"):   # Plan-Schlüssel "metahuman": true: Testdatei-Aussehen = Standard-MetaHuman-Satz der Lobby (K1, GenderType Metahuman) statt Paket-Vorgabe Male (nur Testdateien, CDO im Speicher)
        lc = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_LobbyComponent.BPC_LobbyComponent_C"))
        unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Save/SAV_AshCharacter.SAV_AshCharacter_C")).set_editor_property("CustomizationData", lc.get_editor_property("Player Customization Data"))
        print(f"{TAG} vorher metahuman: Aussehen aus BPC_LobbyComponent, GenderType={unreal.get_default_object(unreal.load_class(None, '/Game/Ash/Core/Save/SAV_AshCharacter.SAV_AshCharacter_C')).get_editor_property('CustomizationData').export_text()[:160]}")
    for v in PLAN.get("vorher", []):
        if v["art"] == "kopie":   # Dateien aus einem früheren Testlauf-Ordner in den frischen SaveGames-Ordner kopieren: von, dateien
            import shutil
            for f in v["dateien"]:
                shutil.copy(f"{v['von']}/{f}", f"H:/ASH/Saved/SaveGames/{f}")
            print(f"{TAG} vorher kopie {v['dateien']}")
        if v["art"] == "char":   # Charakter-Datei über die Test-Hilfsfunktion des Speicher-Umbaus (Eigenschaften der Datei sind aus Python nicht setzbar)
            ac.call_method("TestDateiSchreiben", (v["slot"], v["id"], v["name"], ps))
            f = f"H:/ASH/Saved/SaveGames/{v['slot']}.sav"
            print(f"{TAG} vorher char {v['slot']} md5={hashlib.md5(open(f, 'rb').read()).hexdigest() if os.path.exists(f) else 'fehlt'}")


vorbereiten()
for p in PLAN.get("bps", []):                       # kompilieren, sonst hält ein modaler Dialog den Editor an
    b = unreal.load_asset(p)
    unreal.BlueprintEditorLibrary.compile_blueprint(b)
    if "ERROR" in str(b.get_editor_property("status")).upper():
        raise RuntimeError(f"{TAG}: {p} kompiliert nicht – kein Play")
try:
    ps = unreal.get_default_object(unreal.LevelEditorPlaySettings)
    if ps.get_editor_property("play_number_of_clients") != 1:
        ps.set_editor_property("play_number_of_clients", 1)
except Exception as e:  # noqa: BLE001
    print(f"{TAG} Hinweis: PlayNumberOfClients nicht gesetzt ({str(e)[:80]})")
# Karten-Regel (S7even 11.11.): geladene Karte nie neu laden; ist eine Karte ungespeichert, Abbruch (L_AshLobby baut S7even selbst)
_cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
_dirty = [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
REISE = bool(PLAN.get("reise")) and bool(_dirty) and _cur != MAP   # ED49: fremde ungespeicherte Karte bleibt, Lobby per servertravel im Play
if REISE:
    pass
elif _dirty and not (PLAN.get("karte_dirty_ok") and _cur == MAP and all(MAP in d for d in _dirty)):   # Plan-Schluessel karte_dirty_ok: Karte nur durch Neuaufbau der Akteure nach Blueprint-Aenderung ungespeichert, Karte ist schon geladen (kein Laden, kein Speichern)
    raise RuntimeError(f"{TAG}: Karte ungespeichert {_dirty}, kein Laden, kein Play")
if _cur != MAP and not REISE:
    unreal.EditorLoadingAndSavingUtils.load_map(MAP)
LOBBYMENU = unreal.load_asset("/Game/Ash/UI/Lobby/W_LobbyMenu").generated_class()
st = {"t": 0.0, "i": 0, "ts": 0.0, "fehler": [], "gestartet": False}


def welt():
    ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False) if x.get_name().startswith("L_Ash")]
    return ws[-1] if ws else None


def widgets(w, cls):
    return [x for x in unreal.WidgetLibrary.get_all_widgets_of_class(w, cls, False) if x.is_in_viewport() or x.get_parent() is not None]


def klasse(pfad):
    return unreal.load_asset(pfad).generated_class()


def schuss(name):
    ziel = f"{QA}/{name}.png"
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", "G:/Game/Tools/pie_fenster_bild.ps1", ziel, "NetMode"],
                     stdout=open(f"{QA}/{name}.txt", "w"), stderr=subprocess.STDOUT, creationflags=0x08000000)
    print(f"{TAG} Bild {name} angestoßen -> {ziel}")


def groesse(v):
    b, h = v.split("x")
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", "G:/Game/Tools/pie_fenster_groesse.ps1", b, h, "NetMode"],
                     creationflags=0x08000000)
    print(f"{TAG} Fenstergröße {v} angestoßen")


def schritt(w, s):
    op = s["op"]
    if op == "wait":
        return True if st["t"] - st["ts"] >= s["s"] else None
    if op == "main":
        lob = widgets(w, LOBBYMENU)
        if not lob:
            return None
        am = lob[0].get_editor_property("AshMain")
        r = am.call_method(s["fn"], args=tuple(s.get("args", [])))
        print(f"{TAG} Hauptmenü.{s['fn']} -> {r}")
        return True
    if op == "seite":
        ws = widgets(w, klasse(s["cls"]))
        if not ws:
            st["fehler"].append(f"keine Seite {s['cls']} für {s['fn']}")
            return True
        r = ws[0].call_method(s["fn"], args=tuple(s.get("args", [])))
        print(f"{TAG} {s['cls'].rsplit('/', 1)[1]}.{s['fn']} -> {r}")
        return True
    if op == "size":
        groesse(s["v"])
        return True
    if op == "fenster":
        subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
                          "& 'G:/Game/Tools/hm_fenster.ps1'"],
                         stdout=open(f"{QA}/fenster.txt", "w"), stderr=subprocess.STDOUT, creationflags=0x08000000)
        return True
    if op == "shot":
        schuss(s["name"])
        return True
    if op == "recs":   # Datensätze der Seite setzen (Test mit langen Namen, leerer Liste) und neu aufbauen
        ws = widgets(w, klasse(s["cls"]))
        if not ws:
            st["fehler"].append(f"keine Seite {s['cls']} für recs")
            return True
        ws[0].call_method("HmTest", args=("~".join(s["werte"]),))
        print(f"{TAG} Datensätze gesetzt: {len(s['werte'])}")
        return True
    if op == "settext":   # Text eines EditableTextBox der Seite setzen: cls, name, text
        ws = widgets(w, klasse(s["cls"]))
        if ws:
            ws[0].get_editor_property(s["name"]).set_text(unreal.Text(s["text"]))
        print(f"{TAG} settext {s['name']} = {s['text']}")
        return True
    if op == "saves":   # alle Spielstände im SaveGames-Ordner: Name und AshReiseStufe
        d = "H:/ASH/Saved/SaveGames"
        for f in sorted(os.listdir(d)):
            if f.endswith(".sav"):
                o = unreal.GameplayStatics.load_game_from_slot(f[:-4], 0)
                try:
                    print(f"{TAG} slot {f[:-4]} Reise={o.get_editor_property('AshReiseStufe')} Wer={o.get_editor_property('AshWerDarf')} Klasse={o.get_class().get_name()}")
                except Exception as e:  # noqa: BLE001
                    print(f"{TAG} slot {f[:-4]} ? {str(e)[:60]}")
        return True
    if op == "ansicht":   # Ansichtsziel und Kameralage des ersten Spielers
        cm = unreal.GameplayStatics.get_player_camera_manager(w, 0)
        vt = None
        for pfad in ("get_view_target", "view_target"):
            if hasattr(cm, pfad):
                vt = getattr(cm, pfad)
                vt = vt() if callable(vt) else vt
                break
        if vt is None:
            print(f"{TAG} ansicht dir: {[n for n in dir(cm) if 'view' in n.lower() or 'target' in n.lower()]}")
        elif not isinstance(vt, unreal.Actor):
            vt = getattr(vt, "target", None)
        l, r = cm.get_camera_location(), cm.get_camera_rotation()
        print(f"{TAG} ansicht Ziel={vt.get_name() if vt else None} ({vt.get_class().get_name() if vt else ''}) Ort=({l.x:.0f},{l.y:.0f},{l.z:.0f}) yaw={r.yaw:.0f} pitch={r.pitch:.0f} fov={cm.get_fov_angle():.1f}")
        return True
    if op == "optionen":   # Felder von SAVE_LocalData ausgeben: felder (Namen der Eigenschaften)
        o = unreal.GameplayStatics.load_game_from_slot("SAVE_LocalData", 0)
        for f in s["felder"]:
            try:
                print(f"{TAG} optionen {f} = {o.get_editor_property(f)}")
            except Exception as e:  # noqa: BLE001
                print(f"{TAG} optionen {f} = ? {str(e)[:60]}")
        return True
    if op == "rucksack":   # Charakter-/Park-Datei mit Rucksack schreiben (TestDateiSchreiben): slot ("<Welt>" wird durch die erste Welt-Datei ersetzt), id, name, items {Platz: [ID, Menge]}, optional armor {"Head Armor": ID}, power (Stufe)
        d = "H:/ASH/Saved/SaveGames"
        welten = [f[:-4] for f in sorted(os.listdir(d)) if f.startswith("SAVE_") and f.endswith(".sav") and "_" not in f[5:] and f[:-4] not in ("SAVE_Customization", "SAVE_LocalData")]
        ds = unreal.GameplayStatics.load_game_from_slot("DefaultServerSave", 0)
        basis = [v for k, v in ds.get_editor_property("Players Save").items()][0]
        vorlage = list(basis.get_editor_property("Inventory"))[0]
        inv = []
        for i in range(24):
            it = vorlage.copy()
            iid, amt = s["items"].get(str(i), ["None", 0])
            it.set_editor_property("ID", iid)
            it.set_editor_property("Amount", amt)
            inv.append(it)
        ps_ = basis.copy()
        ps_.set_editor_property("Inventory", inv)
        if s.get("armor"):
            arm_ = ps_.get_editor_property("Armor")
            for k_, v_ in s["armor"].items():
                arm_.set_editor_property(k_, v_)
            ps_.set_editor_property("Armor", arm_)
        if s.get("power"):
            sd_ = ps_.get_editor_property("Power Skill Data")
            sd_.set_editor_property("Level", int(s["power"]))
            ps_.set_editor_property("Power Skill Data", sd_)
        ac = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"))
        slot_ = s["slot"].replace("<Welt>", welten[0])
        ac.call_method("TestDateiSchreiben", (slot_, s["id"], s["name"], ps_))
        print(f"{TAG} rucksack {slot_} geschrieben")
        return True
    if op == "dateien":
        import hashlib
        for sl in s["slots"]:
            f = f"H:/ASH/Saved/SaveGames/{sl}.sav"
            print(f"{TAG} datei {sl} = {hashlib.md5(open(f, 'rb').read()).hexdigest() if os.path.exists(f) else 'fehlt'}")
        return True
    if op == "lobvis":   # Sichtbarkeit von Hauptmenü und Szene des Lobby-Menüs (AshMain, AshSzene) ausgeben
        lob = widgets(w, LOBBYMENU)
        if lob:
            print(f"{TAG} lobvis Main={lob[0].get_editor_property('AshMain').get_editor_property('visibility')} Szene={lob[0].get_editor_property('AshSzene').get_editor_property('visibility')}")
        return True
    if op == "vis":   # Sichtbarkeit eines benannten Widgets der Seite ausgeben
        ws = widgets(w, klasse(s["cls"]))
        print(f"{TAG} vis {s['name']} = {ws[0].get_editor_property(s['name']).get_editor_property('visibility') if ws else None}")
        return True
    if op == "zeilen":   # je Zeile der Liste: Alpha, Gewaehlt, Deckkraft von GrundWahl
        ws = widgets(w, klasse(s["cls"]))
        for k in (ws[0].get_editor_property("Liste").get_all_children() if ws else []):
            print(f"{TAG} zeile Alpha={k.get_editor_property('Alpha')} Gewaehlt={k.get_editor_property('Gewaehlt')} Wahl-Deckkraft={k.get_editor_property('GrundWahl').get_editor_property('render_opacity')}")
        return True
    if op in ("text", "var", "rect"):
        ws = widgets(w, klasse(s["cls"]))
        if not ws:
            st["fehler"].append(f"keine Seite {s['cls']} für {op}")
            return True
        seite = ws[0]
        if op == "var":
            print(f"{TAG} {s['name']} = {seite.get_editor_property(s['name'])}")
        elif op == "text":
            for f in s["felder"]:
                try:
                    o = seite
                    for teil in f.split("."):
                        o = o.get_editor_property(teil)
                    print(f"{TAG} {f} = {o.get_text()}")
                except Exception as e:  # noqa: BLE001
                    print(f"{TAG} {f} = ? {str(e)[:60]}")
        else:
            cdo = unreal.get_default_object(unreal.load_asset("/Game/Ash/UI/Menus/BFL_AshMenuDaten").generated_class())
            for f in s["felder"]:
                try:
                    wd = seite.get_editor_property(f)
                    print(f"{TAG} rect {f} = {cdo.call_method('ScreenRect', (w, wd))}")
                except Exception as e:  # noqa: BLE001
                    print(f"{TAG} rect {f} = ? {str(e)[:80]}")
        return True
    if op == "testchar":   # Charakter-Datei über HmTestChar der Seite Characters schreiben; Welt = erster Welt-Spielstand im Ordner: id, name, sek
        d = "H:/ASH/Saved/SaveGames"
        welten = [f[:-4] for f in sorted(os.listdir(d)) if f.startswith("SAVE_") and f.endswith(".sav") and f[:-4] not in ("SAVE_Customization", "SAVE_LocalData")]
        ws = widgets(w, klasse(s["cls"]))
        if not ws or not welten:
            st["fehler"].append(f"testchar: Seite {bool(ws)} Welten {welten}")
            return True
        ws[0].call_method("HmTestChar", args=(s["id"], s["name"], welten[0], float(s["sek"])))
        ws[0].call_method("HmTestOptionen", args=(s["id"], s["name"]))
        print(f"{TAG} testchar {s['id']} {s['name']} Welt={welten[0]}")
        return True
    if op == "testsich":   # drei Sicherungen der ersten Welt anlegen (HmTestSich der Seite Backups) und die Liste neu laden
        import time as _t
        d = "H:/ASH/Saved/SaveGames"
        welten = [f[:-4] for f in sorted(os.listdir(d)) if f.startswith("SAVE_") and f.endswith(".sav") and "_" not in f[5:] and f[:-4] not in ("SAVE_Customization", "SAVE_LocalData")]
        ws = widgets(w, klasse(s["cls"]))
        if not ws or not welten:
            st["fehler"].append(f"testsich: Seite {bool(ws)} Welten {welten}")
            return True
        n = int(_t.time())
        for k, off, nm, tag in (("B1", 3600, "", 5), ("B2", 86400 + 3600, "", 4), ("N1", 3 * 86400, "Before the ruin", 3)):
            ws[0].call_method("HmTestSich", args=(welten[0], k, str(n - off), nm, tag))
        ws[0].call_method("HmNeuLaden")
        print(f"{TAG} testsich Welt={welten[0]}")
        return True
    if op == "weltdateien":   # md5 der ersten Welt-Datei und aller Dateien <Welt>_*
        import hashlib
        d = "H:/ASH/Saved/SaveGames"
        welten = [f[:-4] for f in sorted(os.listdir(d)) if f.startswith("SAVE_") and f.endswith(".sav") and "_" not in f[5:] and f[:-4] not in ("SAVE_Customization", "SAVE_LocalData")]
        for f in sorted(os.listdir(d)):
            if welten and f[:-4].startswith(welten[0]):
                print(f"{TAG} weltdatei {f[len(welten[0]):-4] or 'WELT'} = {hashlib.md5(open(d + '/' + f, 'rb').read()).hexdigest()}")
        return True
    if op == "anzahl":   # Zahl der Widgets einer Klasse (und Sichtbarkeit des ersten): cls
        ws = widgets(w, klasse(s["cls"]))
        print(f"{TAG} anzahl {s['cls'].rsplit('/', 1)[1]} = {len(ws)} vis={ws[0].get_editor_property('visibility') if ws else None}")
        return True
    if op == "klassen":
        lob = widgets(w, LOBBYMENU)
        sek = lob[0].get_editor_property("SecondaryMenu") if lob else None
        print(f"{TAG} SecondaryMenu: {[c.get_class().get_name() for c in sek.get_all_children()] if sek else None}")
        return True
    if op == "pods":   # Lager-Plätze mit n Testspielern belegen (LoadPod am BP_LobbyPod): n, optional namen, bereit
        pc = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod").generated_class()
        pods = sorted(unreal.GameplayStatics.get_all_actors_of_class(w, pc), key=lambda a: a.get_name())
        namen = s.get("namen", ["Runa", "Halvar", "Mika Langername", "Ingrid"])
        for i, pod in enumerate(pods[:s["n"]]):
            pod.call_method("Load Pod", (namen[i], f"T{i}", i % 2 == 0, None))
            if s.get("echt", True):   # wie BPC_LobbyComponent.CLIENTLoadPod: danach LoadPlayerData (Standard-Spielerdaten) und ApplyCustomization (Standard-Aussehen)
                pd_ = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Save/SAV_AshCharacter.SAV_AshCharacter_C")).get_editor_property("PlayerData")
                if PLAN.get("ruestung") and s.get("hemd"):   # Option hemd: Ausrüstung aus dem Plan-Schlüssel ruestung auch im Lager (sonst nur in den Charakter-Dateien)
                    import re
                    a_ = pd_.get_editor_property("armor")
                    for k_, w_ in PLAN["ruestung"].items():
                        a_.set_editor_property(re.sub(r"(?<=[a-z])(?=[A-Z])", " ", k_), w_)
                    pd_.set_editor_property("armor", a_)
                cd_ = (unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_LobbyComponent.BPC_LobbyComponent_C")).get_editor_property("Player Customization Data") if s.get("mh")
                       else unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Save/SAV_Customization.SAV_Customization_C")).get_editor_property("Customization Data"))   # Option mh: MetaHuman-Satz der Lobby statt Paket-Vorgabe Male
                if s.get("hemd"):   # Option hemd: erst Aussehen (setzt das Geschlecht), dann Spielerdaten, damit die Ausrüstung das richtige Mesh bekommt (wie im Aussehen-Fenster)
                    pod.call_method("Apply Customization", (cd_,))
                    pod.call_method("Load Player Data", (pd_,))
                else:
                    pod.call_method("Load Player Data", (pd_,))
                    pod.call_method("Apply Customization", (cd_,))
        print(f"{TAG} pods {len(pods)} gefunden, {min(len(pods), s['n'])} belegt")
        return True
    if op == "paketpod":   # echter Lager-Weg: BPC_LobbyComponent.CLIENTLoadPod am ersten Spieler (Spielerdaten mit Plan-Schluessel ruestung, Aussehen = Paket-Vorgabe der Datei SAV_Customization, Male): name, id
        lc_ = unreal.GameplayStatics.get_player_controller(w, 0).get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_LobbyComponent.BPC_LobbyComponent_C"))
        pd_ = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Save/SAV_AshCharacter.SAV_AshCharacter_C")).get_editor_property("PlayerData")
        cd_ = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Save/SAV_Customization.SAV_Customization_C")).get_editor_property("Customization Data")
        lc_.call_method("CLIENT Load Pod", (s.get("name", "Testa"), s.get("id", "T9"), False, cd_, pd_, None))
        print(f"{TAG} paketpod CLIENTLoadPod gerufen, Gender-Vorgabe der Datei: {cd_.export_text()[-60:]}")
        return True
    if op == "zeige":   # Widget einer Klasse erzeugen und einblenden (Bildpruefung eigener Fenster in der Lager-Karte): cls
        wc = klasse(s["cls"])
        pc_ = unreal.GameplayStatics.get_player_controller(w, 0)
        wd = unreal.WidgetBlueprintLibrary.create(w, wc, pc_)
        wd.add_to_viewport(50)
        print(f"{TAG} zeige {s['cls'].rsplit('/', 1)[1]} -> {wd.get_name()}")
        return True
    if op == "podinfo":   # je Lager-Platz: Skelett-Bauteile mit Mesh, Sichtbarkeit und Gier (Körper-Prüfung)
        pc = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod").generated_class()
        for pod in sorted(unreal.GameplayStatics.get_all_actors_of_class(w, pc), key=lambda a: a.get_name()):
            teile = []
            for c in pod.get_components_by_class(unreal.SkeletalMeshComponent):
                m = c.get_editor_property("skeletal_mesh_asset") if hasattr(c, "get_editor_property") else None
                teile.append(f"{c.get_name()}={m.get_name() if m else None}{'' if c.is_visible() else '(unsichtbar)'}")
            print(f"{TAG} podinfo {pod.get_name()} yaw={pod.get_actor_rotation().yaw:.0f} " + "; ".join(teile))
        return True
    if op == "animinfo":   # je Lager-Platz und je Skelett-Bauteil: Animationsart, Anim-Klasse, laufende Anim-Instanz, Bone-Zahl; zusätzlich die Spielerfigur (erster Spieler)
        pc = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod").generated_class()
        akt = list(sorted(unreal.GameplayStatics.get_all_actors_of_class(w, pc), key=lambda a: a.get_name()))
        pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
        if pawn:
            akt.append(pawn)
        for a in akt:
            for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
                try:
                    ai = c.get_anim_instance()
                    print(f"{TAG} animinfo {a.get_name()} {c.get_name()} mode={c.get_editor_property('animation_mode')} cls={c.get_editor_property('anim_class')} inst={ai.get_class().get_name() if ai else None} mesh={(c.get_editor_property('skeletal_mesh_asset') or unreal.Object).get_name() if c.get_editor_property('skeletal_mesh_asset') else None} lead={c.get_editor_property('leader_pose_component')}")
                except Exception as e:  # noqa: BLE001
                    print(f"{TAG} animinfo {a.get_name()} {c.get_name()} ? {str(e)[:80]}")
        return True
    if op == "schalter":   # Schalter AshCharakterDateiAn im Standardobjekt der Spielinstanz setzen (nur im Speicher, nicht gespeichert): v
        cdo_ = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance").generated_class())
        cdo_.set_editor_property("AshCharakterDateiAn", bool(s["v"]), unreal.PropertyAccessChangeNotifyMode.NEVER)
        print(f"{TAG} schalter = {cdo_.get_editor_property('AshCharakterDateiAn')}")
        return True
    if op == "augen":   # je Lager-Platz mit Figur-Bauteil: AshFigurCode und Iris-Werte der Gesichts-Materialien ausgeben (nur lesen)
        pc = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod").generated_class()
        acc = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur").generated_class()
        for pod in sorted(unreal.GameplayStatics.get_all_actors_of_class(w, pc), key=lambda a: a.get_name()):
            ac_ = pod.get_component_by_class(acc)
            print(f"{TAG} augen {pod.get_name()} code={list(ac_.get_editor_property('AshFigurCode')) if ac_ else 'kein AC'}")
            for c in pod.get_components_by_class(unreal.SkeletalMeshComponent):
                for i, m in enumerate(c.get_materials()):
                    if m and "eye" in m.get_name().lower():
                        try:
                            wte = [m.get_scalar_parameter_value(n) for n in ("Iris Primary Color Hue", "Iris Primary Color Value")]
                        except Exception:  # noqa: BLE001
                            wte = "?"
                        print(f"{TAG} augen   {c.get_name()}[{i}] {m.get_name()} ({m.get_class().get_name()}) hue/value={wte}")
        return True
    if op == "teile":   # alle Bauteile eines Ziels ("lager" Pod Nr. pod, "editor") mit Klasse, Eltern, Sichtbarkeit, Mesh/Groom, Leader, Materialien (nur lesen)
        if s["ziel"] == "editor":
            zc = unreal.load_asset("/Game/Ash/Characters/Player/Figur/BP_AshEditorFigur").generated_class()
        else:
            zc = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod").generated_class()
        zl = sorted(unreal.GameplayStatics.get_all_actors_of_class(w, zc), key=lambda a: a.get_name())
        z = zl[s.get("pod", 0)] if zl and s["ziel"] != "editor" else (zl[-1] if zl else None)
        if z is None:
            st["fehler"].append("teile: kein Ziel")
            return True
        print(f"{TAG} teile {s['ziel']} {z.get_name()}")
        for c in z.get_components_by_class(unreal.SceneComponent):
            par = c.get_attach_parent()
            zeile = f"{c.get_name()} [{c.get_class().get_name()}] eltern={par.get_name() if par else None} sichtbar={c.is_visible()} rel={c.relative_location.x:.1f},{c.relative_location.y:.1f},{c.relative_location.z:.1f} s={c.relative_scale3d.x:.2f}"
            if isinstance(c, unreal.SkinnedMeshComponent):
                m = c.get_editor_property("skinned_asset") if hasattr(c, "skinned_asset") else c.get_editor_property("skeletal_mesh_asset")
                ld = c.get_editor_property("leader_pose_component")
                zeile += f" mesh={m.get_path_name() if m else None} leader={ld.get_name() if ld else None} mats=" + ",".join((x.get_name() if x else "-") for x in c.get_materials())
            if isinstance(c, unreal.GroomComponent):
                ga, gb = c.get_editor_property("groom_asset"), c.get_editor_property("binding_asset")
                zeile += f" groom={ga.get_name() if ga else None} bind={gb.get_name() if gb else None}"
                for m in c.get_materials():
                    if m is None:
                        continue
                    try:
                        zeile += f" | {m.get_name()} melanin={m.get_scalar_parameter_value('hairMelanin'):.2f} redness={m.get_scalar_parameter_value('hairRedness'):.2f}"
                    except Exception:  # noqa: BLE001
                        zeile += f" | {m.get_name()} (kein hairMelanin)"
            print(f"{TAG} teile   {zeile}")
            if isinstance(c, unreal.SkinnedMeshComponent) and s.get("masken"):
                for i, m in enumerate(c.get_materials()):
                    if m is None:
                        continue
                    pr = []
                    for pn in s["masken"]:
                        try:
                            t = m.get_texture_parameter_value(pn)
                            pr.append(f"{pn}={t.get_name() if t else None}")
                        except Exception:  # noqa: BLE001
                            pr.append(f"{pn}=?")
                    print(f"{TAG} teile     [{i}] {m.get_name()} parent={m.get_editor_property('parent').get_path_name() if hasattr(m, 'get_editor_property') and m.get_class().get_name().startswith('MaterialInstance') else '-'} " + " ".join(pr))
        return True
    if op == "sicht":   # Bauteil (Name) eines Ziels ein-/ausblenden (Fehlersuche am Hals): ziel, pod, teil, v
        if s["ziel"] == "editor":
            zc = unreal.load_asset("/Game/Ash/Characters/Player/Figur/BP_AshEditorFigur").generated_class()
        else:
            zc = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod").generated_class()
        zl = sorted(unreal.GameplayStatics.get_all_actors_of_class(w, zc), key=lambda a: a.get_name())
        z = zl[s.get("pod", 0)] if zl and s["ziel"] != "editor" else (zl[-1] if zl else None)
        for c in z.get_components_by_class(unreal.SceneComponent):
            if s["teil"] in c.get_name():
                c.set_visibility(bool(s["v"]), False)
                print(f"{TAG} sicht {c.get_name()} = {bool(s['v'])}")
        return True
    if op == "hals":   # Kamera-Nahbild vom Halsansatz: ziel "editor" (BP_AshEditorFigur) oder "lager" (pod = Nummer, nach Name sortiert), winkel 0 = von vorn, 90 = seitlich, dist (cm, 55), bone (neck_01), fov (40), dz (-4)
        import math
        if s["ziel"] == "editor":
            ac_ = unreal.load_asset("/Game/Ash/Characters/Player/Figur/BP_AshEditorFigur").generated_class()
            ziele = unreal.GameplayStatics.get_all_actors_of_class(w, ac_)
        else:
            pc_ = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod").generated_class()
            ziele = sorted(unreal.GameplayStatics.get_all_actors_of_class(w, pc_), key=lambda a: a.get_name())
        if not ziele:
            st["fehler"].append(f"hals: kein Ziel {s['ziel']}")
            return True
        z = ziele[s.get("pod", 0)] if s["ziel"] != "editor" else ziele[-1]
        cm = unreal.GameplayStatics.get_player_camera_manager(w, 0)
        if "ref" not in st:   # Blickrichtung der ersten Kamera merken (die Figur schaut zur Lobby-/Editor-Kamera)
            st["ref"] = cm.get_camera_location()
        bone = s.get("bone", "neck_01")
        hals = None
        for c in z.get_components_by_class(unreal.SkeletalMeshComponent):
            if c.get_editor_property("skeletal_mesh_asset") is not None and c.get_bone_index(bone) >= 0:
                hals = c.get_socket_location(bone)
                break
        if hals is None:
            st["fehler"].append(f"hals: Knochen {bone} fehlt an {z.get_name()}")
            return True
        hals = unreal.Vector(hals.x, hals.y, hals.z + s.get("dz", -4))
        dx, dy = st["ref"].x - hals.x, st["ref"].y - hals.y
        n = math.hypot(dx, dy) or 1.0
        dx, dy = dx / n, dy / n
        a = math.radians(s.get("winkel", 0))
        ex, ey = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
        d = s.get("dist", 55)
        pos = unreal.Vector(hals.x + ex * d, hals.y + ey * d, hals.z + 3)
        rot = unreal.MathLibrary.find_look_at_rotation(pos, hals)
        if "halskam" not in st:
            kams = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor)   # Spawnen ist aus Python im Play nicht frei: vorhandene Karten-Kamera (Gesicht, sonst irgendeine) im Play-Abbild verschieben
            if not kams:
                st["fehler"].append("hals: keine CameraActor in der Welt")
                return True
            st["halskam"] = ([k for k in kams if "Gesicht" in k.get_actor_label()] or kams)[0]
        kam = st["halskam"]
        kam.set_actor_location_and_rotation(pos, rot, False, True)
        kam.get_component_by_class(unreal.CameraComponent).set_editor_property("field_of_view", float(s.get("fov", 40)))
        unreal.GameplayStatics.get_player_controller(w, 0).set_view_target_with_blend(kam, 0.0)
        print(f"{TAG} hals {s['ziel']} {z.get_name()} {bone}=({hals.x:.0f},{hals.y:.0f},{hals.z:.0f}) winkel={s.get('winkel', 0)} kamera=({pos.x:.0f},{pos.y:.0f},{pos.z:.0f})")
        return True
    if op == "py":   # ed32: freier Code im Play-Abbild (w, st, unreal)
        try:
            exec(s["code"], {"w": w, "st": st, "unreal": unreal, "print": lambda *a: print(TAG, "py", *a)})
        except Exception as e:  # noqa: BLE001
            print(f"{TAG} py FEHLER {e.__class__.__name__}: {str(e)[:300]}")
        return True
    if op == "ende":
        st["ende"] = True
        return True
    raise RuntimeError(f"unbekannter Schritt {op}")


def tick(dt):
    try:
        innen(dt)
    except Exception as e:  # noqa: BLE001
        print(f"{TAG} FAILED: Fehler im Prüf-Tick: {e.__class__.__name__}: {e}")
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def innen(dt):
    st["t"] += dt
    if st.get("fertig"):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    w = welt()
    if w is None:
        if st["t"] > 60:
            raise RuntimeError("keine Play-Welt nach 60 s")
        return
    if REISE and not st.get("gereist"):
        if st["t"] > 4:
            pc = unreal.GameplayStatics.get_player_controller(w, 0)
            unreal.SystemLibrary.execute_console_command(w, "servertravel " + MAP.rsplit("/", 1)[1] + "?listen", pc)
            st["gereist"], st["t"] = True, 0.0
            print(f"{TAG} servertravel {MAP}")
        return
    if not st["gestartet"]:
        if not widgets(w, LOBBYMENU):
            if st["t"] > 60:
                raise RuntimeError("Hauptmenü nach 60 s nicht da")
            return
        st["gestartet"], st["ts"] = True, st["t"]
        print(f"{TAG} Hauptmenü steht nach {st['t']:.1f} s")
    if st.get("ende") or st["i"] >= len(PLAN["schritte"]):
        print(f"{TAG} " + ("PASSED" if not st["fehler"] else "FAILED: " + " | ".join(st["fehler"])))
        st["fertig"] = True
        les.editor_request_end_play()
        return
    s = PLAN["schritte"][st["i"]]
    if schritt(w, s):
        st["i"] += 1
        st["ts"] = st["t"]


subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
                  "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Cursor]::Position = New-Object System.Drawing.Point(5, 5)"],
                 creationflags=0x08000000)
r = unreal.ToolsetRegistry.execute_tool("EditorToolset.EditorAppToolset", "StartPIE", json.dumps({"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 2}}))
print(f"{TAG} StartPIE floating: {str(r.error) or 'ok'}")
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
