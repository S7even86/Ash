# U5 u3 Prüfung Spiegel-Ecke (10.11.): Play, warten bis Spieler da, Schulter-Sicht, eigene Figur (Wirt) auf den Prüfpunkt AshT_14_Figur_P
# stellen, Sicht nacheinander auf die drei Kameras AshT_14_Kamera_vorn/seitlich/hinten schalten (Set View Target), je ein Bild, dabei
# prüfen, ob Gesicht und Grooms der eigenen Figur noch sichtbar/gezeichnet sind (UMPS blendet Kopfteile bei der eigenen Kamera aus –
# bei fremdem Sichtziel hoffentlich nicht). Bilder u3_08_spiegel_vorn/seitlich/hinten.png (1920×1080). Log: ASH-U3-SPIEGEL PASSED | FAILED
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_check_spiegel.py" --project Ash --timeout 120
import glob
import os
import shutil
import time
import unreal

TAG = "ASH-U3-SPIEGEL"
QA = "H:/ASH/Saved/qa/u5"
SHOTS = "H:/ASH/Saved/Screenshots/WindowsEditor"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
cls = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter").generated_class()
KAMERAS = ("vorn", "seitlich", "hinten", "wimpern")   # wimpern = Kamera vorn mit Blickfeld 8 auf den Kopf (Überwacher: Wimpern-Nahbild, 10.11.)
st = {"t": 0.0, "t0": None, "phase": "warten", "i": 0, "errs": [], "shots": []}
START = time.time()


def eigener(w):
    return next((ch for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if ch.is_locally_controlled()), None)


def gesicht(ch):
    return next((c for c in ch.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_skeletal_mesh_asset() and "FaceMesh" in c.get_skeletal_mesh_asset().get_name()), None)


def actor(w, label):
    return next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == label), None)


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
        if welten and eigener(welten[0]):
            st["t0"] = st["t"]
        elif st["t"] > 90.0:
            raise RuntimeError("Welt/Spieler nach 90 s nicht bereit")
        return
    w = welten[0]
    tz = st["t"] - st["t0"]
    pawn = eigener(w)
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    if st["phase"] == "warten" and tz > 3.0:
        pawn.call_method("Set ViewMode", args=(False, True))
        punkt = actor(w, "AshT_14_Figur_P")
        if punkt is None:
            raise RuntimeError("Prüfpunkt AshT_14_Figur_P fehlt (Schritt 8 zuerst)")
        ziel = punkt.get_actor_location() + unreal.Vector(0.0, 0.0, 95.0)
        pawn.set_actor_location_and_rotation(ziel, unreal.Rotator(0.0, 0.0, -90.0), False, True)   # Blick nach −y, zur Kamera „vorn“
        pc.set_control_rotation(unreal.Rotator(0.0, 0.0, -90.0))
        st["phase"], st["ts"] = "kamera", st["t"]
    elif st["phase"] == "kamera" and st["t"] - st["ts"] > 2.0:
        name = KAMERAS[st["i"]]
        kam = actor(w, f"AshT_14_Kamera_{'vorn' if name == 'wimpern' else name}")
        if kam is None:
            raise RuntimeError(f"Kamera AshT_14_Kamera_{name} fehlt")
        if name == "wimpern":                                           # Nahbild der Augenpartie: Blick auf den Kopfknochen, Blickfeld 8
            kopf = pawn.get_components_by_class(unreal.SkeletalMeshComponent)[0].get_socket_location("head") + unreal.Vector(0.0, 0.0, 8.0)
            kam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(kam.get_actor_location(), kopf), False)
            kam.camera_component.set_editor_property("field_of_view", 8.0)
        pc.set_view_target_with_blend(kam, 0.0)
        st["phase"], st["ts"] = "bild", st["t"]
    elif st["phase"] == "bild" and st["t"] - st["ts"] > 1.5:
        name = KAMERAS[st["i"]]
        f = gesicht(pawn)
        grooms = pawn.get_components_by_class(unreal.GroomComponent)
        zustand = {"Gesicht": f.was_recently_rendered(0.3) if f else None, "Grooms": [g.was_recently_rendered(0.3) for g in grooms],
                   "ownerNoSee": [g.get_editor_property("owner_no_see") for g in grooms] + ([f.get_editor_property("owner_no_see")] if f else []),
                   "Abstand Kamera–Kopf": round((pc.player_camera_manager.get_camera_location() - pawn.get_components_by_class(unreal.SkeletalMeshComponent)[0].get_socket_location("head")).length(), 0)}
        print(f"{TAG} {name}: {zustand}")
        if name == "wimpern":
            zustand["Wimpern"] = [g.get_editor_property("groom_asset").get_name() for g in grooms if g.get_editor_property("groom_asset") and "Eyelashes" in g.get_editor_property("groom_asset").get_name()]
            if not zustand["Wimpern"]:
                st["errs"].append("kein Wimpern-Groom an der Spielfigur")
        if f is None or not zustand["Gesicht"] or not all(zustand["Grooms"]) or len(grooms) < 3:
            st["errs"].append(f"{name}: Kopfteile nicht gezeichnet ({zustand})")
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1920x1080")
        st["shots"].append(name)
        st["i"] += 1
        if st["i"] >= len(KAMERAS):
            st["phase"], st["ts"] = "schluss", st["t"]
        else:
            st["phase"], st["ts"] = "kamera", st["t"]
    elif st["phase"] == "schluss" and st["t"] - st["ts"] > 1.5:
        pc.set_view_target_with_blend(pawn, 0.0)
        kv = actor(w, "AshT_14_Kamera_vorn")
        if kv:
            kv.camera_component.set_editor_property("field_of_view", 30.0)   # Karte bleibt wie gebaut (Play-Kopie, nicht gespeichert)
        dateien = sorted((f for f in glob.glob(f"{SHOTS}/HighresScreenshot*.png") if os.path.getmtime(f) > START), key=os.path.getmtime)[-len(st["shots"]):]
        for f, n in zip(dateien, st["shots"]):
            shutil.copy2(f, f"{QA}/u3_08_spiegel_{n}.png")
            print(f"{TAG} Bild {QA}/u3_08_spiegel_{n}.png")
        print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))
        st["phase"] = "ende"
        les.editor_request_end_play()


welt_jetzt = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()
if not welt_jetzt.startswith("/Game/Ash/World/Maps/L_AshTests"):          # nach der Lobby-Prüfung ist L_AshLobby offen – dort gibt es keine Spielfigur (10.11.)
    print(f"{TAG} lade L_AshTests (offen war {welt_jetzt})")
    unreal.EditorLoadingAndSavingUtils.load_map("/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
