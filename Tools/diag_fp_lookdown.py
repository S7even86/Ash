# Fehlersuche "Ich-Sicht, Blick nach unten: Kamera steckt im Hemd" (02.10.2026, S7even bei FOV 90): Play auf L_AshTests,
# Ich-Sicht an, Blick schrittweise nach unten; schreibt je Neigung Kamera, Augen und Oberkörper-Knochen in Figur-Koordinaten
# (x vor, y rechts, z hoch, cm) und fotografiert. Speichert nichts.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/diag_fp_lookdown.py   (Editor offen, kein Play)
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
PITCHES = [-60, -70, -80]
BONES = ["head", "neck_02", "neck_01", "spine_05", "spine_04", "clavicle_l", "clavicle_r", "foot_l"]
st = {"t": 0.0, "i": -1, "next": 12.0, "done": False}


def host():
    ws = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
    pc = unreal.GameplayStatics.get_player_controller(ws[0], 0)
    return ws[0], pc, pc.get_controlled_pawn()


def fmt(v):
    return f"({v.x:6.1f},{v.y:6.1f},{v.z:6.1f})"


def tick(dt):
    st["t"] += dt
    if st["done"]:
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            print("ASH-DIAGLOOK fertig")
        return
    try:
        if st["t"] < st["next"] or not unreal.EditorLevelLibrary.get_pie_worlds(False):
            return
        w, pc, pawn = host()
        comps = {c.get_name(): c for c in pawn.get_components_by_class(unreal.ActorComponent)}
        mode, mesh, face = comps["AshCameraMode"], comps["CharacterMesh0"], comps["MH_Face"]
        if st["i"] == -1:
            mode.call_method("SetFirstPerson", (True, False))
            cm = pc.player_camera_manager
            print("ASH-DIAGLOOK Blickgrenzen", cm.view_pitch_min, cm.view_pitch_max, "FOV", pawn.get_components_by_class(unreal.CameraComponent)[0].field_of_view,
                  "EyeMaxForward", mode.get_editor_property("EyeMaxForward"))
        else:
            t = pawn.get_actor_transform()
            cam = pc.player_camera_manager.get_camera_location()
            rot = pc.player_camera_manager.get_camera_rotation()
            eyes = (face.get_socket_location("FACIAL_L_Eye") + face.get_socket_location("FACIAL_R_Eye")) * 0.5
            line = f"Neigung soll {PITCHES[st['i']]} ist {rot.pitch:.1f} | Kamera {fmt(t.inverse_transform_location(cam))} Augen {fmt(t.inverse_transform_location(eyes))}"
            for b in BONES:
                line += f" {b} {fmt(t.inverse_transform_location(mesh.get_socket_location(b)))}"
            near = pawn.get_components_by_class(unreal.CameraComponent)[0]
            print("ASH-DIAGLOOK", line)
            unreal.SystemLibrary.execute_console_command(w, "HighResShot 1600x900")
        st["i"] += 1
        if st["i"] >= len(PITCHES):
            st["done"] = True
            st["next"] = st["t"] + 2.0
            les.editor_request_end_play()
            return
        pc.set_control_rotation(unreal.Rotator(roll=0, pitch=PITCHES[st["i"]], yaw=0))
        st["next"] = st["t"] + 2.0
    except Exception as e:
        print("ASH-DIAGLOOK Fehler", e)
        st["done"] = True
        les.editor_request_end_play()


if les.is_in_play_in_editor():
    raise RuntimeError("ASH-DIAGLOOK: Play läuft")
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-DIAGLOOK gestartet")
