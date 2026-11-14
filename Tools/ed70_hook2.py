import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
g = bt_dsl.graphs(bp)["EventGraph"]
o = ""
for t in ["CallFunction|InventoryUpdated", "Custom|InventoryUpdated", "CallFunction|Custom|InventoryUpdated", "Utilities|FlowControl|Delay"]:
    try:
        n = BT.create_node(g, t, unreal.IntPoint(5000, 5000)); o += "OK %s %s\n" % (t, BT.get_node_infos([n])[0].type_id if hasattr(BT.get_node_infos([n])[0], "type_id") else n)
        BT.delete_node(n)
    except Exception as e: o += "NO %s %s\n" % (t, str(e)[:100])
print(o); open(OUT, "w").write(o)
