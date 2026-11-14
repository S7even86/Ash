import unreal
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
cols = [str(c) for c in unreal.DataTableFunctionLibrary.get_data_table_column_names(dt)]
o = str(cols)+"\n"
c = [c for c in cols if c.startswith("Name")][0]
names = [str(n) for n in unreal.DataTableFunctionLibrary.get_data_table_row_names(dt)]
vals = unreal.DataTableFunctionLibrary.get_data_table_column_as_string(dt, c)
for n,v in list(zip(names,vals)):
    if n in ("Ash_Pickaxe_Stone","Ash_Cloth_Linen_Body","Cap","Ash_Hatchet_Stone"): o += "%s -> %s\n" % (n,v)
open(OUT,"w",encoding="utf-8").write(o)
