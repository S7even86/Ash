# Bilder-Spike Ich-Sicht (Paket 7 vorbereiten, 01.10.2026): Halte-Pose "Werkzeug unten rechts" × Blickfeld (FOV).
# Aufruf: Tools/ue_remote.py G:/Game/Tools/spike_fp_look.py   (Editor offen, kein Play; lädt L_AshValley, startet Play)
# Nur die Figur des Hosts bekommt die Spike-Animation /Game/Ash/Dev/Spike/ABP_Jess_MH_FPSpike (IK der rechten Hand, siehe
# Tools/spike_fp_pose.mjs) – das Spiel selbst bleibt unverändert, nichts wird gespeichert.
# Szenen in Tools/spike_fp_scenes.json: [{"name", "fov", "hand": [vor, rechts, hoch] in cm relativ zur Kamera,
#   "elbow": [vor, rechts, hoch] relativ zur Hand, "rot": [roll, pitch, yaw] Handgelenk, "alpha" (0 = heutige Pose),
#   "pitch", "yaw", "wait", "fpfov": Blickfeld nur für den eigenen Körper (True First Person), "real": echte Spiel-Logik}].
# Fotos: Ash/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png, Reihenfolge im Log (ASH-FPLOOK shot …).
import json
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
ABP = "/Game/Ash/Dev/Spike/ABP_Jess_MH_FPSpike"
SCENES = json.load(open("G:/Game/Tools/spike_fp_scenes.json", encoding="utf-8"))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-FPLOOK: Play läuft schon")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if dirty:
        raise RuntimeError(f"ASH-FPLOOK: ungespeicherte Karten-Änderungen ({dirty})")
    les.load_level(MAP)
spike_cls = unreal.load_asset(ABP).generated_class()
st = {"t": 0.0, "next": 12.0, "i": -1, "phase": "set", "ready": False, "setup": False, "scene": None}


def host():
    ws = sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)
    w = ws[0]
    return w, unreal.GameplayStatics.get_player_controller(w, 0)


def parts(pawn):
    comps = {c.get_name(): c for c in pawn.get_components_by_class(unreal.ActorComponent)}
    return comps["AshCameraMode"], comps["CharacterMesh0"], pawn.get_components_by_class(unreal.CameraComponent)[0]


def setup(w, pc):
    # 12 Uhr, klar (gleiches Licht für alle Bilder)
    mgr = unreal.GameplayStatics.get_actor_of_class(w, unreal.load_asset("/Game/Ash/Systems/Weather/BP_AshWeatherManager").generated_class())
    if mgr:
        t = unreal.GameplayTag()
        t.import_text('(TagName="Ash.Weather.Clear")')
        mgr.call_method("SetWeather", (t,))
        mgr.call_method("SetTimeOfDay", (12.0,))
    pawn = pc.get_controlled_pawn()
    pawn.set_actor_location(unreal.Vector(273.0, 2250.0, 175.0), False, True)
    mode, mesh, _ = parts(pawn)
    mode.call_method("SetFirstPerson", (True, False))
    if not all(sc.get("real") for sc in SCENES):  # "real": echte Spiel-Logik (AC_AshCameraMode.UpdateHoldPose) zeigen
        mesh.set_anim_instance_class(spike_cls)


def drive(w, pc):
    # jedes Bild: Hand an den Punkt relativ zur Kamera der aktuellen Szene führen, Blickfeld setzen
    sc = st["scene"]
    if not sc or (sc.get("real") and "fpfov" not in sc):
        return
    pawn = pc.get_controlled_pawn()
    _, mesh, cam = parts(pawn)
    cm = pc.player_camera_manager
    loc, rot = cm.get_camera_location(), cm.get_camera_rotation()
    f, r, u = rot.get_forward_vector(), rot.get_right_vector(), rot.get_up_vector()
    h = sc.get("hand", [45, 22, -30])
    e = sc.get("elbow", [-15, 25, -35])
    target = loc + f * h[0] + r * h[1] + u * h[2]
    elbow = target + f * e[0] + r * e[1] + u * e[2]
    anim = mesh.get_anim_instance()
    if anim and not sc.get("real"):
        anim.call_method("SetFPHand", (target, elbow, float(sc.get("alpha", 1.0))))
        r3 = sc.get("rot", [0, 0, 0])  # Handgelenk zusätzlich drehen (roll, pitch, yaw im Knochenraum)
        anim.call_method("SetFPHandRot", (unreal.Rotator(roll=float(r3[0]), pitch=float(r3[1]), yaw=float(r3[2])),))
    cam.set_field_of_view(float(sc.get("fov", 90.0)))
    # True First Person: eigenes Blickfeld für den eigenen Körper ("fpfov"), Figur-Teile als First-Person-Primitive
    fpfov = sc.get("fpfov")
    cam.set_enable_first_person_field_of_view(fpfov is not None)
    if fpfov is not None:
        cam.set_first_person_field_of_view(float(fpfov))
    kind = unreal.FirstPersonPrimitiveType.FIRST_PERSON if fpfov is not None else unreal.FirstPersonPrimitiveType.NONE
    for comp in pawn.get_components_by_class(unreal.SkeletalMeshComponent):
        if comp.get_name() != "MH_Face" and comp.first_person_primitive_type != kind:
            comp.set_first_person_primitive_type(kind)


def step(w, pc):
    if st["phase"] == "set":
        st["i"] += 1
        if st["i"] >= len(SCENES):
            print("ASH-FPLOOK fertig")
            les.editor_request_end_play()
            return None
        sc = SCENES[st["i"]]
        st["scene"] = sc
        pc.set_control_rotation(unreal.Rotator(roll=0, pitch=float(sc.get("pitch", -5.0)), yaw=float(sc.get("yaw", 90.0))))
        st["phase"] = "shot"
        return float(sc.get("wait", 2.5))
    sc = st["scene"]
    print(f"ASH-FPLOOK shot {st['i']:02d} {sc['name']}")
    unreal.SystemLibrary.execute_console_command(w, "HighResShot 1600x900")  # 16:9 wie ein normaler Bildschirm
    st["phase"] = "set"
    return 1.5


def tick(dt):
    st["t"] += dt
    if st["i"] >= len(SCENES):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    try:
        ws = unreal.EditorLevelLibrary.get_pie_worlds(False)
        if not ws:
            return
        w, pc = host()
        if pc is None or pc.get_controlled_pawn() is None:
            return
        if not st["setup"]:
            if st["t"] < st["next"]:
                return
            setup(w, pc)
            st["setup"] = True
            st["next"] = st["t"] + 8.0  # Wetter/Licht stellen sich ein
            return
        drive(w, pc)
        if st["t"] < st["next"]:
            return
        wait = step(w, pc)
        if wait is None:
            st["i"] = len(SCENES)
        else:
            st["next"] = st["t"] + wait
    except Exception as ex:
        print(f"ASH-FPLOOK Fehler in Szene {st['i']}: {ex}")
        st["i"] = len(SCENES)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"ASH-FPLOOK gestartet ({len(SCENES)} Szenen)")
