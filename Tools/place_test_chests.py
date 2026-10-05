# Entwickler-Hilfe (Plan v2, Task 1 Koop-Test): zwei Test-Kisten hinter den PlayerStarts mit ESRPG-Debug-Beutelisten,
# weil beim direkten PIE-Start kein Startinventar vergeben wird (ESRPG gibt es nur über Hauptmenü → Neues Spiel).
# Label "Ash_Dev_*", Ordner "Ash/Dev". VOR DEM RELEASE ENTFERNEN (Release-Checkliste, Paket 13).
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
CRATE = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Presets/BP_Container_Crate1"
LOOT = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists.DT_LootLists"
CHESTS = [("Ash_Dev_TestKiste_Material", "Debug_CraftingLoot", 300.0), ("Ash_Dev_TestKiste_Werkzeug", "Debug_CommonItems", 700.0)]
Y = 1950.0  # 3 m hinter den PlayerStarts (y = 2250, Blick nach +Y)

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
# Archiv-Tal (05.10.): Weltname ist L_AshValley_Alt, nicht L_AshValley; nie selbst laden (load_level verwirft
# ungespeicherte Änderungen der offenen Karte ohne Nachfrage)
if not ues.get_editor_world().get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshValley_Alt."):
    raise RuntimeError(f"falsche Karte offen: {ues.get_editor_world().get_path_name()} – erst /Game/Ash/Dev/Maps/L_AshValley_Alt öffnen")
world = ues.get_editor_world()
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Ash_Dev_TestKiste"):
        eas.destroy_actor(a)

cls = unreal.EditorAssetLibrary.load_blueprint_class(CRATE)
table = unreal.load_asset(LOOT)
for label, row, x in CHESTS:
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, Y, 3000.0), unreal.Vector(x, Y, -3000.0),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                 unreal.DrawDebugTrace.NONE, True)
    z = hit.to_tuple()[4].z if hit else 100.0
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x, Y, z))
    a.set_actor_label(label)
    a.set_folder_path("Ash/Dev")
    a.set_editor_property("is_spatially_loaded", False)
    handle = unreal.DataTableRowHandle()
    handle.set_editor_property("data_table", table)
    handle.set_editor_property("row_name", row)
    a.set_editor_property("LootHandle", handle)
    print("ASH-CHEST", label, row, a.get_actor_location(), a.get_editor_property("LootHandle").get_editor_property("row_name"))
print("ASH-CHEST saved:", les.save_current_level())
