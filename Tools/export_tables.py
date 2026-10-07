"""Exportiert alle DataTables unter /Game/EasySurvivalRPG/Blueprints/DataTables und die Ash-Tabellen aus ASH_TABLES als CSV und JSON,
dazu die String Table ST_Ash_UI als CSV, nach G:/Game/Tools/ash_tables."""
import os, unreal
OUT = r"G:/Game/Tools/ash_tables"
os.makedirs(OUT, exist_ok=True)
registry = unreal.AssetRegistryHelpers.get_asset_registry()
filt = unreal.ARFilter(package_paths=["/Game/EasySurvivalRPG/Blueprints/DataTables"], recursive_paths=True,
                       class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "DataTable")])
# Ash-eigene Tabellen außerhalb des ESRPG-Ordners (Interface Task 1)
ASH_TABLES = ["/Game/Ash/UI/Style/DT_AshUiStyle", "/Game/Ash/Core/DT_AshPlaces"]
ok_count = 0
for path in [str(d.package_name) for d in registry.get_assets(filt)] + ASH_TABLES:
    table = unreal.load_asset(path)
    name = path.rsplit("/", 1)[1]
    csv_ok = unreal.DataTableFunctionLibrary.export_data_table_to_csv_file(table, os.path.join(OUT, name + ".csv"))
    json_ok = unreal.DataTableFunctionLibrary.export_data_table_to_json_file(table, os.path.join(OUT, name + ".json"))
    print(f"ASH-EXPORT {name}: csv={'ok' if csv_ok else 'FEHLER'} json={'ok' if json_ok else 'FEHLER'} rows={len(unreal.DataTableFunctionLibrary.get_data_table_row_names(table))}")
    ok_count += 1 if (csv_ok and json_ok) else 0
st_csv = os.path.join(OUT, "ST_Ash_UI.csv")
st_ok = unreal.StringTableLibrary.export_table_to_csv_file("/Game/Ash/Core/Localization/ST_Ash_UI.ST_Ash_UI", st_csv)
if st_ok:
    # Unreal schreibt UTF-16; als UTF-8 (ohne BOM, LF) sieht git die Datei als Text
    text = open(st_csv, encoding="utf-16").read()
    open(st_csv, "w", encoding="utf-8", newline="\n").write(text.replace("\r\n", "\n"))
print(f"ASH-EXPORT ST_Ash_UI: csv={'ok' if st_ok else 'FEHLER'}")
print(f"ASH-EXPORT gesamt {ok_count}")
