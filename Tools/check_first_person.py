# Prüfung Paket 3 (First Person), läuft im Editor über Tools/ue_remote.py auf der Testkarte L_AshTests:
# startet Play, schaltet die eigene Figur per AC_AshCameraMode.ToggleCameraMode in die Ich-Sicht und zurück, misst und
# fotografiert (Ash/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png). Ergebnis im Log:
#   "ASH-FPCHECK PASSED" oder "ASH-FPCHECK FAILED: ..."
# Geprüft wird: Kamera sitzt in der Ich-Sicht auf Augenhöhe am Kopf (auch beim Hinunterschauen), Kopf/Haare sind für den
# eigenen Blick ausgeblendet (bei 2 Spielern: nicht für den anderen), der Körper folgt dem Blick sofort, zurück in der
# Schulter-Sicht ist alles wie vorher.
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-FPCHECK: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshTests"):
    les.load_level("/Game/Ash/Dev/Maps/L_AshTests")
cls = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
st = {"t": 0.0, "step": 0, "errs": [], "m": {}}
MAX_EYE_DIST = 12.0   # cm: Abstand Kamera – Augen (Mitte zwischen den Augen) in der Ich-Sicht
STEPS = []            # (Zeit, Funktion)


def local_player():
    w = unreal.EditorLevelLibrary.get_pie_worlds(False)[0]
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    return w, pc, pc.get_controlled_pawn()


def parts(ch):
    comps = {c.get_name(): c for c in ch.get_components_by_class(unreal.ActorComponent)}
    return comps["AshCameraMode"], comps["MH_Face"], [c for n, c in comps.items() if c.component_has_tag("AshHideInFirstPerson")]


def eyes(face):
    l, r = face.get_socket_location("FACIAL_L_Eye"), face.get_socket_location("FACIAL_R_Eye")
    return (l + r) * 0.5


def cam(pc):
    return pc.player_camera_manager.get_camera_location()


def shot(_):
    unreal.SystemLibrary.execute_console_command(local_player()[0], "HighResShot 1")


def measure(tag):
    def f(_):
        w, pc, ch = local_player()
        ac, face, hidden = parts(ch)
        c, e = cam(pc), eyes(face)
        st["m"][tag] = {"fp": ac.get_editor_property("bFirstPerson"), "dist": (c - e).length(), "cam": c, "eyes": e,
                        "no_see": [h.get_editor_property("owner_no_see") for h in hidden], "n": len(hidden),
                        "yaw_err": abs(unreal.MathLibrary.normalized_delta_rotator(ch.get_actor_rotation(), pc.get_control_rotation()).yaw)}
        m = st["m"][tag]
        # Koop (Play mit 2 Spielern): Figuren, die ein Fenster nicht selbst steuert, behalten dort Kopf und Haare
        m["remote"], m["remote_hidden"] = 0, 0
        for world in unreal.EditorLevelLibrary.get_pie_worlds(False):
            for other in unreal.GameplayStatics.get_all_actors_of_class(world, cls):
                if not other.is_locally_controlled():
                    m["remote"] += 1
                    m["remote_hidden"] += int(any(h.get_editor_property("owner_no_see") for h in parts(other)[2]))
        print(f"ASH-FPCHECK {tag}: Ich-Sicht={m['fp']} Kamera–Augen={m['dist']:.1f} cm (Kamera z {c.z:.0f}, Augen z {e.z:.0f}) "
              f"ausgeblendet {sum(m['no_see'])}/{m['n']} Gier-Abweichung {m['yaw_err']:.1f}° | fremde Figuren ohne Kopf {m['remote_hidden']}/{m['remote']}")
    return f


def start(_):
    w, pc, ch = local_player()
    if not ch or not unreal.MathLibrary.class_is_child_of(ch.get_class(), cls):
        raise RuntimeError(f"Figur ist {ch.get_class().get_name() if ch else None}")
    ch.set_actor_location(unreal.Vector(900, -250, 100), False, True)
    pc.set_control_rotation(unreal.Rotator(roll=0, pitch=0, yaw=8))
    saved_fp = parts(ch)[0].get_editor_property("bFirstPerson")
    print("ASH-FPCHECK gespeicherte Wahl beim Start:", "Ich-Sicht" if saved_fp else "Schulter-Sicht")
    if saved_fp:  # für den Test zurück in die Schulter-Sicht
        parts(ch)[0].call_method("ToggleCameraMode")


def toggle(_):
    parts(local_player()[2])[0].call_method("ToggleCameraMode")


def look(pitch, yaw):
    return lambda _: local_player()[1].set_control_rotation(unreal.Rotator(roll=0, pitch=pitch, yaw=yaw))


STEPS = [(12, start), (15, measure("Schulter")), (15.5, shot),
         (17, toggle), (20, measure("Ich-Sicht geradeaus")), (20.5, shot),
         (22, look(-60, 8)), (24, measure("Ich-Sicht nach unten")), (24.5, shot),
         (26, look(0, 120)), (26.4, measure("Ich-Sicht nach Drehung")),
         (28, look(0, 8)), (29, toggle), (32, measure("zurück Schulter")), (32.5, shot), (34, None)]


def verdict():
    m, errs = st["m"], st["errs"]
    for tag in ("Ich-Sicht geradeaus", "Ich-Sicht nach unten"):
        if not m[tag]["fp"]:
            errs.append(f"{tag}: nicht in der Ich-Sicht")
        if m[tag]["dist"] > MAX_EYE_DIST:
            errs.append(f"{tag}: Kamera {m[tag]['dist']:.1f} cm von den Augen entfernt (erlaubt {MAX_EYE_DIST})")
        if not all(m[tag]["no_see"]) or m[tag]["n"] < 6:
            errs.append(f"{tag}: Kopf/Haare nicht ausgeblendet ({sum(m[tag]['no_see'])}/{m[tag]['n']})")
    for tag, v in m.items():
        if v["remote_hidden"]:
            errs.append(f"{tag}: {v['remote_hidden']} fremd gesteuerte Figur(en) mit ausgeblendetem Kopf")
    if m["Ich-Sicht nach Drehung"]["yaw_err"] > 5.0:
        errs.append(f"Körper folgt dem Blick nicht sofort ({m['Ich-Sicht nach Drehung']['yaw_err']:.0f}° nach 0,4 s)")
    for tag in ("Schulter", "zurück Schulter"):
        if m[tag]["fp"] or any(m[tag]["no_see"]):
            errs.append(f"{tag}: Ich-Sicht aktiv oder Kopf ausgeblendet")
        if m[tag]["dist"] < 150.0:
            errs.append(f"{tag}: Kamera nur {m[tag]['dist']:.0f} cm vom Kopf (Schulter-Sicht erwartet ca. 300)")
    print("ASH-FPCHECK " + ("PASSED" if not errs else "FAILED: " + " | ".join(errs)))


def tick(dt):
    st["t"] += dt
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    t, fn = STEPS[st["step"]]
    if st["t"] < t:
        return
    st["step"] += 1
    try:
        if fn:
            fn(None)
        else:
            verdict()
            les.editor_request_end_play()
    except Exception as e:
        print("ASH-FPCHECK FAILED: Ausnahme in Schritt", st["step"], e)
        st["step"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-FPCHECK gestartet")
