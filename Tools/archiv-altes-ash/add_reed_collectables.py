"""Sammelbares Schilf an Ufern (04.10., S7even: "Dann importiere das Schilf"; Beute Ash_Reed = Fasern 2-4, später auch Schilf fürs Reetdach).
Megascans Aquatic (Fab, im Lager geholt, nach Vendor/MegascansAquatic). Drei Schilf-Formen A/B/C, Aufbau wie Büsche und Grasbüschel:
  BP_AshCollectable_Reed_<V>   Kind von ESRPG BP_Collectable_Base: Beute Ash_Reed, nach dem Sammeln weg, wächst in 15 min nach
  BP_AshInstanced_Reed_<V>     Kind von BP_InstancedComponent_Collectable
  FT_AshCollectable_Reed_<V>   Kopie ESRPG FT_Flowers_001, Distanzfeld an, Ausblenden 70-100 m
Aufruf: ue_remote.py "G:/Game/Tools/add_reed_collectables.py <MeshA> <MeshB> <MeshC>" --project Ash   (kein Play)"""
import sys
import unreal

TAG = "ASH-SCHILF"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
RES = "/Game/Ash/Items/Resources"
ESRPG = "/Game/EasySurvivalRPG/Blueprints/"
LOOT = unreal.load_asset(ESRPG + "DataTables/DT_LootLists")
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if len(sys.argv) != 4:
    raise RuntimeError(f"{TAG}: drei Mesh-Pfade erwartet")


def child_bp(path, parent):
    if not eal.does_asset_exist(path):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", parent)
        folder, name = path.rsplit("/", 1)
        tools.create_asset(name, folder, None, f)
    return unreal.load_asset(path)


for v, mesh_path in zip("ABC", sys.argv[1:4]):
    mesh = unreal.load_asset(mesh_path)
    if not mesh:
        raise RuntimeError(f"{TAG}: Mesh fehlt {mesh_path}")
    harvest = child_bp(f"{RES}/BP_AshCollectable_Reed_{v}", unreal.load_asset(ESRPG + "InteractionObjects/Collectable/BP_Collectable_Base").generated_class())
    cdo = unreal.get_default_object(harvest.generated_class())
    for k, val in {"DefaultMesh": mesh, "CollectedMesh": None,
                   "LootHandle": unreal.DataTableRowHandle(data_table=LOOT, row_name="Ash_Reed"), "CanRespawn": True,
                   "RespawnTime": 900.0, "Experience": 1.0, "ShouldReturnInstance": False}.items():
        cdo.set_editor_property(k, val)
    unreal.BlueprintEditorLibrary.compile_blueprint(harvest)
    ic = child_bp(f"{RES}/BP_AshInstanced_Reed_{v}",
                  unreal.load_asset(ESRPG + "Components/InstancedComponents/BP_InstancedComponent_Collectable").generated_class())
    ic_cdo = unreal.get_default_object(ic.generated_class())
    ic_cdo.set_editor_property("CollectableActorClass", harvest.generated_class())
    ic_cdo.set_editor_property("SpawnOnServerOnly", True)
    unreal.BlueprintEditorLibrary.compile_blueprint(ic)
    cdo = unreal.get_default_object(harvest.generated_class())
    ft_path = f"{RES}/FT_AshCollectable_Reed_{v}"
    if not eal.does_asset_exist(ft_path):
        eal.duplicate_asset("/Game/EasySurvivalRPG/FoliageType/FT_Flowers_001", ft_path)
    ft = unreal.load_asset(ft_path)
    ft.set_editor_property("mesh", mesh)
    ft.set_editor_property("component_class", ic.generated_class())
    ft.set_editor_property("affect_distance_field_lighting", True)
    iv = unreal.Int32Interval()
    iv.min, iv.max = 7000, 10000
    ft.set_editor_property("cull_distance", iv)
    cdo.set_editor_property("InstancedComponentClass", ic.generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(harvest)
    for a in (ic, ft, harvest):
        a.modify()
        eal.save_loaded_asset(a, False)
    e = mesh.get_bounds().box_extent
    print(f"{TAG} {v}: {mesh.get_name()} ({e.x * 2 / 100:.1f} x {e.z * 2 / 100:.1f} m, Nanite {mesh.get_editor_property('nanite_settings').enabled}), "
          f"Bauteil {ft.get_editor_property('component_class').get_name()}, Beute {cdo.get_editor_property('LootHandle').row_name}")
