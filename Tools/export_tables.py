"""Exportiert alle DataTables unter /Game/EasySurvivalRPG/Blueprints/DataTables als CSV und JSON nach G:/Game/Tools/ash_tables."""
import os, unreal
OUT = r"G:/Game/Tools/ash_tables"
os.makedirs(OUT, exist_ok=True)
registry = unreal.AssetRegistryHelpers.get_asset_registry()
filt = unreal.ARFilter(package_paths=["/Game/EasySurvivalRPG/Blueprints/DataTables"], recursive_paths=True,
                       class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "DataTable")])
ok_count = 0
for data in registry.get_assets(filt):
    table = unreal.load_asset(str(data.package_name))
    name = str(data.asset_name)
    csv_ok = unreal.DataTableFunctionLibrary.export_data_table_to_csv_file(table, os.path.join(OUT, name + ".csv"))
    json_ok = unreal.DataTableFunctionLibrary.export_data_table_to_json_file(table, os.path.join(OUT, name + ".json"))
    print(f"ASH-EXPORT {name}: csv={'ok' if csv_ok else 'FEHLER'} json={'ok' if json_ok else 'FEHLER'} rows={len(unreal.DataTableFunctionLibrary.get_data_table_row_names(table))}")
    ok_count += 1 if (csv_ok and json_ok) else 0
print(f"ASH-EXPORT gesamt {ok_count}")
