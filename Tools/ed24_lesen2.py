import unreal, json
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
d = json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt))
sh2 = lambda v: str(list(v.values())[0] if isinstance(v, dict) and v else v).split("/")[-1]
for x in d:
    a = x["Armor Properties"]; am = a["Armor Mesh"]
    if a["Armor to Add"] in ("Head", "Vest", "Feet") and not x["Name"].startswith("Ash_Cloth"):
        print("ED24b", x["Name"], a["Armor to Add"], sh2(am.get("Male")), sh2(am.get("Female")), sh2(am.get("Metahuman")), "hide", a.get("Hide Mesh"))
print("ED24b Enum", set(x["Armor Properties"]["Armor to Add"] for x in d))
