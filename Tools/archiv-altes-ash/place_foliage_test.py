# Test-Ressourcen als Foliage im Tal (02.10.2026, Tools/setup_foliage_resources.py): östlich vom Dorfbrunnen drei Fichten,
# eine Eiche, ein Beerenstrauch und ein Moos (je ein Foliage-Typ FT_Ash*), auf den Boden gesetzt.
# Grundlage für Tools/check_foliage_resources.py.
# Mehrfach ausführbar (vorhandene Test-Instanzen bleiben, es kommen keine doppelt dazu).
# Aufruf: Tools/ue_remote.py G:/Game/Tools/place_foliage_test.py --timeout 300   (Editor offen, kein Play)
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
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
R = "/Game/Ash/Items/Resources/"
WELL = unreal.Vector(460.0, 2850.0, 0.0)
# Foliage-Typ, Tausch-Teil, Stellen (dx, dy) ab Brunnen
PLAN = [("FT_AshTree_Spruce", "BP_AshInstanced_Spruce", [(1800.0, -600.0), (1800.0, 0.0), (1800.0, 600.0)]),
        ("FT_AshTree_Oak", "BP_AshInstanced_Oak", [(3200.0, 0.0)]),
        ("FT_AshCollectable_Berry", "BP_AshInstanced_Berry", [(1800.0, 300.0)]),
        ("FT_AshCollectable_Moss", "BP_AshInstanced_Moss", [(1800.0, -300.0)])]
ifas = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor)
for ft_name, ic_name, spots in PLAN:
    ft = unreal.load_asset(R + ft_name)
    ic_cls = unreal.load_asset(R + ic_name).generated_class()
    have = []
    for a in ifas:
        for c in a.get_components_by_class(ic_cls):
            for i in range(c.get_instance_count()):
                have.append(c.get_instance_transform(i, True).translation)
    transforms = []
    for dx, dy in spots:
        x, y = WELL.x + dx, WELL.y + dy
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 20000.0), unreal.Vector(x, y, -20000.0),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
        if not hit:
            print("ASH-FOLTEST kein Boden bei", x, y)
            continue
        p = hit.to_tuple()[4]   # Location
        if any(abs(p.x - h.x) < 100.0 and abs(p.y - h.y) < 100.0 for h in have):   # nur waagerecht: der Strahl trifft sonst den vorhandenen Baum
            continue
        transforms.append(unreal.Transform(location=p, rotation=unreal.Rotator(0, 0, 0), scale=unreal.Vector(1, 1, 1)))
    if transforms:
        unreal.InstancedFoliageActor.add_instances(w, ft, transforms)
        print("ASH-FOLTEST", ft_name, "gesetzt", [(round(t.translation.x), round(t.translation.y), round(t.translation.z)) for t in transforms])
    else:
        print("ASH-FOLTEST", ft_name, "schon da", len(have))
# Schild über den Test-Pflanzen (S7even 03.10.: „Wo?“)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if not any(a.get_actor_label() == "Ash_Test_Schild_Foliage" for a in eas.get_all_level_actors()):
    x, y = WELL.x + 2400.0, WELL.y
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 20000.0), unreal.Vector(x, y, -20000.0),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    z = hit.to_tuple()[4].z if hit else 600.0
    sign = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z + 450.0), unreal.Rotator(0, 180, 0))
    sign.set_actor_label("Ash_Test_Schild_Foliage")
    sign.set_folder_path("Ash/Test")
    t = sign.text_render
    t.set_editor_property("text", "Test: gemalte Ressourcen (Fichte, Eiche, Beeren, Moos)")
    t.set_editor_property("world_size", 45.0)
    t.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    print("ASH-FOLTEST Schild gesetzt")
dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
ok = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
print(f"ASH-FOLTEST gespeichert ({len(dirty)} Pakete): {ok}")
