import unreal, sys
sys.path.insert(0,"G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b=unreal.load_asset("/Game/Ash/Core/SurvivalGamemode")
print("ED43 gm",[n for n in sorted(bt_dsl.graphs(b)) if "ave" in n or "Server" in n])
print("ED43 vars",[str(v) for v in BT.list_variables(b) if "ave" in str(v)])
