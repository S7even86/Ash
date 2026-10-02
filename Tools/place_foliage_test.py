# Test-Fichten als Foliage im Tal (02.10.2026, Tools/setup_foliage_resources.py): drei Instanzen von FT_AshTree_Spruce
# östlich vom Dorfbrunnen, auf den Boden gesetzt. Grundlage für Tools/check_foliage_resources.py.
# Mehrfach ausführbar (vorhandene Test-Instanzen bleiben, es kommen keine doppelt dazu).
# Aufruf: Tools/ue_remote.py G:/Game/Tools/place_foliage_test.py --timeout 300   (Editor offen, kein Play)
import unreal

MAP = "/Game/Ash/World/Maps/L_AshValley"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-FOLTEST: Play läuft")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    d = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if d:
        raise RuntimeError(f"ASH-FOLTEST: ungespeicherte Karten-Änderungen {d}")
    les.load_level(MAP)
w = ues.get_editor_world()
ft = unreal.load_asset("/Game/Ash/Items/Resources/FT_AshTree_Spruce")
ic_cls = unreal.load_asset("/Game/Ash/Items/Resources/BP_AshInstanced_Spruce").generated_class()
WELL = unreal.Vector(460.0, 2850.0, 0.0)
SPOTS = [(1800.0, -600.0), (1800.0, 0.0), (1800.0, 600.0)]

have = []
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor):
    for c in a.get_components_by_class(ic_cls):
        for i in range(c.get_instance_count()):
            have.append(c.get_instance_transform(i, True).translation)
print("ASH-FOLTEST vorhanden", len(have))

transforms = []
for dx, dy in SPOTS:
    x, y = WELL.x + dx, WELL.y + dy
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 20000.0), unreal.Vector(x, y, -20000.0),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    if not hit:
        print("ASH-FOLTEST kein Boden bei", x, y)
        continue
    p = hit.to_tuple()[4]   # Location
    if any((p - h).length() < 200.0 for h in have):
        continue
    transforms.append(unreal.Transform(location=p, rotation=unreal.Rotator(0, 0, 0), scale=unreal.Vector(1, 1, 1)))
if transforms:
    unreal.InstancedFoliageActor.add_instances(w, ft, transforms)
    print("ASH-FOLTEST gesetzt", [(round(t.translation.x), round(t.translation.y), round(t.translation.z)) for t in transforms])
dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
ok = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
print(f"ASH-FOLTEST gespeichert ({len(dirty)} Pakete): {ok}")
