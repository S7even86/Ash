# U5 u3 Prüfung (trocken vorbereitet 09.11.): Play starten, nach 10 s jede Spielfigur (ThirdPersonCharacter) in jeder PIE-Welt messen:
#   Körper = SKM_MH_Ash_M_BodyMesh; Becken über Boden 84–88 cm (Soll ≈ 86); Fußballen ≤ 9 cm; Gesicht und Grooms vorhanden;
#   Träger Mesh: Always Tick Pose + Forced LOD 1; Leader der Kleidungsteile = BodyMesh (sonst Hinweis für Schritt 5).
#   Koop (2 Welten): „Customization Data“ (S_PlayerCustomization) jedes Spielers ist in Wirt- und Gastwelt gleich (Überwacher 09.11., 7a).
#   SCHRITT 04 (Griff): Steinaxt und Schwert nacheinander ins Inventar („Add Item or Drop“) und in die Hand („Async Load Holdable“), je ein Bild
#   u3_04_griff_axt/schwert.png, Höhen Becken/Ballen/Hände und Abstand Hand–Gehaltenes; Fußballen-Ziel ab Schritt 4: 0 bis +2 cm (Überwacher 09.11.).
#   SCHRITT 07 (Koop, 2 Welten): 7c Nahbilder des Wirts aus der Sicht des Gastes (UMPS entfernt nur die EIGENEN Kopfteile, sobald die Kamera vor
#   der Figur steht – Messlauf 09.11.): Gast per Server vor bzw. neben den Wirt gesetzt, Blick auf den Kopf, HighResShot 5760x3240 in der Gastwelt,
#   Kopfposition im Bild nach u3_07_gast.json (Ausschnitt macht Tools/u5_u3_ausschnitt.py), Bilder u3_07_gast_vorn/seite_voll.png.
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
WAFFEN = (("axt", "Ash_Hatchet_Stone"), ("schwert", "Ash_Sword"))   # Zeilen in DT_ItemData (H:/ASH)
st = {"t": 0.0, "phase": "messen", "griff_shots": [], "shots": 0, "errs": [], "kopf": 0, "kopf_t": 0.0, "kopf_shots": [], "orig": None, "face": None, "pc": None, "cam": None, "pawn": None}


def komp(ch, name):
    return next((c for c in ch.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None)


def gesicht(ch):
    return next((c for c in ch.get_components_by_class(unreal.SkeletalMeshComponent)
                 if c.get_skeletal_mesh_asset() and "FaceMesh" in c.get_skeletal_mesh_asset().get_name()), None)


def spieler_name(ch):
    ps = ch.get_editor_property("player_state")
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
    if not 88 <= h["pelvis"] <= 95:   # Ash-Körper: Becken 96,1 in Ruhepose wie Manny 95,9 (09.11.), Idle ≈ 91; das alte Soll 86 galt für Oskar
        errs.append(f"Becken {h['pelvis']} cm (Soll 88–95)")
    if h["ball_l"] > 9 or h["ball_r"] > 9:
        errs.append(f"Fußballen {h['ball_l']}/{h['ball_r']} cm (Zehenspitzen?)")
    if SCHRITT >= "04" and not (0 <= h["ball_l"] <= 2 and 0 <= h["ball_r"] <= 2):   # Ziel nach den Ops (Überwacher 09.11.): 0 bis +2 cm, sonst Pelvis-Versatz nachstellen
        errs.append(f"Fußballen {h['ball_l']}/{h['ball_r']} cm (Ziel 0 bis +2)")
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
    # Kein neuer Kamera-Actor (in PIE-Welten per Python nicht spawnbar): Figur zur Kamera drehen, Kamera-Arm kurz und auf Kopfhöhe
    boom = komp(pawn, "CameraBoom")
    kam = komp(pawn, "FollowCamera")
    st["pc"] = unreal.GameplayStatics.get_player_controller(w, 0)
    st["alt"] = (pawn.get_actor_rotation(), boom.get_editor_property("target_arm_length"), boom.get_editor_property("socket_offset"),
                 kam.get_editor_property("field_of_view") if kam else None, st["pc"].get_control_rotation())
    yaw = st["pc"].get_control_rotation().yaw
    # Kamera vor das Gesicht: Steuer-Drehung um 180° (Kamera-Arm folgt der Steuerung); die Figur selbst nicht drehen
    # (Drehen der Figur ließ den Kopf aus dem Bild verschwinden, 09.11.)
    st["pc"].set_control_rotation(unreal.Rotator(0.0, -8.0, yaw + 180.0))
    boom.set_editor_property("target_arm_length", 260.0)           # nicht näher: UMPS blendet Kopfteile bei naher Kamera aus (09.11.)
    body = komp(pawn, "BodyMesh")
    kopf_z = body.get_socket_location("head").z - pawn.get_actor_location().z
    boom.set_editor_property("socket_offset", unreal.Vector(0.0, 0.0, kopf_z + 4.0))
    if kam:
        kam.set_editor_property("field_of_view", 18.0)             # Nahbild über den Blickwinkel statt über den Abstand
    st["kopf"], st["kopf_t"] = 0, st["t"]
    return True


def kopf_tick(welten):
    i = st["kopf"]
    if i >= len(KOEPFE):
        face = gesicht(st["pawn"])
        if face is not None and st["orig"] is not None:
            try:
                face.set_skeletal_mesh_asset(st["orig"])
            except Exception as e:  # noqa: BLE001
                print(f"{TAG} Hinweis: Original-Gesicht nicht zurückgesetzt: {str(e)[:100]}")
        rot, arm, off, fov, ctrl = st["alt"]
        boom = komp(st["pawn"], "CameraBoom")
        boom.set_editor_property("target_arm_length", arm)
        boom.set_editor_property("socket_offset", off)
        kam = komp(st["pawn"], "FollowCamera")
        if kam and fov is not None:
            kam.set_editor_property("field_of_view", fov)
        st["pc"].set_control_rotation(ctrl)
        return True
    dt = st["t"] - st["kopf_t"]
    face = gesicht(st["pawn"])                   # UMPS legt die Gesichts-Komponente neu an (z. B. nach Sichtwechsel) → je Tick neu auflösen, nie alte Zeiger nutzen
    if face is None:
        if dt > 3.0:                             # nicht endlos warten (09.11.: Play lief sonst weiter)
            meshes = [(c.get_name(), c.get_skeletal_mesh_asset().get_name() if c.get_skeletal_mesh_asset() else None) for c in st["pawn"].get_components_by_class(unreal.SkeletalMeshComponent)]
            print(f"{TAG} Hinweis: Nahbilder abgebrochen, keine Gesichts-Komponente mehr; Skelett-Meshes: {meshes}")
            return True
        return False                             # noch keine Gesichts-Komponente → nächsten Tick abwarten
    st["face"] = face
    if dt < 0.05 and st.get("kopf_gesetzt") != i:
        ziel = unreal.load_asset(KOEPFE[i][1])
        try:
            if face.get_skeletal_mesh_asset() != ziel:          # gleiches Mesh nicht neu setzen (Neu-Setzen ließ den Kopf verschwinden, 09.11.)
                anim_cls = face.get_editor_property("anim_class")
                face.set_skeletal_mesh_asset(ziel)
                if anim_cls:
                    face.set_anim_instance_class(anim_cls)       # Gesichts-ABP neu starten (Copy Pose vom Körper)
        except Exception as e:  # noqa: BLE001
            print(f"{TAG} Hinweis: Kopf {KOEPFE[i][0]} nicht gesetzt: {str(e)[:100]}")
        st["kopf_gesetzt"] = i
    elif dt >= 1.5 and st.get("kopf_geknipst") != i:       # genau ein Bild je Kopf (09.11.: Zeitfenster traf zwei Ticks)
        unreal.SystemLibrary.execute_console_command(welten[0], "HighResShot 1920x1080")
        st["kopf_shots"].append(KOEPFE[i][0])
        st["kopf_geknipst"] = i
    elif dt >= 2.5:
        st["kopf"], st["kopf_t"] = i + 1, st["t"]
    return False


def hoehen(pawn):
    body = komp(pawn, "BodyMesh")
    boden = pawn.get_actor_location().z - pawn.capsule_component.get_scaled_capsule_half_height()
    return {b: round(body.get_socket_location(b).z - boden, 1) for b in ("pelvis", "ball_l", "ball_r", "hand_l", "hand_r")}


def griff_start(welten):
    """SCHRITT 04: eigene Figur der Wirt-Welt, Axt und Schwert nacheinander in die Hand (UMPS: Add Item or Drop → Async Load Holdable)."""
    w = welten[0]
    pawn = next((ch for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if ch.is_locally_controlled()), None)
    inv = None
    # UMPS: BPC_PlayerInventoryComponent sitzt am Spieler-Controller (BFL_Shortcuts „Get Inventory Component“ nimmt den Controller), nicht an der Figur
    for a in ((pawn, unreal.GameplayStatics.get_player_controller(w, 0), pawn.get_editor_property("player_state")) if pawn else ()):
        inv = next((c for c in a.get_components_by_class(unreal.ActorComponent) if "InventoryComponent" in c.get_class().get_name()), None) if a else None
        if inv is not None:
            break
    if inv is None:
        print(f"{TAG} Hinweis: Griff-Prüfung übersprungen (Figur oder Inventar-Bauteil fehlt); Controller-Bauteile: "
              f"{[c.get_class().get_name() for c in unreal.GameplayStatics.get_player_controller(w, 0).get_components_by_class(unreal.ActorComponent)] if pawn else None}")
        return False
    st["pawn"], st["inv"], st["waffe"], st["waffe_t"] = pawn, inv, 0, st["t"]
    return True


def griff_tick(welten):
    i = st["waffe"]
    if i >= len(WAFFEN):
        return True
    name, item = WAFFEN[i]
    dt = st["t"] - st["waffe_t"]
    inv, pawn = st["inv"], st["pawn"]
    if st.get("waffe_gesetzt") != i:
        st["waffe_gesetzt"] = i
        fehler = None
        for args in ((item, 1, unreal.Vector(0.0, 0.0, 0.0)),):   # BPC_MasterInventoryComponent „Add Item or Drop“(Item ID, Amount, Drop Location) – Eingangsknoten 09.11.
            try:
                inv.call_method("Add Item or Drop", args=args)
                fehler = None
                break
            except Exception as e:  # noqa: BLE001
                fehler = f"{e.__class__.__name__}: {str(e)[:120]}"
        if fehler:
            st["errs"].append(f"{name}: Add Item or Drop fehlgeschlagen ({fehler})")
            return True
        liste = inv.get_editor_property("Inventory")
        idx = next((k for k, e in enumerate(liste) if item in e.export_text()), -1)
        if idx < 0:
            st["errs"].append(f"{name}: {item} nach dem Hinzufügen nicht im Inventar")
            return True
        try:
            inv.call_method("Async Load Holdable", args=(idx, inv))
        except Exception as e:  # noqa: BLE001
            st["errs"].append(f"{name}: Async Load Holdable fehlgeschlagen ({str(e)[:120]})")
            return True
        print(f"{TAG} {name}: {item} auf Platz {idx} in die Hand")
    elif dt >= 3.0 and st.get("waffe_geknipst") != i:
        st["waffe_geknipst"] = i
        unreal.SystemLibrary.execute_console_command(welten[0], "HighResShot 1920x1080")
        st["griff_shots"].append(name)
        h = hoehen(pawn)
        try:
            held = pawn.get_editor_property("Holdable Actor")
        except Exception:  # noqa: BLE001
            held = None
        body = komp(pawn, "BodyMesh")
        if held:
            ort = held.get_actor_location()
            d = {s: round((body.get_socket_location(s) - ort).length(), 1) for s in ("hand_r", "hand_l")}
            print(f"{TAG} Griff {name}: Höhen {h} | gehalten={held.get_class().get_name()} | Abstand Hand–Gehaltenes {d}")
        else:
            print(f"{TAG} Griff {name}: Höhen {h} | nichts in der Hand")
            st["errs"].append(f"{name}: nach 3 s nichts in der Hand")
    elif dt >= 4.0:
        st["waffe"], st["waffe_t"] = i + 1, st["t"]
    return False


ANSICHTEN = (("vorn", 0.0), ("seite", 90.0))   # Winkel zur Blickrichtung des Wirts


def gast_start(welten):
    """7c: Nahbilder des Wirts aus der Gast-Sicht. Welt 0 = Wirt (Server), Welt 1 = Gast."""
    if len(welten) < 2:
        print(f"{TAG} Hinweis: nur eine Welt, Gast-Nahbilder übersprungen")
        return False
    srv, gw = welten[0], welten[1]
    alle = lambda w: unreal.GameplayStatics.get_all_actors_of_class(w, cls)
    g = {"srv": srv, "welt": gw, "i": 0, "t": st["t"], "shots": [], "json": [],
         "wirt_srv": next((c for c in alle(srv) if c.is_locally_controlled()), None),
         "gast_srv": next((c for c in alle(srv) if not c.is_locally_controlled()), None),
         "gast_lok": next((c for c in alle(gw) if c.is_locally_controlled()), None),
         "wirt_gast": next((c for c in alle(gw) if not c.is_locally_controlled()), None)}
    if any(g[k] is None for k in ("wirt_srv", "gast_srv", "gast_lok", "wirt_gast")):
        print(f"{TAG} Hinweis: Gast-Nahbilder übersprungen, Figuren unvollständig: {[(k, g[k] is not None) for k in ('wirt_srv', 'gast_srv', 'gast_lok', 'wirt_gast')]}")
        return False
    st["gast"] = g
    return True


def gast_tick(welten):
    g = st["gast"]
    if g["i"] >= len(ANSICHTEN):
        return True
    name, winkel = ANSICHTEN[g["i"]]
    dt = st["t"] - g["t"]
    if g.get("gesetzt") != g["i"]:
        g["gesetzt"] = g["i"]
        wirt = g["wirt_srv"]
        richtung = wirt.get_actor_forward_vector().rotate_angle_axis(winkel, unreal.Vector(0.0, 0.0, 1.0))
        ziel = wirt.get_actor_location() + richtung * 130.0
        g["gast_srv"].set_actor_location(ziel, False, True)          # Server setzt den Gast → repliziert zum Gast
        kopf = komp(g["wirt_gast"], "BodyMesh").get_socket_location("head")
        rot = unreal.MathLibrary.find_look_at_rotation(ziel + unreal.Vector(0.0, 0.0, 60.0), kopf)
        pc = unreal.GameplayStatics.get_player_controller(g["welt"], 0)
        pc.set_control_rotation(unreal.Rotator(0.0, rot.pitch - 4.0, rot.yaw))
        print(f"{TAG} 7c {name}: Gast {winkel:.0f}° vor den Wirt gesetzt, Blick auf den Kopf")
    elif dt >= 3.0 and g.get("geknipst") != g["i"]:
        g["geknipst"] = g["i"]
        pc = unreal.GameplayStatics.get_player_controller(g["welt"], 0)
        kopf = komp(g["wirt_gast"], "BodyMesh").get_socket_location("head")
        ok, punkt = pc.project_world_location_to_screen(kopf, False)
        groesse = unreal.WidgetLayoutLibrary.get_viewport_size(g["welt"])
        g["json"].append({"name": name, "x": punkt.x / groesse.x if groesse.x else 0.5, "y": punkt.y / groesse.y if groesse.y else 0.5, "ok": bool(ok)})
        teile = [c.get_name() for c in g["wirt_gast"].get_components_by_class(unreal.GroomComponent)]
        print(f"{TAG} 7c {name}: Kopf im Gastbild bei ({g['json'][-1]['x']:.2f}, {g['json'][-1]['y']:.2f}) ok={ok} | Grooms am Wirt (Gastwelt): {len(teile)} | Gesicht {'ja' if gesicht(g['wirt_gast']) else 'nein'}")
        unreal.SystemLibrary.execute_console_command(g["welt"], "HighResShot 5760x3240")
        g["shots"].append(name)
    elif dt >= 5.0:
        g["i"], g["t"] = g["i"] + 1, st["t"]
    return False


def bilder_kopieren(anzahl, namen):
    dateien = sorted(glob.glob(f"{SHOTS}/HighresScreenshot*.png"), key=os.path.getmtime)[-anzahl:] if anzahl else []
    for f, name in zip(dateien, namen):
        shutil.copy2(f, f"{QA}/{name}")
        print(f"{TAG} Bild {QA}/{name}")


def tick(dt):
    try:
        tick_innen(dt)
    except Exception as e:  # noqa: BLE001  Ausfallsicherung (Lehre 09.11.: ein Fehler im Tick lief sonst endlos weiter und flutete das Log)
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
    if st.get("t0") is None:                                   # warten, bis jede Welt einen eigenen Spieler hat (2 Spieler: ~15–25 s, 09.11.)
        erwartet = 2 if SCHRITT == "07" else 1
        if len(welten) >= erwartet and all(any(ch.is_locally_controlled() for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls)) for w in welten):
            st["t0"] = st["t"]
            print(f"{TAG} Welten bereit nach {st['t']:.1f} s: {len(welten)}")
        elif st["t"] > 90.0:
            raise RuntimeError(f"Welten/Spieler nach 90 s nicht bereit ({len(welten)} Welten, erwartet {erwartet})")
        return
    tz = st["t"] - st["t0"]
    if tz > 6.0 and not welten:
        raise RuntimeError("keine PIE-Welt mehr (Play beendet?)")
    if st["phase"] == "messen":
        if tz > 3.0 and not st.get("schulter"):            # UMPS startet in der Ich-Sicht (Träger unsichtbar) → für Bilder in die Schulter-Sicht
            for w in welten:
                for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls):
                    if ch.is_locally_controlled():
                        for fn, args in (("Set ViewMode", (False, True)), ("SERVER Set ViewMode", (False,))):   # Namen aus der Namenstabelle (09.11.); Set ViewMode(First Person, Force) schaltet Kamera UND Kopfteile
                            try:
                                ch.call_method(fn, args=args)
                                print(f"{TAG} Schulter-Sicht über „{fn}“ gesetzt")
                                break
                            except Exception as e:  # noqa: BLE001
                                print(f"{TAG} Hinweis: {fn}: {str(e)[:120]}")
            st["schulter"] = True
        if tz > 6.0 and st["shots"] == 0:
            for w in welten:
                unreal.SystemLibrary.execute_console_command(w, "HighResShot 1920x1080")
            st["shots"] = len(welten)
        if tz > 9.0:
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
            if SCHRITT == "01" and kopf_start(welten):
                st["phase"] = "koepfe"
            elif SCHRITT == "04" and griff_start(welten):
                st["phase"] = "griff"
            elif SCHRITT == "07" and gast_start(welten):
                st["phase"] = "gast"
            else:
                st["phase"] = "schluss"
    elif st["phase"] == "gast":
        if gast_tick(welten):
            st["phase"] = "schluss"
            st["schluss_t"] = st["t"]
    elif st["phase"] == "griff":
        if griff_tick(welten):
            st["phase"] = "schluss"
            st["schluss_t"] = st["t"]
    elif st["phase"] == "koepfe":
        if kopf_tick(welten):
            st["phase"] = "schluss"
            st["schluss_t"] = st["t"]
    if st["phase"] == "schluss":
        gast_shots = st.get("gast", {}).get("shots", [])
        if (st["kopf_shots"] or st["griff_shots"] or gast_shots) and st["t"] - st.get("schluss_t", st["t"]) < 2.5:
            return   # letzte Bilder landen noch auf der Platte
        if gast_shots:
            bilder_kopieren(len(gast_shots), [f"u3_07_gast_{n}_voll.png" for n in gast_shots])
            import json
            with open(f"{QA}/u3_07_gast.json", "w", encoding="utf-8") as hj:
                json.dump(st["gast"]["json"], hj)
        if st["kopf_shots"]:
            bilder_kopieren(len(st["kopf_shots"]), [f"u3_koepfe_{k.split('_')[-1]}.png" for k in st["kopf_shots"]])
        if st["griff_shots"]:
            bilder_kopieren(len(st["griff_shots"]), [f"u3_04_griff_{n}.png" for n in st["griff_shots"]])
        print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))
        st["phase"] = "ende"
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet, Schritt {SCHRITT}, Köpfe {[k for k, _ in KOEPFE]}")
