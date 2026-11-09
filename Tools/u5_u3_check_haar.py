# U5 u3 Haar-Prüfung (09.11., aus check_player_hair.py für H:\ASH): Play starten, nach 7 s in die Schulter-Sicht (UMPS „Set ViewMode“), nach 10 s
# jede Spielfigur prüfen:
#   1. Gesicht (Komponente mit *FaceMesh): grobe Stufen head_LOD3/head_LOD57 tragen die Haut von head_LOD1 (UseUnbakedScalpSkin, Schritt 6b).
#   2. Grooms tragen die Creator-Materialien MI_WI_* (Spalte materialien in Tools/ash_tables/ash_figur_grooms.csv), Bindung vorhanden, sichtbar.
#   3. LODSync (falls vorhanden): Haar-Zuordnung 1,1,1,1, ForcedLOD -1; fehlt LODSync, nur Hinweis (Schritt 6 Nachtrag).
#   Bilder (Überwacher 09.11.: Haar, Bart, Brauen, Wimpern nur in der Nahaufnahme beurteilbar): Schulter-Sicht u3_06_haar_3m.png, dann Kamera-Arm
#   260 cm, Blickwinkel 18° auf Kopfhöhe, Steuer-Drehung +180° = von vorn (u3_06_haar_vorn.png), +90° = von der Seite (u3_06_haar_seite.png);
#   kein Mesh-Tausch (der ließ 7b die Gesichts-Komponente verschwinden).
# Ergebnis im Log: ASH-U3-HAAR PASSED | FAILED: …   Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_check_haar.py" --project Ash --timeout 120
import csv
import glob
import os
import shutil
import unreal

TAG = "ASH-U3-HAAR"
NAHBILDER = False   # 09.11.: Steuer-Drehung vor die Figur → UMPS entfernt Gesichts- und Groom-Komponenten und setzt Arm/Blickwinkel zurück (Messlauf); Nahbilder kommen aus Schritt 7 (Gast-Sicht) oder 8 (Spiegel-Ecke)
QA = "H:/ASH/Saved/qa/u5"
SHOTS = "H:/ASH/Saved/Screenshots/WindowsEditor"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
soll = {}   # Groom-Asset-Name → erwartete Materialnamen (Reihenfolge wie Gruppen)
for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8")):
    soll[r["asset"].rsplit("/", 1)[1]] = [m.rsplit("/", 1)[1] for m in r["materialien"].split(";") if m]
BINDUNGEN = {}   # Groom-Asset-Name → Bindung Kopf_K1 (Diagnose)
_grooms = {r["groom"]: r["asset"].rsplit("/", 1)[1] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8")) if r["kopf"] == "Kopf_K1"}
for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_bindungen.csv", encoding="utf-8")):
    if r["kopf"] == "Kopf_K1" and r["groom"] in _grooms:
        BINDUNGEN[_grooms[r["groom"]]] = r["binding"]
cls = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter").generated_class()
st = {"t": 0.0, "phase": "warten", "errs": [], "shots": [], "pawn": None, "pc": None, "alt": None}


def komp(ch, name):
    return next((c for c in ch.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None)


def source(m):
    return m.get_editor_property("parent") if isinstance(m, unreal.MaterialInstanceDynamic) else m


def check(ch):
    errs, hinweise = [], []
    faces = [c for c in ch.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_skeletal_mesh_asset() and "FaceMesh" in c.get_skeletal_mesh_asset().get_name()]
    if not faces:
        return ["kein Gesicht"], hinweise
    face = faces[0]
    i0 = face.get_material_index("head_LOD1_shader_shader")
    if i0 < 0:
        errs.append("Slot head_LOD1_shader_shader fehlt")
    else:
        skin0 = source(face.get_material(i0))
        for slot in ("head_LOD3_shader_shader", "head_LOD57_shader_shader"):
            i = face.get_material_index(slot)
            m = source(face.get_material(i)) if i >= 0 else None
            if m != skin0:
                errs.append(f"{slot}={m.get_name() if m else None} (Schritt 6b Kopfhaut)")
    grooms = ch.get_components_by_class(unreal.GroomComponent)
    if not grooms:
        errs.append("keine Grooms")
    for gc in grooms:
        ga = gc.get_editor_property("groom_asset")
        if not ga:
            continue
        bind = gc.get_editor_property("binding_asset")
        have = [source(gc.get_material(i)).get_name() if gc.get_material(i) else None for i in range(gc.get_num_materials())]
        print(f"{TAG} Groom {ga.get_name()}: Bindung={bind.get_name() if bind else None} sichtbar={gc.is_visible()} Materialien={have}")
        want = soll.get(ga.get_name())
        if want and any(m not in want for m in have):      # Reihenfolge = Gruppen (nach Slot-Name), darum nur Mengenvergleich
            errs.append(f"{ga.get_name()} Materialien={have} (Soll {want})")
        if bind is None:
            hinweise.append(f"{ga.get_name()} ohne Bindung (u2-Hülle hat keine *_Binding-Assets; Haar folgt keiner Mimik – Entscheidung Überwacher 09.11.)")
    wimpern = [gc for gc in grooms if gc.get_editor_property("groom_asset") and "Eyelashes" in gc.get_editor_property("groom_asset").get_name()]
    if not wimpern:
        errs.append("keine Wimpern (Schritt 6c UpdateEyelashes)")
    for gc in wimpern:
        eltern = gc.get_attach_parent()
        if eltern is None or eltern not in faces:
            errs.append(f"Wimpern hängen nicht am Gesicht (Eltern {eltern.get_name() if eltern else None})")
    syncs = ch.get_components_by_class(unreal.LODSyncComponent)
    if not syncs:
        hinweise.append("kein LODSync (Haare wählen ihre Stufe selbst; Nachtrag Schritt 6, wenn sie auf Entfernung verschwinden)")
    for sync in syncs:
        bad = [str(k) for k, v in sync.custom_lod_mapping.items() if tuple(v.mapping) != (1, 1, 1, 1)]
        if bad:
            errs.append(f"LODSync-Zuordnung falsch: {bad}")
        if sync.forced_lod != -1:
            errs.append(f"LODSync ForcedLOD={sync.forced_lod}")
    return errs, hinweise


def kamera(yaw_plus):
    """Kamera-Arm der eigenen Figur auf Kopfhöhe, 260 cm, 18° – Steuer-Drehung um yaw_plus gegenüber der Figur (nicht näher: UMPS blendet Kopfteile aus)."""
    pawn, pc = st["pawn"], st["pc"]
    boom, kam = komp(pawn, "CameraBoom"), komp(pawn, "FollowCamera")
    if st["alt"] is None:
        st["alt"] = (boom.get_editor_property("target_arm_length"), boom.get_editor_property("socket_offset"),
                     kam.get_editor_property("field_of_view") if kam else None, pc.get_control_rotation(), pawn.get_actor_rotation().yaw)
    body = komp(pawn, "BodyMesh")
    kopf_z = body.get_socket_location("head").z - pawn.get_actor_location().z
    boom.set_editor_property("target_arm_length", 260.0)
    boom.set_editor_property("socket_offset", unreal.Vector(0.0, 0.0, kopf_z + 4.0))
    if kam:
        kam.set_editor_property("field_of_view", 18.0)
    pc.set_control_rotation(unreal.Rotator(0.0, -8.0, st["alt"][4] + yaw_plus))


def kamera_zurueck():
    if st["alt"] is None:
        return
    arm, off, fov, ctrl, _ = st["alt"]
    boom, kam = komp(st["pawn"], "CameraBoom"), komp(st["pawn"], "FollowCamera")
    boom.set_editor_property("target_arm_length", arm)
    boom.set_editor_property("socket_offset", off)
    if kam and fov is not None:
        kam.set_editor_property("field_of_view", fov)
    st["pc"].set_control_rotation(ctrl)


def lage(name):
    """Messung vor jedem Bild: Kamera, Kopf, Sichtbarkeit der Kopfteile (09.11.: Nahbilder zeigten die Figur ohne Kopf)."""
    pawn = st["pawn"]
    boom, kam = komp(pawn, "CameraBoom"), komp(pawn, "FollowCamera")
    body = komp(pawn, "BodyMesh")
    kopf = body.get_socket_location("head")
    kams = [(c.get_name(), c.get_class().get_name(), c.is_active() if hasattr(c, "is_active") else None) for c in pawn.get_components_by_class(unreal.CameraComponent)]
    aktiv = next((c for c in pawn.get_components_by_class(unreal.CameraComponent) if c.is_active()), kam)
    abstand = round((aktiv.get_world_location() - kopf).length(), 0) if aktiv else None
    teile = []
    for c in pawn.get_components_by_class(unreal.SceneComponent):
        n = c.get_name()
        if any(k in n for k in ("Face", "BodyMesh", "Groom", "Hair", "Beard", "Eyebrow", "Head")) or isinstance(c, unreal.GroomComponent):
            teile.append(f"{n}:{'sichtbar' if c.is_visible() else 'UNSICHTBAR'}{'/hidden' if c.get_editor_property('hidden_in_game') else ''}{'/ownerNoSee' if c.get_editor_property('owner_no_see') else ''}")
    print(f"{TAG} Lage {name}: Arm={boom.get_editor_property('target_arm_length'):.0f} FOV={aktiv.get_editor_property('field_of_view') if aktiv else None} Kameras={kams} Abstand Kamera–Kopf={abstand} | {teile}")


def schuss(w, name):
    lage(name)
    unreal.SystemLibrary.execute_console_command(w, "HighResShot 1920x1080")
    st["shots"].append(name)


def tick(dt):
    try:
        tick_innen(dt)
    except Exception as e:  # noqa: BLE001  Ausfallsicherung (Lehre 09.11.)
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
    if st.get("t0") is None:                                   # warten, bis jede Welt einen eigenen Spieler hat (2 Spieler starten langsamer, 09.11.)
        if welten and all(any(ch.is_locally_controlled() for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls)) for w in welten):
            st["t0"] = st["t"]
            print(f"{TAG} Welten bereit nach {st['t']:.1f} s: {len(welten)}")
        elif st["t"] > 90.0:
            raise RuntimeError("Welten/Spieler nach 90 s nicht bereit")
        return
    tz = st["t"] - st["t0"]
    if tz > 4.0 and not welten:
        raise RuntimeError("keine PIE-Welt mehr (Play beendet?)")
    if st["phase"] == "warten":
        if tz > 2.0 and not st.get("vorher"):            # Messung VOR dem Sichtwechsel (09.11.: UMPS legt Kopfteile beim Wechsel neu an – Bindungen danach weg?)
            st["vorher"] = True
            for w in welten:
                for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls):
                    e, _ = check(ch)
                    print(f"{TAG} vor Sichtwechsel {ch.get_name()}: {'ohne Befund' if not e else ' | '.join(e)}")
                    # Diagnose: lässt sich die K1-Bindung aus ash_figur_bindungen.csv von Hand setzen? (UMPS setzt keine – 23:03)
                    for gc in ch.get_components_by_class(unreal.GroomComponent):
                        ga = gc.get_editor_property("groom_asset")
                        if ga is None or gc.get_editor_property("binding_asset") is not None:
                            continue
                        pfad = BINDUNGEN.get(ga.get_name())
                        if not pfad:
                            print(f"{TAG} Diagnose {ga.get_name()}: keine Bindung in der Tabelle")
                            continue
                        b = unreal.load_asset(pfad)
                        gc.set_binding_asset(b)
                        face = next((c for c in ch.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_skeletal_mesh_asset() and "FaceMesh" in c.get_skeletal_mesh_asset().get_name()), None)
                        ziel = b.get_editor_property("target_skeletal_mesh") if b else None
                        print(f"{TAG} Diagnose {ga.get_name()}: Bindung von Hand → {gc.get_editor_property('binding_asset').get_name() if gc.get_editor_property('binding_asset') else 'ABGELEHNT'} | Ziel {ziel.get_name() if ziel else None} | Gesicht {face.get_skeletal_mesh_asset().get_name() if face else None} | Eltern {gc.get_attach_parent().get_name() if gc.get_attach_parent() else None}")
        if tz > 3.0:
            w = welten[0]
            st["pawn"] = next((ch for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if ch.is_locally_controlled()), None)
            st["pc"] = unreal.GameplayStatics.get_player_controller(w, 0)
            if st["pawn"]:
                st["pawn"].call_method("Set ViewMode", args=(False, True))   # Schulter-Sicht samt Kopfteilen (Namenstabelle 09.11.)
            st["phase"] = "messen"
    elif st["phase"] == "messen":
        if tz > 6.0:
            n = 0
            for w in welten:
                for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls):
                    n += 1
                    e, hw = check(ch)
                    st["errs"] += [f"{w.get_name()[:12]}/{ch.get_name()}: {x}" for x in e]
                    for x in hw:
                        print(f"{TAG} Hinweis {ch.get_name()}: {x}")
            print(f"{TAG} geprüfte Figuren: {n}")
            if n == 0:
                st["errs"].append("keine Figur gefunden")
            if st["pawn"]:
                schuss(welten[0], "3m")
            if st["pawn"] and NAHBILDER:
                kamera(180.0)
                st["phase"], st["phase_t"] = "vorn", st["t"]
            else:
                st["phase"], st["phase_t"] = "schluss", st["t"]
    elif st["phase"] == "vorn":
        if st["t"] - st["phase_t"] > 2.5:
            schuss(welten[0], "vorn")
            kamera(90.0)
            st["phase"], st["phase_t"] = "seite", st["t"]
    elif st["phase"] == "seite":
        if st["t"] - st["phase_t"] > 2.5:
            schuss(welten[0], "seite")
            kamera_zurueck()
            st["phase"], st["phase_t"] = "schluss", st["t"]
    elif st["phase"] == "schluss":
        if st["t"] - st["phase_t"] < 1.5:
            return   # letztes Bild landet noch auf der Platte
        dateien = sorted((f for f in glob.glob(f"{SHOTS}/HighresScreenshot*.png") if os.path.getmtime(f) > START), key=os.path.getmtime)[-len(st["shots"]):] if st["shots"] else []
        for f, name in zip(dateien, st["shots"]):
            shutil.copy2(f, f"{QA}/u3_06_haar_{name}.png")
            print(f"{TAG} Bild {QA}/u3_06_haar_{name}.png")
        print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))
        st["phase"] = "ende"
        les.editor_request_end_play()


import time
START = time.time()          # nur Bilder dieses Laufs zuordnen
les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
