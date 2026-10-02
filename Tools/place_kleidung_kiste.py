# Testkarte: Kiste "Kleidung" (S7even 02.10., Befund t7) mit je einem Leinen-, Woll- und Lederteil für Körper und Beine
# (Beute-Zeile Ash_Debug_Kleidung in Tools/ash_tables/ash_loot_slice.csv → apply_slice.py). Neben den anderen Test-Kisten,
# gleiches Muster wie Tools/create_test_map.py. Mehrfach ausführbar. Editor offen, kein Play.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/place_kleidung_kiste.py --timeout 60
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-KISTE: Play läuft")
if not ues.get_editor_world().get_path_name().startswith(MAP):
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError("ASH-KISTE: ungespeicherte Karten-Änderungen")
    les.load_level(MAP)
actors = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
if "Ash_Test_Kiste_Kleidung" in actors:
    print("ASH-KISTE schon da")
else:
    ref = actors["Ash_Test_Kiste_Paket5"].get_actor_location()
    x, y = ref.x, ref.y + 450.0
    blocking = [l for l, a in actors.items() if (a.get_actor_location() - unreal.Vector(x, y, ref.z)).length() < 200.0]
    if blocking:
        raise RuntimeError(f"ASH-KISTE: Platz belegt von {blocking}")
    loot = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
    cls = unreal.EditorAssetLibrary.load_blueprint_class("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Presets/BP_Container_Crate1")
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, 0.0), unreal.Rotator(roll=0, pitch=0, yaw=180.0))
    a.set_actor_label("Ash_Test_Kiste_Kleidung")
    a.set_folder_path("Ash/Test")
    a.set_editor_property("LootHandle", unreal.DataTableRowHandle(data_table=loot, row_name="Ash_Debug_Kleidung"))
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x - 120.0, y, 180.0), unreal.Rotator(roll=0, pitch=0, yaw=180.0))
    r = t.text_render
    r.set_text(unreal.Text("Kiste: Kleidung"))
    r.set_editor_property("world_size", 42.0)
    r.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    r.set_editor_property("text_render_color", unreal.Color(255, 230, 150, 255))
    t.set_actor_label("Ash_Test_Schild_Kiste_Kleidung")
    t.set_folder_path("Ash/Test/Schilder")
    print("ASH-KISTE gesetzt bei", x, y)
print("ASH-KISTE gespeichert", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False))
