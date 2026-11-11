import unreal, json
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
j = json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt))
for r in j:
    if r["Name"] in ("Sword","Cap","Apple","Wood","Bow","Scope_Holo","Ash_Mallet"):
        print("PROBE", r["Name"], {k:v for k,v in r.items() if "Type" in k}, str(r.get("Building Data"))[:150])
