"""U3a: Plattenstand der UMPS-Tabellen als CSV exportieren (nur lesen). Ziel: H:/ASH/Saved/u3/vorher/<Tabelle>.csv
Aufruf: <Engine-Python> Tools/ue_remote.py G:/Game/Tools/ash_tables/u3_export.py --timeout 60"""
import os, unreal
TAG = "ASH-U3EXPORT"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
assert unreal.Paths.get_project_file_path().endswith("ASH/Ash.uproject"), unreal.Paths.get_project_file_path()
ZIEL = "H:/ASH/Saved/u3/vorher"
os.makedirs(ZIEL, exist_ok=True)
P = "/Game/Ash/Core/Data/Inventory/"
for n in ["DT_ItemData", "DT_Crafting_Player", "DT_Crafting_Workbench", "DT_Crafting_Building", "DT_Crafting_Repair", "DT_ShopList",
          "DT_ItemSpawner_Common", "DT_ItemSpawner_Food", "DT_ItemSpawner_LootBox", "DT_ItemSpawner_ToolBox", "DT_ItemSpawner_Ammo",
          "DT_ItemSpawner_Weapons", "DT_ItemSpawner_Airdrop"]:
    t = unreal.EditorAssetLibrary.load_asset(P + n)
    if not t: print(TAG, "fehlt", n); continue
    s = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(t)
    open(f"{ZIEL}/{n}.csv", "w", encoding="utf-8", newline="").write(s)
    print(TAG, n, len(unreal.DataTableFunctionLibrary.get_data_table_row_names(t)), "Zeilen")
