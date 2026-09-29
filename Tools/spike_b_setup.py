# Spike B (Plan v2 Task 4): Runtime-Data-Layer + ESRPG-Speichern. Nur auf der lokalen Testkarte /Game/Ash/Spike/Demo_WP.
# Legt DL_SpikeCorrupted (Runtime, Anfangszustand Unloaded) an und hängt 3 Würfel neben dem PlayerStart daran.
import unreal

MAP = "/Game/Ash/Spike/Demo_WP"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
dls = unreal.get_editor_subsystem(unreal.DataLayerEditorSubsystem)
EAL = unreal.EditorAssetLibrary
ELS = unreal.EditorLoadingAndSavingUtils
if ues.get_editor_world().get_path_name() != f"{MAP}.Demo_WP":
    les.load_level(MAP)
world = ues.get_editor_world()

asset_path = "/Game/Ash/Spike/DL_SpikeCorrupted"
asset = EAL.load_asset(asset_path) if EAL.does_asset_exist(asset_path) else \
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("DL_SpikeCorrupted", "/Game/Ash/Spike", unreal.DataLayerAsset, None)
asset.set_editor_property("data_layer_type", unreal.DataLayerType.RUNTIME)
print("ASH-SPB asset:", asset.get_path_name(), asset.get_type())

inst = next((i for i in dls.get_all_data_layers() if i.get_editor_property("data_layer_asset") == asset), None) if hasattr(dls, "get_all_data_layers") else None
if not inst:
    params = unreal.DataLayerCreationParameters()
    params.set_editor_property("data_layer_asset", asset)
    inst = dls.create_data_layer_instance(params)
print("ASH-SPB instance:", inst, "runtime:", inst.is_runtime())
dls.set_data_layer_initial_runtime_state(inst, unreal.DataLayerRuntimeState.UNLOADED)
print("ASH-SPB initial state:", inst.get_initial_runtime_state())

start = next(a for a in eas.get_all_level_actors() if isinstance(a, unreal.PlayerStart)).get_actor_location()
cube = unreal.load_asset("/Engine/BasicShapes/Cube")
cubes = []
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Ash_Spike_Corrupted_"):
        eas.destroy_actor(a)
for i in range(3):
    x, y = start.x + 400 + i * 250, start.y
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, start.z + 2000), unreal.Vector(x, y, start.z - 3000),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    z = hit.to_tuple()[4].z if hit else start.z
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z + 75))
    a.static_mesh_component.set_static_mesh(cube)
    a.set_actor_scale3d(unreal.Vector(1.5, 1.5, 1.5))
    a.set_actor_label(f"Ash_Spike_Corrupted_{i + 1}")
    cubes.append(a)
print("ASH-SPB add to layer:", dls.add_actors_to_data_layer(cubes, inst), [c.get_actor_location() for c in cubes])
print("ASH-SPB actors in layer:", len(dls.get_actors_from_data_layer(inst)))
dirty = list(ELS.get_dirty_map_packages()) + [p for p in ELS.get_dirty_content_packages() if p.get_name().startswith(("/Game/Ash/", "/Game/__External"))]
print("ASH-SPB saving", len(dirty), ELS.save_packages(dirty, True))
