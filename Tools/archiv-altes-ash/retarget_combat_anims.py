# Paket 7a Task 5: Kampf-Animationen auf den MetaHuman umrechnen (wie Tools/create_retarget.py + retarget_anims.py für Jess).
# Quellen (übernommen über das Lager, docs/reference/vendor-migrationen.md), beide UE4-Mannequin-Skelett, je eigenes Skelett-Asset:
#   Close Combat Animset:   Treffer-Reaktionen (Root Motion) Vendor/CloseCombatAnimSet/Animations/RootMotion/HitReactions
#   Flexible Combat System: Rolle Vendor/FlexibleCombatSystem/Animations/Common/Roll (S7even 04.10.: „Rolle“)
# Je Quelle ein IK-Rig (Ketten wie IK_Jess: automatisch, Beine bis zum Ballen) und ein Retargeter → MetaHuman (Einstellungen wie
# RTG_Jess_To_MH: Root-Motion-Schritt auf root, Mittelhand/Root ohne Quelle, nur Ziel ausrichten).
# Ergebnis: /Game/Ash/Characters/Animations/{IK_UE4Mannequin_CCA, IK_UE4Mannequin_FCS, RTG_CCA_To_MH, RTG_FCS_To_MH} und
# /Game/Ash/Characters/Animations/Retargeted/<Name>_MH. Mehrfach ausführbar: vorhandene _MH-Animationen werden übersprungen.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/retarget_combat_anims.py --timeout 900   (Editor offen, kein Play)
import unreal

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-CRTG: Play läuft – erst beenden")
AN = "/Game/Ash/Characters/Animations"
OUT = f"{AN}/Retargeted"
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
ik_mh = unreal.load_asset("/MetaHumanCharacter/Animation/Retargeting/IK_MH_IKRig")
V = "/Game/Vendor"
SOURCES = [
    ("CCA", f"{V}/CloseCombatAnimSet/Mannequin/Character/Mesh/SK_Mannequin",
     [f"{V}/CloseCombatAnimSet/Animations/RootMotion/HitReactions/{n}" for n in
      ("NinjaTorsoHit_01", "NinjaTorsoBackHit_01", "NinjaLArmHit_01", "NinjaRArmHit_01", "NinjaHeadHit_01")]),
    ("FCS", f"{V}/FlexibleCombatSystem/DemoRoom/Meshes/SK_Mannequin", [f"{V}/FlexibleCombatSystem/Animations/Common/Roll"]),
]


def get_or_create(name, cls, factory):
    return unreal.load_asset(f"{AN}/{name}") or at.create_asset(name, AN, cls, factory)


for tag, mesh_path, anim_paths in SOURCES:
    src_mesh = unreal.load_asset(mesh_path)
    if not src_mesh:
        raise RuntimeError(f"ASH-CRTG: {mesh_path} fehlt")
    ik = get_or_create(f"IK_UE4Mannequin_{tag}", unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    ikc = unreal.IKRigController.get_controller(ik)
    ikc.set_skeletal_mesh(src_mesh)
    ikc.apply_auto_generated_retarget_definition()
    while ikc.get_num_solvers():
        ikc.remove_solver(0)
    ikc.apply_auto_fbik()
    for side in ("Left", "Right"):
        s = side[0].lower()
        ikc.set_retarget_chain_end_bone(f"{side}Leg", f"ball_{s}")
        ikc.remove_retarget_chain(f"{side}Foot")
    ik.modify()
    eal.save_loaded_asset(ik, only_if_is_dirty=False)

    rtg = get_or_create(f"RTG_{tag}_To_MH", unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_ik_rig(SRC, ik)
    rc.set_ik_rig(TGT, ik_mh)
    rc.set_preview_mesh(SRC, src_mesh)
    rc.set_preview_mesh(TGT, mh_mesh)
    if rc.get_num_retarget_ops() == 0:
        rc.add_default_ops()
    rc.assign_ik_rig_to_all_ops(SRC, ik)
    rc.assign_ik_rig_to_all_ops(TGT, ik_mh)
    root_op = rc.get_op_controller(rc.get_index_of_op_by_name("Root Motion"))
    root_op.set_source_root_bone("root")
    root_op.set_target_root_bone("root")
    root_op.set_target_pelvis_bone("pelvis")
    rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    tc = unreal.IKRigController.get_controller(ik_mh)
    for c in tc.get_retarget_chains():
        t = str(c.get_editor_property("chain_name"))
        if t == "Root" or t.endswith("Metacarpal"):
            rc.set_source_chain("None", t)
    try:
        rc.auto_align_all_bones(TGT)
    except Exception as e:
        print("ASH-CRTG Ausrichtung übersprungen:", e)
    rtg.modify()
    eal.save_loaded_asset(rtg, only_if_is_dirty=False)

    todo = [unreal.EditorAssetLibrary.find_asset_data(p) for p in anim_paths
            if not eal.does_asset_exist(f"{OUT}/{p.split('/')[-1]}_MH")]
    if todo:
        result = unreal.IKRetargetBatchOperation.duplicate_and_retarget(
            todo, src_mesh, mh_mesh, rtg, "", "", "", "_MH", OUT, False, False, True)
        unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in result], True)
        print(f"ASH-CRTG {tag}: umgerechnet", [str(r.asset_name) for r in result])
    else:
        print(f"ASH-CRTG {tag}: schon umgerechnet")
    for p in anim_paths:
        a = unreal.load_asset(f"{OUT}/{p.split('/')[-1]}_MH")
        if a:
            print(f"ASH-CRTG {a.get_name()}: Länge {a.get_play_length():.2f} s, Root Motion {a.get_editor_property('enable_root_motion')}, "
                  f"Skelett {a.get_editor_property('skeleton').get_name()}")
