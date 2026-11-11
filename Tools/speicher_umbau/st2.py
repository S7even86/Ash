import unreal
tid = unreal.Name("ST_AshUI")
csv = unreal.StringTableLibrary.export_table_to_csv_string(tid)
open(r"C:/Users/s7eve/AppData/Local/Temp/claude/611a1e650b1f4753/3cc60f08-9e78-4b53-b51d-1fabd6e8ab6f/scratchpad/st_before.csv", "w", encoding="utf-8").write(str(csv))
print("PROBE rows", str(csv).count("\n"))
