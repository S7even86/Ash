import unreal, json
from editor_toolset.toolsets.data_table import DataTableTools as DT
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
names = [str(n) for n in unreal.DataTableFunctionLibrary.get_data_table_row_names(dt)]
rows = json.loads(DT.get_rows(dt, names))
upd = {}
for n, v in rows.items():
    if v.get("item Type") == "Armor" and "Use" not in v.get("actions", []):
        upd[n] = {"actions": ["Use"] + list(v["actions"])}
print("ED60 zu aendern", len(upd), list(upd)[:5])
print(DT.set_rows(dt, json.dumps(upd)))
rows = json.loads(DT.get_rows(dt, ["Ash_Cloth_Linen_Body", "ClothShirt", "Ash_Cloth_Gold_Body"]))
print({k: v["actions"] for k, v in rows.items()})
print("save", unreal.EditorAssetLibrary.save_loaded_asset(dt, False))
