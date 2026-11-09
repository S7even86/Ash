# U5 u3 Prüfung (trocken vorbereitet 09.11.): Play starten, nach 10 s jede Spielfigur (ThirdPersonCharacter) in jeder PIE-Welt messen:
#   Körper = SKM_MH_Ash_M_BodyMesh; Becken über Boden 84–88 cm (Soll ≈ 86); Fußballen ≤ 9 cm; Gesicht und Grooms vorhanden;
#   Träger Mesh: Always Tick Pose + Forced LOD 1; Leader der Kleidungsteile = BodyMesh (sonst Hinweis für Schritt 5).
#   Koop (2 Welten): „Customization Data“ (S_PlayerCustomization) jedes Spielers ist in Wirt- und Gastwelt gleich (Überwacher 09.11., 7a).
#   Nahbilder K1–K4 (SCHRITT 01 oder 07): Gesichts-Mesh der eigenen Figur im Play zeitweise tauschen, Kamera vor dem Kopf, nichts speichern (7b).
# Kontrollbilder: HighResShot 1920x1080 → Saved/Screenshots/WindowsEditor/, danach nach H:/ASH/Saved/qa/u5/u3_<SCHRITT>_*.png bzw. u3_koepfe_K1..K4.png.
# Schritt-Nummer über Datei H:/ASH/Saved/qa/u5/SCHRITT (Standard „03“). Ergebnis im Log: ASH-U3-CHECK PASSED | FAILED: …
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_check_figur.py" --project Ash --timeout 180   (Play 1 Spieler oder 2 im Listen Server)
import csv
import glob
import os
import shutil
import unreal

TAG = "ASH-U3-CHECK"
QA = "H:/ASH/Saved/qa/u5"
SHOTS = "H:/ASH/Saved/Screenshots/WindowsEditor"
os.makedirs(QA, exist_ok=True)
try:
    SCHRITT = open(f"{QA}/SCHRITT", encoding="utf-8").read().strip() or "03"
except OSError:
    SCHRITT = "03"
KOEPFE = sorted(((r["row"], r["asset"]) for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_teile.csv", encoding="utf-8"))
                 if r["art"] == "Kopf" and r["geschlecht"] == "M"), key=lambda x: x[0])
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
cls = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter").generated_class()
st = {"t": 0.0, "phase": "messen", "shots": 0, "errs": [], "kopf": 0, "kopf_t": 0.0, "kopf_shots": [], "orig": None, "face": None, "pc": None, "cam": None, "pawn": None}


def komp(ch, name):
    return next((c for c in ch.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None)


def gesicht(ch):
    return next((c for c in ch.get_components_by_class(unreal.SkeletalMeshComponent)
                 if c.get_skeletal_mesh_asset() and "FaceMesh" in c.get_skeletal_mesh_asset().get_name()), None)


def spieler_name(ch):
    ps = ch.get_player_state()
    return ps.get_player_name() if ps else ch.get_name()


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
        tick_opt, lod = mesh.get_editor_property("visibility_based_anim_tick_option"), mesh.get_editor_property("forced_lod_model")
        info.append(f"Träger Tick={tick_opt} ForcedLOD={lod} sichtbar={mesh.get_editor_property('render_in_main_pass')}")
        if "ALWAYS_TICK_POSE_AND_REFRESH" not in str(tick_opt) or lod != 1:
            errs.append("Träger nicht auf Always Tick Pose / Forced LOD 1 (Schritt 2)")
    grooms = ch.get_components_by_class(unreal.GroomComponent)
    info.append(f"Gesicht={'ja' if gesicht(ch) else 'nein'} Grooms={len(grooms)}")
    if gesicht(ch) is None:
        errs.append("kein Gesicht")
    for t in ("Torso", "Bottom", "Feet", "Head", "Vest", "Mask"):
        c = komp(ch, t)
        if c is not None and c.get_skeletal_mesh_asset() is not None:
            leader = c.get_editor_property("leader_pose_component")
            info.append(f"{t}: Leader={leader.get_name() if leader else None}")
            if leader is None or leader.get_name() != "BodyMesh":
                errs.append(f"{t} folgt nicht dem BodyMesh (Schritt 5)")
    return errs, info


def koop_aussehen(welten):
    """7a: S_PlayerCustomization je Spieler in allen Welten gleich (Variable „Customization Data“ an BPC_PlayerComponent)."""
    if len(welten) < 2:
        print(f"{TAG} Hinweis: nur eine Welt, Koop-Prüfung 7a übersprungen")
        return []
    texte = {}
    for w in welten:
        for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls):
            comp = komp(ch, "BP_PlayerComponent")
            if comp is None:
                continue
            daten = comp.get_editor_property("Customization Data")
            texte.setdefault(spieler_name(ch), {})[w.get_name()[:14]] = daten.export_text() if hasattr(daten, "export_text") else str(daten)
    errs = []
    for name, je_welt in texte.items():
        werte = set(je_welt.values())
        print(f"{TAG} 7a {name}: {len(je_welt)} Welten, {'gleich' if len(werte) == 1 else 'VERSCHIEDEN'}")
        if len(je_welt) < 2:
            errs.append(f"7a {name} nur in einer Welt gefunden")
        elif len(werte) != 1:
            errs.append(f"7a Customization Data von {name} weicht zwischen Welten ab")
    return errs


def kopf_start(welten):
    """7b: eigene Figur der Wirt-Welt, Kamera vor dem Kopf, Gesichts-Mesh K1–K4 zeitweise tauschen."""
    w = welten[0]
    pawn = next((ch for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if ch.is_locally_controlled()), None)
    face = gesicht(pawn) if pawn else None
    if pawn is None or face is None or not KOEPFE:
        print(f"{TAG} Hinweis: Nahbilder K1–K4 übersprungen (Figur/Gesicht/Köpfe fehlen)")
        return False
    st["pawn"], st["face"], st["orig"] = pawn, face, face.get_skeletal_mesh_asset()
    kopf = pawn.get_components_by_class(unreal.SkeletalMeshComponent)
    body = komp(pawn, "BodyMesh")
    kopfpunkt = body.get_socket_location("head")
    vorn = pawn.get_actor_forward_vector()
    pos = unreal.Vector(kopfpunkt.x + vorn.x * 70, kopfpunkt.y + vorn.y * 70, kopfpunkt.z + 8)
    cam = w.spawn_actor_from_class(unreal.CameraActor, pos, unreal.MathLibrary.find_look_at_rotation(pos, kopfpunkt)) if hasattr(w, "spawn_actor_from_class") else \
        unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(w, unreal.CameraActor, unreal.Transform(pos, unreal.MathLibrary.find_look_at_rotation(pos, kopfpunkt), unreal.Vector(1, 1, 1)))
    if cam is not None and not hasattr(w, "spawn_actor_from_class"):
        unreal.GameplayStatics.finish_spawning_actor(cam, unreal.Transform(pos, unreal.MathLibrary.find_look_at_rotation(pos, kopfpunkt), unreal.Vector(1, 1, 1)))
    cam.camera_component.set_editor_property("field_of_view", 35.0)
    st["cam"], st["pc"] = cam, unreal.GameplayStatics.get_player_controller(w, 0)
    st["pc"].set_view_target_with_blend(cam, 0.0)
    st["kopf"], st["kopf_t"] = 0, st["t"]
    return True


def kopf_tick(welten):
    i = st["kopf"]
    if i >= len(KOEPFE):
        st["face"].set_skeletal_mesh_asset(st["orig"])
        st["pc"].set_view_target_with_blend(st["pawn"], 0.0)
        return True
    dt = st["t"] - st["kopf_t"]
    if dt < 0.05:
        st["face"].set_skeletal_mesh_asset(unreal.load_asset(KOEPFE[i][1]))
    elif 1.5 <= dt < 1.55:
        unreal.SystemLibrary.execute_console_command(welten[0], "HighResShot 1920x1080")
        st["kopf_shots"].append(KOEPFE[i][0])
    elif dt >= 2.5:
        st["kopf"], st["kopf_t"] = i + 1, st["t"]
    return False


def bilder_kopieren(anzahl, namen):
    dateien = sorted(glob.glob(f"{SHOTS}/HighresScreenshot*.png"), key=os.path.getmtime)[-anzahl:] if anzahl else []
    for f, name in zip(dateien, namen):
        shutil.copy2(f, f"{QA}/{name}")
        print(f"{TAG} Bild {QA}/{name}")


def tick(dt):
    st["t"] += dt
    if st["phase"] == "ende":
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    welten = unreal.EditorLevelLibrary.get_pie_worlds(False)
    if st["phase"] == "messen":
        if st["t"] > 10.0 and st["shots"] == 0:
            for w in welten:
                unreal.SystemLibrary.execute_console_command(w, "HighResShot 1920x1080")
            st["shots"] = len(welten)
        if st["t"] > 13.0:
            n = 0
            for w in welten:
                for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls):
                    n += 1
                    e, info = check(ch)
                    print(f"{TAG} {w.get_name()[:14]}/{ch.get_name()}: " + " | ".join(info))
                    st["errs"] += [f"{w.get_name()[:12]}/{ch.get_name()}: {x}" for x in e]
            st["errs"] += koop_aussehen(welten)
            bilder_kopieren(st["shots"], [f"u3_{SCHRITT}_{i + 1}.png" for i in range(st["shots"])])
            print(f"{TAG} geprüfte Figuren: {n}")
            if n == 0:
                st["errs"].append("keine Figur gefunden")
            st["phase"] = "koepfe" if SCHRITT in ("01", "07") and kopf_start(welten) else "schluss"
    elif st["phase"] == "koepfe":
        if kopf_tick(welten):
            st["phase"] = "schluss"
            st["schluss_t"] = st["t"]
    if st["phase"] == "schluss":
        if st["kopf_shots"] and st["t"] - st.get("schluss_t", st["t"]) < 1.5:
            return   # letzte Bilder landen noch auf der Platte
        if st["kopf_shots"]:
            bilder_kopieren(len(st["kopf_shots"]), [f"u3_koepfe_{k.split('_')[-1]}.png" for k in st["kopf_shots"]])
        print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))
        st["phase"] = "ende"
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet, Schritt {SCHRITT}, Köpfe {[k for k, _ in KOEPFE]}")
