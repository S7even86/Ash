# Bilder-Spike Ich-Sicht: Einstellungen des IK-Knotens in der Spike-Kopie (nach Tools/spike_fp_pose.mjs):
# Knochen hand_r, Ziel und Ellbogen-Richtung in Weltkoordinaten, kein Strecken. Kompiliert und speichert die Kopie.
import unreal

SRC = "/Game/Ash/Characters/Animations/Retargeted/ABP_Jess_MH"
ABP = "/Game/Ash/Dev/Spike/ABP_Jess_MH_FPSpike"
bp = unreal.load_asset(ABP)
def top(n):  # nur Knoten im obersten AnimGraph (die Rücken-Knoten im Zustand ProceduralOffsets bleiben unberührt)
    return n.get_outermost() == bp.get_outermost() and n.get_outer().get_name() == "AnimGraph"


nodes = [n for n in unreal.ObjectIterator(unreal.AnimGraphNode_TwoBoneIK) if top(n)]
print("ASH-FPSPIKE IK-Knoten:", len(nodes))
for n in nodes:
    s = n.get_editor_property("node")
    bone = unreal.BoneReference()
    bone.import_text('(BoneName="hand_r")')
    s.set_editor_property("ik_bone", bone)
    s.set_editor_property("effector_location_space", unreal.BoneControlSpace.BCS_WORLD_SPACE)
    s.set_editor_property("joint_target_location_space", unreal.BoneControlSpace.BCS_WORLD_SPACE)
    s.set_editor_property("allow_stretching", False)
    n.set_editor_property("node", s)
    print("ASH-FPSPIKE", n.get_name(), n.get_editor_property("node").export_text()[:300])
for n in [n for n in unreal.ObjectIterator(unreal.AnimGraphNode_ModifyBone) if top(n)]:
    s = n.get_editor_property("node")
    bone = unreal.BoneReference()
    bone.import_text('(BoneName="hand_r")')
    s.set_editor_property("bone_to_modify", bone)
    s.set_editor_property("rotation_mode", unreal.BoneModificationMode.BMM_ADDITIVE)
    s.set_editor_property("rotation_space", unreal.BoneControlSpace.BCS_BONE_SPACE)
    s.set_editor_property("translation_mode", unreal.BoneModificationMode.BMM_IGNORE)
    s.set_editor_property("scale_mode", unreal.BoneModificationMode.BMM_IGNORE)
    n.set_editor_property("node", s)
    print("ASH-FPSPIKE", n.get_name(), "hand_r additiv im Knochenraum")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print("ASH-FPSPIKE gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
