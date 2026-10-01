# Prüfung Halte-Pose der Ich-Sicht (Paket 7 vorbereitet, 01.10.2026), läuft im Editor über Tools/ue_remote.py auf
# L_AshTests. Aufruf: Tools/run_check.sh Tools/check_fp_holdpose.py ASH-HOLDCHECK   (Editor offen, kein Play; 2 Fenster)
# Geprüft wird:
#   - Ich-Sicht (Host): Pose-Stärke FPAlpha ≈ 1, Blickfeld = FirstPersonFOV, die rechte Hand ist im Bild unten rechts
#     (Bildschirm-Projektion von hand_r: rechte Hälfte, untere Hälfte).
#   - Beim Mitspieler zeigt dieselbe Figur keine Halte-Pose (FPAlpha 0 – die Pose gilt nur im eigenen Bild).
#   - Läuft eine Montage (Schwung, hier AM_Jess_Shovel_Mining_MH), lässt die Pose die Hand los (FPAlpha < 0,3).
#   - Zurück in der Schulter-Sicht: FPAlpha ≈ 0, Blickfeld = ThirdPersonFOV.
# Der Test speichert nichts; am Ende gilt die Sicht wie beim Start.
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests"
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


def err(text):
    st["errs"].append(text)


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
    pawn.set_actor_location(unreal.Vector(300.0, -900.0, 100.0), False, True)
    pc.set_control_rotation(unreal.Rotator(roll=0, pitch=-5, yaw=0))
    mode.call_method("SetFirstPerson", (True, False))


def check_fp(_):
    w, pc, pawn = host()
    mode, mesh, cam = parts(pawn)
    alpha = mesh.get_anim_instance().get_editor_property("FPAlpha")
    fov = cam.field_of_view
    hand = mesh.get_socket_location("hand_r")
    res = unreal.GameplayStatics.project_world_to_screen(pc, hand, False)
    ok, screen = (res[0], res[1]) if isinstance(res, tuple) else (res is not None, res)
    vx, vy = pc.get_viewport_size()
    print(f"ASH-HOLDCHECK Ich-Sicht: FPAlpha {alpha:.2f}, FOV {fov:.0f}, Hand auf dem Bild {ok} bei {screen.x:.0f},{screen.y:.0f} von {vx}x{vy}")
    if alpha < 0.95:
        err(f"Ich-Sicht: FPAlpha {alpha:.2f}, erwartet ≥ 0,95")
    if abs(fov - st["fp_fov"]) > 0.5:
        err(f"Ich-Sicht: Blickfeld {fov:.1f}, erwartet {st['fp_fov']}")
    if not ok or not (vx * 0.5 < screen.x < vx and vy * 0.5 < screen.y < vy):
        err(f"Ich-Sicht: rechte Hand nicht unten rechts im Bild ({ok}, {screen.x:.0f},{screen.y:.0f} von {vx}x{vy})")
    # Mitspieler-Fenster: dieselbe Figur (vom Host gesteuert) ohne Halte-Pose
    for other in unreal.GameplayStatics.get_all_actors_of_class(worlds()[1], cls):
        if not other.is_locally_controlled():
            a = parts(other)[1].get_anim_instance().get_editor_property("FPAlpha")
            if a > 0.01:
                err(f"Mitspieler sieht bei einer fremden Figur FPAlpha {a:.2f}, erwartet 0")


def swing(_):
    w, pc, pawn = host()
    parts(pawn)[1].get_anim_instance().montage_play(montage)


def check_swing(_):
    w, pc, pawn = host()
    alpha = parts(pawn)[1].get_anim_instance().get_editor_property("FPAlpha")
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
    alpha = mesh.get_anim_instance().get_editor_property("FPAlpha")
    fov = cam.field_of_view
    print(f"ASH-HOLDCHECK Schulter-Sicht: FPAlpha {alpha:.2f}, FOV {fov:.0f}")
    if alpha > 0.05:
        err(f"Schulter-Sicht: FPAlpha {alpha:.2f}, erwartet ~0")
    if abs(fov - st["tp_fov"]) > 0.5:
        err(f"Schulter-Sicht: Blickfeld {fov:.1f}, erwartet {st['tp_fov']}")
    parts(pawn)[0].call_method("SetFirstPerson", (bool(st["orig"]), False))


STEPS = [(14, start), (17, check_fp), (17.5, swing), (18.2, check_swing), (19, third), (22, check_tp), (22.5, None)]


def verdict():
    print("ASH-HOLDCHECK " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))


def tick(dt):
    st["t"] += dt
    if st["step"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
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


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print("ASH-HOLDCHECK gestartet")
