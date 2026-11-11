# Altes Bett aus den ROG Modular Medieval Beds (S7even 23.10.: Variante C „schlicht hell“, kurze Beine, helles Holz).
# Acht Bauteile (gemeinsamer Nullpunkt am Boden) werden weit außerhalb der offenen Karte gesetzt, zu EINEM Modell
# /Game/Ash/Items/Bed/SM_AshBed_002 verschmolzen (Ordner je Gegenstand wie Bedroll/Torch), Holzteile mit MI_Bed_Light.
# Danach wird das Modell im Bauteil „StaticMesh“ von BP_AshBed gesetzt (Muster Gegenstands-BPs: Modell und Lage im BP,
# Tabelle neutral). Lange Seite des neuen Modells liegt auf Y; war die alte lange Seite auf X, wird um 90° gedreht.
# Karte wird NICHT gespeichert (nur Modell und BP). Darf erneut laufen: vorhandenes Modell wird wiederverwendet.
# Aufruf im Ash-Editor (kein Play): ue_remote.py "G:/Game/Tools/bett_rog.py" --timeout 300
import unreal

TAG = "ASH-BETT"
V = "/Game/Vendor/ROG_Medieval_Beds/"
TEILE = ["SM_01_Down_Legs_Short", "SM_02_Down_Bedhead_1", "SM_03_Sides", "SM_04_Top_Legs_Short", "SM_05_Top_Bedhead_1",
         "SM_06_Lounger", "SM_07-2_Cover_1", "SM_08-1_Pillow"]
HOLZ = [t for t in TEILE if "Cover" not in t and "Pillow" not in t]
HELL = V + "Materials/MI_Bed_Light"
ORDNER, ZIEL = "/Game/Ash/Items/Bed", "/Game/Ash/Items/Bed/SM_AshBed_002"
BP = "/Game/Ash/Items/BP_AshBed"
BASIS = unreal.Vector(-300000.0, -310000.0, 0.0)

eal = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
if not unreal.Paths.get_project_file_path().endswith("Ash.uproject"):
    raise RuntimeError(f"{TAG} läuft nicht in Ash")
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG} Play läuft")

# 1. Modell verschmelzen
if not eal.does_asset_exist(ZIEL):
    hell = unreal.load_asset(HELL)
    if hell is None:
        raise RuntimeError(f"{TAG} {HELL} fehlt – Vendor-Paket kopiert?")
    for a in eas.get_all_level_actors():   # Reste eines abgebrochenen Laufs
        if a.get_actor_label().startswith("AshBett"):
            eas.destroy_actor(a)
    actors = []
    for t in TEILE:
        sm = unreal.load_asset(V + "Meshes/" + t)
        if sm is None:
            raise RuntimeError(f"{TAG} fehlt {t}")
        a = eas.spawn_actor_from_object(sm, BASIS, unreal.Rotator(0, 0, 0))
        a.set_actor_label("AshBett_" + t)
        if t in HOLZ:
            a.static_mesh_component.set_material(0, hell)
        actors.append(a)
    if not eal.does_directory_exist(ORDNER):
        eal.make_directory(ORDNER)
    einst = unreal.MeshMergingSettings(lod_selection_type=unreal.MeshLODSelectionType.ALL_LODS, merge_physics_data=True,
                                       merge_materials=False, computed_light_map_resolution=False)
    # Nullpunkt des neuen Modells = gemeinsamer Nullpunkt der Teile (BASIS), nicht der Welt-Ursprung
    typ = type(einst.get_editor_property("pivot_type"))
    custom = next((getattr(typ, n) for n in dir(typ) if "CUSTOM" in n.upper()), None)
    if custom is None:
        raise RuntimeError(f"{TAG} kein CUSTOM-Pivot in {typ.__name__}: {[n for n in dir(typ) if n.isupper()]}")
    einst.set_editor_property("pivot_type", custom)
    einst.set_editor_property("custom_pivot_location", BASIS)
    # Der Editor hängt selbst „SM_“ vor den Namen (erster Lauf ergab SM_SM_AshBed_002)
    opt = unreal.MergeStaticMeshActorsOptions(destroy_source_actors=True, new_actor_label="AshBettMerge",
                                              base_package_name=ORDNER + "/AshBed_002", spawn_merged_actor=False, mesh_merging_settings=einst)
    sms.merge_static_mesh_actors(actors, opt)
    doppel = ORDNER + "/SM_SM_AshBed_002"
    if not eal.does_asset_exist(ZIEL) and eal.does_asset_exist(doppel):
        unreal.AssetToolsHelpers.get_asset_tools().rename_assets([unreal.AssetRenameData(unreal.load_asset(doppel), ORDNER, "SM_AshBed_002")])
        print(f"{TAG} {doppel} umbenannt nach {ZIEL}")
    for a in actors:   # falls destroy_source_actors nicht griff
        try:
            eas.destroy_actor(a)
        except Exception:
            pass
    if not eal.does_asset_exist(ZIEL):
        raise RuntimeError(f"{TAG} Verschmelzen ergab kein {ZIEL}; Ordner: {eal.list_assets(ORDNER, True, False)}")
sm_neu = unreal.load_asset(ZIEL)
if sms.get_simple_collision_count(sm_neu) == 0:
    sms.add_simple_collisions(sm_neu, unreal.ScriptCollisionShapeType.BOX)
eal.save_asset(ZIEL, only_if_is_dirty=False)
b = sm_neu.get_bounding_box()
groesse = (b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z)
mats = [m.material_interface.get_name() if m.material_interface else "None" for m in sm_neu.static_materials]
print(f"{TAG} Modell {ZIEL}: {groesse[0]:.0f}×{groesse[1]:.0f}×{groesse[2]:.0f} cm, z von {b.min.z:.0f}, "
      f"Dreiecke {sm_neu.get_num_triangles(0)}, LODs {sm_neu.get_num_lods()}, Kollision {sms.get_simple_collision_count(sm_neu)}, Materialien {mats}")

# 2. BP_AshBed: Bauteil StaticMesh auf das neue Modell
bp = unreal.load_asset(BP)
comps = {}
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    o = sdl.get_associated_object(d)
    if o is not None:
        comps.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (h, d))
m = sdl.get_object_for_blueprint(comps["StaticMesh"][1], bp)
if m.get_outer().get_name() != bp.generated_class().get_name():
    raise RuntimeError(f"{TAG} StaticMesh gehört {m.get_outer().get_name()} – abgebrochen")
alt = m.static_mesh
alt_rot = m.relative_rotation
yaw = alt_rot.yaw
if alt is not None and alt != sm_neu:
    ab = alt.get_bounding_box()
    s = m.relative_scale3d
    alt_x, alt_y = (ab.max.x - ab.min.x) * s.x, (ab.max.y - ab.min.y) * s.y
    if abs(alt_rot.yaw) % 180 > 45:   # alte Lage war schon gedreht: lange Seite tauschen
        alt_x, alt_y = alt_y, alt_x
    print(f"{TAG} vorher {alt.get_name()} {alt_x:.0f}×{alt_y:.0f} cm (Welt), Lage {m.relative_location} {alt_rot} {s}")
    yaw = 90.0 if alt_x > alt_y else 0.0   # neues Modell: lange Seite auf Y
m.set_editor_property("static_mesh", sm_neu)
m.set_editor_property("relative_rotation", unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
m.set_editor_property("relative_scale3d", unreal.Vector(1.0, 1.0, 1.0))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eal.save_loaded_asset(bp)
print(f"{TAG} BP_AshBed: StaticMesh = {sm_neu.get_name()}, Lage {m.relative_location}, Gier {yaw}, Maßstab 1; gespeichert")
print(f"{TAG} fertig")
