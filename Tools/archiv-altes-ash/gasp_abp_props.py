"""GASP-Mischform Task 3, zwischen gasp_bewegung.mjs abp1 und abp2: Einstellungen der neuen Knoten in ABP_AshPlayer_MH.
RetargetPoseFromMesh: Quelle = eigenes Bauteil (Pin SourceMeshComponent sichtbar), Umrechner RTG_AshUEFN_To_MH;
SaveCachedPose: Name 'GASPPose'. Danach Neuladen, damit der Pin entsteht (Muster gasp_spike_abp.py der Probe).
Aufruf: ue_remote.py "G:/Game/Tools/gasp_abp_props.py" --project Ash   (Editor offen, kein Play)"""
import unreal

TAG = "ASH-GASPABP"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("PIE läuft")
PATH = "/Game/Ash/Characters/Animations/GASP/ABP_AshPlayer_MH"
abp = unreal.load_asset(PATH)
rtg = unreal.load_asset("/Game/Ash/Characters/Animations/GASP/RTG_AshUEFN_To_MH")


def mine(cls):
    return [n for n in unreal.ObjectIterator(cls) if n.get_outermost() == abp.get_outermost() and "TRASH" not in n.get_path_name()]


rts = mine(unreal.AnimGraphNode_RetargetPoseFromMesh)
if len(rts) != 1:
    raise RuntimeError(f"{TAG}: {len(rts)} Umrechen-Knoten statt 1")
n = rts[0]
pins = n.get_editor_property("show_pin_for_properties")
for o in pins:
    t = o.export_text()
    if 'PropertyName="SourceMeshComponent"' in t:
        o.import_text(t.replace("bShowPin=False", "bShowPin=True"))
n.set_editor_property("show_pin_for_properties", pins)
node = n.get_editor_property("node")
node.import_text(node.export_text().replace("RetargetFrom=ParentSkeletalMeshComponent", "RetargetFrom=CustomSkeletalMeshComponent"))
node.set_editor_property("ik_retargeter_asset", rtg)
n.set_editor_property("node", node)
# vorhandene Zwischenspeicher heißen MainPose, UpperBody, …; der neue ist der einzige ohne Namen
saves = [s for s in mine(unreal.AnimGraphNode_SaveCachedPose) if s.get_editor_property("cache_name") == "GASPPose" or str(s.get_editor_property("cache_name")).startswith("SavedPose")]
if len(saves) != 1:
    raise RuntimeError(f"{TAG}: neuer Zwischenspeicher nicht eindeutig: {[s.get_editor_property('cache_name') for s in mine(unreal.AnimGraphNode_SaveCachedPose)]}")
saves[0].set_editor_property("cache_name", "GASPPose")
abp.modify()
unreal.EditorAssetLibrary.save_loaded_asset(abp, only_if_is_dirty=False)
unreal.EditorLoadingAndSavingUtils.reload_packages([abp.get_outermost()])
abp = unreal.load_asset(PATH)
for n in mine(unreal.AnimGraphNode_RetargetPoseFromMesh):
    print(f"{TAG} Umrechnen {n.get_editor_property('node').export_text()[:160]}")
print(f"{TAG} Zwischenspeicher {[s.get_editor_property('cache_name') for s in mine(unreal.AnimGraphNode_SaveCachedPose)]}")
