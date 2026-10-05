# Setzt bei direkt in L_AshValley aufgestellten ESRPG-Bauteilen (Ash_Res_Workbench/Campfire aus Paket 1) die
# DT_BuildingObjects-Zeile. Ohne sie fehlt dem Lagerfeuer das Modell (ESRPG setzt Modell/Werte im Konstruktions-Skript
# aus BuildingObjectHandle; beim Bauen im Spiel übergibt das Bausystem die Zeile, beim Platzieren im Editor nicht).
import unreal

ROWS = {"BP_Building_Workbench_C": "Building_Workbench", "BP_Building_Campfire_C": "Building_Campfire",
        "BP_Building_Mortar_C": "Building_Mortar"}
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if ues.get_game_world():
    raise RuntimeError("ASH-FIX: Spiel (PIE) läuft – erst beenden")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
# Archiv-Tal (05.10.): Weltname ist L_AshValley_Alt, nicht L_AshValley; nie selbst laden (load_level verwirft
# ungespeicherte Änderungen der offenen Karte ohne Nachfrage)
if not ues.get_editor_world().get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshValley_Alt."):
    raise RuntimeError(f"falsche Karte offen: {ues.get_editor_world().get_path_name()} – erst /Game/Ash/Dev/Maps/L_AshValley_Alt öffnen")
table = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
fixed = []
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    row = ROWS.get(a.get_class().get_name())
    if row and a.get_actor_label().startswith("Ash_"):
        a.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=table, row_name=row))
        fixed.append(a.get_actor_label())
print("ASH-FIX", fixed, "gespeichert:", les.save_current_level())
