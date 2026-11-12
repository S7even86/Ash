import unreal, json
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
d = json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt))
for x in d:
    a = x.get("Armor Properties") or {}
    if x.get("Item Type") == "Armor" or a.get("Armor to Add") not in (None, "None"):
        am = a.get("Armor Mesh", {})
        mh = (am.get("Metahuman") or {})
        print("ED22", x["Name"], a.get("Armor to Add"), "M" if am.get("Male") else "-", "MH:" + (list(mh.values())[0].split("/")[-1] if mh else "LEER"))
