"""Plattenstand aller Gegenstands-, Rezept-, Spawner- und Händler-Tabellen nach H:/ASH/Saved/m0/ist (nur lesen), für sinn_pruefung.py.
Aufruf: <Engine-Python> Tools/ue_remote.py G:/Game/Tools/ash_tables/m0_export.py --timeout 60"""
import os, unreal
P, Z = "/Game/Ash/Core/Data/Inventory", "H:/ASH/Saved/m0/ist"
os.makedirs(Z, exist_ok=True)
for a in unreal.EditorAssetLibrary.list_assets(P, recursive=False):
    n = a.split("/")[-1].split(".")[0]
    if n == "DT_ItemData" or n.startswith(("DT_Crafting_", "DT_ItemSpawner_", "DT_ShopList")):
        t = unreal.EditorAssetLibrary.load_asset(a)
        open(f"{Z}/{n}.csv", "w", encoding="utf-8", newline="").write(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(t))
        print("ASH-M0EXP", n)
