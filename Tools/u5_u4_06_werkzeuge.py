# U5 u4.6 (10.11.): Werkzeuge in der Ich-Sicht. Play, warten bis der eigene Spieler da ist, „Set ViewMode“(True, True), dann Steinaxt und
#   Schwert nacheinander ins Inventar („Add Item or Drop“) und in die Hand („Async Load Holdable“, Weg aus u5_u3_check_figur.py SCHRITT 04),
#   je ein Bild aus der Ich-Sicht nach 3 s: u4_06_axt.png, u4_06_schwert.png. Gemessen: Gehaltenes vorhanden, Abstand Hand–Gehaltenes,
#   Gehaltenes im Hauptpass (sichtbar), Kamera–Hand-Abstand (Hand im Bild: 30–110 cm vor der Kamera). Danach zurück in die Schulter-Sicht.
# Log: ASH-U4-06 PASSED | FAILED: … Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u4_06_werkzeuge.py" --project Ash --timeout 180
import glob
import os
import shutil
import time
import unreal

TAG = "ASH-U4-06"
QA = "H:/ASH/Saved/qa/u5"
SHOTS = "H:/ASH/Saved/Screenshots/WindowsEditor"
WAFFEN = (("axt", "Ash_Hatchet_Stone"), ("schwert", "Ash_Sword"))   # Zeilen in DT_ItemData (H:/ASH)
os.makedirs(QA, exist_ok=True)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
cls = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter").generated_class()
st = {"t": 0.0, "phase": "warten", "errs": [], "shots": [], "t0": None, "waffe": 0}
START = time.time()


def komp(ch, name):
    return next((c for c in ch.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None)


def eigener(w):
    return next((ch for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if ch.is_locally_controlled()), None)


def inventar(w, pawn):
    # UMPS: BPC_PlayerInventoryComponent sitzt am Spieler-Controller, nicht an der Figur (09.11.)
    for a in (pawn, unreal.GameplayStatics.get_player_controller(w, 0), pawn.get_editor_property("player_state")):
        inv = next((c for c in a.get_components_by_class(unreal.ActorComponent) if "InventoryComponent" in c.get_class().get_name()), None) if a else None
        if inv is not None:
            return inv
    return None


def in_die_hand(w, name, item):
    pawn = eigener(w)
    inv = inventar(w, pawn)
    if inv is None:
        st["errs"].append(f"{name}: kein Inventar-Bauteil")
        return
    try:
        inv.call_method("Add Item or Drop", args=(item, 1, unreal.Vector(0.0, 0.0, 0.0)))
    except Exception as e:  # noqa: BLE001
        st["errs"].append(f"{name}: Add Item or Drop fehlgeschlagen ({str(e)[:120]})")
        return
    liste = inv.get_editor_property("Inventory")
    idx = next((k for k, e in enumerate(liste) if item in e.export_text()), -1)
    if idx < 0:
        st["errs"].append(f"{name}: {item} nach dem Hinzufügen nicht im Inventar")
        return
    try:
        inv.call_method("Async Load Holdable", args=(idx, inv))
    except Exception as e:  # noqa: BLE001
        st["errs"].append(f"{name}: Async Load Holdable fehlgeschlagen ({str(e)[:120]})")
        return
    print(f"{TAG} {name}: {item} auf Platz {idx} in die Hand")


def messen(w, name):
    pawn = eigener(w)
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    kam = pc.player_camera_manager.get_camera_location()
    body = komp(pawn, "BodyMesh")
    hand = body.get_socket_location("hand_r")
    try:
        held = pawn.get_editor_property("Holdable Actor")
    except Exception:  # noqa: BLE001
        held = None
    m = {"gehalten": held.get_class().get_name() if held else None,
         "hand_gehalten": round((held.get_actor_location() - hand).length(), 0) if held else None,
         "kamera_hand": round((kam - hand).length(), 0),
         "gehalten_sichtbar": [c.is_visible() and c.get_editor_property("render_in_main_pass") for c in held.get_components_by_class(unreal.PrimitiveComponent)] if held else None,
         "fov": round(pc.player_camera_manager.get_fov_angle(), 1)}
    print(f"{TAG} {name}: {m}")
    if not held:
        st["errs"].append(f"{name}: nichts in der Hand (Holdable Actor leer)")
    elif m["hand_gehalten"] > 40:
        st["errs"].append(f"{name}: Gehaltenes {m['hand_gehalten']} cm von der Hand")
    elif not all(m["gehalten_sichtbar"]):
        st["errs"].append(f"{name}: Gehaltenes nicht im Hauptpass")
    if not 30 <= m["kamera_hand"] <= 110:
        st["errs"].append(f"{name}: Hand {m['kamera_hand']} cm von der Kamera (erwartet 30–110)")


def tick(dt):
    try:
        tick_innen(dt)
    except Exception as e:  # noqa: BLE001
        print(f"{TAG} FAILED: Fehler im Prüf-Tick: {e.__class__.__name__}: {e}")
        st["phase"] = "ende"
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def tick_innen(dt):
    st["t"] += dt
    if st["phase"] == "ende":
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    welten = unreal.EditorLevelLibrary.get_pie_worlds(False)
    if st["t0"] is None:
        if welten and all(eigener(w) for w in welten):
            st["t0"] = st["t"]
            print(f"{TAG} Welten bereit nach {st['t']:.1f} s: {len(welten)}")
        elif st["t"] > 90.0:
            raise RuntimeError("Welten/Spieler nach 90 s nicht bereit")
        return
    tz = st["t"] - st["t0"]
    w = welten[0]
    if st["phase"] == "warten" and tz > 3.0:
        eigener(w).call_method("Set ViewMode", args=(True, True))
        st["phase"], st["ts"] = "ich", st["t"]
    elif st["phase"] == "ich" and st["t"] - st["ts"] > 1.5:          # Kamera-Überblendung abwarten
        st["phase"], st["ts"] = "greifen", st["t"]
    elif st["phase"] == "greifen":
        if st["waffe"] >= len(WAFFEN):
            eigener(w).call_method("Set ViewMode", args=(False, True))
            st["phase"], st["ts"] = "schluss", st["t"]
            return
        name, item = WAFFEN[st["waffe"]]
        in_die_hand(w, name, item)
        st["phase"], st["ts"] = "halten", st["t"]
    elif st["phase"] == "halten" and st["t"] - st["ts"] > 3.0:
        name = WAFFEN[st["waffe"]][0]
        messen(w, name)
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1920x1080")
        st["shots"].append(name)
        st["waffe"] += 1
        st["phase"], st["ts"] = "bild", st["t"]
    elif st["phase"] == "bild" and st["t"] - st["ts"] > 0.5:         # HighResShot greift erst im nächsten Bild
        st["phase"] = "greifen"
    elif st["phase"] == "schluss" and st["t"] - st["ts"] > 1.5:
        dateien = sorted((f for f in glob.glob(f"{SHOTS}/HighresScreenshot*.png") if os.path.getmtime(f) > START), key=os.path.getmtime)[-len(st["shots"]):]
        for f, n in zip(dateien, st["shots"]):
            shutil.copy2(f, f"{QA}/u4_06_{n}.png")
            print(f"{TAG} Bild {QA}/u4_06_{n}.png")
        print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))
        st["phase"] = "ende"
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
