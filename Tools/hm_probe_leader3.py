import sys
import unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g = bt_dsl.graphs(b)["KoerperSichern"]
for t in ("Components|SkinnedMesh|SetLeaderPoseComponent", "Class|SkinnedMeshComponent|GetLeaderPoseComponent"):
    try:
        r = BT.get_node_type_pins(g, t)
    except Exception as e:
        r = str(e)[:100]
    print("HM-LEADER", t, [str(p.name) for p in list(r.input_pins)], [str(p.name) for p in list(r.output_pins)])
