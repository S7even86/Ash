# Prüfung Paket 3 (First Person), läuft im Editor über Tools/ue_remote.py auf der Testkarte L_AshTests_V2.
# Vorher den Editor in den Vordergrund holen (Tools/editor_foreground.ps1) – im Hintergrund drosselt er die Bildrate.
# Startet Play, schaltet die eigene Figur per AC_AshCameraMode.SetFirstPerson in die Ich-Sicht und zurück, misst in jedem
# Bild und fotografiert (Ash/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png). Ergebnis im Log:
#   "ASH-FPCHECK PASSED" oder "ASH-FPCHECK FAILED: ..."
# Geprüft wird:
#   - Ich-Sicht: Kamera sitzt an den Augen (beim Hinunterschauen höchstens EyeMaxForward cm vor dem Federarm, siehe
#     view_point), Kopf/Haare sind für den eigenen Blick
#     ausgeblendet und werfen weiter Schatten, der Körper folgt dem Blick sofort.
#   - Umschalten (Befund f1, Test Woche 3): in keinem Bild ist der Kopf ausgeblendet, während die Kamera noch weiter als
#     60 cm weg ist (Körper ohne Kopf), und in keinem Bild sichtbar, während die Kamera näher als 30 cm ist (Blick ins
#     Kopfinnere). Die Kamerafahrt dauert in beide Richtungen höchstens 0,35 s (S7even 30.09.: Umschalten war zu langsam).
#   - Zurück in der Schulter-Sicht ist alles wie vorher (Abstand, Kopf, Kamera-Nachziehen, Federarm-Versatz).
#   - Bei 2 Spielern: der Mitspieler sieht immer die ganze Figur; die Ich-Sicht geht auch im Fenster des Mitspielers.
#   - Die Taste (Aktion AshToggleCamera) ist in den Projekt-Eingaben eingetragen.
# Der Test speichert nichts: er schaltet mit SetFirstPerson(…, bSave=False) und stellt am Ende die Sicht wieder her, die
# beim Start aktiv war. Nicht abgedeckt: der Tastendruck selbst und das Merken der Wahl über einen Neustart (von Hand).
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-FPCHECK: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    # load_level fragt nicht nach ungespeicherten Änderungen – dann lieber abbrechen als Arbeit verwerfen
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"ASH-FPCHECK: ungespeicherte Karten-Änderungen ({dirty}) – erst speichern oder verwerfen")
    les.load_level(MAP)
cls = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
st = {"t": 0.0, "step": 0, "errs": [], "notes": [], "m": {}, "orig": {}, "win": None, "wins": {}}
MAX_EYE_DIST = 12.0     # cm: Abstand Kamera – Augen (Mitte zwischen den Augen) in der Ich-Sicht
HEADLESS_DIST = 60.0    # cm: weiter weg darf der Kopf nie ausgeblendet sein
INSIDE_DIST = 30.0      # cm: näher darf der Kopf nie sichtbar sein
MAX_SWITCH_TIME = 0.35  # s: so lange darf die Kamerafahrt beim Umschalten höchstens dauern (SwitchTime 0,2 s + Auslauf)


def worlds():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)


def local_player(i=0):
    w = worlds()[i]
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    return w, pc, pc.get_controlled_pawn()


def parts(ch):
    comps = {c.get_name(): c for c in ch.get_components_by_class(unreal.ActorComponent)}
    return comps["AshCameraMode"], comps["MH_Face"], [c for n, c in comps.items() if c.component_has_tag("AshHideInFirstPerson")]


def eyes(face):
    return (face.get_socket_location("FACIAL_L_Eye") + face.get_socket_location("FACIAL_R_Eye")) * 0.5


def view_point(ch, ac, boom, e):
    """Augen, aber wie in UpdateEyeOffset höchstens EyeMaxForward cm vor dem Federarm (02.10.: beim Blick nach unten
    beugt sich der Kopf vor; die Kamera bleibt zurück, damit Füße und Hand im Bild sind und sie nicht im Hemd steckt)."""
    t = ch.get_actor_transform()
    local, base = t.inverse_transform_location(e), boom.get_editor_property("relative_location")
    local.x = min(local.x, base.x + ac.get_editor_property("EyeMaxForward"))
    return t.transform_location(local)


def set_fp(on, i=0):
    parts(local_player(i)[2])[0].call_method("SetFirstPerson", (on, False))


def shot(_):
    unreal.SystemLibrary.execute_console_command(local_player()[0], "HighResShot 1")


def measure(tag, i=0):
    def f(_):
        w, pc, ch = local_player(i)
        ac, face, hidden = parts(ch)
        boom = ch.get_components_by_class(unreal.SpringArmComponent)[0]
        c, e = pc.player_camera_manager.get_camera_location(), eyes(face)
        m = {"fp": ac.get_editor_property("bFirstPerson"), "dist": (c - view_point(ch, ac, boom, e)).length(), "n": len(hidden),
             "no_see": [h.get_editor_property("owner_no_see") for h in hidden],
             "shadow": [h.get_editor_property("cast_hidden_shadow") for h in hidden],
             "yaw_err": abs(unreal.MathLibrary.normalized_delta_rotator(ch.get_actor_rotation(), pc.get_control_rotation()).yaw),
             "lag": boom.enable_camera_lag, "offset": boom.target_offset.length(), "arm": boom.target_arm_length,
             "remote": 0, "remote_hidden": 0}
        # Koop (Play mit 2 Spielern): Figuren, die ein Fenster nicht selbst steuert, behalten dort Kopf und Haare
        for world in worlds():
            for other in unreal.GameplayStatics.get_all_actors_of_class(world, cls):
                if not other.is_locally_controlled():
                    m["remote"] += 1
                    m["remote_hidden"] += int(any(h.get_editor_property("owner_no_see") for h in parts(other)[2]))
        st["m"][tag] = m
        print(f"ASH-FPCHECK {tag}: Ich-Sicht={m['fp']} Kamera–Augen={m['dist']:.1f} cm ausgeblendet {sum(m['no_see'])}/{m['n']} "
              f"(Schatten {sum(m['shadow'])}) Gier-Abweichung {m['yaw_err']:.1f}° Federarm {m['arm']:.0f} Versatz {m['offset']:.1f} "
              f"Nachziehen={m['lag']} | fremde Figuren ohne Kopf {m['remote_hidden']}/{m['remote']}")
    return f


def start(_):
    for i in range(len(worlds())):
        w, pc, ch = local_player(i)
        if not ch or not unreal.MathLibrary.class_is_child_of(ch.get_class(), cls):
            raise RuntimeError(f"Figur in Fenster {i + 1} ist {ch.get_class().get_name() if ch else None}")
        st["orig"][i] = parts(ch)[0].get_editor_property("bFirstPerson")
        set_fp(False, i)
    w, pc, ch = local_player()
    ch.set_actor_location(unreal.Vector(900, -250, 100), False, True)
    pc.set_control_rotation(unreal.Rotator(roll=0, pitch=-30, yaw=8))
    print("ASH-FPCHECK Fenster:", len(worlds()), "| Sicht beim Start:", ["Ich-Sicht" if v else "Schulter" for v in st["orig"].values()])


def restore():
    for i, on in st["orig"].items():
        try:
            set_fp(on, i)
        except Exception as e:
            print("ASH-FPCHECK Wiederherstellen fehlgeschlagen:", e)


def look(pitch, yaw):
    return lambda _: local_player()[1].set_control_rotation(unreal.Rotator(roll=0, pitch=pitch, yaw=yaw))


def switch(on, window, i=0):
    """Umschalten und ab jetzt jedes Bild mitschreiben (Auswertung in verdict)."""
    def f(_):
        set_fp(on, i)
        st["win"] = window
        st["wins"][window] = []
    return f


def stop_window(_):
    st["win"] = None


def sample_window(dt):
    w, pc, ch = local_player()
    ac, face, hidden = parts(ch)
    d = (pc.player_camera_manager.get_camera_location() - eyes(face)).length()
    st["wins"][st["win"]].append((dt, d, face.get_editor_property("owner_no_see")))


STEPS = [(12, start), (15, measure("Schulter")), (15.5, shot),
         (17, switch(True, "Schulter → Ich-Sicht")), (19.5, stop_window), (20, measure("Ich-Sicht")), (20.5, shot),
         (21, look(-60, 8)), (23, measure("Ich-Sicht nach unten")), (23.5, shot),
         (25, look(0, 120)), (25.4, measure("Ich-Sicht nach Drehung")),
         (27, look(-30, 8)), (28, switch(False, "Ich-Sicht → Schulter")), (30.5, stop_window),
         (31, measure("zurück Schulter")), (31.5, shot),
         (32, lambda _: set_fp(True, 1) if len(worlds()) > 1 else None),
         (35, lambda _: measure("Mitspieler-Fenster Ich-Sicht", 1)(None) if len(worlds()) > 1 else None),
         (35.5, lambda _: set_fp(False, 1) if len(worlds()) > 1 else None),
         (37, None)]


def verdict():
    m, errs, notes = st["m"], st["errs"], st["notes"]
    fp_tags = ["Ich-Sicht", "Ich-Sicht nach unten"] + (["Mitspieler-Fenster Ich-Sicht"] if "Mitspieler-Fenster Ich-Sicht" in m else [])
    for tag in fp_tags:
        if not m[tag]["fp"]:
            errs.append(f"{tag}: nicht in der Ich-Sicht")
        if m[tag]["dist"] > MAX_EYE_DIST:
            errs.append(f"{tag}: Kamera {m[tag]['dist']:.1f} cm von den Augen entfernt (erlaubt {MAX_EYE_DIST})")
        if not all(m[tag]["no_see"]) or m[tag]["n"] < 1:
            errs.append(f"{tag}: Kopf/Haare nicht ausgeblendet ({sum(m[tag]['no_see'])}/{m[tag]['n']})")
        if not all(m[tag]["shadow"]):
            errs.append(f"{tag}: ausgeblendete Teile werfen keinen Schatten ({sum(m[tag]['shadow'])}/{m[tag]['n']})")
    for tag, v in m.items():
        if v["remote_hidden"]:
            errs.append(f"{tag}: {v['remote_hidden']} fremd gesteuerte Figur(en) mit ausgeblendetem Kopf")
    if m["Schulter"]["remote"] == 0:
        notes.append("Koop nicht geprüft (Play läuft mit 1 Spieler)")
    if m["Ich-Sicht nach Drehung"]["yaw_err"] > 5.0:
        errs.append(f"Körper folgt dem Blick nicht sofort ({m['Ich-Sicht nach Drehung']['yaw_err']:.0f}° nach 0,4 s)")
    for tag in ("Schulter", "zurück Schulter"):
        if m[tag]["fp"] or any(m[tag]["no_see"]):
            errs.append(f"{tag}: Ich-Sicht aktiv oder Kopf ausgeblendet")
        if m[tag]["dist"] < 150.0:
            errs.append(f"{tag}: Kamera nur {m[tag]['dist']:.0f} cm vom Kopf (Schulter-Sicht erwartet ca. 300)")
    back, before = m["zurück Schulter"], m["Schulter"]
    if back["lag"] != before["lag"] or back["offset"] > 0.5 or abs(back["arm"] - before["arm"]) > 2.0:
        errs.append(f"zurück Schulter: Kamera nicht wie vorher (Nachziehen {back['lag']}/{before['lag']}, Versatz {back['offset']:.1f}, Federarm {back['arm']:.0f}/{before['arm']:.0f})")
    # Umschalten Bild für Bild (Befund f1)
    for name, rows in st["wins"].items():
        if not rows:
            errs.append(f"{name}: keine Bilder aufgezeichnet")
            continue
        fps = len(rows) / sum(r[0] for r in rows)
        headless = [r for r in rows if r[2] and r[1] > HEADLESS_DIST]
        inside = [r for r in rows if not r[2] and r[1] < INSIDE_DIST]
        to_fp = name.endswith("Ich-Sicht")
        flip = next((r[1] for a, r in zip(rows, rows[1:]) if a[2] != r[2]), None)
        if flip is None:   # kein Wechsel zwischen zwei Bildern: schon im ersten Bild passiert (schnelle Fahrt) oder gar nicht
            flip = rows[0][1] if rows[0][2] == to_fp else None
        print(f"ASH-FPCHECK {name}: {len(rows)} Bilder ({fps:.0f} FPS), Kopf wechselt {'nicht' if flip is None else f'bei {round(flip)} cm Kamera-Abstand'}, "
              f"ohne Kopf von außen {len(headless)} Bilder, Blick ins Kopfinnere {len(inside)} Bilder")
        # Dauer der Kamerafahrt: bis die Kamera an den Augen ist bzw. 95 % des Schulter-Abstands wieder erreicht hat
        goal = MAX_EYE_DIST if to_fp else 0.95 * rows[-1][1]
        t, took = 0.0, None
        for dt, d, _hidden in rows:
            t += dt
            if (d <= goal) if to_fp else (d >= goal):
                took = t
                break
        print(f"ASH-FPCHECK {name}: Kamerafahrt {'nicht beendet' if took is None else f'{took:.2f} s'} (erlaubt {MAX_SWITCH_TIME} s)")
        if took is None or took > MAX_SWITCH_TIME:
            errs.append(f"{name}: Kamerafahrt dauert {'länger als die Messung' if took is None else f'{took:.2f} s'} (erlaubt {MAX_SWITCH_TIME} s)")
        if headless:
            errs.append(f"{name}: {len(headless)} Bilder Körper ohne Kopf (Kamera bis {max(r[1] for r in headless):.0f} cm entfernt)")
        if inside:
            errs.append(f"{name}: {len(inside)} Bilder Blick ins Kopfinnere (Kamera bis {min(r[1] for r in inside):.0f} cm nah)")
        if fps < 20:
            notes.append(f"{name}: nur {fps:.0f} FPS – Editor im Hintergrund? Zeitverlauf wenig aussagekräftig")
    keys = [m2.key.export_text() for m2 in unreal.InputSettings.get_input_settings().get_editor_property("action_mappings")
            if str(m2.action_name) == "AshToggleCamera"]
    if not keys:
        errs.append("Eingabe-Aktion AshToggleCamera fehlt in den Projekt-Eingaben")
    for n in notes:
        print("ASH-FPCHECK Hinweis:", n)
    print("ASH-FPCHECK " + ("PASSED" if not errs else "FAILED: " + " | ".join(errs)))


def tick(dt):
    st["t"] += dt
    # Prüf-Uhr = Spielzeit des Servers (Nacht 06.10.: ein Editor im Hintergrund läuft mit 3–15 Bildern/s, die Slate-Zeit misst
    # dann zu kurz); vor dem Play zählt weiter die Slate-Zeit, ein Setzen von st["t"] von außen verankert neu
    _pw = unreal.EditorLevelLibrary.get_pie_worlds(False) if les.is_in_play_in_editor() else None
    if _pw:
        _gt = unreal.GameplayStatics.get_time_seconds(_pw[0])
        if abs(st.get("_gt_last", -1.0) - (st["t"] - dt)) > 1e-6 or _gt < st.get("_gt_prev", _gt):
            st["_gt0"] = _gt - (st["t"] - dt)
        st["t"] = _gt - st["_gt0"]
        st["_gt_last"] = st["t"]; st["_gt_prev"] = _gt
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    try:
        if st["win"]:
            sample_window(dt)
        t, fn = STEPS[st["step"]]
        if st["t"] < t:
            return
        st["step"] += 1
        if fn:
            fn(None)
        else:
            restore()
            verdict()
            les.editor_request_end_play()
    except Exception as e:
        restore()
        print("ASH-FPCHECK FAILED: Ausnahme in Schritt", st["step"], e)
        st["step"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-FPCHECK gestartet")
