# U5 u6.5c (10.11. nachts): Play-Prüfung des Creator-Bands in der Lobby. L_AshLobby laden, Play (1 Fenster), warten bis das Lager-Band
#   (WBP_AshLager) steht: Bild u6_05_lager.png (6 Einträge, Appearance), dann Eintrag 4 bestätigen → WBP_AshCharacterPick im SecondaryMenu:
#   Bild u6_05_band.png; FensterWechsel(0, Kopf, +1): Bild u6_05_kopf2.png; Wert-Text von FVal0 vorher/nachher und Code am AC_AshFigur des Pods;
#   FensterZurueck schließt. Log: ASH-U6-05c PASSED | FAILED: …   Bilder nach H:/ASH/Saved/qa/u5/.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u6_05c_check.py" --project Ash --timeout 240
import glob
import os
import shutil
import time
import sys
import unreal

TAG = "ASH-U6-05c"
QA = "H:/ASH/Saved/qa/u5"
SHOTS = "H:/ASH/Saved/Screenshots/WindowsEditor"
os.makedirs(QA, exist_ok=True)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
try:   # ein Play-Fenster (u3 Koop stellte 2 ein)
    ps = unreal.get_default_object(unreal.LevelEditorPlaySettings)
    if ps.get_editor_property("play_number_of_clients") != 1:
        ps.set_editor_property("play_number_of_clients", 1)
        print(f"{TAG} PlayNumberOfClients -> 1")
except Exception as e:  # noqa: BLE001
    print(f"{TAG} Hinweis: PlayNumberOfClients nicht gesetzt ({str(e)[:80]})")
unreal.EditorLoadingAndSavingUtils.load_map("/Game/Ash/World/Maps/L_AshLobby")
LAGER = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshLager").generated_class()
PICK = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick").generated_class()
AC = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur").generated_class()
LOBBYMENU = unreal.load_asset("/Game/Ash/UI/Lobby/W_LobbyMenu").generated_class()
COOP = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshCoop").generated_class()
st = {"t": 0.0, "phase": "warten", "errs": [], "shots": [], "t0": None, "ts": 0.0, "val0": None}
START = time.time()


def welt():
    # Gast-Welt (letztes Play-Fenster „Client 1“); Übergangswelt „Untitled“ beim Netz-Beitritt ausgelassen. Nicht festhalten: die Fassung mit
    # fester Welt scheiterte (02:55), die dynamische Wahl je Tick lief viermal durch (02:06–02:44).
    ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False) if x.get_name().startswith("L_Ash")]
    return ws[-1] if ws else None


def widgets(w, cls):
    # nur lebende, eingehängte Widgets (nach RemoveFromParent bleibt das Objekt bis zur Speicherbereinigung in der Liste)
    return [x for x in unreal.WidgetLibrary.get_all_widgets_of_class(w, cls, False) if x.is_in_viewport() or x.get_parent() is not None]


GROESSE = next((a for a in sys.argv if "x" in a and a.replace("x", "").isdigit()), None)   # z. B. 1280x720: Client-Fenster vor den Bildern umstellen (Mangel d, Bandgrößen)
SUFFIX = f"_{GROESSE.split('x')[0]}" if GROESSE else ""


def groesse_setzen():
    import subprocess
    b, h = GROESSE.split("x")
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", "G:/Game/Tools/pie_fenster_groesse.ps1", b, h, "NetMode"], creationflags=0x08000000)
    print(f"{TAG} Fenstergröße {GROESSE} angestoßen")


def schuss(w, name):
    # HighResShot und „Shot showui“ nehmen im Play-Fenster keine Oberfläche mit (10.11.) → Windows-Bild des PIE-Fensters über pie_fenster_bild.ps1
    import subprocess
    ziel = f"{QA}/{'u6_02_' if name.startswith('code_') else 'u6_05_'}{name}{SUFFIX}.png"
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", "G:/Game/Tools/pie_fenster_bild.ps1", ziel, "NetMode"],   # einziges Play-Fenster: Client 1 (Gast-Welt)
                     creationflags=0x08000000)   # nicht warten (Editor-Thread), keine Konsole; Bild liegt nach ~1 s unter QA
    print(f"{TAG} Bild {name} angestoßen -> {ziel}")
    st["shots"].append(name)


def figur_assets(ac):
    out = {}
    try:
        f = ac.get_editor_property("Face")
        out["face"] = f.get_skeletal_mesh_asset().get_name() if f and f.get_skeletal_mesh_asset() else None
        for n in ("Hair", "Beard", "Brows"):
            g = ac.get_editor_property(n)
            ga = g.get_editor_property("groom_asset") if g else None
            out[n.lower()] = ga.get_name() if ga else None
    except Exception as e:  # noqa: BLE001
        out["fehler"] = str(e)[:80]
    return out


def fval0(fenster):
    try:
        return str(fenster.get_editor_property("FVal0").get_text())
    except Exception as e:  # noqa: BLE001
        return f"? {str(e)[:40]}"


def tick(dt):
    try:
        innen(dt)
    except Exception as e:  # noqa: BLE001
        print(f"{TAG} FAILED: Fehler im Prüf-Tick: {e.__class__.__name__}: {e}")
        st["phase"] = "ende"
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def innen(dt):
    st["t"] += dt
    if st["phase"] == "ende":
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    w = welt()
    if w is None:
        if st["t"] > 60:
            raise RuntimeError("keine Play-Welt nach 60 s")
        return
    if st["phase"] == "warten":
        lager = widgets(w, LAGER)
        if not lager and widgets(w, LOBBYMENU) and st["t"] - st["ts"] > 3.0:
            # im Play auf L_AshLobby steht nur das Hauptmenü; das Lager legt WBP_AshCoop.LagerAuf an (Weg Koop → Start). Python kann keine
            # Widgets anlegen → Hauptmenü KoopAuf rufen, dann LagerAuf am Koop-Fenster (Sitzungs-Update schlägt offline fehl, das Lager kommt trotzdem)
            if not st.get("koop_auf"):
                lob = widgets(w, LOBBYMENU)[0]
                lob.get_editor_property("AshMain").call_method("KoopAuf")
                st["koop_auf"], st["ts"] = True, st["t"]
                print(f"{TAG} Hauptmenü → KoopAuf")
                return
            koop = widgets(w, COOP)
            if koop and not st.get("lager_auf") and st["t"] - st["ts"] > 1.0:
                koop[0].call_method("LagerAuf")
                st["lager_auf"], st["ts"] = True, st["t"]
                print(f"{TAG} Koop → LagerAuf")
                return
            if st.get("lager_auf") and st["t"] - st["ts"] > 15:
                raise RuntimeError("Lager nach LagerAuf nicht da")
            return
        if lager:
            st["t0"] = st["t"]
            n = lager[0].get_editor_property("Liste").get_children_count()
            print(f"{TAG} Lager steht nach {st['t']:.1f} s, Einträge: {n}")
            if n != 6:
                st["errs"].append(f"Lager hat {n} Einträge statt 6")
            st["phase"], st["ts"] = "lager_bild", st["t"]
        elif st["t"] > 60:
            raise RuntimeError("Lager-Band nach 60 s nicht da")
    elif st["phase"] == "lager_bild" and st["t"] - st["ts"] > 1.0:
        if GROESSE:
            groesse_setzen()
        schuss(w, "lager")
        st["phase"], st["ts"] = "oeffnen", st["t"]
    elif st["phase"] == "oeffnen" and st["t"] - st["ts"] > 0.5:
        lager = widgets(w, LAGER)[0]
        for _ in range(8):                       # Auswahl ist nicht von außen setzbar → Schritt(+1), bis 4 = Appearance (Gast überspringt 0 und 3)
            if lager.get_editor_property("Auswahl") == 4:
                break
            lager.call_method("Schritt", args=(1,))
        print(f"{TAG} Lager-Auswahl jetzt {lager.get_editor_property('Auswahl')}")
        if lager.get_editor_property("Auswahl") != 4:         # das Lager folgt im Tick dem Mauszeiger; 5 = Zurück = disconnect beim Gast (02:58: Play-Ende)
            st["errs"].append(f"Lager-Auswahl {lager.get_editor_property('Auswahl')} statt 4 – nicht bestätigt")
            st["phase"], st["ts"] = "schluss", st["t"]
            return
        lager.call_method("Bestaetigen")
        st["phase"], st["ts"] = "band", st["t"]
    elif st["phase"] == "band" and st["t"] - st["ts"] > 2.0:
        fen = widgets(w, PICK)
        if not fen:
            st["errs"].append("Creator-Band nach Appearance nicht geöffnet")
            st["phase"], st["ts"] = "schluss", st["t"]
            return
        f = fen[0]
        st["val0"] = fval0(f)
        pod = f.get_editor_property("Pod")
        ac = f.get_editor_property("Figur")
        code = list(ac.get_editor_property("AshFigurCode")) if ac else None
        print(f"{TAG} Band offen: Pod {pod.get_actor_label() if pod else None}, AC {ac.get_name() if ac else None}, Code {code}, FVal0 '{st['val0']}'")
        if not pod:
            st["errs"].append("kein Pod gefunden")
        if not ac:
            st["errs"].append("kein AC_AshFigur am Pod")
        if not st["val0"] or "MISSING" in st["val0"].upper() or st["val0"].startswith("?"):
            st["errs"].append(f"FVal0 zeigt '{st['val0']}'")
        schuss(w, "band")
        st["phase"], st["ts"] = "wechsel", st["t"]
    elif st["phase"] == "wechsel" and st["t"] - st["ts"] > 2.0:
        f = widgets(w, PICK)[0]
        f.call_method("FensterWechsel", args=(0, "Kopf", 1))
        st["phase"], st["ts"] = "kopf2", st["t"]
    elif st["phase"] == "kopf2" and st["t"] - st["ts"] > 1.5:
        f = widgets(w, PICK)[0]
        v = fval0(f)
        ac = f.get_editor_property("Figur")
        code = list(ac.get_editor_property("AshFigurCode")) if ac else None
        face = ac.get_editor_property("Face") if ac else None
        mesh = face.get_skeletal_mesh_asset().get_name() if face and face.get_skeletal_mesh_asset() else None
        print(f"{TAG} nach ‹›: FVal0 '{v}', Code {code}, Pod-Gesicht {mesh}")
        if v == st["val0"]:
            st["errs"].append(f"FVal0 unverändert nach Wechsel ('{v}')")
        if code and code[0] != 1:
            st["errs"].append(f"Code[0] = {code[0]} statt 1")
        schuss(w, "kopf2")
        st["phase"], st["ts"] = "gesicht", st["t"]
    elif st["phase"] == "gesicht" and st["t"] - st["ts"] > 1.0:
        f = widgets(w, PICK)[0]
        f.call_method("FensterGesicht", args=(True,))
        kam = f.get_editor_property("Kamera")
        print(f"{TAG} Gesicht an: Kamera {kam.get_actor_location() if kam else None}, Sicht {unreal.GameplayStatics.get_player_controller(w, 0).player_camera_manager.get_camera_location()}")
        if not kam:
            st["errs"].append("keine Creator-Kamera (Bühne)")
        st["phase"], st["ts"] = "gesicht_bild", st["t"]
    elif st["phase"] == "gesicht_bild" and st["t"] - st["ts"] > 3.0:          # Fensterkopie startet erst nach ~1 s PowerShell-Anlauf: länger warten, sonst Bild mitten in der Kamerafahrt (10.11. 05:50)
        schuss(w, "gesicht")
        st["phase"], st["ts"] = "wimpern_an", st["t"]
    elif st["phase"] == "wimpern_an" and st["t"] - st["ts"] > 3.5:          # erst nach der Fensterkopie „gesicht“ umstellen: die Kopie hinkt ~3 s (PowerShell-Anlauf), sonst zeigt „gesicht“ schon den Zoom (10.11. 06:00)
        f = widgets(w, PICK)[0]
        kam = f.get_editor_property("Kamera")                               # Wimpern-Nahbild (Überwacher, Schritt-8-Nachlieferung): dieselbe Kamera, Blickfeld 10, Blick auf die Augen
        pod = f.get_editor_property("Pod")
        face = next((c for c in pod.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_skeletal_mesh_asset() and "FaceMesh" in c.get_skeletal_mesh_asset().get_name()), None) if pod else None
        if kam and face:
            augen = face.get_socket_location("head") + unreal.Vector(0.0, 0.0, 8.0)
            kam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(kam.get_actor_location(), augen), False)
            kam.camera_component.set_editor_property("field_of_view", 10.0)
        st["phase"], st["ts"] = "wimpern", st["t"]
    elif st["phase"] == "wimpern" and st["t"] - st["ts"] > 1.5:
        schuss(w, "wimpern")
        st["phase"], st["ts"] = "wimpern_aus", st["t"]
    elif st["phase"] == "wimpern_aus" and st["t"] - st["ts"] > 4.0:          # Zoom erst nach der Kopie zurücknehmen
        kam = widgets(w, PICK)[0].get_editor_property("Kamera")
        if kam:
            kam.camera_component.set_editor_property("field_of_view", 30.0)
        st["phase"], st["ts"] = "code_a", st["t"]
    elif st["phase"] == "code_a" and st["t"] - st["ts"] > 2.0:
        # Wirk-Beleg u6.2 (Überwacher 02:00): zwei Codes direkt am Bauteil anwenden, je Nahbild von vorn
        f = widgets(w, PICK)[0]
        f.get_editor_property("Figur").call_method("FigurAnwenden", args=([0] * 18,))
        f.call_method("FensterAnzeigen")                       # Band-Werte nachziehen (aq: direkter Aufruf am Bauteil ließ die Anzeige stehen)
        st["phase"], st["ts"] = "code_a_bild", st["t"]
    elif st["phase"] == "code_a_bild" and st["t"] - st["ts"] > 2.5:
        ac = widgets(w, PICK)[0].get_editor_property("Figur")
        print(f"{TAG} Code A {list(ac.get_editor_property('AshFigurCode'))}: {figur_assets(ac)}")
        schuss(w, "code_a")
        st["phase"], st["ts"] = "code_b", st["t"]
    elif st["phase"] == "code_b" and st["t"] - st["ts"] > 2.0:
        f = widgets(w, PICK)[0]
        f.get_editor_property("Figur").call_method("FigurAnwenden", args=([1, 3, 5, 4, 3, 1, 1, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],))   # K2, Haut 4, Haar Layered, Haarfarbe 5, Bart Full, Brauen Dense, Augen 2; ohne Alter/Schmutz (ar: Fleckenmuster getrennt belegen)
        f.call_method("FensterAnzeigen")
        st["phase"], st["ts"] = "code_b_bild", st["t"]
    elif st["phase"] == "code_b_bild" and st["t"] - st["ts"] > 2.5:
        ac = widgets(w, PICK)[0].get_editor_property("Figur")
        za = figur_assets(ac)
        print(f"{TAG} Code B {list(ac.get_editor_property('AshFigurCode'))}: {za} | Band Head-Zeile: '{fval0(widgets(w, PICK)[0])}'")
        if fval0(widgets(w, PICK)[0]) != "Head 2":
            st["errs"].append(f"Band zeigt nach Code B '{fval0(widgets(w, PICK)[0])}' statt Head 2 (aq)")
        if za.get("face") == "SKM_MH_Ash_M_K1_FaceMesh":
            st["errs"].append("Code B: Gesicht blieb K1")
        schuss(w, "code_b")
        st["phase"], st["ts"] = "zurueck", st["t"]
    elif st["phase"] == "zurueck" and st["t"] - st["ts"] < 2.5:
        return                                               # Fensterkopie braucht ~1 s; erst danach Back (sonst zeigt das Bild die Rückblende)
    elif st["phase"] == "zurueck" and st["t"] - st["ts"] > 0.5:
        f = widgets(w, PICK)[0]
        lager = widgets(w, LAGER)
        if lager and lager[0].is_visible():
            st["errs"].append("Lager-Band während des Creators sichtbar")
        f.call_method("FensterZurueck")                          # nach Änderungen → Rückfrage „Discard changes?“ (u6.7)
        st["phase"], st["ts"] = "frage", st["t"]
    elif st["phase"] == "frage" and st["t"] - st["ts"] > 0.8:
        f = widgets(w, PICK)
        if not f:
            st["errs"].append("Band nach Back ohne Rückfrage geschlossen (Geaendert war gesetzt)")
            st["phase"], st["ts"] = "schluss", st["t"]
            return
        frage = f[0].get_editor_property("Frage")
        if not frage or not frage.is_visible():
            st["errs"].append("Rückfrage nach Back nicht sichtbar")
        schuss(w, "frage")
        st["phase"], st["ts"] = "verwerfen", st["t"]
    elif st["phase"] == "verwerfen" and st["t"] - st["ts"] > 2.0:
        widgets(w, PICK)[0].call_method("FensterVerwerfen")
        st["phase"], st["ts"] = "zu", st["t"]
    elif st["phase"] == "zu" and st["t"] - st["ts"] > 1.5:
        if widgets(w, PICK):
            st["errs"].append("Band nach Verwerfen noch offen")
        lager = widgets(w, LAGER)
        if not lager or not lager[0].is_visible():
            st["errs"].append("Lager-Band nach dem Schließen nicht wieder sichtbar")
        ac = None
        st["phase"], st["ts"] = "schluss", st["t"]
    elif st["phase"] == "schluss" and st["t"] - st["ts"] > 1.0:
        print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))
        st["phase"] = "ende"
        les.editor_request_end_play()


# Vor dem Play: das Band muss kompilieren, sonst hält ein modaler Dialog „Blueprint Asset Compilation Error“ den Editor an (10.11. 02:31)
_bp = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
unreal.BlueprintEditorLibrary.compile_blueprint(_bp)
if "ERROR" in str(_bp.get_editor_property("status")).upper():
    raise RuntimeError(f"{TAG}: WBP_AshCharacterPick kompiliert nicht ({_bp.get_editor_property('status')}) – kein Play")
import subprocess
subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
                  "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Cursor]::Position = New-Object System.Drawing.Point(5, 5)"],
                 creationflags=0x08000000)   # Mauszeiger in die Ecke: das Lager-Band wählt per Hover, „Zurück“ beim Gast trennt die Verbindung
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
