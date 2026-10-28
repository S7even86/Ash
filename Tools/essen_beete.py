# 28.10. Essen-Umzug A3: Beete auf Ultimate Farming. Vorher Tools/blender_beete.py (FBX in G:/AshLager/Quellen/Beete/, Quelle SM_Planter_D_02).
#   modelle  – sechs FBX nach /Game/Ash/Items/Farming/CropPlot/ (Beet: Erde MI_AshCropPlot_Soil – das Pflanzkasten-Material MI_Planter_D schiebt die Erde
#              über World Position Offset zu Spitzen hoch –, Rahmen MI_WoodenFence_Planters, einfache Kiste als Kollision; *_Fertilized: MI_AshCropPlot_Fertilized, ohne Kollision)
#   bp       – Bauteil FertilizedMesh der drei ESRPG-Beete (BP_Building_CropPlot_Small/Medium/Large) auf die passende Dünger-Schicht (docs/esrpg-changes.md)
#   futter   – A4: Futterstellen aus Tools/blender_futter.py (G:/AshLager/Quellen/Futter/) nach /Game/Ash/Items/Farming/Feeder/ (Trog MGE MI_OldWoodenTrough,
#              Körner MI_GrainBag_1_Grain, Rüben MI_Turnip_Fruit), dazu EmptyMesh/FoodMesh der ESRPG-Futterstellen BP_Building_PigFeeder/ChickenFeeder
# Bau-Modell der Tabelle: Tools/building_meshes_plan.py + Tools/ash_tables/apply_building_meshes.py.
# Aufruf: ue_remote.py "G:/Game/Tools/essen_beete.py modelle|bp|futter" --project Ash   (kein Play)
import sys
import unreal

TAG = "ASH-BEETE"
QUELLE, ZIEL = "G:/AshLager/Quellen/Beete/", "/Game/Ash/Items/Farming/CropPlot"   # 28.10. Ordner Farming (S7even)
# Die zwei Beet-Materialien liegen noch in Food/CropPlot: L_AshTests verweist auf sie, Umzug mit essen_farming_umzug.py --materialien
MAT = "/Game/Ash/Items/Food/CropPlot"
UF = "/Game/Vendor/UltimateFarming/Materials/"
BO = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Farming/BP_Building_CropPlot_"
GROESSEN = ("Small", "Medium", "Large")
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sme = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)


def importieren(name, mats, kiste, quelle=QUELLE, ziel=ZIEL):
    t = unreal.AssetImportTask()
    t.filename, t.destination_path, t.automated, t.save, t.replace_existing = f"{quelle}{name}.fbx", ziel, True, True, True
    ui = unreal.FbxImportUI()
    ui.import_materials = ui.import_textures = False
    ui.static_mesh_import_data.set_editor_property("auto_generate_collision", False)
    t.options = ui
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    m = unreal.load_asset(f"{ziel}/{name}")
    for i, p in enumerate(mats[:len(m.static_materials)]):
        m.set_material(i, unreal.load_asset(p))
    sme.remove_collisions(m)
    if kiste:
        sme.add_simple_collisions(m, unreal.ScriptCollisionShapeType.BOX)
    eal.save_asset(m.get_path_name(), only_if_is_dirty=False)
    b = m.get_bounding_box()
    print(f"{TAG} {name}: {b.max.x - b.min.x:.0f} x {b.max.y - b.min.y:.0f} x {b.min.z:.0f}..{b.max.z:.0f} cm, "
          f"Material {[(str(x.material_slot_name), x.material_interface.get_name()) for x in m.static_materials]}")


DUENGER_MI = MAT + "/MI_AshCropPlot_Fertilized"
ERDE_MI = MAT + "/MI_AshCropPlot_Soil"


def erd_mi(pfad, eltern, helligkeit, ton):
    """Kind eines ESRPG-Beetmaterials mit der Ultimate-Farming-Erde – die ESRPG-Farbe kommt aus der Palette T_Environment und passt nicht auf die neuen UVs"""
    if not eal.does_asset_exist(pfad):
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(pfad.split("/")[-1], pfad.rsplit("/", 1)[0], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi = unreal.load_asset(pfad)
    mel = unreal.MaterialEditingLibrary
    mel.set_material_instance_parent(mi, unreal.load_asset(eltern))
    mel.set_material_instance_texture_parameter_value(mi, "Albedo", unreal.load_asset("/Game/Vendor/UltimateFarming/Textures/T_FertileGround_Basecolor"))
    mel.set_material_instance_scalar_parameter_value(mi, "Brightness", helligkeit)
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*ton, 1.0))
    eal.save_asset(pfad, only_if_is_dirty=False)


if "modelle" in sys.argv:
    # Das Beet baut sein Nass-Material (Gießen) aus MainSourceMaterial = MI_CropPlot, den Dünger aus FertilizedSourceMaterial (Dither-Werte) –
    # darum Kinder dieser zwei ESRPG-Materialien statt MI_FertileGround, sonst fehlt das Nass- bzw. Dünger-Einblenden
    erd_mi(ERDE_MI, "/Game/EasySurvivalRPG/Materials/Instances/MI_CropPlot", 0.55, (0.75, 0.65, 0.58))
    erd_mi(DUENGER_MI, "/Game/EasySurvivalRPG/Materials/Instances/MI_CropPlot_Fertilizer", 0.35, (0.36, 0.33, 0.32))
    for g in GROESSEN:
        importieren(f"SM_AshCropPlot_{g}", [ERDE_MI, UF + "MI_WoodenFence_Planters"], True)
        importieren(f"SM_AshCropPlot_{g}_Fertilized", [DUENGER_MI], False)

sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary


def bauteil_modell(bp, bauteil, pfad):
    """Modell eines Bauteils im BP setzen – nur, wenn die Vorlage diesem BP gehört (sonst gehört sie der ESRPG-Elternklasse)"""
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        d = sds.k2_find_subobject_data_from_handle(h)
        o = sdl.get_associated_object(d)
        if o is None or o.get_name().replace("_GEN_VARIABLE", "") != bauteil:
            continue
        o = sdl.get_object_for_blueprint(d, bp)
        if o.get_outer().get_name() != bp.generated_class().get_name():
            print(f"{TAG} {bp.get_name()}: {bauteil} gehört {o.get_outer().get_name()} – nicht gesetzt")
            return
        alt = o.static_mesh.get_name() if o.static_mesh else None
        o.set_editor_property("static_mesh", unreal.load_asset(pfad))
        print(f"{TAG} {bp.get_name()}: {bauteil} {alt} -> {pfad.split('/')[-1]}")
        return
    raise RuntimeError(f"{TAG} {bp.get_name()}: kein Bauteil {bauteil}")


# Bauteil StaticMesh: im Spiel setzt ESRPG das Tabellen-Modell, im Editor zeigt der BP seine Vorlage – beide gleich, damit L_AshTests stimmt
if "bp" in sys.argv:
    for g in GROESSEN:
        bp = unreal.load_asset(BO + g)
        bauteil_modell(bp, "FertilizedMesh", f"{ZIEL}/SM_AshCropPlot_{g}_Fertilized")
        bauteil_modell(bp, "StaticMesh", f"{ZIEL}/SM_AshCropPlot_{g}")
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        cdo = unreal.get_default_object(bp.generated_class())
        cdo.set_editor_property("FertilizedSourceMaterial", unreal.load_asset(DUENGER_MI))
        cdo.set_editor_property("MainSourceMaterial", unreal.load_asset(ERDE_MI))
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        print(f"{TAG} {g}: gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}")

if "futter" in sys.argv:
    FQ, FZ = "G:/AshLager/Quellen/Futter/", "/Game/Ash/Items/Farming/Feeder"
    TROG = ["/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/OldWoodenTrough/MI_OldWoodenTrough",
            "/Game/Vendor/Modular_MedievalTown_WI/Materials/Materialnstances/MI_GrainBag_1_Grain", "/Game/Vendor/UltimateFarming/Materials/MI_Turnip_Fruit"]
    for g in ("PigFeeder", "ChickenFeeder"):
        for art in ("Empty", "Full"):
            importieren(f"SM_Ash{g}_{art}", TROG, True, FQ, FZ)
        bp = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Farming/BP_Building_" + g)
        cdo = unreal.get_default_object(bp.generated_class())
        cdo.set_editor_property("EmptyMesh", unreal.load_asset(f"{FZ}/SM_Ash{g}_Empty"))
        cdo.set_editor_property("FoodMesh", unreal.load_asset(f"{FZ}/SM_Ash{g}_Full"))
        bauteil_modell(bp, "StaticMesh", f"{FZ}/SM_Ash{g}_Empty")
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        print(f"{TAG} {g}: EmptyMesh/FoodMesh -> SM_Ash{g}_Empty/_Full, gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}")
