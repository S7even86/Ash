"""Brushify-Nadelbäume als fällbare Ernte-Bäume (04.10., S7even: "alle Bäume fällen können"; Spec neues Tal §4: Wälder mit
Brushify Kiefer/Fichte). Je Modell drei Teile unter /Game/Ash/Items/Resources wie bei Eiche/Fichte (create_resources.py +
setup_foliage_resources.py):
  BP_AshTree_<Name>       Ernte-Blueprint, Kind von ESRPG BP_Tree_Base (Beute wie Fichte: Weichholz)
  BP_AshInstanced_<Name>  Tausch-Teil (Kind von BP_InstancedComponent_Tree_Base, TreeClass = Ernte-Blueprint)
  FT_AshTree_<Name>       Foliage-Typ (Kopie ESRPG FT_Palm_001, Modell + Tausch-Teil)
Mehrfach ausführbar. Aufruf: ue_remote.py "G:/Game/Tools/add_brushify_trees.py" --project Ash --timeout 300 (kein Play)"""
import unreal

TAG = "ASH-BTREES"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
RES = "/Game/Ash/Items/Resources"
IO = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/"
IC = "/Game/EasySurvivalRPG/Blueprints/Components/InstancedComponents"
B = "/Game/Vendor/Brushify/Meshes/Foliage/Trees/"
STUMP = "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/BrokenTreeStump/SM_BrokenTreeStump"
LOOT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
MAE = "/Game/Vendor/MAEOakForest/Meshes/Environments/"
OAK_STUMP = MAE + "Logs/SM_Oak_Log_b"
# Name, Modell, Stumpf, Beute (Zeilen-Präfix in DT_LootLists), Haltbarkeit. S7even 04.10.: "unterschiedliche Bäume als Ressourcen-BP"
# Brushify-Kiefer/-Fichte: am 04.10. mittags kurz ausgemustert (sahen flach/eckig aus) – Ursache waren die Render-Einstellungen
# (keine globale Beleuchtung, Foliage nicht im Distanzfeld, Editor auf "Hoch"/87 %), nicht die Modelle; nach der Umstellung wieder drin.
TREES = [("Pine_01", B + "Pine/S_Pine_01", STUMP, "Ash_Tree_Spruce", 100.0), ("Pine_02", B + "Pine/S_Pine_02", STUMP, "Ash_Tree_Spruce", 100.0),
         ("Pine_03", B + "Pine/S_Pine_03", STUMP, "Ash_Tree_Spruce", 100.0), ("Fir_01", B + "Spruce/S_Spruce_01", STUMP, "Ash_Tree_Spruce", 100.0),
         ("Fir_02", B + "Spruce/S_Spruce_02", STUMP, "Ash_Tree_Spruce", 100.0), ("Fir_03", B + "Spruce/S_Spruce_03", STUMP, "Ash_Tree_Spruce", 100.0)]
TREES += [(f"Oak_{v}", MAE + f"Trees/SM_Oak_Tree_{v}", OAK_STUMP, "Ash_Tree_Oak", 150.0) for v in "bcdef"]
EB = "/Game/Vendor/EuropeanBeech/Geometry/SimpleWind/SM_EuropeanBeech_"    # Quixel European Beech (Lager, 04.10. migriert)
TREES += [(f"Beech_0{i}", EB + m, OAK_STUMP, "Ash_Tree_Oak", 150.0) for i, m in ((1, "Forest_01"), (2, "Forest_04"), (3, "Forest_07"), (4, "Field_01"))]


def loot(row):
    return unreal.DataTableRowHandle(data_table=LOOT, row_name=row)


def child_bp(path, parent):
    if not eal.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", parent)
        folder, name = path.rsplit("/", 1)
        tools.create_asset(name, folder, None, f)
    return unreal.load_asset(path)


for name, mesh_path, stump, lp, dur in TREES:
    mesh = unreal.load_asset(mesh_path)
    harvest = child_bp(f"{RES}/BP_AshTree_{name}", unreal.load_asset(IO + "Trees/BP_Tree_Base").generated_class())
    cdo = unreal.get_default_object(harvest.generated_class())
    # Kapitel 8 (Widerspruch 4): Baum-Leben setzt nur noch baum_setup.py werte (ash_schaden.csv); dur wird nicht mehr geschrieben
    for k, v in {"DefaultMesh": mesh, "CuttedMesh": unreal.load_asset(stump),
                 "CanRespawn": True, "RespawnTime": 900.0, "Experience": 5.0,
                 "HitLootHandle": loot(lp + "_Hit"), "DestructLootHandle": loot(lp + "_Destruct"),
                 "DestructTopLootHandle": loot(lp + "_DestructTop"), "FullDestructLootHandle": loot(lp + "_FullDestruct")}.items():
        cdo.set_editor_property(k, v)
    unreal.BlueprintEditorLibrary.compile_blueprint(harvest)
    ic = child_bp(f"{RES}/BP_AshInstanced_{name}", unreal.load_asset(f"{IC}/BP_InstancedComponent_Tree_Base").generated_class())
    ic_cdo = unreal.get_default_object(ic.generated_class())
    ic_cdo.set_editor_property("TreeClass", harvest.generated_class())
    ic_cdo.set_editor_property("SpawnOnServerOnly", True)
    unreal.BlueprintEditorLibrary.compile_blueprint(ic)
    cdo = unreal.get_default_object(harvest.generated_class())     # nach dem Kompilieren neu holen (02.10.)
    ft_path = f"{RES}/FT_AshTree_{name}"
    if not eal.does_asset_exist(ft_path):
        eal.duplicate_asset("/Game/EasySurvivalRPG/FoliageType/FT_Palm_001", ft_path)
    ft = unreal.load_asset(ft_path)
    ft.set_editor_property("mesh", mesh)
    ft.set_editor_property("component_class", ic.generated_class())
    ft.set_editor_property("affect_distance_field_lighting", True)    # ESRPG-Vorlage hat es aus -> Laub ohne Lumen-Licht
    cdo.set_editor_property("InstancedComponentClass", ic.generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(harvest)
    for a in (ic, ft, harvest):
        a.modify()
        eal.save_loaded_asset(a, False)
    if not mesh.get_editor_property("nanite_settings").enabled and mesh.get_num_vertices(0) > 200000:
        unreal.log_warning(f"{TAG} {name}: {mesh.get_num_vertices(0)} Punkte ohne Nanite")
    b = mesh.get_bounds()
    coll = mesh.get_editor_property("body_setup") is not None
    print(f"{TAG} {name}: {mesh.get_name()} Höhe {b.box_extent.z * 2 / 100:.0f} m, Kollision {coll}, "
          f"Tausch-Teil {ft.get_editor_property('component_class').get_name()}, Punkte LOD0 {mesh.get_num_vertices(0)}, "
          f"Nanite {mesh.get_editor_property('nanite_settings').enabled}, LODs {mesh.get_num_lods()}")
