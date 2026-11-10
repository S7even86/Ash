# U5 u4 Prüfung (trocken vorbereitet 09.11. nachts, nicht gelaufen; aus check_first_person.py für UMPS/H:\ASH): Play, warten bis Welten und
# Spieler da sind, Schulter-Sicht messen, per „Set ViewMode“(True, True) in die Ich-Sicht, 0,5 s später messen, zurück, messen.
#   Ich-Sicht: Kamera höchstens 12 cm von der Augenmitte (FACIAL_L/R_Eye der Gesichts-Komponente); Gesicht + Grooms owner_no_see, cast_hidden_shadow;
#   Blickfeld 90 ± 1; Träger „Mesh“ nicht im Hauptpass (kein Arm-Modell, u4.4); Blick −80°: Kamera über den Füßen (ball-Sockel im Bild = Kamera
#   höchstens 40 cm vor den Füßen). Schulter-Sicht danach: owner_no_see aus, Arm > 100. Koop (2 Welten): fremde Figur zeigt Kopf (owner_no_see egal,
#   sie ist nicht Besitzer) – geprüft wird, dass die fremde Figur Gesicht + Grooms sichtbar hat (is_visible, render_in_main_pass).
# Bilder: u4_ichsicht_1.png (Ich-Sicht geradeaus), u4_ichsicht_45.png (−45°), u4_ichsicht_unten.png (−80°), u4_schulter.png. Log: ASH-U4-CHECK PASSED | FAILED: …
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u4_check.py" --project Ash --timeout 180
import glob
import os
import shutil
import time
import unreal

TAG = "ASH-U4-CHECK"
QA = "H:/ASH/Saved/qa/u5"
SHOTS = "H:/ASH/Saved/Screenshots/WindowsEditor"
os.makedirs(QA, exist_ok=True)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
cls = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter").generated_class()
st = {"t": 0.0, "phase": "warten", "errs": [], "shots": [], "t0": None}
START = time.time()


def komp(ch, name):
    return next((c for c in ch.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None)


def gesicht(ch):
    return next((c for c in ch.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_skeletal_mesh_asset() and "FaceMesh" in c.get_skeletal_mesh_asset().get_name()), None)


def kopfteile(ch):
    f = gesicht(ch)
    return ([f] if f else []) + list(ch.get_components_by_class(unreal.GroomComponent))


def eigener(w):
    return next((ch for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if ch.is_locally_controlled()), None)


def messen(w, name):
    ch = eigener(w)
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    f = gesicht(ch)
    kam = pc.player_camera_manager.get_camera_location()
    body = komp(ch, "BodyMesh")
    augen = body.get_socket_location("AshEyes") if body and body.does_socket_exist("AshEyes") else None   # Sockel aus u4.2 (Gesichts-Sockel FACIAL_* liefern den Komponentenursprung, 10.11.)
    teile = kopfteile(ch)
    boom = komp(ch, "CameraBoom")
    fov = pc.player_camera_manager.get_fov_angle()
    traeger = komp(ch, "Mesh") or komp(ch, "CharacterMesh0")      # Träger heißt CharacterMesh0 (10.11.)
    m = {"kamera_augen": round((kam - augen).length(), 1) if augen else None,
         "owner_no_see": [t.get_editor_property("owner_no_see") for t in teile],
         "hidden_shadow": [t.get_editor_property("cast_hidden_shadow") for t in teile],
         "fov": round(fov, 1), "arm": round(boom.get_editor_property("target_arm_length"), 0) if boom else None,
         "traeger_hauptpass": traeger.get_editor_property("render_in_main_pass") if traeger else None,
         "fuesse": round(min(kam.z - body.get_socket_location(b).z for b in ("ball_l", "ball_r")), 0),
         "kopf_z": round(kam.z - body.get_socket_location("head").z, 0),
         "vorn": round(ch.get_actor_transform().inverse_transform_location(kam).x, 0),   # u4.8: Kamera höchstens EyeMaxForward (30 cm) vor der Figurenmitte
         "offset": str(boom.get_editor_property("target_offset")) if boom else None,
         "figur_tick": [(c.get_name(), c.is_component_tick_enabled()) for c in ch.get_components_by_class(unreal.ActorComponent) if "Figur" in c.get_name() or "Figur" in c.get_class().get_name()],
         "pitch": round(pc.player_camera_manager.get_camera_rotation().pitch, 0),
         "kamera_pitch": round(komp(ch, "FollowCamera").get_world_rotation().pitch, 0) if komp(ch, "FollowCamera") else None}
    kams = [(c.get_name(), c.is_active(), round(c.get_world_rotation().pitch, 0), round((c.get_world_location() - kam).length(), 0), c.get_attach_parent().get_name() if c.get_attach_parent() else None, str(c.get_attach_socket_name())) for c in ch.get_components_by_class(unreal.CameraComponent)]
    m["kameras"] = kams   # (Name, aktiv, Neigung, Abstand zur Sicht-Kamera, Eltern, Sockel) – welche Kamera liefert das Bild? (10.11.)
    print(f"{TAG} {name}: {m}")
    return m


def schuss(w, name):
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    print(f"{TAG} Bild {name}: Kamera-Neigung {round(pc.player_camera_manager.get_camera_rotation().pitch, 0)}°, Höhe {round(pc.player_camera_manager.get_camera_location().z, 0)}, Zeit {time.time() - START:.1f} s")
    unreal.SystemLibrary.execute_console_command(w, "HighResShot 1920x1080")
    st["shots"].append(name)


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
        eigener(w).call_method("Set ViewMode", args=(False, True))          # erst sauber in die Schulter-Sicht
        st["phase"] = "schulter"
    elif st["phase"] == "schulter" and tz > 5.0:
        m = messen(w, "Schulter vorher")
        if any(m["owner_no_see"]):
            st["errs"].append("Schulter-Sicht: Kopfteile owner_no_see")
        schuss(w, "schulter")
        st["phase"], st["ts"] = "schulter_bild", st["t"]
    elif st["phase"] == "schulter_bild" and st["t"] - st["ts"] > 0.4:   # HighResShot greift erst im nächsten Bild → Zustand erst danach ändern
        eigener(w).call_method("Set ViewMode", args=(True, True))
        st["phase"], st["ts"] = "ich", st["t"]
    elif st["phase"] == "ich" and st["t"] - st["ts"] > 1.5:        # 1,5 s: Kamera-Überblendung von UMPS abwarten (10.11.)
        m = messen(w, "Ich-Sicht")
        if not all(m["owner_no_see"]):                        # Diagnose 10.11.: Funktion direkt rufen → greift sie, liegt es am Einhängen in Set ViewMode
            try:
                eigener(w).call_method("AshHeadForOwner", args=(True,))
                m2 = messen(w, "Ich-Sicht nach direktem AshHeadForOwner(True)")
            except Exception as e:  # noqa: BLE001
                print(f"{TAG} Diagnose: AshHeadForOwner nicht aufrufbar: {str(e)[:160]}")
        if m["kamera_augen"] is None or m["kamera_augen"] > 12:
            st["errs"].append(f"Kamera {m['kamera_augen']} cm von den Augen (Soll ≤ 12)")
        if not all(m["owner_no_see"]):
            st["errs"].append(f"Kopfteile nicht owner_no_see: {m['owner_no_see']}")
        if not all(m["hidden_shadow"]):
            st["errs"].append(f"Kopfteile ohne cast_hidden_shadow: {m['hidden_shadow']}")
        if abs(m["fov"] - 85) > 1 and abs(m["fov"] - 90) > 1:     # UMPS: Ich-Sicht = Video-Blickfeld × 0,85 (100 → 85); Soll 90 aus Ash offen → STAND Frage (10.11.)
            st["errs"].append(f"Blickfeld {m['fov']} (UMPS 85 oder Ash 90 erwartet)")
        if m["kopf_z"] is not None and abs(m["kopf_z"]) > 15:
            st["errs"].append(f"Kamera {m['kopf_z']} cm über dem Kopfknochen (Soll etwa +6)")
        if m["traeger_hauptpass"]:
            st["errs"].append("Träger Mesh im Hauptpass (Arm-Modell sichtbar, u4.4)")
        if abs(m["pitch"]) > 15 or (m["kamera_pitch"] is not None and abs(m["kamera_pitch"]) > 15):
            st["errs"].append(f"Blick geradeaus hat Neigung {m['pitch']}°/Kamera {m['kamera_pitch']}° (Sockel-Drehung, u4.2b)")
        schuss(w, "ichsicht_1")
        st["phase"], st["ts"] = "ich_bild", st["t"]
    elif st["phase"] == "ich_bild" and st["t"] - st["ts"] > 0.4:
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        rot = pc.get_control_rotation()
        pc.set_control_rotation(unreal.Rotator(0.0, -45.0, rot.yaw))
        st["phase"], st["ts"] = "halb", st["t"]
    elif st["phase"] == "halb" and st["t"] - st["ts"] > 1.0:
        m = messen(w, "Ich-Sicht −45°")
        if m["vorn"] > 32:
            st["errs"].append(f"Blick −45°: Kamera {m['vorn']} cm vor der Figurenmitte (Soll ≤ 30, u4.8)")
        schuss(w, "ichsicht_45")
        st["phase"], st["ts"] = "halb_bild", st["t"]
    elif st["phase"] == "halb_bild" and st["t"] - st["ts"] > 0.4:
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        pc.set_control_rotation(unreal.Rotator(0.0, -80.0, pc.get_control_rotation().yaw))
        st["phase"], st["ts"] = "unten", st["t"]
    elif st["phase"] == "unten" and st["t"] - st["ts"] > 1.0:
        m = messen(w, "Ich-Sicht −80°")
        if m["fuesse"] is not None and m["fuesse"] < 40:
            st["errs"].append(f"Blick nach unten: Kamera nur {m['fuesse']} cm über den Füßen (Blick ins Hemd?)")
        if m["vorn"] > 32:
            st["errs"].append(f"Blick −80°: Kamera {m['vorn']} cm vor der Figurenmitte (Soll ≤ 30, u4.8)")
        schuss(w, "ichsicht_unten")
        st["phase"], st["ts"] = "unten_bild", st["t"]
    elif st["phase"] == "unten_bild" and st["t"] - st["ts"] > 0.4:
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        pc.set_control_rotation(unreal.Rotator(0.0, 0.0, pc.get_control_rotation().yaw))
        eigener(w).call_method("Set ViewMode", args=(False, True))
        st["phase"], st["ts"] = "zurueck", st["t"]
    elif st["phase"] == "zurueck" and st["t"] - st["ts"] > 0.7:
        m = messen(w, "Schulter nachher")
        if any(m["owner_no_see"]):
            st["errs"].append("Schulter-Sicht nachher: Kopfteile noch owner_no_see")
        if m["arm"] is not None and m["arm"] < 100:
            st["errs"].append(f"Schulter-Sicht nachher: Arm {m['arm']}")
        for wx in welten[1:]:                                     # Koop: fremde Figur zeigt Kopf und Haar
            for ch in unreal.GameplayStatics.get_all_actors_of_class(wx, cls):
                if not ch.is_locally_controlled():
                    unsichtbar = [t.get_name() for t in kopfteile(ch) if not t.is_visible() or not t.get_editor_property("render_in_main_pass")]
                    if unsichtbar:
                        st["errs"].append(f"Mitspieler sieht Kopfteile nicht: {unsichtbar}")
        st["phase"], st["ts"] = "schluss", st["t"]
    elif st["phase"] == "schluss" and st["t"] - st["ts"] > 1.5:
        dateien = sorted((f for f in glob.glob(f"{SHOTS}/HighresScreenshot*.png") if os.path.getmtime(f) > START), key=os.path.getmtime)[-len(st["shots"]):]
        for f, n in zip(dateien, st["shots"]):
            shutil.copy2(f, f"{QA}/u4_{n}.png")
            print(f"{TAG} Bild {QA}/u4_{n}.png")
        print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))
        st["phase"] = "ende"
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
