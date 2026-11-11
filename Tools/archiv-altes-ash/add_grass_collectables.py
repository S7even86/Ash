"""Sammelbare Grasbüschel für Fasern (04.10., S7even: "wie der Spieler Fasern per Hand sammeln kann"; Beute Ash_GrassTuft = Fasern 2-3).
Megascans Reetgras (ThatchingGrass, MedievalGameEnvironment-Pack, realistisch, Nanite) in zwei Formen. Aufbau wie die Büsche
(add_bush_collectables.py):
  BP_AshCollectable_Grass_<V>   Kind von ESRPG BP_Collectable_Base: Beute Ash_GrassTuft, nach dem Sammeln weg, wächst in 10 min nach
  BP_AshInstanced_Grass_<V>     Kind von BP_InstancedComponent_Collectable
  FT_AshCollectable_Grass_<V>   Kopie ESRPG FT_Flowers_001, Distanzfeld an, Ausblenden 50-70 m
Mehrfach ausführbar. Aufruf: ue_remote.py "G:/Game/Tools/add_grass_collectables.py" --project Ash   (kein Play)"""
import unreal

TAG = "ASH-GRAS"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
RES = "/Game/Ash/Items/Resources"
ESRPG = "/Game/EasySurvivalRPG/Blueprints/"
G = "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Plants/ThatchingGrass/SM_ThatchingGrass00_"
LOOT = unreal.load_asset(ESRPG + "DataTables/DT_LootLists")
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")


def child_bp(path, parent):
    if not eal.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", parent)
        folder, name = path.rsplit("/", 1)
        tools.create_asset(name, folder, None, f)
    return unreal.load_asset(path)


for v, mesh_name in [("A", "V2"), ("B", "V10")]:
    mesh = unreal.load_asset(G + mesh_name)
    harvest = child_bp(f"{RES}/BP_AshCollectable_Grass_{v}", unreal.load_asset(ESRPG + "InteractionObjects/Collectable/BP_Collectable_Base").generated_class())
    cdo = unreal.get_default_object(harvest.generated_class())
    for k, val in {"DefaultMesh": mesh, "CollectedMesh": None,
                   "LootHandle": unreal.DataTableRowHandle(data_table=LOOT, row_name="Ash_GrassTuft"), "CanRespawn": True,
                   "RespawnTime": 600.0, "Experience": 1.0, "ShouldReturnInstance": False}.items():
        cdo.set_editor_property(k, val)
    unreal.BlueprintEditorLibrary.compile_blueprint(harvest)
    ic = child_bp(f"{RES}/BP_AshInstanced_Grass_{v}",
                  unreal.load_asset(ESRPG + "Components/InstancedComponents/BP_InstancedComponent_Collectable").generated_class())
    ic_cdo = unreal.get_default_object(ic.generated_class())
    ic_cdo.set_editor_property("CollectableActorClass", harvest.generated_class())
    ic_cdo.set_editor_property("SpawnOnServerOnly", True)
    unreal.BlueprintEditorLibrary.compile_blueprint(ic)
    cdo = unreal.get_default_object(harvest.generated_class())
    ft_path = f"{RES}/FT_AshCollectable_Grass_{v}"
    if not eal.does_asset_exist(ft_path):
        eal.duplicate_asset("/Game/EasySurvivalRPG/FoliageType/FT_Flowers_001", ft_path)
    ft = unreal.load_asset(ft_path)
    ft.set_editor_property("mesh", mesh)
    ft.set_editor_property("component_class", ic.generated_class())
    ft.set_editor_property("affect_distance_field_lighting", True)
    iv = unreal.Int32Interval()
    iv.min, iv.max = 5000, 7000
    ft.set_editor_property("cull_distance", iv)
    cdo.set_editor_property("InstancedComponentClass", ic.generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(harvest)
    for a in (ic, ft, harvest):
        a.modify()
        eal.save_loaded_asset(a, False)
    e = mesh.get_bounds().box_extent
    print(f"{TAG} {v}: {mesh.get_name()} ({e.x * 2 / 100:.1f} x {e.z * 2 / 100:.1f} m), "
          f"Bauteil {ft.get_editor_property('component_class').get_name()}, Beute {cdo.get_editor_property('LootHandle').row_name}")
