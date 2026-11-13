import unreal, re
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Shared/BaseAssets/Animations/UE5_Manny/ABP_SPFP_Manny_FirstPerson")
g = [x for x in BT.list_graphs(bp) if x.get_path_name().endswith(":AnimGraph")][0]
ks=[k for k in BT.find_nodes(g,"") if k.get_name() in ("AnimGraphNode_ModifyBone_49","AnimGraphNode_ModifyBone_50")]
for i in BT.get_node_infos(ks):
    print("ED47", re.findall(r'name="(\w+)"',str(i)), re.findall(r'value="([^"]*)"',str(i))[:8])
for k in ks:
    n=k.get_editor_property("node"); print("ED47 typ", n.get_editor_property("alpha_input_type"), n.get_editor_property("alpha"))
