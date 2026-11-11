"""GASP-Mischform, nach gasp_bewegung.mjs abp4: Knochenfilter der neuen Arm-Schicht in ABP_AshPlayer_MH.
Die Arm-Schicht ist der einzige LayeredBoneBlend im AnimGraph ohne Knochenfilter -> Arme ab Schlüsselbein (clavicle_l/_r),
Drehungen im Modell-Raum wie bei ESRPGs LayeredBoneBlend_0. Aufruf: ue_remote.py "G:/Game/Tools/gasp_abp_arme.py" --project Ash"""
import re
import unreal

TAG = "ASH-GASPARME"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("PIE läuft")
abp = unreal.load_asset("/Game/Ash/Characters/Animations/GASP/ABP_AshPlayer_MH")
lbs = [n for n in unreal.ObjectIterator(unreal.AnimGraphNode_LayeredBoneBlend)
       if n.get_outermost() == abp.get_outermost() and "TRASH" not in n.get_path_name() and n.get_outer().get_name() == "AnimGraph"]
new = [n for n in lbs if "BoneName" not in n.get_editor_property("node").export_text()]
done = [n for n in lbs if 'BoneName="clavicle_l",BlendDepth=0),(BoneName="clavicle_r"' in n.get_editor_property("node").export_text()]
if not new and len(done) == 1:
    print(f"{TAG} schon gesetzt: {done[0].get_name()}")
else:
    if len(new) != 1:
        raise RuntimeError(f"{TAG}: Arm-Schicht nicht eindeutig ({[n.get_name() for n in new]})")
    node = new[0].get_editor_property("node")
    txt = re.sub(r"LayerSetup=\(.*?\)(?=,BlendWeights)", 'LayerSetup=((BranchFilters=((BoneName="clavicle_l",BlendDepth=0),(BoneName="clavicle_r",BlendDepth=0))))',
                 node.export_text()).replace("bMeshSpaceRotationBlend=False", "bMeshSpaceRotationBlend=True")
    node.import_text(txt)
    new[0].set_editor_property("node", node)
    print(f"{TAG} {new[0].get_name()}: {new[0].get_editor_property('node').export_text()[:300]}")
unreal.BlueprintEditorLibrary.compile_blueprint(abp)
unreal.EditorAssetLibrary.save_loaded_asset(abp, only_if_is_dirty=False)
print(f"{TAG} gespeichert")
