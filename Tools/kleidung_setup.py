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
SLOTS = {"Body": "AshCloth_Body", "Legs": "AshCloth_Legs", "Feet": "AshCloth_Feet", "Head": "AshCloth_Head", "Hands": "AshCloth_Hands"}   # Head seit 27.10., Hands seit 28.10.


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
    # 27.10.: beide Spieler-BPs (Mann und Frau), dazu AshCloth_Head (Test-Helm); vorhandene Bauteile werden nur nachgestellt
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    for bp_pfad in (PLAYER, PLAYER + "_F"):
        if not eal.does_asset_exist(bp_pfad):
            continue
        bp = unreal.load_asset(bp_pfad)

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
                continue   # vorhandene Bauteile nicht anfassen (andere Chats arbeiten in den Spieler-BPs)
            h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=body_handle, new_class=unreal.SkeletalMeshComponent, blueprint_context=bp))
            if not lib.is_handle_valid(h):
                raise RuntimeError(f"{TAG}: {name} nicht angelegt: {fail}")
            sds.rename_subobject(h, unreal.Text(name))
            c = lib.get_object(lib.get_data(h))
            c.set_editor_property("relative_location", unreal.Vector(0, 0, 0))
            c.set_editor_property("relative_rotation", unreal.Rotator(0, 0, 0))
            c.set_editor_property("cast_shadow", True)
            c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            c.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_BLUEPRINT)
            c.set_editor_property("anim_class", None)
            neu.append(name)
        if neu:
            unreal.BlueprintEditorLibrary.compile_blueprint(bp)
            eal.save_loaded_asset(bp, only_if_is_dirty=False)
        print(TAG, "bauteile", bp_pfad.rsplit("/", 1)[1], "neu:", neu or "keine", "vorhanden:", sorted(n for n in SLOTS.values() if n in comps()))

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

elif PART == "material":
    # Aufgabe 2: eigenes Körper-Elternmaterial mit drei Masken-Eingaben.
    # Kette heute: MI_Body_Baked -> MI_Head_Baked_LOD0 (auch Gesicht!) -> M_skin_unified_baked (Epic, Opaque, kein Opacity-Mask-Eingang).
    # Neu: MI_Body_Baked -> MI_AshBody_Base (Kopie von MI_Head_Baked_LOD0) -> M_AshSkinBaked (Kopie des Epic-Materials, Masked,
    # AshMask_Body * AshMask_Legs * AshMask_Feet (Rot-Kanal) -> Opacity Mask). Mehrfach ausführbar.
    ORDNER = "/Game/Ash/Characters/Player/Kleidung"
    SRC_M = "/Game/MetaHumans/Common/Lookdev_UHM/Skin/Materials/M_skin_unified_baked"
    SRC_MI = "/Game/MetaHumans/Common/Lookdev_UHM/Skin/Materials/Baked/MI_Head_Baked_LOD0"
    BODY_MI = "/Game/MetaHumans/MH_Ash_M/Body/Materials/MI_Body_Baked"
    mel = unreal.MaterialEditingLibrary
    weiss = unreal.load_asset(f"{ORDNER}/T_AshClothMask_White")   # eigene weiße Maske (TC_MASKS), passt zum Sampler-Typ Masks
    if not eal.does_asset_exist(f"{ORDNER}/M_AshSkinBaked"):
        eal.duplicate_asset(SRC_M, f"{ORDNER}/M_AshSkinBaked")
    m = unreal.load_asset(f"{ORDNER}/M_AshSkinBaked")
    vorhanden = {}
    for e in (mel.get_material_expressions(m) if hasattr(mel, "get_material_expressions") else []):
        if isinstance(e, unreal.MaterialExpressionTextureSampleParameter2D) and str(e.get_editor_property("parameter_name")).startswith("AshMask_"):
            vorhanden[str(e.get_editor_property("parameter_name"))] = e
    knoten = []
    for i, slot in enumerate(("Body", "Legs", "Feet")):
        name = f"AshMask_{slot}"
        e = vorhanden.get(name)
        if not e:
            e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -1200, -800 + i * 260)
            e.set_editor_property("parameter_name", name)
            e.set_editor_property("texture", weiss)
            e.set_editor_property("group", "AshKleidung")
        # Sampler-Typ muss zur Textur-Kompression passen (TC_MASKS <-> Masks), sonst verwirft UE die Textur und nimmt die Standardtextur
        e.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
        e.set_editor_property("texture", weiss)
        knoten.append(e)
    if not vorhanden:
        mul1 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -900, -700)
        mul2 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -700, -650)
        mel.connect_material_expressions(knoten[0], "R", mul1, "A")
        mel.connect_material_expressions(knoten[1], "R", mul1, "B")
        mel.connect_material_expressions(mul1, "", mul2, "A")
        mel.connect_material_expressions(knoten[2], "R", mul2, "B")
        mel.connect_material_property(mul2, "", unreal.MaterialProperty.MP_OPACITY_MASK)
    # Das Epic-Material nutzt gebündelte Materialattribute (use_material_attributes): der einzelne Opacity-Mask-Pin wird ignoriert.
    # Darum: Attribute aufbrechen und mit der Maske als OpacityMask neu zusammensetzen (Break -> Make -> Material Attributes).
    ma_in = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    if ma_in and not (isinstance(ma_in, unreal.MaterialExpressionMakeMaterialAttributes) and ma_in.get_editor_property("desc") == "AshKleidung"):
        mul_out = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_OPACITY_MASK)
        brk = mel.create_material_expression(m, unreal.MaterialExpressionBreakMaterialAttributes, -500, -300)
        mk = mel.create_material_expression(m, unreal.MaterialExpressionMakeMaterialAttributes, -150, -300)
        mk.set_editor_property("desc", "AshKleidung")
        mel.connect_material_expressions(ma_in, "", brk, "Attr")
        pins = ["BaseColor", "Metallic", "Specular", "Roughness", "Anisotropy", "EmissiveColor", "Opacity", "Normal", "Tangent", "WorldPositionOffset",
                "SubsurfaceColor", "ClearCoat", "ClearCoatRoughness", "AmbientOcclusion", "Refraction", "PixelDepthOffset", "ShadingModel", "Displacement"] + [f"CustomizedUV{i}" for i in range(8)]
        fehl = [pn for pn in pins if not mel.connect_material_expressions(brk, pn, mk, pn)]
        ok_mask = mel.connect_material_expressions(mul_out, "", mk, "OpacityMask")
        ok_out = mel.connect_material_property(mk, "", unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
        print(TAG, "material: Attribute neu gebündelt; nicht verbundene Pins:", fehl or "keine", "| Maske", ok_mask, "| Ausgang", ok_out)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property("opacity_mask_clip_value", 0.33)
    mel.recompile_material(m)
    eal.save_loaded_asset(m, only_if_is_dirty=False)
    if not eal.does_asset_exist(f"{ORDNER}/MI_AshBody_Base"):
        eal.duplicate_asset(SRC_MI, f"{ORDNER}/MI_AshBody_Base")
    base = unreal.load_asset(f"{ORDNER}/MI_AshBody_Base")
    if base.get_editor_property("parent") != m:
        mel.set_material_instance_parent(base, m)
    eal.save_loaded_asset(base, only_if_is_dirty=False)
    body_mi = unreal.load_asset(BODY_MI)
    if body_mi.get_editor_property("parent") != base:
        mel.set_material_instance_parent(body_mi, base)
    eal.save_loaded_asset(body_mi, only_if_is_dirty=False)
    kette = []
    cur = body_mi
    while isinstance(cur, unreal.MaterialInstance):
        kette.append(cur.get_name()); cur = cur.get_editor_property("parent")
    kette.append(cur.get_name())
    print(TAG, "material", "Kette:", " -> ".join(kette), "| Blend", m.get_editor_property("blend_mode"), "| Masken:", [str(k.get_editor_property("parameter_name")) for k in knoten],
          "| Gesicht unverändert:", unreal.load_asset(SRC_MI).get_editor_property("parent").get_name())

elif PART == "schurke":
    # S7even 28.10.: leichte Rüstung = Schurken-Set aus Modular Rogue (Polyphoria, Lager 267/277/278/275/272/265), in MetaHuman-Form
    # gebaut -> kleidung_umbinden.py … direkt; Handschuhe + Armschienen zusammen (kleidung_zusammen.py) auf den Platz Hände.
    # Polyphoria-Elternmaterial (Farbmasken) bleibt im Lager: Instanzen von M_Armor_ORM mit Farbe/ORM/Normal des Pakets.
    ORDNER = "/Game/Ash/Characters/Player/Kleidung"
    TEXORDNER = ORDNER + "/Texturen/Schurke"
    QUELLE = "G:/Game/Tools/blender/out/kleidung/tex/rogue/"
    OUT = "G:/Game/Tools/blender/out/kleidung/"
    ROG = "/Game/Vendor/ROG_Modular_Armor/Common/Materials/M_Armor_ORM"
    MIS = {"MI_AshRogue_Chest": "T_rogue_chest", "MI_AshRogue_Pants": "T_rogue_pants", "MI_AshRogue_Shoes": "T_rogue_shoes",
           "MI_AshRogue_Gloves": "T_glove_leather", "MI_AshRogue_Bracer": "T_bracer", "MI_AshRogue_Wraps": "T_bracer_wraps", "MI_AshRogue_Hood": "T_rogue_cloak_01"}
    # Farbe: Polyphoria färbt über Farbmasken; beim FBX-Export im Lager gebacken (bake_material_inputs SIMPLE) -> tex/rogue_bake.
    # M_BaseComplex (Wams) backt nicht – dort ist die Grundfarbe schon das fertige Braun.
    GEBACKEN = {"MI_AshRogue_Pants": "MI_rogue_pants_a_BaseColor_0", "MI_AshRogue_Shoes": "MI_rogue_shoes_01_BaseColor_0", "MI_AshRogue_Gloves": "MI_glove_01_b_BaseColor_0",
                "MI_AshRogue_Bracer": "MI_bracers_a_BaseColor_0", "MI_AshRogue_Wraps": "MI_wraps_01_a_dark_orange_BaseColor_1", "MI_AshRogue_Hood": "MI_cloak_01_brown_black_BaseColor_0"}
    # Materialplatz (Teil des Namens) -> Instanz
    PLATZ = [("rogue_dress", "MI_AshRogue_Chest"), ("pants", "MI_AshRogue_Pants"), ("shoes", "MI_AshRogue_Shoes"), ("glove", "MI_AshRogue_Gloves"),
             ("bracers", "MI_AshRogue_Bracer"), ("wraps", "MI_AshRogue_Wraps"), ("cloak", "MI_AshRogue_Hood")]
    MODELLE = ["SK_AshRogue_Chest_MH", "SK_AshRogue_Pants_MH", "SK_AshRogue_Shoes_MH", "SK_AshRogue_Hands_MH", "SK_AshRogue_Hood_MH"]
    MASKEN = ["RogueChest", "RoguePants", "RogueShoes", "RogueHands"]
    at = unreal.AssetToolsHelpers.get_asset_tools()
    mel = unreal.MaterialEditingLibrary

    def bild_import(datei, ziel):
        t = unreal.AssetImportTask()
        for k, v in (("filename", datei), ("destination_path", ziel), ("automated", True), ("save", True), ("replace_existing", True)):
            t.set_editor_property(k, v)
        at.import_asset_tasks([t])
        return unreal.load_asset(str(t.get_editor_property("imported_object_paths")[0]))

    for name, stamm in MIS.items():
        texe = {}
        for param, endung in (("Diffuse", "_D"), ("ORM", "_ORM"), ("Normal", "_N")):
            datei = QUELLE + stamm + endung + ".tga"
            if param == "Diffuse" and name in GEBACKEN:
                datei = QUELLE.replace("/rogue/", "/rogue_bake/") + GEBACKEN[name] + ".png"
            tex = bild_import(datei, TEXORDNER)
            if param == "Normal":
                tex.set_editor_property("srgb", False); tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            elif param == "ORM":
                tex.set_editor_property("srgb", False); tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
            eal.save_loaded_asset(tex, only_if_is_dirty=False)
            texe[param] = tex
        pfad = f"{ORDNER}/{name}"
        mi = eal.load_asset(pfad) if eal.does_asset_exist(pfad) else at.create_asset(name, ORDNER, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, eal.load_asset(ROG))
        for param, tex in texe.items():
            mel.set_material_instance_texture_parameter_value(mi, param, tex)
        mel.set_material_instance_scalar_parameter_value(mi, "Swap ORM Metallic to 1", 0.0)
        mel.set_material_instance_scalar_parameter_value(mi, "Diffuse Texture Multiply", 1.0)
        mel.set_material_instance_scalar_parameter_value(mi, "Diffuse Texture Power", 1.0)
        if name == "MI_AshRogue_Chest":   # ungebacken: Grundfarbe ist heller als im Lager-Foto -> abdunkeln
            mel.set_material_instance_vector_parameter_value(mi, "Diffuse Color Tint", unreal.LinearColor(0.5, 0.42, 0.36, 1.0))
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi, only_if_is_dirty=False)
    skel = unreal.load_asset(BODY).get_editor_property("skeleton")
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    ss = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    for modell in MODELLE:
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
        mgr.import_asset(ORDNER, unreal.InterchangeManager.create_source_data(f"{OUT}{modell}.fbx"), params)
        mesh = unreal.load_asset(f"{ORDNER}/{modell}")
        if not mesh:
            raise RuntimeError(f"{TAG}: {modell} nicht importiert")
        neu = []
        for m in mesh.get_editor_property("materials"):
            slot = str(m.get_editor_property("material_slot_name"))
            mi_name = next((mi for teil, mi in PLATZ if teil in slot.lower()), None)
            if not mi_name:
                raise RuntimeError(f"{TAG}: {modell} Platz {slot} ohne Instanz")
            neu.append(unreal.SkeletalMaterial(material_interface=eal.load_asset(f"{ORDNER}/{mi_name}"), material_slot_name=m.get_editor_property("material_slot_name")))
        mesh.modify()
        mesh.set_editor_property("materials", neu)
        eal.save_loaded_asset(mesh, only_if_is_dirty=False)
        b = mesh.get_imported_bounds()
        print(TAG, "schurke", modell, "Verts", ss.get_num_verts(mesh, 0), "z", round(b.origin.z - b.box_extent.z, 1), "bis", round(b.origin.z + b.box_extent.z, 1),
              "Plätze", [(str(x.get_editor_property("material_slot_name")), x.get_editor_property("material_interface").get_name()) for x in neu])
    for name in MASKEN:
        tex = bild_import(f"{OUT}masken/T_AshClothMask_{name}.png", ORDNER)
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        eal.save_loaded_asset(tex, only_if_is_dirty=False)
    print(TAG, "schurke fertig: Masken", MASKEN)

elif PART == "material_haende":
    # 28.10. (S7even: „ich will nicht, dass die Hände durchclippen“): vierte Maske AshMask_Hands ins Hautmaterial – nur ein Sampler und
    # ein Multiply hinter der bestehenden Kette (Body*Legs*Feet), Tattoo-/Schmutz-Schichten des Charakter-Chats bleiben unberührt. Wiederholbar.
    ORDNER = "/Game/Ash/Characters/Player/Kleidung"
    mel = unreal.MaterialEditingLibrary
    m = unreal.load_asset(f"{ORDNER}/M_AshSkinBaked")
    if "AshMask_Hands" in [str(n) for n in mel.get_texture_parameter_names(m)]:
        print(TAG, "material_haende: AshMask_Hands schon da")
    else:
        alt = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_OPACITY_MASK)
        mk = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
        if not alt or not (isinstance(mk, unreal.MaterialExpressionMakeMaterialAttributes) and mk.get_editor_property("desc") == "AshKleidung"):
            raise RuntimeError(f"{TAG}: Maskenkette nicht gefunden")
        e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -1200, -800 + 3 * 260)
        e.set_editor_property("parameter_name", "AshMask_Hands")
        e.set_editor_property("texture", unreal.load_asset(f"{ORDNER}/T_AshClothMask_White"))
        e.set_editor_property("group", "AshKleidung")
        e.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -500, -600)
        ok = [mel.connect_material_expressions(alt, "", mul, "A"), mel.connect_material_expressions(e, "R", mul, "B"),
              mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_OPACITY_MASK), mel.connect_material_expressions(mul, "", mk, "OpacityMask")]
        mel.recompile_material(m)
        eal.save_loaded_asset(m, only_if_is_dirty=False)
        print(TAG, "material_haende: eingebaut", ok)
    tex = unreal.AssetImportTask()
    for k, v in (("filename", "G:/Game/Tools/blender/out/kleidung/masken/T_AshClothMask_LeatherGloves.png"), ("destination_path", ORDNER), ("automated", True), ("save", True), ("replace_existing", True)):
        tex.set_editor_property(k, v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([tex])
    t = unreal.load_asset(f"{ORDNER}/T_AshClothMask_LeatherGloves")
    t.set_editor_property("srgb", False); t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
    t.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    eal.save_loaded_asset(t, only_if_is_dirty=False)
    print(TAG, "material_haende: Maske", t.get_path_name(), "| Masken im Material:", [str(n) for n in mel.get_texture_parameter_names(m) if str(n).startswith("AshMask_")])

elif PART == "masken_import":
    # Bereichs-Masken aus Tools/blender/kleidung_masken.py nach /Game/Ash/Characters/Player/Kleidung (Graustufen, kein sRGB)
    import glob
    ORDNER = "/Game/Ash/Characters/Player/Kleidung"
    tasks = []
    for f in sorted(glob.glob("G:/Game/Tools/blender/out/kleidung/masken/T_AshClothMask_*.png")):
        t = unreal.AssetImportTask()
        for k, v in (("filename", f), ("destination_path", ORDNER), ("automated", True), ("save", True), ("replace_existing", True)):
            t.set_editor_property(k, v)
        tasks.append(t)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    out = []
    for t in tasks:
        for p in t.get_editor_property("imported_object_paths"):
            tex = unreal.load_asset(str(p))
            tex.set_editor_property("srgb", False)
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
            tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
            eal.save_loaded_asset(tex, only_if_is_dirty=False)
            out.append(tex.get_name())
    print(TAG, "masken_import", out)

elif PART == "masken_probe":
    # Aufgabe 2 Probe ohne Play: Körper (ohne Kleidung) zweimal nebeneinander, rechts mit Masken Unterarme/Unterschenkel/Füße;
    # dynamische Materialinstanz auf dem Schauspieler. Foto -> Ash/Saved/KleidungSichtung/07_Masken_probe.png
    ORDNER = "/Game/Ash/Characters/Player/Kleidung"
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    seq = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/MH/AS_BH_Idle_Seq_MH")
    BASIS = unreal.Vector(-230000.0, -230000.0, 0.0)
    neu = []
    for k, masken in enumerate((None, ("Forearms", "Calves", "Feet"), ("UpperArms", "Thighs", "Feet"), ("Black", "White", "White"))):   # 4. Figur: ganz schwarz = Pipeline-Test
        ort = BASIS + unreal.Vector(0.0, k * 120.0, 0.0)
        act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, ort, unreal.Rotator(roll=0, pitch=0, yaw=90))
        act.set_actor_label(f"AshProbe_Maske_{k}")
        c = act.skeletal_mesh_component
        c.set_editor_property("skeletal_mesh_asset", unreal.load_asset(BODY))
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        c.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=seq, saved_looping=False, saved_playing=False, saved_position=0.0))
        a2 = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, ort, unreal.Rotator(roll=0, pitch=0, yaw=90))
        a2.set_actor_label(f"AshProbe_Maske_{k}_Kopf")
        a2.skeletal_mesh_component.set_editor_property("skeletal_mesh_asset", unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Face/SKM_MH_Ash_M_FaceMesh"))
        a2.skeletal_mesh_component.set_leader_pose_component(c, True, False)
        if masken:
            mid = c.create_dynamic_material_instance(0)
            for slot, name in zip(("Body", "Legs", "Feet"), masken):
                mid.set_texture_parameter_value(f"AshMask_{slot}", unreal.load_asset(f"{ORDNER}/T_AshClothMask_{name}"))
        neu += [act, a2]
    st = {"i": 0}

    def tick(dt):
        st["i"] += 1
        if st["i"] == 5:
            ues.set_level_viewport_camera_info(BASIS + unreal.Vector(-400.0, 180.0, 100.0), unreal.Rotator(roll=0, pitch=-2, yaw=0))
        if st["i"] == 20:
            unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, "G:/Game/Ash/Saved/KleidungSichtung/07_Masken_probe.png")
        if st["i"] >= 20 and (os.path.exists("G:/Game/Ash/Saved/KleidungSichtung/07_Masken_probe.png") or st["i"] > 900):
            unreal.unregister_slate_post_tick_callback(st["h"])
            for a in neu:
                eas.destroy_actor(a)
            print(TAG, "masken_probe Foto", os.path.exists("G:/Game/Ash/Saved/KleidungSichtung/07_Masken_probe.png"))

    st["h"] = unreal.register_slate_post_tick_callback(tick)
    print(TAG, "masken_probe aufgebaut")

elif PART == "unterkleidung":
    # Unterkleidung (S7even 24./25.10.: „das weiße Hemd passt nicht zum Mittelalter … man braucht einen Standard“): eigene Instanzen
    # MI_AshUnderwear_Shirt/Short (Kopien der MetaHuman-Standardinstanzen, bleiben bei einem Neuzusammenbau des MetaHuman erhalten),
    # ungefärbtes Leinen: beige Grundfarbe, Leinwandbindung statt Strick, keine Knötchen, matt. Alle Materialplätze des Standardstücks
    # MH_Ash_M_Outfits (4 Detailstufen × Hemd/Bruche) zeigen danach auf die neuen Instanzen.
    ORDNER = "/Game/Ash/Characters/Player/Kleidung"
    SRC = "/Game/MetaHumans/MH_Ash_M/Clothing/MI_WI_DefaultGarment_M_DG_bodyShapeA_"
    mel = unreal.MaterialEditingLibrary
    leinen = unreal.LinearColor(0.56, 0.45, 0.29, 1.0)       # ungefärbtes Leinen, linear, warm (sRGB etwa 198/178/146)
    leinen_hell = unreal.LinearColor(0.62, 0.52, 0.36, 1.0)
    tex = {n: unreal.load_asset(p) for n, p in (("weave", "/Game/MetaHumans/Common/Optional/Clothing/Common/Materials/Textures/micro_weave_plain"),
                                                ("weave_n", "/Game/MetaHumans/Common/Optional/Clothing/Common/Materials/Textures/micro_weave_plain_normal"))}
    if not all(tex.values()):
        # Texturen liegen woanders: aus der Quell-Instanz holen (Parameter B_DetailTex_Color / B_detailTex_normal)
        q = unreal.load_asset(SRC + "Shirt")
        tex["weave"] = tex["weave"] or mel.get_material_instance_texture_parameter_value(q, "B_DetailTex_Color")
        tex["weave_n"] = tex["weave_n"] or mel.get_material_instance_texture_parameter_value(q, "B_detailTex_normal")
    neu_mi = {}
    for teil, farbe in (("Shirt", leinen_hell), ("Short", leinen)):
        ziel = f"{ORDNER}/MI_AshUnderwear_{teil}"
        if not eal.does_asset_exist(ziel):
            eal.duplicate_asset(SRC + teil, ziel)
        mi = unreal.load_asset(ziel)
        for pn in ("diffuse_color_1", "diffuse_color_2"):
            mel.set_material_instance_vector_parameter_value(mi, pn, farbe)
        mel.set_material_instance_texture_parameter_value(mi, "DetailTex_Color", tex["weave"])
        mel.set_material_instance_texture_parameter_value(mi, "detailTex_normal", tex["weave_n"])
        mel.set_material_instance_scalar_parameter_value(mi, "DetailTex_UVTtiling", 60.0)
        mel.set_material_instance_scalar_parameter_value(mi, "detailColor_txOverlay", 0.35)
        mel.set_material_instance_scalar_parameter_value(mi, "pilling_diffuse_strength", 0.0)
        mel.set_material_instance_scalar_parameter_value(mi, "pilling_normal_strength", 0.0)
        mel.set_material_instance_scalar_parameter_value(mi, "WearMaskStrength", 0.35)
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi, only_if_is_dirty=False)
        neu_mi[teil] = mi
    outfit = unreal.load_asset(OUTFIT)
    mats = [unreal.SkeletalMaterial(material_interface=neu_mi["Short" if "Short" in str(m.get_editor_property("material_slot_name")) else "Shirt"],
                                    material_slot_name=m.get_editor_property("material_slot_name")) for m in outfit.get_editor_property("materials")]
    outfit.modify()
    outfit.set_editor_property("materials", mats)
    eal.save_loaded_asset(outfit, only_if_is_dirty=False)
    print(TAG, "unterkleidung", [(str(m.get_editor_property("material_slot_name")), m.get_editor_property("material_interface").get_name()) for m in unreal.load_asset(OUTFIT).get_editor_property("materials")][:2],
          "Stoff:", tex["weave"].get_name() if tex["weave"] else None)

elif PART == "unterkleidung_probe":
    # Kontrollbild ohne Play: Figur in Unterkleidung von vorn und von der Seite -> Ash/Saved/KleidungSichtung/08_Unterkleidung.png
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    seq = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/MH/AS_BH_Idle_Seq_MH")
    BASIS = unreal.Vector(-220000.0, -220000.0 + 3000.0, 0.0)   # helle Stelle der Passform-Serie (Reihe 1)
    neu = []
    for k, gier in enumerate((90.0, 0.0, -90.0)):
        ort = BASIS + unreal.Vector(0.0, k * 110.0, 0.0)
        act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, ort, unreal.Rotator(roll=0, pitch=0, yaw=gier))
        act.set_actor_label(f"AshProbe_Unter_{k}")
        c = act.skeletal_mesh_component
        c.set_editor_property("skeletal_mesh_asset", unreal.load_asset(BODY))
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        c.set_editor_property("animation_data", unreal.SingleAnimationPlayData(anim_to_play=seq, saved_looping=False, saved_playing=False, saved_position=0.0))
        neu.append(act)
        for mesh in ("/Game/MetaHumans/MH_Ash_M/Face/SKM_MH_Ash_M_FaceMesh", OUTFIT):
            a2 = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, ort, unreal.Rotator(roll=0, pitch=0, yaw=gier))
            a2.set_actor_label(f"AshProbe_Unter_{k}_{mesh.rsplit('/', 1)[1]}")
            a2.skeletal_mesh_component.set_editor_property("skeletal_mesh_asset", unreal.load_asset(mesh))
            a2.skeletal_mesh_component.set_leader_pose_component(c, True, False)
            neu.append(a2)
    st = {"i": 0}
    DATEI = "G:/Game/Ash/Saved/KleidungSichtung/08_Unterkleidung.png"

    def tick(dt):
        st["i"] += 1
        if st["i"] == 5:
            ues.set_level_viewport_camera_info(BASIS + unreal.Vector(-300.0, 110.0, 100.0), unreal.Rotator(roll=0, pitch=-2, yaw=0))
        if st["i"] == 20:
            unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, DATEI)
        if st["i"] >= 20 and (os.path.exists(DATEI) or st["i"] > 900):
            unreal.unregister_slate_post_tick_callback(st["h"])
            for a in neu:
                eas.destroy_actor(a)
            print(TAG, "unterkleidung_probe Foto", os.path.exists(DATEI))

    st["h"] = unreal.register_slate_post_tick_callback(tick)
    print(TAG, "unterkleidung_probe aufgebaut")

elif PART == "unsichtbar":
    # Standard = nur Bruche (S7even 25.10.: „Es soll nur eine Hose da sein“): Hemd-Plätze (1/3/5/7) des Standardstücks bekommen ein
    # unsichtbares Material; die Bruche (0/2/4/6) schaltet AC_AshKleidung bei angelegter Hose auf dasselbe Material.
    ORDNER = "/Game/Ash/Characters/Player/Kleidung"
    mel = unreal.MaterialEditingLibrary
    if not eal.does_asset_exist(f"{ORDNER}/M_AshUnsichtbar"):
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_AshUnsichtbar", ORDNER, unreal.Material, unreal.MaterialFactoryNew())
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
        m.set_editor_property("two_sided", False)
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 0)
        k.set_editor_property("r", 0.0)
        mel.connect_material_property(k, "", unreal.MaterialProperty.MP_OPACITY_MASK)
        mel.recompile_material(m)
        eal.save_loaded_asset(m, only_if_is_dirty=False)
    unsichtbar = unreal.load_asset(f"{ORDNER}/M_AshUnsichtbar")
    outfit = unreal.load_asset(OUTFIT)
    mats = outfit.get_editor_property("materials")
    neu_ = [unreal.SkeletalMaterial(material_interface=(unsichtbar if "Shirt" in str(m.get_editor_property("material_slot_name")) else m.get_editor_property("material_interface")),
                                    material_slot_name=m.get_editor_property("material_slot_name")) for m in mats]
    outfit.modify()
    outfit.set_editor_property("materials", neu_)
    eal.save_loaded_asset(outfit, only_if_is_dirty=False)
    print(TAG, "unsichtbar", [(str(m.get_editor_property("material_slot_name")), m.get_editor_property("material_interface").get_name()) for m in unreal.load_asset(OUTFIT).get_editor_property("materials")][:4])

elif PART == "koerper_tausch":
    # Vollständiger Körper (Kleidung/Probe/MH_Ash_M_Body, Sockel/Physik/LODs übertragen) ersetzt den ausgeschnittenen am alten Pfad.
    # Rename speichert Verweisende direkt (Lehre 20.10.); danach zeigen die Spieler-BPs mit CharacterMesh0 auf den neuen Körper.
    ALT_NEU = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh_Ausgeschnitten"
    VOLL = "/Game/Ash/Characters/Player/Kleidung/Probe/MH_Ash_M_Body"
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    if eal.does_asset_exist(VOLL) and not eal.does_asset_exist(ALT_NEU):
        alt = eal.load_asset(BODY)
        voll = eal.load_asset(VOLL)
        if alt.num_sockets() != voll.num_sockets():
            raise RuntimeError(f"{TAG}: Sockelzahl alt {alt.num_sockets()} ≠ neu {voll.num_sockets()} – erst Sockel übertragen")
        ok1 = eal.rename_asset(BODY, ALT_NEU)
        ok2 = eal.rename_asset(VOLL, BODY)
        print(TAG, "koerper_tausch rename", ok1, ok2)
    neu_body = eal.load_asset(BODY)
    for bp_pfad in (PLAYER, PLAYER + "_F"):
        bp = eal.load_asset(bp_pfad)
        if not bp:
            continue
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = lib.get_object(lib.get_data(h))
            if o and isinstance(o, unreal.SkeletalMeshComponent) and o.get_name().replace("_GEN_VARIABLE", "") == "CharacterMesh0":
                o.set_editor_property("skeletal_mesh_asset", neu_body)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        eal.save_loaded_asset(bp, only_if_is_dirty=False)
        print(TAG, "koerper_tausch", bp_pfad.rsplit("/", 1)[1], "CharacterMesh0 ->", neu_body.get_name())
    ss = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    print(TAG, "koerper_tausch fertig: Verts LOD0", ss.get_num_verts(neu_body, 0), "Sockel", neu_body.num_sockets(), "alt liegt unter", ALT_NEU if eal.does_asset_exist(ALT_NEU) else "-")

elif PART == "bruche_import":
    # Lumpen-Bruche (S7even 25.10.): SK_AshBruche.fbx aus Tools/blender/kleidung_bruche.py per Interchange mit MetaHuman-Skelett importieren,
    # Lumpen-Stoff auf MI_AshUnderwear_Short (Abnutzung, Schmutz, zwei Töne), MH_Outfit in beiden Spieler-BPs auf das neue Modell.
    ORDNER = "/Game/Ash/Characters/Player/Kleidung"
    QUELLE = "G:/Game/Tools/blender/out/kleidung/SK_AshBruche.fbx"
    skel = unreal.load_asset(BODY).get_editor_property("skeleton")
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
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
    mgr.import_asset(ORDNER, unreal.InterchangeManager.create_source_data(QUELLE), params)
    mesh = unreal.load_asset(f"{ORDNER}/SK_AshBruche")
    if not mesh:
        raise RuntimeError(f"{TAG}: SK_AshBruche nicht importiert")
    mel = unreal.MaterialEditingLibrary
    mi = unreal.load_asset(f"{ORDNER}/MI_AshUnderwear_Short")
    # Lumpen-Stoff: zwei ungleiche Leinentöne, starke Abnutzung, Schmutz-Overlay, grobe Bindung
    # S7even 25.10.: „Wieso ist sie grau-weiß? Das soll einfach eine Leinenunterhose sein“ -> kräftiges, ungefärbtes Leinen, wenig Abnutzung
    mel.set_material_instance_vector_parameter_value(mi, "diffuse_color_1", unreal.LinearColor(0.50, 0.37, 0.21, 1.0))
    mel.set_material_instance_vector_parameter_value(mi, "diffuse_color_2", unreal.LinearColor(0.42, 0.31, 0.18, 1.0))
    mel.set_material_instance_scalar_parameter_value(mi, "WearMaskStrength", 0.3)
    mel.set_material_instance_scalar_parameter_value(mi, "MacroTexStrength", 0.2)
    mel.set_material_instance_scalar_parameter_value(mi, "DetailTex_UVTtiling", 45.0)
    mel.set_material_instance_scalar_parameter_value(mi, "detailColor_txOverlay", 0.25)
    mel.set_material_instance_scalar_parameter_value(mi, "DetailTex_VariationStrength", 0.6)
    # Bund = Materialzweig B des Epic-Standardstücks (blaugrau; S7even: „Was soll der graue Rand?“) -> dasselbe Leinen
    mel.set_material_instance_vector_parameter_value(mi, "B_diffuse_color_1", unreal.LinearColor(0.50, 0.37, 0.21, 1.0))
    for n in ("B_DetailTex_Color", "B_detailTex_normal"):
        q = mel.get_material_instance_texture_parameter_value(mi, n.replace("B_D", "D").replace("B_d", "d"))
        if q:
            mel.set_material_instance_texture_parameter_value(mi, n, q)
    mel.set_material_instance_scalar_parameter_value(mi, "B_FuzzAmount", 0.3)
    # Bund ist Zweig C (Gummizug: metallisch, glatt, schwarz) -> Leinen, matt, kein Metall
    mel.set_material_instance_vector_parameter_value(mi, "C_color", unreal.LinearColor(0.50, 0.37, 0.21, 1.0))
    for n, v in (("c_metalness value", 0.0), ("C_roughness value", 0.9), ("C_specular value", 0.3), ("C_pearlyCol", 0.0)):
        mel.set_material_instance_scalar_parameter_value(mi, n, v)
    mel.set_material_instance_static_switch_parameter_value(mi, "C_UsePearlyColor", False)
    # der graue Bund war die aufgedruckte Grafik (PrintGraphic/Print1/Print2 mit schwarzer Farbe) -> aus
    for n in ("bDoPrintGraphic", "bDoPrint1", "bDoPrint2"):
        mel.set_material_instance_static_switch_parameter_value(mi, n, False)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi, only_if_is_dirty=False)
    # (25.10.: der dunkle Bund kam aus keiner dieser Stellen, sondern aus der AO-Textur des Stücks, Rot-Kanal 0 am Bund -> Teil bruche_ao)
    mesh.modify()
    mesh.set_editor_property("materials", [unreal.SkeletalMaterial(material_interface=mi, material_slot_name=m.get_editor_property("material_slot_name")) for m in mesh.get_editor_property("materials")])
    eal.save_loaded_asset(mesh, only_if_is_dirty=False)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    for bp_pfad in (PLAYER, PLAYER + "_F"):
        bp = eal.load_asset(bp_pfad)
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = lib.get_object(lib.get_data(h))
            if o and isinstance(o, unreal.SkeletalMeshComponent) and o.get_name().replace("_GEN_VARIABLE", "") == "MH_Outfit":
                o.set_editor_property("skeletal_mesh_asset", mesh)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        eal.save_loaded_asset(bp, only_if_is_dirty=False)
    ss = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    print(TAG, "bruche_import", "Verts", ss.get_num_verts(mesh, 0), "Skelett", mesh.get_editor_property("skeleton").get_name(), "Knochen", len(bones(mesh)),
          "Material", [m.get_editor_property("material_interface").get_name() for m in mesh.get_editor_property("materials")], "MH_Outfit umgesetzt in beiden BPs")

elif PART == "bruche_ao":
    # Bund der Bruche war dunkel (S7even 25.10.: „Was soll der graue Rand?“): die AO-Textur DG_bodyShapeA_Short_AO des Epic-Stücks hat im
    # Rot-Kanal (= AO) am Bund den Wert 0, Farbe/Zweig B/C/Druck/Normalen waren es nicht. Ersatz: einfarbige Textur (R 255, G 255, B 0) wie das
    # Original (TC_DEFAULT, sRGB), aus Tools/kleidung_bruche_ao.py, als AO-Parameter in MI_AshUnderwear_Short.
    ORDNER = "/Game/Ash/Characters/Player/Kleidung"
    t = unreal.AssetImportTask()
    for k, v in (("filename", "G:/Game/Tools/blender/out/kleidung/T_AshBruche_AO.png"), ("destination_path", ORDNER), ("automated", True), ("save", True), ("replace_existing", True)):
        t.set_editor_property(k, v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    tex = unreal.load_asset(f"{ORDNER}/T_AshBruche_AO")
    if not tex:
        raise RuntimeError(f"{TAG}: T_AshBruche_AO nicht importiert")
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    eal.save_loaded_asset(tex, only_if_is_dirty=False)
    mel = unreal.MaterialEditingLibrary
    mi = unreal.load_asset(f"{ORDNER}/MI_AshUnderwear_Short")
    mel.set_material_instance_texture_parameter_value(mi, "AO", tex)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi, only_if_is_dirty=False)
    print(TAG, "bruche_ao: AO =", mel.get_material_instance_texture_parameter_value(mi, "AO").get_name())

elif PART == "koerper_rt":
    # Bund der Bruche blieb dunkel, obwohl er vor der Haut lag (25.10.): Lumens Hardware-Strahlverfolgung nimmt die per Maske ausgeblendete
    # Haut als festen Körper und schluckt das indirekte Licht davor (ohne Lumen-HWRT bzw. ohne Skelettmodelle in der RT-Szene war der Bund hell).
    # Darum der Spielerkörper (CharacterMesh0) raus aus der Strahlverfolgungs-Szene; Gesicht und Kleidung bleiben drin.
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    for bp_pfad in (PLAYER, PLAYER + "_F"):
        bp = eal.load_asset(bp_pfad)
        if not bp:
            continue
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = lib.get_object(lib.get_data(h))
            if o and isinstance(o, unreal.SkeletalMeshComponent) and o.get_name().replace("_GEN_VARIABLE", "") == "CharacterMesh0":
                o.set_editor_property("visible_in_ray_tracing", False)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        eal.save_loaded_asset(bp, only_if_is_dirty=False)
        print(TAG, "koerper_rt", bp_pfad.rsplit("/", 1)[1], "CharacterMesh0 visible_in_ray_tracing = False")

elif PART == "haut_export":
    # Gebackene Hautfarbe des Körpers (T_Body_BC, 4096) als PNG herauslegen -> Tools/kleidung_haut_unterwaesche.py übermalt die Unterwäsche.
    mel = unreal.MaterialEditingLibrary
    mi = eal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/Materials/MI_Body_Baked")
    t = mel.get_material_instance_texture_parameter_value(mi, "Basecolor Baked")
    task = unreal.AssetExportTask()
    for k, v in (("object", t), ("filename", "G:/Game/Ash/Saved/KleidungSichtung/haut_Basecolor Baked.png"), ("automated", True), ("replace_identical", True), ("prompt", False)):
        task.set_editor_property(k, v)
    print(TAG, "haut_export", t.get_name(), unreal.Exporter.run_asset_export_task(task))

elif PART == "haut_import":
    # Hautfarbe ohne gemalte Unterwäsche (S7even 25.10.: „Ich kann immerfort durch den Charakter durchsehen“ – Haut unter der Bruche bleibt
    # jetzt ganz, Maske nur noch für richtige Kleidung). T_AshBody_BC.png aus kleidung_haut_unterwaesche.py einlesen wie das Original
    # (TC_DEFAULT, sRGB) und in MI_Body_Baked als „Basecolor Baked“ setzen; das Epic-Original T_Body_BC bleibt unangetastet.
    ORDNER = "/Game/Ash/Characters/Player/Kleidung"
    t = unreal.AssetImportTask()
    for k, v in (("filename", "G:/Game/Tools/blender/out/kleidung/T_AshBody_BC.png"), ("destination_path", ORDNER), ("automated", True), ("save", True), ("replace_existing", True)):
        t.set_editor_property(k, v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    tex = unreal.load_asset(f"{ORDNER}/T_AshBody_BC")
    if not tex:
        raise RuntimeError(f"{TAG}: T_AshBody_BC nicht importiert")
    orig = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/Baked/T_Body_BC")
    for k in ("srgb", "compression_settings", "lod_group", "mip_gen_settings"):
        tex.set_editor_property(k, orig.get_editor_property(k))
    eal.save_loaded_asset(tex, only_if_is_dirty=False)
    mel = unreal.MaterialEditingLibrary
    mi = eal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/Materials/MI_Body_Baked")
    mel.set_material_instance_texture_parameter_value(mi, "Basecolor Baked", tex)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi, only_if_is_dirty=False)
    print(TAG, "haut_import: Basecolor Baked =", mel.get_material_instance_texture_parameter_value(mi, "Basecolor Baked").get_name(), (tex.blueprint_get_size_x(), tex.blueprint_get_size_y()))

elif PART == "bruche_cultist":
    # Standard-Unterhose = kurze Lumpenhose aus dem Cultist-Paket (S7even 25.10.: Boxershorts-Form der Epic-Hose gefiel nicht, „keine lange
    # Hose“, Wahl Nr. 36 der Lager-Sichtung). Modell auf MetaHuman-Maß, UE5-Mannequin-Skelett, folgt dem Körper per Leader-Pose (wie ROG).
    # Eigene Materialinstanz (Leinen-Tönung über die Färbe-Maske des Pakets), MH_Outfit in beiden Spieler-BPs; Maske Shorts kommt über
    # apply_kleidung.py (BrucheMaske). Das Epic-Stück SK_AshBruche bleibt als Datei liegen (ungenutzt).
    ORDNER = "/Game/Ash/Characters/Player/Kleidung"
    HOSE = "/Game/Vendor/Cultist/CharacterParts_Cultist/Meshes/UE5_Mannequin/Pants_Shoes/SK_ma_meta_tal_nrw_slave_pants_short_01"
    ELTERN = "/Game/Vendor/Cultist/CharacterParts_Cultist/Materials/MI_cultist_pants_01"
    mel = unreal.MaterialEditingLibrary
    mi_pfad = f"{ORDNER}/MI_AshBruche_Cultist"
    if eal.does_asset_exist(mi_pfad):
        mi = eal.load_asset(mi_pfad)
    else:
        mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset("MI_AshBruche_Cultist", ORDNER, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", eal.load_asset(ELTERN))
    # „R: Primary“ tönt den Hauptstoff multiplikativ (Paket: graugrün 0,46/0,50/0,44 auf grau-grüner Albedo ≈ 0,30/0,33/0,28).
    # Ziel ungefärbtes Leinen ≈ 0,50/0,37/0,21 linear -> Tönung = Ziel / Albedo (über 1 erlaubt); Probe mit 0,85/0,66/0,42 blieb graugrün.
    mel.set_material_instance_vector_parameter_value(mi, "R: Primary", unreal.LinearColor(1.7, 1.15, 0.75, 1.0))
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi, only_if_is_dirty=False)
    hose = eal.load_asset(HOSE)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    for bp_pfad in (PLAYER, PLAYER + "_F"):
        bp = eal.load_asset(bp_pfad)
        if not bp:
            continue
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = lib.get_object(lib.get_data(h))
            if o and isinstance(o, unreal.SkeletalMeshComponent) and o.get_name().replace("_GEN_VARIABLE", "") == "MH_Outfit":
                o.set_editor_property("skeletal_mesh_asset", hose)
                o.set_material(0, mi)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        eal.save_loaded_asset(bp, only_if_is_dirty=False)
        print(TAG, "bruche_cultist", bp_pfad.rsplit("/", 1)[1], "MH_Outfit ->", hose.get_name())
    print(TAG, "bruche_cultist fertig:", mi.get_name(), "Eltern", mi.get_editor_property("parent").get_name())

elif PART == "bruche_knie":
    # Standard-Unterhose = knielange Leinenhose (S7even 25.10. abends: „ein gutes Ergebnis“ – keine lange Hose, keine Risse, Leinen):
    # Cultist-Stoffhose caster_pants_02 (MetaHuman-Maß) in Blender unter dem Knie geschnitten (Tools/blender/kleidung_bruche_knie.py),
    # Interchange-Import mit dem MetaHuman-Skelett (Blender bindet um), Material: Albedo neutral weiß + Leinen-Tönung (die Paket-Albedo ist fast schwarz,
    # 0,05 linear, eine Tönung ×10 würde nur Rauschen verstärken), Normal/ORM des Pakets bleiben. MH_Outfit in beiden Spieler-BPs.
    ORDNER = "/Game/Ash/Characters/Player/Kleidung"
    # Dateiname = Modellname. „_MH“ seit 27.10. (MetaHuman-Skelett): ein Neuimport unter dem alten Namen behielt das Paket-Skelett,
    # SkeletalMesh.skeleton ist per Python nicht schreibbar – darum neues Modell, das alte SK_AshBruche_Knie bleibt ungenutzt liegen.
    QUELLE = "G:/Game/Tools/blender/out/kleidung/SK_AshBruche_Knie_MH.fbx"
    ELTERN = "/Game/Vendor/Cultist/CharacterParts_Cultist/Materials/MI_cultist_pants_01"
    # seit 27.10. am MetaHuman-Skelett des Körpers (Blender bindet die Hose um; das Paket-Skelett ließ sie in der Spielhaltung nach vorn wandern)
    skel = unreal.load_asset(BODY).get_editor_property("skeleton")
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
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
    mgr.import_asset(ORDNER, unreal.InterchangeManager.create_source_data(QUELLE), params)
    mesh = unreal.load_asset(f"{ORDNER}/SK_AshBruche_Knie_MH")
    if not mesh:
        raise RuntimeError(f"{TAG}: SK_AshBruche_Knie_MH nicht importiert")
    mel = unreal.MaterialEditingLibrary
    mi_pfad = f"{ORDNER}/MI_AshBruche_Leinen"
    if eal.does_asset_exist(mi_pfad):
        mi = eal.load_asset(mi_pfad)
    else:
        mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset("MI_AshBruche_Leinen", ORDNER, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", eal.load_asset(ELTERN))
    mel.set_material_instance_texture_parameter_value(mi, "Albedo", unreal.load_object(None, "/Engine/EngineResources/WhiteSquareTexture.WhiteSquareTexture"))
    mel.set_material_instance_vector_parameter_value(mi, "R: Primary", unreal.LinearColor(0.50, 0.37, 0.21, 1.0))   # ungefärbtes Leinen, linear
    mel.set_material_instance_scalar_parameter_value(mi, "R: Roughness Multiplier", 1.0)
    mel.update_material_instance(mi)
    eal.save_loaded_asset(mi, only_if_is_dirty=False)
    mesh.modify()
    mesh.set_editor_property("materials", [unreal.SkeletalMaterial(material_interface=mi, material_slot_name=m.get_editor_property("material_slot_name")) for m in mesh.get_editor_property("materials")])
    eal.save_loaded_asset(mesh, only_if_is_dirty=False)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    for bp_pfad in (PLAYER, PLAYER + "_F"):
        bp = eal.load_asset(bp_pfad)
        if not bp:
            continue
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = lib.get_object(lib.get_data(h))
            if o and isinstance(o, unreal.SkeletalMeshComponent) and o.get_name().replace("_GEN_VARIABLE", "") == "MH_Outfit":
                if o.get_editor_property("skeletal_mesh_asset") == mesh and o.get_material(0) == mi:
                    print(TAG, "bruche_knie", bp_pfad.rsplit("/", 1)[1], "MH_Outfit schon richtig – BP nicht angefasst (andere Chats arbeiten darin)")
                    break
                o.set_editor_property("skeletal_mesh_asset", mesh)
                o.set_material(0, mi)
                unreal.BlueprintEditorLibrary.compile_blueprint(bp)
                eal.save_loaded_asset(bp, only_if_is_dirty=False)
                print(TAG, "bruche_knie", bp_pfad.rsplit("/", 1)[1], "MH_Outfit ->", mesh.get_name())
    ss = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    b = mesh.get_imported_bounds()
    print(TAG, "bruche_knie fertig: Verts", ss.get_num_verts(mesh, 0), "z", round(b.origin.z - b.box_extent.z, 1), "bis", round(b.origin.z + b.box_extent.z, 1), "Skelett", mesh.get_editor_property("skeleton").get_name(), "Material", mi.get_name())

elif PART == "stuecke_2710":
    # S7even 27.10. (Zuordnungsseite): Leinenhemd/-hose/Schuhe = Teil 650 (CGTrader „Medieval Clothes“, Hose in Originalfarbe),
    # Wollwams = ROG SK_Chest1_Heavy_T1 (052), Wollhose = ROG SK_Pants_Heavy_T1_Dark (081), Test-Helm = ROG SK_Helm0_Medium_T1 (003).
    # In Blender auf den MetaHuman umgesetzt und gebunden (Tools/blender/kleidung_umbinden.py), Masken aus dem Stück selbst
    # (Tools/blender/kleidung_maske_aus_stueck.py). Hier: Import mit dem Körper-Skelett, ROG-Texturen + Material-Instanzen (Eltern
    # M_Armor_ORM aus Vendor/ROG, Werte wie im Lager), 650 behält sein Material aus Vendor/CGTrader, Masken (Graustufen).
    ORDNER = "/Game/Ash/Characters/Player/Kleidung"
    TEXORDNER = ORDNER + "/Texturen"
    OUT = "G:/Game/Tools/blender/out/kleidung/"
    ROG_ELTERN = "/Game/Vendor/ROG_Modular_Armor/Common/Materials/M_Armor_ORM"
    M650 = "/Game/Vendor/CGTrader/medieval_clothes/Material"
    ROG_MI = {   # Name: (Diffuse, ORM, Normal, Skalare) – Werte aus dem Lager (MI_*_ROG_Male)
        "MI_AshWool_Chest": ("T_Chest_Heavy_T1_m1_D1", "T_Chest_Heavy_T1_m1_ORM1", "T_Chest_Heavy_T1_m1_N1",
                             {"Detail Normal Tiling": 15.0, "Detail Normal Texture Power": 0.3, "Swap ORM Roughness to 1": 0.1}),
        "MI_AshWool_Pants": ("T_Pants_Heavy_1_3_4_5_mat1_D", "T_Pants_Heavy_1_3_4_5_mat1_ORM", "T_Pants_Heavy_1_3_4_5_mat1_N",
                             {"Normal Texture Power": 1.5, "Swap ORM Roughness to 1": 0.25}),
        "MI_AshLinen_Helm": ("T_GS_Helm_T1_2_m1_D", "T_GS_Helm_T1_2_m1_ORM", "T_GS_Helm_T1_2_m1_N", {"Swap ORM Roughness to 1": 0.5}),
    }
    MODELLE = {"SK_AshLinen_Shirt_MH": M650, "SK_AshLinen_Pants_MH": M650, "SK_AshLinen_Shoes_MH": M650,
               "SK_AshWool_Chest_MH": "MI_AshWool_Chest", "SK_AshWool_Pants_MH": "MI_AshWool_Pants", "SK_AshLinen_Helm_MH": "MI_AshLinen_Helm"}
    MASKEN = ["LinenShirt", "LinenPants", "LinenShoes", "WoolChest", "WoolPants"]
    if len(sys.argv) > 2:   # nur diese Modelle neu (28.10.: Haube über die Ohren), Texturen/Instanzen/Masken bleiben
        MODELLE = {k: v for k, v in MODELLE.items() if k in sys.argv[2:]}; ROG_MI = {}; MASKEN = []
    at = unreal.AssetToolsHelpers.get_asset_tools()
    mel = unreal.MaterialEditingLibrary

    def bild_import(datei, ziel):
        t = unreal.AssetImportTask()
        for k, v in (("filename", datei), ("destination_path", ziel), ("automated", True), ("save", True), ("replace_existing", True)):
            t.set_editor_property(k, v)
        at.import_asset_tasks([t])
        return unreal.load_asset(str(t.get_editor_property("imported_object_paths")[0]))

    # 1. Texturen (Farbe sRGB, ORM als Masken, Normal als Normal-Map)
    for name, (d, orm, n, _) in ROG_MI.items():
        for tex_name, art in ((d, "D"), (orm, "ORM"), (n, "N")):
            datei = OUT + "tex/" + tex_name + (".png" if art == "N" else ".tga")
            tex = bild_import(datei, TEXORDNER)
            if art == "ORM":
                tex.set_editor_property("srgb", False); tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
            elif art == "N":
                tex.set_editor_property("srgb", False); tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            eal.save_loaded_asset(tex, only_if_is_dirty=False)
    # 2. Material-Instanzen
    for name, (d, orm, n, skalare) in ROG_MI.items():
        pfad = f"{ORDNER}/{name}"
        mi = eal.load_asset(pfad) if eal.does_asset_exist(pfad) else at.create_asset(name, ORDNER, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, eal.load_asset(ROG_ELTERN))
        for param, tex_name in (("Diffuse", d), ("ORM", orm), ("Normal", n)):
            mel.set_material_instance_texture_parameter_value(mi, param, eal.load_asset(f"{TEXORDNER}/{tex_name}"))
        for param, wert in skalare.items():
            mel.set_material_instance_scalar_parameter_value(mi, param, wert)
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi, only_if_is_dirty=False)
    # 3. Modelle mit dem Körper-Skelett (Interchange, Muster bruche_knie)
    skel = unreal.load_asset(BODY).get_editor_property("skeleton")
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    ss = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    for modell, mat in MODELLE.items():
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
        mgr.import_asset(ORDNER, unreal.InterchangeManager.create_source_data(f"{OUT}{modell}.fbx"), params)
        mesh = unreal.load_asset(f"{ORDNER}/{modell}")
        if not mesh:
            raise RuntimeError(f"{TAG}: {modell} nicht importiert")
        mi = eal.load_asset(mat if mat.startswith("/Game/") else f"{ORDNER}/{mat}")
        mesh.modify()
        mesh.set_editor_property("materials", [unreal.SkeletalMaterial(material_interface=mi, material_slot_name=m.get_editor_property("material_slot_name")) for m in mesh.get_editor_property("materials")])
        eal.save_loaded_asset(mesh, only_if_is_dirty=False)
        b = mesh.get_imported_bounds()
        print(TAG, "stuecke_2710", modell, "Verts", ss.get_num_verts(mesh, 0), "z", round(b.origin.z - b.box_extent.z, 1), "bis", round(b.origin.z + b.box_extent.z, 1),
              "Skelett", mesh.get_editor_property("skeleton").get_name(), "Plätze", len(mesh.get_editor_property("materials")), "Material", mi.get_name())
    # 4. Masken aus den Stücken (wie masken_import)
    for name in MASKEN:
        tex = bild_import(f"{OUT}masken/T_AshClothMask_{name}.png", ORDNER)
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        eal.save_loaded_asset(tex, only_if_is_dirty=False)
    print(TAG, "stuecke_2710 fertig: Masken", MASKEN)

elif PART == "stuecke_2810":
    # S7even 28.10.: Wollstiefel = Krieger-Paket SK_UE5_Fantasy_Hero_Shoes (693), Lederschuhe = Moore SKM_Civilian_Shoes_A_MH (623),
    # Ledermütze = ROG SK_Helm0_Medium_T2 (6), Wollmütze = Form der Leinenmütze mit dunkler, matter Instanz, Lederhandschuhe = ROG
    # SK_Gloves_08_Type3_Medium_T2 (236, nur Modell – Platz Hände fehlt noch). Umgebunden mit Tools/blender/kleidung_umbinden.py.
    ORDNER = "/Game/Ash/Characters/Player/Kleidung"
    TEXORDNER = ORDNER + "/Texturen"
    OUT = "G:/Game/Tools/blender/out/kleidung/"
    ROG = "/Game/Vendor/ROG_Modular_Armor/Common/Materials/M_Armor_ORM"
    PBR = "/InterchangeAssets/Materials/PBRSurfaceMaterial_MR"
    # Name: (Eltern, {Textur-Parameter: Datei}, {Skalar: Wert}); Datei ohne Endung = schon importiert (Texturen-Ordner)
    MIS = {
        "MI_AshLeather_Gloves": (ROG, {"Diffuse": "T_Gloves_07_08_09_10_m3_set_BlackWhite_D.tga", "ORM": "T_Gloves_07_08_09_10_ORM.tga", "Normal": "T_Gloves_07_08_09_10_N.png"},
                                 {"Diffuse Texture Multiply": 1.5, "Diffuse Texture Power": 1.1}),
        # Stiefel und Schuhe auch über M_Armor_ORM: dort gibt es einen Farbton (Moore färbt im Original über eine Maske, roh ist es grell orange)
        "MI_AshWool_Boots": (ROG, {"Diffuse": "T_Fantasy_Hero_Albedo_01.tga", "Normal": "T_Fantasy_Hero_Normals.tga"},
                             {"Diffuse Texture Power": 1.4, "Swap ORM Roughness to 1": 0.9, "Swap ORM Metallic to 1": 0.0, "Diffuse Color Tint": (0.45, 0.4, 0.36)}),
        "MI_AshLeather_Shoes": (ROG, {"Diffuse": "T_AshLeather_Shoes_D.png",   # Moore-Farbe entsättigt und abgedunkelt (roh grell orange)
                                 "Normal": "T_Civilian_Shoe_A_Normal.tga"},
                                {"Diffuse Texture Power": 1.0, "Swap ORM Roughness to 1": 0.55, "Swap ORM Metallic to 1": 0.0, "Diffuse Color Tint": (1.0, 1.0, 1.0)}),
        "MI_AshWool_Helm": (ROG, {"Diffuse": "T_GS_Helm_T1_2_m1_D", "ORM": "T_GS_Helm_T1_2_m1_ORM", "Normal": "T_GS_Helm_T1_2_m1_N"},
                            {"Diffuse Texture Multiply": 0.55, "Diffuse Texture Power": 1.2, "Swap ORM Roughness to 1": 0.9}),
        "MI_AshLeather_Helm": (ROG, {"Diffuse": "T_GS_Helm_T1_2_m1_D", "ORM": "T_GS_Helm_T1_2_m1_ORM", "Normal": "T_GS_Helm_T1_2_m1_N"},
                               {"Diffuse Texture Multiply": 0.85, "Diffuse Texture Power": 1.25, "Swap ORM Roughness to 1": 0.3, "Diffuse Color Tint": (0.6, 0.38, 0.22)}),
    }
    # 28.10. abends (§59): Wollstiefel mit dem Originalmaterial des Krieger-Pakets (Vendor), Lederschuhe sind jetzt das Moore-Original (Zeile zeigt auf Vendor)
    MODELLE = {"SK_AshLeather_Gloves_MH": "MI_AshLeather_Gloves", "SK_AshWool_Boots_MH": "/Game/Vendor/Warriors_Pack/Materials/Fantasy_Hero/M_Fantasy_Hero_01", "SK_AshLeather_Shoes_MH": "MI_AshLeather_Shoes",
               "SK_AshLeather_Helm_MH": "MI_AshLeather_Helm"}
    MASKEN = ["WoolBoots", "LeatherShoes"]
    at = unreal.AssetToolsHelpers.get_asset_tools()
    mel = unreal.MaterialEditingLibrary

    def bild_import(datei, ziel):
        t = unreal.AssetImportTask()
        for k, v in (("filename", datei), ("destination_path", ziel), ("automated", True), ("save", True), ("replace_existing", True)):
            t.set_editor_property(k, v)
        at.import_asset_tasks([t])
        return unreal.load_asset(str(t.get_editor_property("imported_object_paths")[0]))

    for name, (eltern, texe, skalare) in MIS.items():
        pfad = f"{ORDNER}/{name}"
        mi = eal.load_asset(pfad) if eal.does_asset_exist(pfad) else at.create_asset(name, ORDNER, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, eal.load_asset(eltern))
        for param, datei in texe.items():
            if "." in datei:
                tex = bild_import(OUT + "tex/" + datei, TEXORDNER)
                if "Normal" in param:
                    tex.set_editor_property("srgb", False); tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
                elif param in ("ORM", "AmbientOcclusionMap", "MetallicMap", "RoughnessMap"):
                    tex.set_editor_property("srgb", False); tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
                eal.save_loaded_asset(tex, only_if_is_dirty=False)
            else:
                tex = eal.load_asset(f"{TEXORDNER}/{datei}")
            mel.set_material_instance_texture_parameter_value(mi, param, tex)
        for param, wert in skalare.items():
            if isinstance(wert, tuple):
                mel.set_material_instance_vector_parameter_value(mi, param, unreal.LinearColor(*wert, 1.0))
            else:
                mel.set_material_instance_scalar_parameter_value(mi, param, wert)
        mel.update_material_instance(mi)
        eal.save_loaded_asset(mi, only_if_is_dirty=False)
        print(TAG, "stuecke_2810 Instanz", name)
    skel = unreal.load_asset(BODY).get_editor_property("skeleton")
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    ss = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    for modell, mat in MODELLE.items():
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
        mgr.import_asset(ORDNER, unreal.InterchangeManager.create_source_data(f"{OUT}{modell}.fbx"), params)
        mesh = unreal.load_asset(f"{ORDNER}/{modell}")
        if not mesh:
            raise RuntimeError(f"{TAG}: {modell} nicht importiert")
        mi = eal.load_asset(mat if mat.startswith("/Game/") else f"{ORDNER}/{mat}")
        mesh.modify()
        mesh.set_editor_property("materials", [unreal.SkeletalMaterial(material_interface=mi, material_slot_name=m.get_editor_property("material_slot_name")) for m in mesh.get_editor_property("materials")])
        eal.save_loaded_asset(mesh, only_if_is_dirty=False)
        b = mesh.get_imported_bounds()
        print(TAG, "stuecke_2810", modell, "Verts", ss.get_num_verts(mesh, 0), "z", round(b.origin.z - b.box_extent.z, 1), "bis", round(b.origin.z + b.box_extent.z, 1), "Material", mi.get_name())
    for name in MASKEN:
        tex = bild_import(f"{OUT}masken/T_AshClothMask_{name}.png", ORDNER)
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        eal.save_loaded_asset(tex, only_if_is_dirty=False)
    print(TAG, "stuecke_2810 fertig: Masken", MASKEN)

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
