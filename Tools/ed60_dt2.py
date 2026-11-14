import unreal, collections
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
cols = [str(x) for x in unreal.DataTableFunctionLibrary.get_data_table_column_names(dt)]
names = unreal.DataTableFunctionLibrary.get_data_table_row_names(dt)
col = lambda p: [c for c in cols if c.startswith(p)][0]
A = unreal.DataTableFunctionLibrary.get_data_table_column_as_string(dt, col("Actions"))
T = unreal.DataTableFunctionLibrary.get_data_table_column_as_string(dt, col("ItemType"))
c = collections.Counter()
rows = []
for n, a, t in zip(names, A, T):
    c[(str(t), str(a))] += 1; rows.append((str(n), str(t), str(a)))
for k, v in c.most_common(40): print("CNT", v, k)
for r in rows:
    if "Cloth" in r[0] or "Linen" in r[0]: print("ROW", r)
