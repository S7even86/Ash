import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g = bt_dsl.graphs(b)["KoerperSichern"]
for f in ("GetAnimInstance", "CastToABP", "SetIsMale", "IsMale"):
    r = BT.find_node_types(g, f, [])
    print("HM-LEADER", f, [str(getattr(x, "type_id", x)) for x in r][:12])
