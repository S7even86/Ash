# Testkarte: gemalte Ressourcen (Foliage) zum Handtest (03.10.2026). Reihe hinter den Einzel-Ressourcen (x 3800):
# Fichte, Eiche, Beeren, Moos als Foliage (FT_Ash*) + Schild „Gemalt (Foliage)“. Die Axt liegt in der Kiste „Werkzeug“.
# Mehrfach ausführbar. Aufruf: Tools/ue_remote.py G:/Game/Tools/place_foliage_testmap.py --timeout 300 (Editor offen, kein Play)
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests"
R = "/Game/Ash/Items/Resources/"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-FOLTM: Play läuft")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    d = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if d:
        raise RuntimeError(f"ASH-FOLTM: ungespeicherte Karten-Änderungen {d}")
    les.load_level(MAP)
w = ues.get_editor_world()
PLAN = [("FT_AshTree_Spruce", "BP_AshInstanced_Spruce", 3800.0, -900.0),
        ("FT_AshTree_Oak", "BP_AshInstanced_Oak", 3800.0, 0.0),
        ("FT_AshCollectable_Berry", "BP_AshInstanced_Berry", 3800.0, 700.0),
        ("FT_AshCollectable_Moss", "BP_AshInstanced_Moss", 3800.0, 1100.0)]
ifas = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.InstancedFoliageActor)
for ft_name, ic_name, x, y in PLAN:
    ic = unreal.load_asset(R + ic_name).generated_class()
    have = [c.get_instance_transform(i, True).translation for a in ifas for c in a.get_components_by_class(ic)
            for i in range(c.get_instance_count())]
    if any(abs(p.x - x) < 100 and abs(p.y - y) < 100 for p in have):
        print("ASH-FOLTM", ft_name, "schon da")
        continue
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 5000.0), unreal.Vector(x, y, -5000.0),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    p = hit.to_tuple()[4] if hit else unreal.Vector(x, y, 0.0)
    unreal.InstancedFoliageActor.add_instances(w, unreal.load_asset(R + ft_name), [unreal.Transform(location=p)])
    print("ASH-FOLTM", ft_name, "gesetzt bei", round(p.x), round(p.y), round(p.z))
if not any(a.get_actor_label() == "Ash_Test_Schild_Foliage" for a in eas.get_all_level_actors()):
    s = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(3800.0, 100.0, 450.0), unreal.Rotator(0, 180, 0))
    s.set_actor_label("Ash_Test_Schild_Foliage")
    s.set_folder_path("Ash/Test/Schilder")
    t = s.text_render
    t.set_editor_property("text", "Gemalt (Foliage): Fichte, Eiche, Beeren, Moos")
    t.set_editor_property("world_size", 40.0)
    t.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    print("ASH-FOLTM Schild gesetzt")
print("ASH-FOLTM gespeichert", les.save_current_level())
