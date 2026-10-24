"""Kleidung (Plan docs/superpowers/plans/2026-10-25-kleidung.md, Aufgabe 1): Passform-Probe und Bauteile.
Teile:
  skelett   – Knochennamen aller Modelle aus Tools/ash_tables/ash_kleidung.csv (+ Tunika-Varianten) gegen das MetaHuman-Skelett prüfen.
              Fehlende Knochen werden gemeldet. Das Skelett wird NICHT umgehängt: Leader Pose folgt Knochen-Namen, die eigenen
              Skelette der Pakete (ROG SK_Mannequin, Lederrüstung root_00x) bleiben (Entscheidung Aufgabe 1, Plan „Stand“).
  bauteile  – drei SkeletalMeshComponents AshCloth_Body/Legs/Feet als Kinder von CharacterMesh0 an BP_AshPlayerCharacter
              (Lage 0, Schatten an, keine Kollision, kein Anim-Blueprint, kein Modell). Leader Pose setzt zur Laufzeit AC_AshKleidung (Aufgabe 3).
  probe [Zielordner] – ohne Play: Reihen stehender Figuren (MetaHuman-Körper + Unterkleidung, eingefrorene Haltung) mit je einem
              Kleidungs-Satz, Kleidung als Leader-Pose-Bauteile am selben Schauspieler; je Reihe ein Foto der Editor-Ansicht
              (Muster Tools/schwert_sichtung.py). Weit außerhalb der Karte, danach alles entfernt (Karte NICHT speichern).
              Ausgabe: <Zielordner>/<Nr>_<Haltung>_<Sicht>.png (Standard G:/Game/Ash/Saved/KleidungSichtung)
Aufruf: ue_remote.py "G:/Game/Tools/kleidung_setup.py <Teil> [...]" --project Ash --timeout 900   (kein Play, Editor im Vordergrund für probe)"""
import csv
import os
import sys

import unreal

TAG = "ASH-KLEIDUNG"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
PART = sys.argv[1] if len(sys.argv) > 1 else "skelett"
HERE = os.path.dirname(os.path.abspath(__file__))
eal = unreal.EditorAssetLibrary
BODY = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"
OUTFIT = "/Game/MetaHumans/MH_Ash_M/Clothing/MH_Ash_M_Outfits"
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
ROBES = "/Game/Vendor/ROG_Modular_Armor/Accessories_Robes/UE5_Mannequins/Manny/Robes/SkeletalMeshes/"
SLOTS = {"Body": "AshCloth_Body", "Legs": "AshCloth_Legs", "Feet": "AshCloth_Feet"}


def rows():
    return list(csv.DictReader(open(os.path.join(HERE, "ash_tables", "ash_kleidung.csv"), encoding="utf-8")))


def bones(mesh):
    m = unreal.SkeletonModifier()
    m.set_skeletal_mesh(mesh)
    return [str(b) for b in m.get_all_bone_names()]


VARIANTEN = [ROBES + n for n in ("SK_Chest2_Light_T1", "SK_Chest2_Light_T1_green", "SK_Chest2_Light_T1_red", "SK_Chest3_Light_T7")]

if PART == "skelett":
    mh = bones(unreal.load_asset(BODY))
    pfade = sorted({r["mesh"] for r in rows()} | set(VARIANTEN))
    schlecht = []
    for p in pfade:
        mesh = unreal.load_asset(p)
        if not mesh:
            schlecht.append((p, "fehlt"))
            continue
        b = bones(mesh)
        fehlt = [x for x in b if x not in mh]
        print(TAG, p.rsplit("/", 1)[1], f"Knochen {len(b)}, fehlen im MetaHuman: {fehlt or 'keine'}; Skelett {mesh.get_editor_property('skeleton').get_name()}")
        if fehlt:
            schlecht.append((p, fehlt))
    print(TAG, "skelett", "PASSED" if not schlecht else f"FAILED {schlecht}")

elif PART == "bauteile":
    bp = unreal.load_asset(PLAYER)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary

    def comps():
        out = {}
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = lib.get_object(lib.get_data(h))
            if o and isinstance(o, unreal.ActorComponent):
                out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, o))
        return out

    have = comps()
    body_handle = have["CharacterMesh0"][0]
    neu = []
    for name in SLOTS.values():
        if name in have:
            c = have[name][1]
        else:
            h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=body_handle, new_class=unreal.SkeletalMeshComponent, blueprint_context=bp))
            if not lib.is_handle_valid(h):
                raise RuntimeError(f"{TAG}: {name} nicht angelegt: {fail}")
            sds.rename_subobject(h, unreal.Text(name))
            c = lib.get_object(lib.get_data(h))
            neu.append(name)
        c.set_editor_property("relative_location", unreal.Vector(0, 0, 0))
        c.set_editor_property("relative_rotation", unreal.Rotator(0, 0, 0))
        c.set_editor_property("cast_shadow", True)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_BLUEPRINT)
        c.set_editor_property("anim_class", None)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, "bauteile", "neu:", neu or "keine", "vorhanden:", sorted(n for n in SLOTS.values() if n in comps()))

elif PART == "probe":
    ZIEL = (sys.argv[2] if len(sys.argv) > 2 else "G:/Game/Ash/Saved/KleidungSichtung").rstrip("/") + "/"
    os.makedirs(ZIEL, exist_ok=True)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    AN = "/Game/Ash/Characters/Animations/Bewegung/MH/"
    HALTUNGEN = [("Stehen", AN + "AS_BH_Idle_Seq_MH", 0.0), ("Gehen", AN + "AS_BH_Walk_F_Seq_MH", 0.4), ("Kampf", AN + "AS_1H_Idle_Seq_MH", 0.0)]
    R = {r["row"]: r["mesh"] for r in rows()}
    L = R["Ash_Cloth_Linen_Legs"]
    F = R["Ash_Cloth_Linen_Feet"]
    SAETZE = [("Unterkleidung", {}),
              ("Leinen", {"Body": R["Ash_Cloth_Linen_Body"], "Legs": L, "Feet": F}),
              ("T1", {"Body": ROBES + "SK_Chest2_Light_T1", "Legs": L, "Feet": F}),
              ("T1_green", {"Body": ROBES + "SK_Chest2_Light_T1_green", "Legs": L, "Feet": F}),
              ("T1_red", {"Body": ROBES + "SK_Chest2_Light_T1_red", "Legs": L, "Feet": F}),
              ("Wolle_T3", {"Body": R["Ash_Cloth_Wool_Body"], "Legs": L, "Feet": F}),
              ("T7", {"Body": ROBES + "SK_Chest3_Light_T7", "Legs": L, "Feet": F}),
              ("Leder", {"Body": R["Ash_Cloth_Leather_Body"], "Legs": R["Ash_Cloth_Leather_Legs"], "Feet": R["Ash_Cloth_Leather_Feet"]})]
    SICHTEN = [("vorn", 90.0), ("seite", 0.0)]   # Gier des Schauspielers; Kamera schaut von -X nach +X (Gier 90 = Gesicht zur Kamera)
    ABSTAND, REIHE = 140.0, 3000.0
    BASIS = unreal.Vector(-220000.0, -220000.0, 0.0)
    body_mesh, outfit_mesh = unreal.load_asset(BODY), unreal.load_asset(OUTFIT)
    face_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Face/SKM_MH_Ash_M_FaceMesh")   # Kopf folgt wie im MetaHuman-BP per Leader Pose
    neu, reihen = [], []
    boden = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Plane"), BASIS + unreal.Vector(0, 4 * REIHE, 0), unreal.Rotator(0, 0, 0))
    boden.set_actor_scale3d(unreal.Vector(60, 80, 1))
    neu.append(boden)
    nr = 0
    for hname, apfad, t in HALTUNGEN:
        seq = unreal.load_asset(apfad)
        for sname, gier in SICHTEN:
            nr += 1
            y0 = nr * REIHE
            for k, (satz, teile) in enumerate(SAETZE):
                ort = BASIS + unreal.Vector(0.0, y0 + k * ABSTAND, 0.0)
                act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, ort, unreal.Rotator(roll=0, pitch=0, yaw=gier))
                act.set_actor_label(f"AshProbe_{nr}_{satz}")
                c = act.skeletal_mesh_component
                c.set_editor_property("skeletal_mesh_asset", body_mesh)
                c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
                c.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=seq, saved_looping=False, saved_playing=False, saved_position=t))
                neu.append(act)
                # Kleidung: eigene Schauspieler am selben Ort, Leader Pose auf den Körper (Knochen-Namen; Editor-Schauspieler können
                # keine Bauteile per Python bekommen)
                for mesh in [face_mesh, outfit_mesh] + [unreal.load_asset(p) for p in teile.values()]:
                    a2 = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, ort, unreal.Rotator(roll=0, pitch=0, yaw=gier))
                    a2.set_actor_label(f"AshProbe_{nr}_{satz}_{mesh.get_name()}")
                    k2 = a2.skeletal_mesh_component
                    k2.set_editor_property("skeletal_mesh_asset", mesh)
                    k2.set_leader_pose_component(c, True, False)
                    neu.append(a2)
            reihen.append((nr, hname, sname, y0))
    print(TAG, "aufgebaut", len(reihen), "Reihen,", len(neu), "Schauspieler;", "Sätze:", [s for s, _ in SAETZE])

    st = {"i": 0, "warte": 10}

    def aufraeumen():
        for a in neu:
            try:
                eas.destroy_actor(a)
            except Exception:
                pass
        print(TAG, "aufgeräumt", len(neu))

    def tick(dt):
        if st["warte"] > 0:
            st["warte"] -= 1
            return
        if st["i"] >= len(reihen):
            unreal.unregister_slate_post_tick_callback(st["h"])
            aufraeumen()
            print(TAG, f"Fotos fertig: {len(reihen)} in {ZIEL}")
            return
        nr, hname, sname, y0 = reihen[st["i"]]
        if not st.get("kamera"):
            mitte = y0 + (len(SAETZE) - 1) * ABSTAND / 2
            ues.set_level_viewport_camera_info(BASIS + unreal.Vector(-700.0, mitte, 110.0), unreal.Rotator(roll=0, pitch=-4, yaw=0))
            st["kamera"], st["warte"] = True, 8
            return
        datei = f"{ZIEL}{nr:02d}_{hname}_{sname}.png"
        if not st.get("auftrag"):
            unreal.AutomationLibrary.take_high_res_screenshot(2200, 600, datei)
            st["auftrag"], st["warte_datei"] = True, 0
            return
        st["warte_datei"] += 1
        if not os.path.exists(datei) and st["warte_datei"] < 600:
            return
        print(TAG, "Foto", nr, hname, sname, "ok" if os.path.exists(datei) else "FEHLT")
        st["i"] += 1
        st["kamera"], st["auftrag"], st["warte"] = False, False, 5

    st["h"] = unreal.register_slate_post_tick_callback(tick)

elif PART == "leder_knochen":
    # Lederhose/-stiefel: beim Import wurden die MetaHuman-Knochen mit einer Ziffer verlängert (pelvis3, root_001) -> zurückbenennen,
    # danach das MetaHuman-Skelett zuweisen (gleiche Knochen, kein Zusammenführen nötig). Lederwams hat schon die richtigen Namen.
    mh = bones(unreal.load_asset(BODY))
    mh_skel = unreal.load_asset(BODY).get_editor_property("skeleton")
    for p in sorted({r["mesh"] for r in rows() if "leather_armor_mh" in r["mesh"]}):
        mesh = unreal.load_asset(p)
        b = bones(mesh)
        falsch = [x for x in b if x not in mh]
        paare = []
        for x in falsch:
            ziel = x
            while ziel and ziel not in mh and ziel[-1].isdigit():
                ziel = ziel[:-1]
            ziel = ziel.rstrip("_") if ziel not in mh else ziel
            if ziel in mh and ziel not in b:
                paare.append((x, ziel))
        if len(paare) != len(falsch):
            print(TAG, mesh.get_name(), "nicht zuzuordnen:", [x for x in falsch if x not in dict(paare)][:10])
            continue
        if paare:
            m = unreal.SkeletonModifier()
            m.set_skeletal_mesh(mesh)
            ok = all(m.rename_bone(a, z) for a, z in paare)
            m.commit_skeleton_to_skeletal_mesh()
            print(TAG, mesh.get_name(), f"{len(paare)} Knochen umbenannt, ok={ok}")
        rest = [x for x in bones(mesh) if x not in mh]
        if not rest and mesh.get_editor_property("skeleton") != mh_skel:
            mesh.set_editor_property("skeleton", mh_skel)
        eal.save_loaded_asset(mesh, only_if_is_dirty=False)
        print(TAG, mesh.get_name(), "Rest:", rest or "keine", "Skelett:", mesh.get_editor_property("skeleton").get_name())

elif PART == "leder_import":
    # Einzel-FBX aus Tools/blender/kleidung_leder_export.py mit dem MetaHuman-Skelett importieren (Interchange, Muster bogen_setup.py),
    # Material des Pakets (1001) zuweisen. Ziel: /Game/Vendor/Sketchfab/leather_armor_mh/SK_Leather_<Teil>
    QUELLE = "G:/AshLager/Import/2026-10-07/leather_armor_mh/einzeln"
    ORDNER = "/Game/Vendor/Sketchfab/leather_armor_mh"
    skel = unreal.load_asset(BODY).get_editor_property("skeleton")
    mat = unreal.load_asset(f"{ORDNER}/1001")
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    for name in ("SK_Leather_Chest", "SK_Leather_Pants", "SK_Leather_Boots"):
        pipe = unreal.InterchangeGenericAssetsPipeline()
        pipe.get_editor_property("common_skeletal_meshes_and_animations_properties").set_editor_property("skeleton", skel)
        pipe.get_editor_property("common_meshes_properties").set_editor_property("recompute_tangents", True)
        pipe.get_editor_property("mesh_pipeline").set_editor_property("build_nanite", False)
        pipe.get_editor_property("mesh_pipeline").set_editor_property("create_physics_asset", False)
        pipe.get_editor_property("material_pipeline").set_editor_property("import_materials", False)
        pipe.get_editor_property("animation_pipeline").set_editor_property("import_animations", False)
        params = unreal.ImportAssetParameters()
        params.is_automated = True
        params.replace_existing = True
        params.override_pipelines = [unreal.SoftObjectPath(pipe.get_path_name())]
        vorher = set(eal.list_assets(ORDNER, False, False))
        mgr.import_asset(ORDNER, unreal.InterchangeManager.create_source_data(f"{QUELLE}/{name}.fbx"), params)
        neu_ = [a for a in eal.list_assets(ORDNER, False, False) if a not in vorher]
        mesh = unreal.load_asset(f"{ORDNER}/{name}")
        if not mesh:
            print(TAG, name, "FEHLT nach Import; neu:", neu_)
            continue
        mats = mesh.get_editor_property("materials")
        for m in mats:
            m.set_editor_property("material_interface", mat)
        mesh.set_editor_property("materials", mats)
        eal.save_loaded_asset(mesh, only_if_is_dirty=False)
        b = bones(mesh)
        print(TAG, name, "Knochen", len(b), "Skelett", mesh.get_editor_property("skeleton").get_name(), "Materialplätze", len(mats), "neu:", [a.split("/")[-1] for a in neu_])

elif PART == "leder_material":
    # Material 1001 des Pakets auf die drei neuen Lederteile (set_editor_property auf Kopien der Struktur griff nicht -> neue Liste)
    ORDNER = "/Game/Vendor/Sketchfab/leather_armor_mh"
    mat = unreal.load_asset(f"{ORDNER}/1001")
    for name in ("SK_Leather_Chest", "SK_Leather_Pants", "SK_Leather_Boots"):
        mesh = unreal.load_asset(f"{ORDNER}/{name}")
        alt_ = mesh.get_editor_property("materials")
        neu_ = [unreal.SkeletalMaterial(material_interface=mat, material_slot_name=m.get_editor_property("material_slot_name")) for m in alt_]
        mesh.modify()
        mesh.set_editor_property("materials", neu_)
        eal.save_loaded_asset(mesh, only_if_is_dirty=False)
        print(TAG, name, [(str(m.get_editor_property("material_slot_name")), m.get_editor_property("material_interface").get_name() if m.get_editor_property("material_interface") else None) for m in unreal.load_asset(f"{ORDNER}/{name}").get_editor_property("materials")])

elif PART == "leeren":
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    n = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("AshProbe_"):
            eas.destroy_actor(a)
            n += 1
    print(TAG, "leeren", n)
else:
    raise RuntimeError(f"{TAG}: unbekannter Teil {PART}")
