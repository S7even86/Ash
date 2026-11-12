import re, unreal
NL = chr(10)
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
zs = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt).split(NL)
for n in ("SmallBoots", "Ash_Cloth_Chain_Feet", "Ash_Cloth_Chain_Body", "Ash_Cloth_Linen_Feet"):
    z = next(z for z in zs if z.startswith(n + ","))
    print("ED24c", n, re.search(r"Armor Mesh=(.*?),Armor Protec", z)[1])
