import unreal
import sys
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance"); eg = bt_dsl.graphs(bp)["EventGraph"]
out = [str(BT.find_node_types.__doc__)[:900]]
for f in ("NetworkFailure", "SwitchOn"):
    try:
        r = BT.find_node_types(eg, f)
        out.append(f + ": " + str(r)[:1500])
    except Exception as e:
        out.append(f + " ERR " + str(e)[:300])
open("H:/ASH/Saved/qa/hm/ed54_bt.txt", "w", encoding="utf-8").write(chr(10).join(out)); print("ED54-BT")
