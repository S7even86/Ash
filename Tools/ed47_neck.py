# ED47: ModifyBone_50 (spine_04, ohne Wirkung) auf neck_01 umlegen, liest die Pitch-Komponente wie ModifyBone_49. Nur Speicher.
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ED47: Play laeuft")
a49, a50 = [float(x) for x in open("H:/ASH/Saved/qa/hm/ed47_alpha.txt").read().split()]
bone = open("H:/ASH/Saved/qa/hm/ed47_bone.txt").read().strip()
bp = unreal.load_asset("/Game/Ash/Shared/BaseAssets/Animations/UE5_Manny/ABP_SPFP_Manny_FirstPerson")
g = [x for x in BT.list_graphs(bp) if x.get_path_name().endswith(":AnimGraph")][0]
ks = {k.get_name(): k for k in BT.find_nodes(g, "")}
n49, n50, vg = ks["AnimGraphNode_ModifyBone_49"], ks["AnimGraphNode_ModifyBone_50"], ks["K2Node_VariableGet_38"]
i50 = BT.get_node_infos([n50])[0]
iv = BT.get_node_infos([vg])[0]
pin = lambda lst, nm: [p for p in lst if str(p.get_editor_property("name")) == nm][0].get_editor_property("pin_id")
v_pitch = pin(iv.get_editor_property("output_pins"), "Spine Rotation_Pitch")
v_roll = pin(iv.get_editor_property("output_pins"), "Spine Rotation_Roll")
in_roll = pin(i50.get_editor_property("input_pins"), "Rotation_Roll")
in_pitch = pin(i50.get_editor_property("input_pins"), "Rotation_Pitch")
try:
    BT.break_pins(v_roll, in_pitch)
except Exception as e:
    print("ED47 break", str(e)[:120])
try:
    BT.connect_pins(v_pitch, in_roll)
except Exception as e:
    print("ED47 connect", str(e)[:120])
for k, a in ((n49, a49), (n50, a50)):
    n = k.get_editor_property("node")
    n.set_editor_property("alpha", a)
    if k is n50:
        br = n.get_editor_property("bone_to_modify")
        br.set_editor_property("bone_name", bone)
        n.set_editor_property("bone_to_modify", br)
    k.set_editor_property("node", n)
    print("ED47 gesetzt", k.get_name(), a, k.get_editor_property("node").get_editor_property("bone_to_modify").get_editor_property("bone_name"))
BT.compile_blueprint(bp)
print("ED47 kompiliert")
