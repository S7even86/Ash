# U5 u3 Haar-Prüfung (trocken vorbereitet 09.11., aus check_player_hair.py für H:\ASH): Play starten, nach 10 s jede Spielfigur prüfen:
#   1. Gesicht (Komponente mit *FaceMesh): grobe Stufen head_LOD3/head_LOD57 tragen die Haut von head_LOD1 (UseUnbakedScalpSkin).
#   2. Grooms tragen die Creator-Materialien MI_WI_* (Spalte materialien in Tools/ash_tables/ash_figur_grooms.csv).
#   3. LODSync (falls vorhanden): Haar-Zuordnung 1,1,1,1, ForcedLOD -1; fehlt LODSync, nur Hinweis (Schritt 6 Nachtrag).
# Ergebnis im Log: ASH-U3-HAAR PASSED | FAILED: …   Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_check_haar.py" --project Ash --timeout 120
import csv
import unreal

TAG = "ASH-U3-HAAR"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
soll = {}   # Groom-Asset-Name → erwartete Materialnamen (Reihenfolge Hair, Cards, Helmet)
for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_figur_grooms.csv", encoding="utf-8")):
    soll[r["asset"].rsplit("/", 1)[1]] = [m.rsplit("/", 1)[1] for m in r["materialien"].split(";") if m]
cls = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter").generated_class()
st = {"t": 0.0, "done": False}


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
                errs.append(f"{slot}={m.get_name() if m else None} (Schritt 6 Kopfhaut)")
    grooms = ch.get_components_by_class(unreal.GroomComponent)
    if not grooms:
        errs.append("keine Grooms")
    for gc in grooms:
        ga = gc.get_editor_property("groom_asset")
        if not ga:
            continue
        want = soll.get(ga.get_name())
        have = [source(gc.get_material(i)).get_name() if gc.get_material(i) else None for i in range(gc.get_num_materials())]
        if want and have[:len(want)] != want:
            errs.append(f"{ga.get_name()} Materialien={have} (Soll {want})")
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


def tick(dt):
    st["t"] += dt
    if st["done"]:
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    if st["t"] > 10.0:
        errs, n = [], 0
        for w in unreal.EditorLevelLibrary.get_pie_worlds(False):
            for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls):
                n += 1
                e, hw = check(ch)
                errs += [f"{w.get_name()[:12]}/{ch.get_name()}: {x}" for x in e]
                for x in hw:
                    print(f"{TAG} Hinweis {ch.get_name()}: {x}")
        print(f"{TAG} geprüfte Figuren: {n}")
        print(f"{TAG} " + ("PASSED" if n and not errs else "FAILED: " + (" | ".join(errs) if errs else "keine Figur gefunden")))
        st["done"] = True
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
