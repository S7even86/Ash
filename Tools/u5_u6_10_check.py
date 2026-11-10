# U5 u6.10 Bild (10.11. nachts, Mangel t): Schild und Prüfpunkt „Aussehen“ im Hof 14 der Testkarte als Bild – Spieler 3,5 m vor dem Schild,
# Blick darauf, Schulter-Sicht. Lädt L_AshTests selbst. Ergebnis: u6_10_schild.png, Log ASH-U6-10-CHECK PASSED|FAILED.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u6_10_check.py" --project Ash --timeout 60
import glob
import os
import shutil
import time
import unreal

TAG = "ASH-U6-10-CHECK"
QA = "H:/ASH/Saved/qa/u5"
SHOTS = "H:/ASH/Saved/Screenshots/WindowsEditor"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
welt_jetzt = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()
if not welt_jetzt.startswith("/Game/Ash/World/Maps/L_AshTests"):
    print(f"{TAG} lade L_AshTests (offen war {welt_jetzt})")
    unreal.EditorLoadingAndSavingUtils.load_map("/Game/Ash/World/Maps/L_AshTests")
cls = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter").generated_class()
st = {"t": 0.0, "ts": 0.0, "phase": "warten", "errs": []}
START = time.time()


def eigener(w):
    return next((ch for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if ch.is_locally_controlled()), None)


def actor(w, label):
    return next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == label), None)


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
    ws = unreal.EditorLevelLibrary.get_pie_worlds(False)
    if not ws or not eigener(ws[0]):
        if st["t"] > 90:
            raise RuntimeError("Welt/Spieler nach 90 s nicht bereit")
        return
    w = ws[0]
    ch = eigener(w)
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    if st["phase"] == "warten" and st["t"] > 5.0:
        schild = actor(w, "AshT_14_Aussehen_Schild")
        punkt = actor(w, "AshT_14_Aussehen_P")
        if not schild or not punkt:
            raise RuntimeError(f"Schild {bool(schild)} / Prüfpunkt {bool(punkt)} fehlt (u5_u6_10_testkarte.py zuerst)")
        ch.call_method("Set ViewMode", args=(False, True))
        ziel = schild.get_actor_location()
        richtung = schild.get_actor_forward_vector()                         # Vorderseite des Schilds (Bild 07:05 war von hinten, spiegelverkehrt)
        richtung.z = 0.0
        richtung = richtung.normal()
        stand = ziel + richtung * 350.0 + unreal.Vector(0.0, 0.0, 90.0)
        blick = unreal.MathLibrary.find_look_at_rotation(stand, ziel)
        ch.set_actor_location_and_rotation(stand, unreal.Rotator(0.0, 0.0, blick.yaw), False, True)
        pc.set_control_rotation(unreal.Rotator(0.0, 5.0, blick.yaw))
        print(f"{TAG} Schild bei {ziel}, Prüfpunkt {punkt.get_actor_location()}, Spieler {stand}")
        st["phase"], st["ts"] = "bild", st["t"]
    elif st["phase"] == "bild" and st["t"] - st["ts"] > 2.5:
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1920x1080")
        st["phase"], st["ts"] = "schluss", st["t"]
    elif st["phase"] == "schluss" and st["t"] - st["ts"] > 2.0:
        dateien = sorted((f for f in glob.glob(f"{SHOTS}/HighresScreenshot*.png") if os.path.getmtime(f) > START), key=os.path.getmtime)[-1:]
        for f in dateien:
            shutil.copy2(f, f"{QA}/u6_10_schild.png")
            print(f"{TAG} Bild {QA}/u6_10_schild.png")
        if not dateien:
            st["errs"].append("kein Bild")
        print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))
        st["phase"] = "ende"
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
