# U5 u3 Prüfung (trocken vorbereitet 09.11.): Play starten, nach 10 s jede Spielfigur (ThirdPersonCharacter) in jeder PIE-Welt messen:
#   Körper = SKM_MH_Ash_M_BodyMesh; Becken über Boden 84–88 cm (Soll ≈ 86); Fußballen ≤ 9 cm; Gesicht und Grooms vorhanden;
#   Träger Mesh: Always Tick Pose + Forced LOD 1; Leader der Kleidungsteile = BodyMesh (sonst Hinweis für Schritt 5).
# Kontrollbild je Welt: HighResShot 1920x1080 → Saved/Screenshots/WindowsEditor/, danach nach H:/ASH/Saved/qa/u5/u3_<schritt>_*.png kopieren.
# Schritt-Nummer über Datei H:/ASH/Saved/qa/u5/SCHRITT (Standard „03“). Ergebnis im Log: ASH-U3-CHECK PASSED | FAILED: …
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_check_figur.py" --project Ash --timeout 120   (Play 1 Spieler oder 2 im Listen Server)
import glob
import os
import shutil
import unreal

TAG = "ASH-U3-CHECK"
QA = "H:/ASH/Saved/qa/u5"
os.makedirs(QA, exist_ok=True)
try:
    SCHRITT = open(f"{QA}/SCHRITT", encoding="utf-8").read().strip() or "03"
except OSError:
    SCHRITT = "03"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
cls = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter").generated_class()
st = {"t": 0.0, "done": False, "shots": 0}


def komp(ch, name):
    return next((c for c in ch.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None)


def check(ch):
    errs, info = [], []
    body = komp(ch, "BodyMesh")
    mesh = komp(ch, "Mesh")
    boden = ch.get_actor_location().z - ch.capsule_component.get_scaled_capsule_half_height()
    if body is None or body.get_skeletal_mesh_asset() is None:
        return ["BodyMesh ohne Modell (Metahuman-Zweig nicht aktiv?)"], info
    info.append(f"Körper={body.get_skeletal_mesh_asset().get_name()}")
    if "MH_Ash_M" not in body.get_skeletal_mesh_asset().get_name():
        errs.append(f"Körper ist {body.get_skeletal_mesh_asset().get_name()}")
    h = {b: round(body.get_socket_location(b).z - boden, 1) for b in ("pelvis", "ball_l", "ball_r", "hand_l", "hand_r", "head")}
    info.append(f"Höhen {h}")
    if not 84 <= h["pelvis"] <= 88:
        errs.append(f"Becken {h['pelvis']} cm (Soll 84–88)")
    if h["ball_l"] > 9 or h["ball_r"] > 9:
        errs.append(f"Fußballen {h['ball_l']}/{h['ball_r']} cm (Zehenspitzen?)")
    if mesh is not None:
        tick, lod = mesh.get_editor_property("visibility_based_anim_tick_option"), mesh.get_editor_property("forced_lod_model")
        info.append(f"Träger Tick={tick} ForcedLOD={lod} sichtbar={mesh.get_editor_property('render_in_main_pass')}")
        if "ALWAYS_TICK_POSE_AND_REFRESH" not in str(tick) or lod != 1:
            errs.append("Träger nicht auf Always Tick Pose / Forced LOD 1 (Schritt 2)")
    gesicht = [c for c in ch.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_skeletal_mesh_asset() and "FaceMesh" in c.get_skeletal_mesh_asset().get_name()]
    grooms = ch.get_components_by_class(unreal.GroomComponent)
    info.append(f"Gesicht={len(gesicht)} Grooms={len(grooms)}")
    if not gesicht:
        errs.append("kein Gesicht")
    for t in ("Torso", "Bottom", "Feet", "Head", "Vest", "Mask"):
        c = komp(ch, t)
        if c is not None and c.get_skeletal_mesh_asset() is not None:
            leader = c.get_editor_property("leader_pose_component")
            info.append(f"{t}: Leader={leader.get_name() if leader else None}")
            if leader is None or leader.get_name() != "BodyMesh":
                errs.append(f"{t} folgt nicht dem BodyMesh (Schritt 5)")
    return errs, info


def tick(dt):
    st["t"] += dt
    if st["done"]:
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    if st["t"] > 10.0 and st["shots"] == 0:
        for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
            unreal.SystemLibrary.execute_console_command(w, "HighResShot 1920x1080")
        st["shots"] = 1
    if st["t"] > 13.0:
        errs, n = [], 0
        for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
            for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls):
                n += 1
                e, info = check(ch)
                print(f"{TAG} {w.get_name()[:14]}/{ch.get_name()}: " + " | ".join(info))
                errs += [f"{w.get_name()[:12]}/{ch.get_name()}: {x}" for x in e]
        for i, f in enumerate(sorted(glob.glob("H:/ASH/Saved/Screenshots/WindowsEditor/HighresScreenshot*.png"), key=os.path.getmtime)[-2:]):
            ziel = f"{QA}/u3_{SCHRITT}_{i + 1}.png"
            shutil.copy2(f, ziel)
            print(f"{TAG} Bild {ziel}")
        print(f"{TAG} geprüfte Figuren: {n}")
        print(f"{TAG} " + ("PASSED" if n and not errs else "FAILED: " + (" | ".join(errs) if errs else "keine Figur gefunden")))
        st["done"] = True
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet, Schritt {SCHRITT}")
