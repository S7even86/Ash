# Legt /Game/Ash/Core/DT_AshGameplayTags an bzw. füllt sie aus Tools/ash_tables/DT_AshGameplayTags.csv (Quelle).
# Die Tabelle ist in Config/DefaultGameplayTags.ini (GameplayTagTableList) eingetragen; neue Tags greifen nach Editor-Neustart.
import os
import unreal

PATH, NAME = "/Game/Ash/Core", "DT_AshGameplayTags"
csv = open(os.path.join(os.path.dirname(__file__), "ash_tables", "DT_AshGameplayTags.csv"), encoding="utf-8").read()
dt = unreal.load_asset(f"{PATH}/{NAME}")
if not dt:
    factory = unreal.DataTableFactory()
    factory.set_editor_property("struct", unreal.GameplayTagTableRow.static_struct())
    dt = unreal.AssetToolsHelpers.get_asset_tools().create_asset(NAME, PATH, unreal.DataTable, factory)
ok = unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, csv)
unreal.EditorAssetLibrary.save_loaded_asset(dt, only_if_is_dirty=False)
print("ASH Tags", ok, [str(r) for r in unreal.DataTableFunctionLibrary.get_data_table_row_names(dt)])
