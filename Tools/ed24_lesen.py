import unreal, json
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
d = json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt))
sh = lambda v: (list(v.values())[0] if isinstance(v, dict) and v else v)
sh2 = lambda v: str(sh(v)).split("/")[-1]
print("ED24 Keys", [k for k in d[0].keys()])
for x in d:
    if x["Name"].startswith("Ash_Cloth") or x["Name"] == "SmallBoots":
        a = x["Armor Properties"]; am = a["Armor Mesh"]
        print("ED24", x["Name"], a["Armor to Add"], "M=" + sh2(am.get("Male")), "F=" + sh2(am.get("Female")), "MH=" + sh2(am.get("Metahuman")), "hide", a.get("Hide Mesh"), "mat", a.get("Postprocess Material Effect"))
