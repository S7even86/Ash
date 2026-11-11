import unreal, csv, io, collections
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
s = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
open("C:/Users/s7eve/AppData/Local/Temp/claude/dd0163664a6ba518/b78b3855-acc6-48a9-9478-77393a760ee6/scratchpad/dt_itemdata.csv", "w", encoding="utf-8").write(s)
rows = list(csv.reader(io.StringIO(s)))
print("PROBE spalten", rows[0][:40])
