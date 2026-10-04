"""Sammelbare Büsche (04.10., S7even: "Büsche wo man auch Stöcke heraus bekommt"; Gegenstand Ash_Stick, Beute Ash_Bush).
Brushify GenericBush klein/mittel/groß wie in der Brushify-Demo. Je Größe wie bei den Kräutern (create_resources/setup_foliage_resources):
  BP_AshCollectable_Bush_<G>   Kind von ESRPG BP_Collectable_Base: Beute Ash_Bush, nach dem Sammeln kleinerer Busch (L->M, M->S, S->weg)
  BP_AshInstanced_Bush_<G>     Kind von BP_InstancedComponent_Collectable
  FT_AshCollectable_Bush_<G>   Kopie ESRPG FT_Flowers_001 (Kollision/Einstellungen), Distanzfeld an (Lumen)
Mehrfach ausführbar. Aufruf: ue_remote.py "G:/Game/Tools/add_bush_collectables.py" --project Ash   (kein Play)"""
import unreal

TAG = "ASH-BUSCH"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
RES = "/Game/Ash/Items/Resources"
ESRPG = "/Game/EasySurvivalRPG/Blueprints/"
B = "/Game/Vendor/Brushify/Meshes/Foliage/Bushes/GenericBush/S_GenericBush_"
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


SIZES = [("L", "Large", "Medium"), ("M", "Medium", "Small"), ("S", "Small", None)]
for g, mesh_name, collected in SIZES:
    mesh = unreal.load_asset(B + mesh_name)
    harvest = child_bp(f"{RES}/BP_AshCollectable_Bush_{g}", unreal.load_asset(ESRPG + "InteractionObjects/Collectable/BP_Collectable_Base").generated_class())
    cdo = unreal.get_default_object(harvest.generated_class())
    for k, v in {"DefaultMesh": mesh, "CollectedMesh": unreal.load_asset(B + collected) if collected else None,
                 "LootHandle": unreal.DataTableRowHandle(data_table=LOOT, row_name="Ash_Bush"), "CanRespawn": True,
                 "RespawnTime": 900.0, "Experience": 1.0, "ShouldReturnInstance": False}.items():
        cdo.set_editor_property(k, v)
    unreal.BlueprintEditorLibrary.compile_blueprint(harvest)
    ic = child_bp(f"{RES}/BP_AshInstanced_Bush_{g}",
                  unreal.load_asset(ESRPG + "Components/InstancedComponents/BP_InstancedComponent_Collectable").generated_class())
    ic_cdo = unreal.get_default_object(ic.generated_class())
    ic_cdo.set_editor_property("CollectableActorClass", harvest.generated_class())
    ic_cdo.set_editor_property("SpawnOnServerOnly", True)
    unreal.BlueprintEditorLibrary.compile_blueprint(ic)
    cdo = unreal.get_default_object(harvest.generated_class())
    ft_path = f"{RES}/FT_AshCollectable_Bush_{g}"
    if not eal.does_asset_exist(ft_path):
        eal.duplicate_asset("/Game/EasySurvivalRPG/FoliageType/FT_Flowers_001", ft_path)
    ft = unreal.load_asset(ft_path)
    ft.set_editor_property("mesh", mesh)
    ft.set_editor_property("component_class", ic.generated_class())
    ft.set_editor_property("affect_distance_field_lighting", True)
    cdo.set_editor_property("InstancedComponentClass", ic.generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(harvest)
    for a in (ic, ft, harvest):
        a.modify()
        eal.save_loaded_asset(a, False)
    e = mesh.get_bounds().box_extent
    print(f"{TAG} {g}: {mesh.get_name()} ({e.x * 2 / 100:.1f} x {e.z * 2 / 100:.1f} m), gesammelt -> {collected or 'weg'}, "
          f"Bauteil {ft.get_editor_property('component_class').get_name()}, Beute {cdo.get_editor_property('LootHandle').row_name}")
