# Prüfung Halte-Pose der Ich-Sicht (Paket 7 vorbereitet, 01.10.2026), läuft im Editor über Tools/ue_remote.py auf
# L_AshTests_V2. Aufruf: Tools/run_check.sh Tools/check_fp_holdpose.py ASH-HOLDCHECK   (Editor offen, kein Play; 2 Fenster)
# Geprüft wird (02.10.: Halte-Pose ist aus – S7even will schlichtes True First Person; die Prüfung richtet sich nach
# bHoldPose am Bauteil):
#   - Ich-Sicht (Host): Blickfeld = FirstPersonFOV. Halte-Pose an: FPAlpha ≈ 1 und die rechte Hand unten rechts im Bild.
#     Halte-Pose aus: FPAlpha ≈ 0 (echte Animation).
#   - Blick nach unten (−70° und −80° = Blickgrenze): Kamera mindestens 10 cm vor den Schlüsselbeinen (kein Blick ins
#     Hemd, S7even 02.10.), bei −80° beide Füße im Bild (Kamera höchstens EyeMaxForward vor dem Federarm).
#   - Konsole "ke * AshSetFOV 95" stellt das Blickfeld der Ich-Sicht auf 95.
#   - Beim Mitspieler zeigt dieselbe Figur keine Halte-Pose (FPAlpha 0 – die Pose gilt nur im eigenen Bild).
#   - Läuft eine Montage (Schwung, hier AM_Jess_Shovel_Mining_MH), lässt die Pose die Hand los (FPAlpha < 0,3).
#   - Zurück in der Schulter-Sicht: FPAlpha ≈ 0, Blickfeld = ThirdPersonFOV.
# Der Test speichert nichts; am Ende gilt die Sicht wie beim Start.
import json
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests_V2"
MONTAGE = "/Game/Ash/Characters/Animations/Retargeted/AM_Jess_Shovel_Mining_MH"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-HOLDCHECK: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"ASH-HOLDCHECK: ungespeicherte Karten-Änderungen ({dirty})")
    les.load_level(MAP)
cls = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
montage = unreal.load_asset(MONTAGE)
st = {"t": 0.0, "step": 0, "errs": [], "orig": None}
CHEST_CLEAR = 10.0   # cm, siehe check_chest


def err(text):
    st["errs"].append(text)


def fp_alpha(mesh):
    # ABP_AshFigur hat FPAlpha im Play nicht mehr (Prüfung 29.10.): ohne die Variable keine Halte-Pose, also 0
    try:
        return mesh.get_anim_instance().get_editor_property("FPAlpha")
    except Exception:
        return 0.0


def worlds():
    ws = list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    return sorted(ws, key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def host():
    w = worlds()[0]
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    return w, pc, pc.get_controlled_pawn()


def parts(pawn):
    comps = {c.get_name(): c for c in pawn.get_components_by_class(unreal.ActorComponent)}
    return comps["AshCameraMode"], comps["CharacterMesh0"], pawn.get_components_by_class(unreal.CameraComponent)[0]


def start(_):
    if len(worlds()) < 2:
        err("Play mit 2 Spielern erwartet")
    w, pc, pawn = host()
    mode, mesh, cam = parts(pawn)
    st["orig"] = mode.get_editor_property("bFirstPerson")
    st["fp_fov"] = mode.get_editor_property("FirstPersonFOV")
    st["tp_fov"] = mode.get_editor_property("ThirdPersonFOV")
    st["hold"] = mode.get_editor_property("bHoldPose")
    pawn.set_actor_location(unreal.Vector(300.0, -900.0, 100.0), False, True)
    pc.set_control_rotation(unreal.Rotator(roll=0, pitch=-5, yaw=0))
    mode.call_method("SetFirstPerson", (True, False))


def check_fp(_):
    w, pc, pawn = host()
    mode, mesh, cam = parts(pawn)
    alpha = fp_alpha(mesh)
    fov = cam.field_of_view
    hand =mesh.get_socket_location("hand_r")
    res = unreal.GameplayStatics.project_world_to_screen(pc, hand, False)
    ok, screen = (res[0], res[1]) if isinstance(res, tuple) else (res is not None, res)
    screen = screen or unreal.Vector2D(-1.0, -1.0)   # Hand nicht im Bild: ohne Halte-Pose erlaubt
    vx, vy = pc.get_viewport_size()
    print(f"ASH-HOLDCHECK Ich-Sicht: FPAlpha {alpha:.2f}, FOV {fov:.0f}, Hand auf dem Bild {ok} bei {screen.x:.0f},{screen.y:.0f} von {vx}x{vy}")
    if st["hold"] and alpha < 0.95:
        err(f"Ich-Sicht: FPAlpha {alpha:.2f}, erwartet ≥ 0,95")
    if not st["hold"] and alpha > 0.05:
        err(f"Ich-Sicht ohne Halte-Pose: FPAlpha {alpha:.2f}, erwartet ~0")
    if abs(fov - st["fp_fov"]) > 0.5:
        err(f"Ich-Sicht: Blickfeld {fov:.1f}, erwartet {st['fp_fov']}")
    if st["hold"] and (not ok or not (vx * 0.5 < screen.x < vx and vy * 0.5 < screen.y < vy)):
        err(f"Ich-Sicht: rechte Hand nicht unten rechts im Bild ({ok}, {screen.x:.0f},{screen.y:.0f} von {vx}x{vy})")
    # Mitspieler-Fenster: dieselbe Figur (vom Host gesteuert) ohne Halte-Pose
    for other in unreal.GameplayStatics.get_all_actors_of_class(worlds()[1], cls):
        if not other.is_locally_controlled():
            a = fp_alpha(parts(other)[1])
            if a > 0.01:
                err(f"Mitspieler sieht bei einer fremden Figur FPAlpha {a:.2f}, erwartet 0")


def look(pitch):
    return lambda _: host()[1].set_control_rotation(unreal.Rotator(roll=0, pitch=pitch, yaw=0))


def check_chest(pitch):
    """02.10. (S7even: "bei FOV 90 stecke ich im Hemd"): beim Blick nach unten beugt sich der Oberkörper vor; die Kamera
    muss klar vor der Brust bleiben (Figur-Koordinaten: Kamera mindestens CHEST_CLEAR cm vor den Schlüsselbeinen)."""
    def f(_):
        w, pc, pawn = host()
        mesh = parts(pawn)[1]
        t = pawn.get_actor_transform()
        cam = t.inverse_transform_location(pc.player_camera_manager.get_camera_location())
        clav = max(t.inverse_transform_location(mesh.get_socket_location(b)).x for b in ("clavicle_l", "clavicle_r"))
        print(f"ASH-HOLDCHECK Blick {pitch}°: Kamera {cam.x - clav:.1f} cm vor den Schlüsselbeinen (mindestens {CHEST_CLEAR})")
        if cam.x - clav < CHEST_CLEAR:
            err(f"Blick {pitch}°: Kamera nur {cam.x - clav:.1f} cm vor den Schlüsselbeinen – Blick ins Hemd")
    return f


def check_feet(_):
    w, pc, pawn = host()
    mesh = parts(pawn)[1]
    vx, vy = pc.get_viewport_size()
    for bone in ("foot_l", "foot_r"):
        res = unreal.GameplayStatics.project_world_to_screen(pc, mesh.get_socket_location(bone), False)
        ok, sc = (res[0], res[1]) if isinstance(res, tuple) else (res is not None, res)
        sc = sc or unreal.Vector2D(-1.0, -1.0)
        print(f"ASH-HOLDCHECK Blick nach unten: {bone} bei {sc.x:.0f},{sc.y:.0f} von {vx}x{vy}")
        if not ok or not (0 <= sc.x <= vx and 0 <= sc.y <= vy):
            err(f"Blick nach unten: {bone} nicht im Bild ({sc.x:.0f},{sc.y:.0f})")
    pc.set_control_rotation(unreal.Rotator(roll=0, pitch=-5, yaw=0))


def console_fov(_):
    unreal.SystemLibrary.execute_console_command(host()[0], "ke * AshSetFOV 95")


def check_console_fov(_):
    fov = parts(host()[2])[2].field_of_view
    print(f"ASH-HOLDCHECK nach ke * AshSetFOV 95: FOV {fov:.0f}")
    if abs(fov - 95.0) > 0.5:
        err(f"Konsole AshSetFOV 95: Blickfeld {fov:.1f}")
    unreal.SystemLibrary.execute_console_command(host()[0], f"ke * AshSetFOV {st['fp_fov']}")


def swing(_):
    w, pc, pawn = host()
    parts(pawn)[1].get_anim_instance().montage_play(montage)


def check_swing(_):
    w, pc, pawn = host()
    alpha = fp_alpha(parts(pawn)[1])
    print(f"ASH-HOLDCHECK während der Montage: FPAlpha {alpha:.2f}")
    if alpha > 0.3:
        err(f"Montage läuft, FPAlpha {alpha:.2f}, erwartet < 0,3 (Hand frei für den Schwung)")


def third(_):
    w, pc, pawn = host()
    anim = parts(pawn)[1].get_anim_instance()
    anim.montage_stop(0.0)
    parts(pawn)[0].call_method("SetFirstPerson", (False, False))


def check_tp(_):
    w, pc, pawn = host()
    mode, mesh, cam = parts(pawn)
    alpha = fp_alpha(mesh)
    fov = cam.field_of_view
    print(f"ASH-HOLDCHECK Schulter-Sicht: FPAlpha {alpha:.2f}, FOV {fov:.0f}")
    if alpha > 0.05:
        err(f"Schulter-Sicht: FPAlpha {alpha:.2f}, erwartet ~0")
    if abs(fov - st["tp_fov"]) > 0.5:
        err(f"Schulter-Sicht: Blickfeld {fov:.1f}, erwartet {st['tp_fov']}")
    parts(pawn)[0].call_method("SetFirstPerson", (bool(st["orig"]), False))


STEPS = [(14, start), (17, check_fp), (17.2, look(-70)), (18.2, check_chest(-70)),
         (18.3, look(-80)), (19.3, check_chest(-80)), (19.4, check_feet), (19.6, console_fov), (20.1, check_console_fov),
         (20.4, swing), (21.1, check_swing), (22, third), (25, check_tp), (25.5, None)]


def verdict():
    print("ASH-HOLDCHECK " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))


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
            CFG.call_method("SetSectionProperties", (*SEC, json.dumps(BEFORE)))
        return
    try:
        t, fn = STEPS[st["step"]]
        if st["t"] < t:
            return
        st["step"] += 1
        if fn:
            fn(None)
        else:
            verdict()
            les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme in Schritt {st['step']}: {e}")
        verdict()
        st["step"] = len(STEPS)
        les.editor_request_end_play()


# 2 Spieler nur für den Lauf
CFG = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
BEFORE = json.loads(CFG.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
CFG.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"})))
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-HOLDCHECK gestartet")
