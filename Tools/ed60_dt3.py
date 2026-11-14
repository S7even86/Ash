import unreal, json
from editor_toolset.toolsets.data_table import DataTableTools as DT
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
r = json.loads(DT.get_rows(dt, ["ClothShirt", "Ash_Cloth_Linen_Body"]))
for k, v in r.items(): print(k, json.dumps(v)[:700])
