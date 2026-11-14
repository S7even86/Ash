import unreal
dt=unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
out=[]
for n in ["Ash_Cloth_Linen_Legs","Ash_Cloth_Linen_Shirt"]:
    try:
        r=unreal.DataTableFunctionLibrary.get_data_table_row_from_name  # may not exist
    except Exception: r=None
    out.append(n)
out.append(str(dt.get_row_names()[:5]))
import json
s=unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt)
open("H:/ASH/Saved/qa/ui61/dt_item.json","w",encoding="utf-8").write(s)
print("ok", len(s))
