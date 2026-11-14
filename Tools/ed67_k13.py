import unreal
ar = unreal.AssetRegistryHelpers.get_asset_registry()
o=""
for a in ar.get_assets_by_path("/Game/Ash/Core/Data", recursive=True):
    if "tart" in str(a.asset_name) or "Equip" in str(a.asset_name): 
        o+="%s\n"%a.package_name
        t=unreal.load_asset(str(a.package_name))
        if isinstance(t,unreal.DataTable): o+=unreal.DataTableFunctionLibrary.export_data_table_to_json_string(t)[:3000]+"\n"
open(OUT,"w",encoding="utf-8").write(o)
