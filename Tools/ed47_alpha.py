# ED47: Alpha der Spine-04-Knoten in ABP_SPFP_Manny_FirstPerson setzen (nur Speicher, kein Speichern). Wert aus H:/ASH/Saved/qa/hm/ed47_alpha.txt
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ED47: Play laeuft")
a, b = [float(x) for x in open("H:/ASH/Saved/qa/hm/ed47_alpha.txt").read().split()]
bp = unreal.load_asset("/Game/Ash/Shared/BaseAssets/Animations/UE5_Manny/ABP_SPFP_Manny_FirstPerson")
g = [x for x in BT.list_graphs(bp) if x.get_path_name().endswith(":AnimGraph")][0]
for k in BT.find_nodes(g, ""):
    if k.get_name() in ("AnimGraphNode_ModifyBone_49", "AnimGraphNode_ModifyBone_50"):
        n = k.get_editor_property("node")
        print("ED47 vorher", k.get_name(), n.get_editor_property("alpha"), n.get_editor_property("alpha_input_type"), n.get_editor_property("rotation_mode"))
        n.set_editor_property("alpha_input_type", unreal.AnimAlphaInputType.FLOAT)
        n.set_editor_property("alpha", a if k.get_name().endswith("49") else b)
        k.set_editor_property("node", n)
        BT.write_graph_dsl if False else None
        print("ED47 nachher", k.get_name(), k.get_editor_property("node").get_editor_property("alpha"))
BT.compile_blueprint(bp)
print("ED47 kompiliert")
