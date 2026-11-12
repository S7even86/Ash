import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g = bt_dsl.ensure_fn(b, "FigurKopfOwner", ())
V = ["""(fn FigurKopfOwner ()
  (bind _t (Utilities|Casting|CastToThirdPersonCharacter (Components|GetOwner)))
  (bind _ich (Utilities|Equal(Object) (Transformation|GetAttachParent (Class|ThirdPersonCharacter|GetCameraBoom _t)) (Class|ThirdPersonCharacter|GetBodyMesh _t)))
  (Rendering|SetOwnerNoSee (Variables|Default|GetFace) _ich))""",
"""(fn FigurKopfOwner ()
  (bind _t (Utilities|Casting|CastToThirdPersonCharacter (Components|GetOwner)))
  (bind _ich (Class|BPCPlayerComponent|GetFirstPersonView (|GetBP_PlayerComponent _t)))
  (Rendering|SetOwnerNoSee (Variables|Default|GetFace) _ich))"""]
for i, c in enumerate(V):
    for k in BT.find_nodes(g, ""):
        if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name():
            BT.delete_node(k)
    try:
        print("ED38-T ret", i, BT.write_graph_dsl(g, c))
    except Exception as e:
        print("ED38-T", i, "Ausnahme", str(e)[:300])
    print("ED38-T", i, str(BT.read_graph_dsl(g)))
